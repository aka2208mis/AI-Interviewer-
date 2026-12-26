import json
import uuid
from datetime import datetime, timedelta
from fastapi import FastAPI, Depends, UploadFile, File, HTTPException, Request, Header
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from .config import get_settings
from .models import (
    Interview, Question, Message, Report, User, AuthSession,
    init_db, get_session, json_list,
)
from .schemas import (
    CreateInterviewRequest, StartInterviewRequest, MessageRequest,
    AuthRequest, DemoStartRequest, Profile, QuestionPlan, ChatTurn, InterviewSummary,
)
from .services.resume import validate_pdf, extract_text
from .services.llm import GroqClient, GroqServiceError
from .services.interview import plan_mix, add_questions, get_questions, seconds_left
from .services.video import get_video_provider, VideoUnavailable
from .services.scoring import score_batches, average_ratings, calculate_score, score_label
from .services.auth import (
    create_auth_session, hash_password, hash_token,
    normalize_email, verify_password,
)
from .prompts import RESUME_READER, QUESTION_PLANNER, TEXT_INTERVIEWER, SUMMARY_WRITER

app = FastAPI(title="AI Interviewer", version="1.1")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
llm = GroqClient()


@app.exception_handler(GroqServiceError)
async def groq_error_handler(request: Request, exc: GroqServiceError):
    status = 503 if exc.code == "RATE_LIMIT" else 502
    return JSONResponse(status_code=status, content={"error": {"code": exc.code, "message": exc.message}})


@app.exception_handler(HTTPException)
async def http_error_handler(request: Request, exc: HTTPException):
    if isinstance(exc.detail, dict) and "error" in exc.detail:
        return JSONResponse(status_code=exc.status_code, content=exc.detail)
    return JSONResponse(status_code=exc.status_code, content={"error": {"code": "REQUEST_ERROR", "message": str(exc.detail)}})


def api_error(status: int, code: str, message: str):
    raise HTTPException(status_code=status, detail={"error": {"code": code, "message": message}})


def get_current_auth_session(
    authorization: str | None = Header(default=None),
    session: Session = Depends(get_session),
) -> AuthSession:
    if not authorization:
        api_error(401, "AUTH_REQUIRED", "Please sign in to continue.")
    scheme, separator, token = authorization.partition(" ")
    if not separator or scheme.lower() != "bearer" or not token.strip():
        api_error(401, "AUTH_REQUIRED", "Please sign in to continue.")
    auth_session = session.exec(
        select(AuthSession).where(AuthSession.token_hash == hash_token(token.strip()))
    ).first()
    if (
        not auth_session
        or auth_session.revoked_at is not None
        or auth_session.expires_at <= datetime.utcnow()
        or (not auth_session.is_demo and not auth_session.user_id)
    ):
        api_error(401, "SESSION_EXPIRED", "Your session expired. Please sign in again.")
    return auth_session


def require_interview_access(interview_id: str, auth: AuthSession, session: Session) -> Interview:
    interview = session.get(Interview, interview_id)
    if not interview:
        api_error(404, "NOT_FOUND", "Interview not found")
    if auth.is_demo:
        if interview.demo_session_id != auth.id:
            api_error(404, "NOT_FOUND", "Interview not found")
    elif interview.owner_user_id != auth.user_id:
        api_error(404, "NOT_FOUND", "Interview not found")
    return interview


@app.on_event("startup")
def startup():
    init_db()
    from datetime import datetime, timedelta
    cutoff = datetime.utcnow() - timedelta(days=7)
    session_cutoff = datetime.utcnow()
    with Session(get_settings_db_engine()) as session:
        old = session.exec(select(Interview).where(Interview.created_at < cutoff)).all()
        for interview in old:
            if interview.bey_agent_id:
                try:
                    get_video_provider().delete_agent(interview.bey_agent_id)
                except Exception:
                    pass
            for model in (Message, Question, Report):
                rows = session.exec(select(model).where(model.interview_id == interview.id)).all()
                for row in rows:
                    session.delete(row)
            session.delete(interview)
        retryable = session.exec(select(Interview).where(Interview.status == "completed", Interview.bey_agent_id != None)).all()
        provider = get_video_provider()
        for interview in retryable:
            try:
                provider.delete_agent(interview.bey_agent_id)
                interview.bey_agent_id = None
                session.add(interview)
            except Exception:
                pass
        expired_sessions = session.exec(
            select(AuthSession).where(AuthSession.expires_at < session_cutoff)
        ).all()
        for auth_session in expired_sessions:
            session.delete(auth_session)
        session.commit()


