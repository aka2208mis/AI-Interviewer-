from types import SimpleNamespace
from datetime import datetime, timedelta

from sqlmodel import SQLModel, Session, create_engine, select

from backend import main
from backend.models import AuthSession, Interview
from backend.schemas import DemoStartRequest, PlannedQuestion, QuestionPlan, StartInterviewRequest
from backend.services import auth as auth_service


def test_demo_sessions_can_be_created_repeatedly(monkeypatch):
    engine = create_engine("sqlite://")
    SQLModel.metadata.create_all(engine)
    settings = SimpleNamespace(
        GROQ_API_KEY="test-key",
        BEY_API_KEY="",
        VIDEO_PROVIDER="fake",
        DEMO_SESSION_HOURS=2,
        AUTH_SESSION_DAYS=7,
    )
    monkeypatch.setattr(main, "get_settings", lambda: settings)
    monkeypatch.setattr(auth_service, "get_settings", lambda: settings)

    with Session(engine) as session:
        first = main.create_demo_session(DemoStartRequest(mode="text"), session)
        second = main.create_demo_session(DemoStartRequest(mode="text"), session)
        interviews = session.exec(select(Interview)).all()

    assert first["interview_id"] != second["interview_id"]
    assert len(interviews) == 2


def test_demo_question_planning_uses_faster_model(monkeypatch):
    engine = create_engine("sqlite://")
    SQLModel.metadata.create_all(engine)
    settings = SimpleNamespace(
        TEXT_QUESTION_COUNT=1,
        TEXT_MAX_MINUTES=30,
        VIDEO_QUESTION_COUNT=3,
        VIDEO_MAX_MINUTES=3,
    )
    monkeypatch.setattr(main, "get_settings", lambda: settings)

    class FakeLlm:
        chat_model_requested = False

        def structured(self, prompt, model, chat=False, temperature=0):
            self.chat_model_requested = chat
            return QuestionPlan(questions=[
                PlannedQuestion(
                    category="role skill",
                    text="How would you analyze a dataset?",
                    resume_reference="",
                    expected_points=["Clean data", "Explain findings"],
                )
            ])

    fake_llm = FakeLlm()
    monkeypatch.setattr(main, "llm", fake_llm)
    auth = AuthSession(
        id="demo-session",
        token_hash="test-token",
        is_demo=True,
        expires_at=datetime.utcnow() + timedelta(hours=1),
    )
    interview = Interview(
        id="demo-interview",
        name="Demo Candidate",
        role="Data Scientist",
        status="resume_ready",
        profile_json="{}",
        demo_session_id=auth.id,
    )

    with Session(engine) as session:
        session.add(interview)
        session.commit()
        main.start_interview(
            interview.id,
            StartInterviewRequest(mode="text"),
            session,
            auth,
        )

    assert fake_llm.chat_model_requested
