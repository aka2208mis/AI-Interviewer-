from typing import Optional, Literal
from pydantic import BaseModel, EmailStr, Field, ConfigDict


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class CreateInterviewRequest(StrictModel):
    name: str = Field(min_length=1, max_length=80)
    role: str = Field(min_length=2, max_length=100)
    job_description: str = Field(default="", max_length=3000)


class AuthRequest(StrictModel):
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)


class DemoStartRequest(StrictModel):
    mode: Literal["text", "video"]


class StartInterviewRequest(StrictModel):
    mode: Literal["text", "video"]


class MessageRequest(StrictModel):
    content: str = Field(min_length=1, max_length=2000)


class Profile(StrictModel):
    summary: str
    skills: list[str]
    experience: list[str]
    projects: list[str]
    education: list[str]


class PlannedQuestion(StrictModel):
    category: str
    text: str
    resume_reference: str
    expected_points: list[str] = Field(min_length=2, max_length=4)


class QuestionPlan(StrictModel):
    questions: list[PlannedQuestion]


class ChatTurn(StrictModel):
    action: Literal["follow_up", "next"]
    reply: str


class CriterionRating(StrictModel):
    knowledge: int = Field(ge=0, le=10)
    relevance: int = Field(ge=0, le=10)
    evidence: int = Field(ge=0, le=10)
    communication: int = Field(ge=0, le=10)
    evidence_quote: str


class QuestionEvaluation(StrictModel):
    question_id: str
    status: Literal["answered", "unanswered", "not_asked"]
    ratings: CriterionRating
    worked: str
    missing: str
    stronger_approach: str


class QuestionEvaluations(StrictModel):
    evaluations: list[QuestionEvaluation]


class InterviewSummary(StrictModel):
    strengths: list[str] = Field(min_length=3, max_length=3)
    improvements: list[str] = Field(min_length=3, max_length=3)