def get_settings_db_engine():
    from .models import engine
    return engine


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/auth/signup")
def signup(body: AuthRequest, session: Session = Depends(get_session)):
    email = normalize_email(str(body.email))
    existing = session.exec(select(User).where(User.email == email)).first()
    if existing:
        api_error(409, "EMAIL_IN_USE", "An account with this email already exists.")
    user = User(id=str(uuid.uuid4()), email=email, password_hash=hash_password(body.password))
    session.add(user)
    try:
        session.commit()
        session.refresh(user)
    except IntegrityError:
        session.rollback()
        api_error(409, "EMAIL_IN_USE", "An account with this email already exists.")
    auth_session, token = create_auth_session(session, user)
    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_at": auth_session.expires_at.isoformat(),
        "user": {"id": user.id, "email": user.email, "is_demo": False},
    }


@app.post("/api/auth/login")
def login(body: AuthRequest, session: Session = Depends(get_session)):
    email = normalize_email(str(body.email))
    user = session.exec(select(User).where(User.email == email)).first()
    if not user or not verify_password(body.password, user.password_hash):
        api_error(401, "INVALID_CREDENTIALS", "Email or password is incorrect.")
    auth_session, token = create_auth_session(session, user)
    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_at": auth_session.expires_at.isoformat(),
        "user": {"id": user.id, "email": user.email, "is_demo": False},
    }


@app.get("/api/auth/me")
def current_user(auth: AuthSession = Depends(get_current_auth_session), session: Session = Depends(get_session)):
    if auth.is_demo:
        return {"id": None, "email": "Live demo visitor", "is_demo": True}
    user = session.get(User, auth.user_id)
    if not user:
        api_error(401, "SESSION_EXPIRED", "Your session expired. Please sign in again.")
    return {"id": user.id, "email": user.email, "is_demo": False}


@app.post("/api/auth/logout")
def logout(auth: AuthSession = Depends(get_current_auth_session), session: Session = Depends(get_session)):
    auth.revoked_at = datetime.utcnow()
    session.add(auth)
    session.commit()
    return {"logged_out": True}


@app.get("/api/demo/availability")
def demo_availability():
    settings = get_settings()
    return {
        "text_available": bool(settings.GROQ_API_KEY),
        "video_available": (
            settings.VIDEO_PROVIDER.lower() == "bey"
            and bool(settings.BEY_API_KEY)
            and bool(settings.GROQ_API_KEY)
        ),
    }


@app.post("/api/demo/session")
def create_demo_session(
    body: DemoStartRequest,
    session: Session = Depends(get_session),
):
    settings = get_settings()
    if not settings.GROQ_API_KEY:
        api_error(503, "DEMO_UNAVAILABLE", "The live demo is not configured.")
    if body.mode == "video" and not (
        settings.VIDEO_PROVIDER.lower() == "bey" and settings.BEY_API_KEY
    ):
        api_error(503, "VIDEO_UNAVAILABLE", "Real video is not configured. Choose text mode.")

    auth_session, token = create_auth_session(session, None, is_demo=True)
    profile = {
        "summary": "Demo candidate with experience building data products and machine-learning prototypes.",
        "skills": ["Python", "SQL", "Machine learning", "Data analysis"],
        "experience": ["Data analyst intern: prepared datasets and communicated findings to a product team."],
        "projects": ["Customer churn prediction prototype using Python, feature engineering and model evaluation."],
        "education": ["Computer science degree (sample profile)"],
    }
    interview = Interview(
        id=str(uuid.uuid4()),
        name="Demo Candidate",
        role="Data Scientist",
        job_description="A role involving Python, SQL, data analysis, machine learning and clear communication.",
        status="resume_ready",
        profile_json=json.dumps(profile),
        demo_session_id=auth_session.id,
    )
    session.add(interview)
    session.commit()
    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_at": auth_session.expires_at.isoformat(),
        "interview_id": interview.id,
        "profile": profile,
    }


