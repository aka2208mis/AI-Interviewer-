import uuid
from datetime import datetime, timedelta
from typing import Iterable
from sqlmodel import Session, select
from ..models import Interview, Question, Message
from ..schemas import PlannedQuestion


def plan_mix(mode: str, count: int) -> str:
    if mode == "text":
        return "1 introduction, 4 resume projects, 4 role skills, 3 behavioural"
    if count == 3:
        return "1 resume project, 1 role skill, 1 behavioural"
    return "1 introduction, 3 resume projects, 4 role skills, 2 behavioural"


def add_questions(session: Session, interview: Interview, questions: Iterable[PlannedQuestion]) -> list[Question]:
    rows = []
    for position, item in enumerate(questions, start=1):
        row = Question(
            id=str(uuid.uuid4()),
            interview_id=interview.id,
            position=position,
            category=item.category,
            text=item.text,
            resume_reference=item.resume_reference or "",
            expected_points_json=__import__("json").dumps(item.expected_points),
        )
        session.add(row)
        rows.append(row)
    session.commit()
    return rows


def get_questions(session: Session, interview_id: str) -> list[Question]:
    return session.exec(select(Question).where(Question.interview_id == interview_id).order_by(Question.position)).all()


def get_question_answer_count(session: Session, interview_id: str) -> int:
    return len(session.exec(select(Message).where(
        Message.interview_id == interview_id,
        Message.sender == "candidate",
        Message.is_follow_up == False,
    )).all())


def count_follow_ups(session: Session, interview_id: str) -> int:
    return len(session.exec(select(Message).where(
        Message.interview_id == interview_id,
        Message.sender == "candidate",
        Message.is_follow_up == True,
    )).all())


def seconds_left(interview: Interview, max_minutes: int) -> int:
    if not interview.start_time:
        return max_minutes * 60
    deadline = interview.start_time + timedelta(minutes=max_minutes)
    return max(0, int((deadline - datetime.utcnow()).total_seconds()))
