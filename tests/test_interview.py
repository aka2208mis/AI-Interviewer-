from datetime import datetime, timedelta
from types import SimpleNamespace

from sqlmodel import SQLModel, Session, create_engine

from backend import main
from backend.models import AuthSession, Interview, Report
from backend.schemas import InterviewSummary
from backend.services.interview import seconds_left, plan_mix


def test_seconds_left():
    interview = Interview(id="1", name="Asha", role="Engineer", start_time=datetime.utcnow())
    assert 1799 <= seconds_left(interview, 30) <= 1800


def test_seconds_left_zero_at_deadline():
    interview = Interview(
        id="1", name="Asha", role="Engineer",
        start_time=datetime.utcnow() - timedelta(minutes=31),
    )
    assert seconds_left(interview, 30) == 0


def test_text_mix():
    assert "1 introduction" in plan_mix("text", 12)


def test_short_video_mix():
    assert "1 resume project" in plan_mix("video", 3)


def test_finish_retries_interview_left_in_scoring(monkeypatch):
    engine = create_engine("sqlite://")
    SQLModel.metadata.create_all(engine)
    auth = AuthSession(
        id="demo-session",
        token_hash="test-token",
        is_demo=True,
        expires_at=datetime.utcnow() + timedelta(hours=1),
    )
    interview = Interview(
        id="scoring-interview",
        name="Demo Candidate",
        role="Engineer",
        mode="text",
        status="scoring",
        demo_session_id=auth.id,
        start_time=datetime.utcnow(),
    )
    settings = SimpleNamespace(
        TEXT_MAX_MINUTES=30,
        VIDEO_MAX_MINUTES=3,
        GROQ_MODEL_MAIN="test-model",
    )
    monkeypatch.setattr(main, "get_settings", lambda: settings)
    monkeypatch.setattr(main, "score_batches", lambda client, batches: [])

    class FakeLlm:
        def structured(self, prompt, model):
            return InterviewSummary(
                strengths=["Clear communication", "Relevant experience", "Structured examples"],
                improvements=["Add measurable outcomes", "Explain trade-offs", "Be more specific"],
            )

    monkeypatch.setattr(main, "llm", FakeLlm())
    with Session(engine) as session:
        session.add(interview)
        session.commit()

        result = main.finish_interview(interview.id, session, auth)

        assert result["status"] == "completed"
        assert session.get(Interview, interview.id).status == "completed"
        assert session.get(Report, interview.id) is not None