@app.post("/api/interviews")
def create_interview(
    body: CreateInterviewRequest,
    session: Session = Depends(get_session),
    auth: AuthSession = Depends(get_current_auth_session),
):
    if auth.is_demo:
        api_error(403, "DEMO_RESTRICTED", "The demo uses its preloaded sample interview.")
    if not body.name.strip():
        api_error(422, "INVALID_NAME", "Name must contain 1 to 80 characters.")
    interview = Interview(
        id=str(uuid.uuid4()),
        name=body.name.strip(),
        role=body.role.strip(),
        job_description=body.job_description,
        owner_user_id=auth.user_id,
        demo_session_id=auth.id if auth.is_demo else None,
    )
    session.add(interview)
    session.commit()
    session.refresh(interview)
    return {"id": interview.id, "status": interview.status}


@app.post("/api/interviews/{interview_id}/resume")
async def upload_resume(
    interview_id: str,
    resume: UploadFile = File(...),
    session: Session = Depends(get_session),
    auth: AuthSession = Depends(get_current_auth_session),
):
    interview = require_interview_access(interview_id, auth, session)
    if interview.status not in ("created",):
        api_error(409, "INVALID_STATE", "Resume can only be uploaded in created state")
    data = await resume.read()
    try:
        validate_pdf(data)
        text = extract_text(data)
    except ValueError as exc:
        code = str(exc)
        messages = {
            "FILE_TOO_LARGE": "The PDF is larger than 5 MB.",
            "NOT_PDF": "That file is not a PDF.",
            "PASSWORD_PROTECTED": "The PDF is password-protected. Upload an unlocked PDF.",
            "CORRUPT_PDF": "The PDF is corrupt or unreadable.",
            "TOO_MANY_PAGES": "The PDF has more than 5 pages.",
            "SCANNED_PDF": "The PDF looks scanned or has too little text. Upload a text-based PDF.",
        }
        status = 413 if code == "FILE_TOO_LARGE" else 422
        api_error(status, code, messages[code])
    prompt = RESUME_READER.format(resume=text)
    try:
        profile: Profile = llm.structured(prompt, Profile)
    except GroqServiceError:
        raise
    interview.profile_json = profile.model_dump_json()
    interview.status = "resume_ready"
    session.add(interview)
    session.commit()
    return {"profile": profile.model_dump()}


