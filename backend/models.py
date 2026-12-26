import json
from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field, create_engine, Session
from sqlalchemy import Column, DateTime, String, inspect, text
from .config import get_settings


class Interview(SQLModel, table=True):
    __tablename__ = "interviews"

    id: str = Field(primary_key=True)
    name: str
    role: str
    job_description: str = ""
    mode: str = ""
    status: str = "created"
    profile_json: str = "{}"
    owner_user_id: Optional[str] = Field(default=None, index=True)
    demo_session_id: Optional[str] = Field(default=None, index=True)
    bey_agent_id: Optional[str] = None
    bey_conversation_id: Optional[str] = None
    start_time: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=False)))
    created_at: datetime = Field(default_factory=datetime.utcnow, sa_column=Column(DateTime(timezone=False)))
    completed_at: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=False)))


class Question(SQLModel, table=True):
    __tablename__ = "questions"

    id: str = Field(primary_key=True)
    interview_id: str = Field(index=True)
    position: int
    category: str
    text: str
    resume_reference: str = ""
    expected_points_json: str = "[]"


class Message(SQLModel, table=True):
    __tablename__ = "messages"

    id: str = Field(primary_key=True)
    interview_id: str = Field(index=True)
    question_id: Optional[str] = None
    sender: str
    content: str
    is_follow_up: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow, sa_column=Column(DateTime(timezone=False)))


class Report(SQLModel, table=True):
    __tablename__ = "reports"

    interview_id: str = Field(primary_key=True)
    overall_score: Optional[int] = None
    criteria_json: str = "{}"
    feedback_json: str = "[]"
    strengths_json: str = "[]"
    improvements_json: str = "[]"
    model: str = ""
    prompt_version: str = "1"


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: str = Field(primary_key=True)
    email: str = Field(sa_column=Column(String(320), unique=True, index=True, nullable=False))
    password_hash: str
    created_at: datetime = Field(default_factory=datetime.utcnow, sa_column=Column(DateTime(timezone=False)))


class AuthSession(SQLModel, table=True):
    __tablename__ = "auth_sessions"

    id: str = Field(primary_key=True)
    token_hash: str = Field(sa_column=Column(String(64), unique=True, index=True, nullable=False))
    user_id: Optional[str] = Field(default=None, index=True)
    is_demo: bool = False
    expires_at: datetime = Field(sa_column=Column(DateTime(timezone=False), nullable=False))
    revoked_at: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=False)))
    created_at: datetime = Field(default_factory=datetime.utcnow, sa_column=Column(DateTime(timezone=False)))


settings = get_settings()
engine = create_engine(settings.DATABASE_URL, connect_args={"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {})


def init_db() -> None:
    SQLModel.metadata.create_all(engine)
    if engine.dialect.name == "sqlite":
        columns = {column["name"] for column in inspect(engine).get_columns("interviews")}
        with engine.begin() as connection:
            if "owner_user_id" not in columns:
                connection.execute(text("ALTER TABLE interviews ADD COLUMN owner_user_id VARCHAR"))
            if "demo_session_id" not in columns:
                connection.execute(text("ALTER TABLE interviews ADD COLUMN demo_session_id VARCHAR"))
            connection.execute(text(
                "CREATE INDEX IF NOT EXISTS ix_interviews_owner_user_id ON interviews (owner_user_id)"
            ))
            connection.execute(text(
                "CREATE INDEX IF NOT EXISTS ix_interviews_demo_session_id ON interviews (demo_session_id)"
            ))


def get_session():
    with Session(engine) as session:
        yield session


def json_list(value: str) -> list:
    try:
        parsed = json.loads(value)
        return parsed if isinstance(parsed, list) else []
    except json.JSONDecodeError:
        return []