@app.post("/api/interviews/{interview_id}/start")
def start_interview(
    interview_id: str,
    body: StartInterviewRequest,
    session: Session = Depends(get_session),
    auth: AuthSession = Depends(get_current_auth_session),
):
    interview = require_interview_access(interview_id, auth, session)
    if interview.status != "resume_ready":
        api_error(409, "INVALID_STATE", "Upload and read the resume before starting")
    settings = get_settings()
    interview.mode = body.mode
    if body.mode == "text":
        count = settings.TEXT_QUESTION_COUNT
        max_minutes = settings.TEXT_MAX_MINUTES
    else:
        count = settings.VIDEO_QUESTION_COUNT
        max_minutes = settings.VIDEO_MAX_MINUTES
    profile = json.loads(interview.profile_json)
    mix = plan_mix(body.mode, count)
    prompt = QUESTION_PLANNER.format(
        role=interview.role,
        count=count,
        mix=mix,
        profile=json.dumps(profile),
        job_description=interview.job_description or "No job description provided.",
    )
    plan: QuestionPlan = llm.structured(prompt, QuestionPlan, chat=auth.is_demo)
    if len(plan.questions) != count:
        api_error(502, "INVALID_LLM_OUTPUT", "The AI returned the wrong number of questions. Please retry.")
    add_questions(session, interview, plan.questions)
    interview.start_time = datetime.utcnow()
    interview.status = "in_progress"
    questions = get_questions(session, interview_id)

    if body.mode == "text":
        greeting = f"Hi {interview.name}. I'm Rimjhim, your interviewer for the {interview.role} role."
        message = Message(
            id=str(uuid.uuid4()), interview_id=interview_id, question_id=questions[0].id,
            sender="interviewer", content=f"{greeting} {questions[0].text}",
        )
        session.add(message)
        session.commit()
        session.refresh(interview)
        return {
            "status": interview.status,
            "question_number": 1,
            "total_questions": len(questions),
            "is_follow_up": False,
            "reply": message.content,
            "seconds_left": seconds_left(interview, max_minutes),
        }

    provider = get_video_provider()
    try:
        agent_id = provider.create_agent(interview.name, interview.role, [q.text for q in questions], max_minutes)
        interview.bey_agent_id = agent_id
        session.add(interview)
        session.commit()
        return {
            "status": "in_progress",
            "video_url": f"https://bey.chat/{agent_id}",
            "agent_id": agent_id,
        }
    except VideoUnavailable as exc:
        interview.mode = "text"
        greeting = f"Hi {interview.name}. I'm Rimjhim. Video is unavailable, so we'll continue by text."
        message = Message(
            id=str(uuid.uuid4()), interview_id=interview_id, question_id=questions[0].id,
            sender="interviewer", content=f"{greeting} {questions[0].text}",
        )
        session.add(message)
        session.commit()
        return {
            "status": "in_progress",
            "video_fallback": True,
            "video_error": str(exc),
            "question_number": 1,
            "total_questions": len(questions),
            "reply": message.content,
            "seconds_left": seconds_left(interview, settings.TEXT_MAX_MINUTES),
        }


@app.post("/api/interviews/{interview_id}/messages")
def send_message(
    interview_id: str,
    body: MessageRequest,
    session: Session = Depends(get_session),
    auth: AuthSession = Depends(get_current_auth_session),
):
    interview = require_interview_access(interview_id, auth, session)
    if interview.status != "in_progress":
        api_error(409, "INVALID_STATE", "The interview is not in progress")
    if interview.mode != "text":
        api_error(409, "INVALID_STATE", "Video answers are collected after the call")
    if not body.content.strip():
        api_error(422, "EMPTY_ANSWER", "The answer cannot be empty")
    settings = get_settings()
    seconds_left_value = seconds_left(interview, settings.TEXT_MAX_MINUTES)
    if seconds_left_value == 0:
        interview.status = "scoring"
        session.add(interview)
        session.commit()
        api_error(409, "TIME_UP", "The 30-minute limit has ended.")
    questions = get_questions(session, interview_id)
    last_interviewer = session.exec(
        select(Message).where(Message.interview_id == interview_id, Message.sender == "interviewer").order_by(Message.created_at.desc())
    ).first()
    current_question = session.get(Question, last_interviewer.question_id) if last_interviewer and last_interviewer.question_id else questions[0]

    skipped = body.content.strip().lower() in ("[skip]", "[skipped]", "skip")
    if skipped:
        candidate = Message(
            id=str(uuid.uuid4()), interview_id=interview_id, question_id=current_question.id,
            sender="candidate", content="[Skipped]", is_follow_up=False,
        )
        session.add(candidate)
        session.commit()
    else:
        candidate = Message(
            id=str(uuid.uuid4()), interview_id=interview_id, question_id=current_question.id,
            sender="candidate", content=body.content.strip(), is_follow_up=bool(last_interviewer and last_interviewer.is_follow_up),
        )
        session.add(candidate)
        session.commit()

    followup_count = len(session.exec(
        select(Message).where(
            Message.interview_id == interview_id,
            Message.sender == "interviewer",
            Message.is_follow_up == True,
        )
    ).all())
    can_followup = followup_count < settings.TEXT_MAX_FOLLOW_UPS
    if skipped:
        chat = ChatTurn(action="next", reply="")
    else:
        prompt = TEXT_INTERVIEWER.format(
            follow_up_allowed=str(can_followup).lower(),
            question=current_question.text,
            answer=body.content.strip(),
        )
        chat = llm.structured(prompt, ChatTurn, chat=True, temperature=0)

    if chat.action == "follow_up" and can_followup:
        reply = Message(
            id=str(uuid.uuid4()), interview_id=interview_id, question_id=current_question.id,
            sender="interviewer", content=chat.reply, is_follow_up=True,
        )
        session.add(reply)
        session.commit()
        return {
            "status": "in_progress",
            "question_number": current_question.position,
            "total_questions": len(questions),
            "is_follow_up": True,
            "reply": chat.reply,
            "seconds_left": seconds_left(interview, settings.TEXT_MAX_MINUTES),
        }

    next_position = current_question.position + 1
    if next_position <= len(questions):
        next_question = next((q for q in questions if q.position == next_position), None)
        reply = Message(
            id=str(uuid.uuid4()), interview_id=interview_id, question_id=next_question.id,
            sender="interviewer", content=next_question.text,
        )
        session.add(reply)
        session.commit()
        return {
            "status": "in_progress",
            "question_number": next_position,
            "total_questions": len(questions),
            "is_follow_up": False,
            "reply": next_question.text,
            "seconds_left": seconds_left(interview, settings.TEXT_MAX_MINUTES),
        }
    return {
        "status": "ready_to_finish",
        "question_number": len(questions),
        "total_questions": len(questions),
        "is_follow_up": False,
        "reply": "Thank you. You have finished the questions. Generate your report when you are ready.",
        "seconds_left": seconds_left(interview, settings.TEXT_MAX_MINUTES),
    }


@app.post("/api/interviews/{interview_id}/switch")
def switch_to_text(
    interview_id: str,
    session: Session = Depends(get_session),
    auth: AuthSession = Depends(get_current_auth_session),
):
    interview = require_interview_access(interview_id, auth, session)
    if interview.status != "in_progress":
        api_error(409, "INVALID_STATE", "The interview is not in progress")
    settings = get_settings()
    for old in get_questions(session, interview_id):
        session.delete(old)
    profile = json.loads(interview.profile_json)
    count = settings.TEXT_QUESTION_COUNT
    prompt = QUESTION_PLANNER.format(
        role=interview.role,
        count=count,
        mix=plan_mix("text", count),
        profile=json.dumps(profile),
        job_description=interview.job_description or "No job description provided.",
    )
    plan: QuestionPlan = llm.structured(prompt, QuestionPlan, chat=auth.is_demo)
    if len(plan.questions) != count:
        api_error(502, "INVALID_LLM_OUTPUT", "The AI returned the wrong number of questions.")
    interview.mode = "text"
    interview.start_time = datetime.utcnow()
    session.add(interview)
    session.commit()
    questions = add_questions(session, interview, plan.questions)
    greeting = f"Hi {interview.name}. I'm Rimjhim. We switched to text. "
    message = Message(
        id=str(uuid.uuid4()), interview_id=interview_id, question_id=questions[0].id,
        sender="interviewer", content=greeting + questions[0].text,
    )
    session.add(message)
    session.commit()
    return {
        "status": "in_progress",
        "question_number": 1,
        "total_questions": len(questions),
        "reply": message.content,
        "seconds_left": seconds_left(interview, settings.TEXT_MAX_MINUTES),
    }


@app.post("/api/interviews/{interview_id}/finish")
def finish_interview(
    interview_id: str,
    session: Session = Depends(get_session),
    auth: AuthSession = Depends(get_current_auth_session),
):
    interview = require_interview_access(interview_id, auth, session)
    if interview.status == "completed":
        return {"status": "completed", "report_url": f"/api/interviews/{interview_id}/report"}
    if interview.status not in ("in_progress", "video_failed", "scoring", "scoring_failed"):
        api_error(409, "INVALID_STATE", "The interview cannot be finished in this state")

    questions = get_questions(session, interview_id)
    if interview.mode == "video" and interview.bey_agent_id:
        provider = get_video_provider()
        conversation_id = provider.poll_conversation(interview.bey_agent_id)
        if conversation_id:
            interview.bey_conversation_id = conversation_id
            try:
                raw_messages = provider.get_messages(conversation_id)
                user_turns = []
                for item in raw_messages:
                    sender = str(item.get("sender", item.get("role", ""))).lower()
                    content = str(item.get("content", item.get("text", ""))).strip()
                    if sender in ("user", "candidate") and content:
                        user_turns.append(content)
                for position, answer in enumerate(user_turns, start=1):
                    if position > len(questions):
                        break
                    session.add(Message(
                        id=str(uuid.uuid4()), interview_id=interview_id,
                        question_id=questions[position - 1].id,
                        sender="candidate", content=answer,
                    ))
                session.commit()
            except Exception:
                pass
        provider.delete_agent(interview.bey_agent_id)

    interview.status = "scoring"
    session.add(interview)
    session.commit()

    candidate_messages = session.exec(
        select(Message).where(Message.interview_id == interview_id, Message.sender == "candidate").order_by(Message.created_at)
    ).all()
    answered_positions = {session.get(Question, m.question_id).position for m in candidate_messages if m.question_id}
    answer_by_question = {}
    for message in candidate_messages:
        if not message.question_id:
            continue
        answer_by_question.setdefault(message.question_id, [])
        answer_by_question[message.question_id].append(message.content)

    settings = get_settings()
    elapsed = datetime.utcnow() - (interview.start_time or interview.created_at)
    timed_out = elapsed >= timedelta(minutes=settings.TEXT_MAX_MINUTES if interview.mode == "text" else settings.VIDEO_MAX_MINUTES)
    highest_asked = max(answered_positions, default=0)
    batch_items = []
    for question in questions:
        status = "not_asked"
        if question.position <= highest_asked:
            status = "answered" if question.id in answer_by_question and not all(
                a.lower() in ("[skipped]", "[skip]", "skip") for a in answer_by_question[question.id]
            ) else "unanswered"
            if status == "unanswered":
                status = "answered" if question.id in answer_by_question and any(
                    a.lower() not in ("[skipped]", "[skip]", "skip") for a in answer_by_question[question.id]
                ) else "unanswered"
        if timed_out and status == "not_asked":
            continue
        answer = "\n".join(answer_by_question.get(question.id, []))
        if answer.lower().strip() in ("[skipped]", "[skip]", "skip"):
            answer = ""
        batch_items.append({
            "question_id": question.id,
            "question": question.text,
            "answer": answer,
            "status": status,
        })

    batches = [batch_items[i:i + 4] for i in range(0, len(batch_items), 4)]
    if not batch_items:
        batches = []
    try:
        evaluations = score_batches(llm, batches)
    except GroqServiceError:
        interview.status = "scoring_failed"
        session.add(interview)
        session.commit()
        raise

    for evaluation in evaluations:
        if evaluation["status"] in ("unanswered", "not_asked"):
            evaluation["ratings"] = {
                "knowledge": 0, "relevance": 0, "evidence": 0,
                "communication": 0, "evidence_quote": "",
            }

    asked_count = len([p for p in answered_positions if p > 0])
    if asked_count < 2:
        overall_score = None
    else:
        averages = average_ratings(evaluations)
        overall_score = calculate_score(averages, asked_count, len(questions), timed_out)
    criteria = average_ratings(evaluations) if evaluations else {
        "knowledge": 0.0, "relevance": 0.0, "evidence": 0.0, "communication": 0.0,
    }

    ratings_text = json.dumps([
        {
            "question_id": e["question_id"],
            "status": e["status"],
            "ratings": e["ratings"],
            "worked": e["worked"],
            "missing": e["missing"],
        }
        for e in evaluations
    ], ensure_ascii=False)
    summary = llm.structured(SUMMARY_WRITER.format(ratings=ratings_text), InterviewSummary)
    report = session.get(Report, interview_id)
    if report:
        session.delete(report)
    report = Report(
        interview_id=interview_id,
        overall_score=overall_score,
        criteria_json=json.dumps({k: round(v, 2) for k, v in criteria.items()}),
        feedback_json=json.dumps(evaluations),
        strengths_json=summary.model_dump_json(include={"strengths"}),
        improvements_json=summary.model_dump_json(include={"improvements"}),
        model=get_settings().GROQ_MODEL_MAIN,
        prompt_version="1",
    )
    report.strengths_json = json.dumps(summary.strengths)
    report.improvements_json = json.dumps(summary.improvements)
    interview.status = "completed"
    interview.completed_at = datetime.utcnow()
    session.add(report)
    session.add(interview)
    session.commit()
    return {"status": "completed", "report_url": f"/api/interviews/{interview_id}/report"}


@app.get("/api/interviews/{interview_id}")
def get_interview(
    interview_id: str,
    session: Session = Depends(get_session),
    auth: AuthSession = Depends(get_current_auth_session),
):
    interview = require_interview_access(interview_id, auth, session)
    questions = get_questions(session, interview_id)
    messages = session.exec(
        select(Message).where(Message.interview_id == interview_id).order_by(Message.created_at)
    ).all()
    settings = get_settings()
    max_minutes = settings.TEXT_MAX_MINUTES if interview.mode == "text" else settings.VIDEO_MAX_MINUTES
    return {
        "id": interview.id,
        "name": interview.name,
        "role": interview.role,
        "mode": interview.mode,
        "status": interview.status,
        "profile": json.loads(interview.profile_json),
        "questions": [
            {
                "id": q.id, "position": q.position, "category": q.category,
                "text": q.text, "resume_reference": q.resume_reference,
                "expected_points": json_list(q.expected_points_json),
            }
            for q in questions
        ],
        "messages": [
            {
                "id": m.id, "sender": m.sender, "content": m.content,
                "question_id": m.question_id, "is_follow_up": m.is_follow_up,
                "created_at": m.created_at.isoformat(),
            }
            for m in messages
        ],
        "seconds_left": seconds_left(interview, max_minutes),
        "video_url": f"https://bey.chat/{interview.bey_agent_id}" if interview.bey_agent_id else None,
    }


@app.get("/api/interviews/{interview_id}/report")
def get_report(
    interview_id: str,
    session: Session = Depends(get_session),
    auth: AuthSession = Depends(get_current_auth_session),
):
    interview = require_interview_access(interview_id, auth, session)
    report = session.get(Report, interview_id)
    if not report:
        api_error(409, "REPORT_NOT_READY", "The report is not ready")
    return {
        "interview_id": interview_id,
        "overall_score": report.overall_score,
        "label": score_label(report.overall_score) if report.overall_score is not None else "Insufficient practice",
        "criteria": json.loads(report.criteria_json),
        "feedback": json.loads(report.feedback_json),
        "strengths": json_list(report.strengths_json),
        "improvements": json_list(report.improvements_json),
        "model": report.model,
        "prompt_version": report.prompt_version,
        "ai_generated_notice": "This score is AI-generated practice feedback, not a hiring decision.",
    }


@app.delete("/api/interviews/{interview_id}")
def delete_interview(
    interview_id: str,
    session: Session = Depends(get_session),
    auth: AuthSession = Depends(get_current_auth_session),
):
    interview = require_interview_access(interview_id, auth, session)
    if interview.bey_agent_id:
        try:
            get_video_provider().delete_agent(interview.bey_agent_id)
        except Exception:
            pass
    for model in (Message, Question, Report):
        rows = session.exec(select(model).where(model.interview_id == interview_id)).all()
        for row in rows:
            session.delete(row)
    session.delete(interview)
    session.commit()
    return {"deleted": True}
