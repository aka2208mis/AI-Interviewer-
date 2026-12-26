import json
import time
from typing import Type, TypeVar
from groq import Groq
from pydantic import BaseModel
from ..config import get_settings

T = TypeVar("T", bound=BaseModel)


class GroqServiceError(Exception):
    def __init__(self, code: str, message: str, retry_after: int = 60):
        super().__init__(message)
        self.code = code
        self.message = message
        self.retry_after = retry_after


class GroqClient:
    def __init__(self):
        settings = get_settings()
        self.main_model = settings.GROQ_MODEL_MAIN
        self.chat_model = settings.GROQ_MODEL_CHAT
        self.client = Groq(api_key=settings.GROQ_API_KEY) if settings.GROQ_API_KEY else None

    def _schema(self, model: Type[T]) -> dict:
        schema = model.model_json_schema()
        schema["additionalProperties"] = False
        return {
            "name": model.__name__,
            "strict": True,
            "schema": schema,
        }

    def structured(self, prompt: str, model: Type[T], chat: bool = False, temperature: float = 0) -> T:
        if self.client is None:
            return self.fake_structured(prompt, model)
        model_name = self.chat_model if chat else self.main_model
        for attempt in range(3):
            try:
                response = self.client.chat.completions.create(
                    model=model_name,
                    messages=[{"role": "user", "content": prompt}],
                    response_format={"type": "json_schema", "json_schema": self._schema(model)},
                    temperature=temperature,
                )
                content = response.choices[0].message.content
                return model.model_validate(json.loads(content))
            except Exception as exc:
                status = getattr(exc, "status_code", None)
                if status == 429 and attempt < 2:
                    time.sleep(2 ** attempt)
                    continue
                if status == 429:
                    raise GroqServiceError("RATE_LIMIT", "Busy, try again in a minute", 60)
                if attempt < 1:
                    time.sleep(1)
                    continue
                raise GroqServiceError("INVALID_LLM_OUTPUT", "The AI returned an invalid response. Please retry.")
        raise GroqServiceError("INVALID_LLM_OUTPUT", "The AI returned an invalid response. Please retry.")

    def fake_structured(self, prompt: str, model: Type[T]) -> BaseModel:
        name = model.__name__
        if name == "Profile":
            return model(summary="Profile extracted for the practice interview.", skills=[], experience=[], projects=[], education=[])
        if name == "QuestionPlan":
            from ..schemas import PlannedQuestion
            count = 12
            import re
            match = re.search(r"Write (\d+) questions", prompt)
            if match:
                count = int(match.group(1))
            questions = []
            mix = ["introduction", "resume project", "role skill", "behavioural"]
            for i in range(count):
                category = mix[(i == 0) * 0 + (1 if i > 0 and i < 5 else 2 if i < 9 else 3)]
                questions.append(PlannedQuestion(
                    category=category,
                    text=f"Interview question {i + 1}: describe a relevant example or approach.",
                    resume_reference="",
                    expected_points=["Situation", "Actions", "Result"],
                ))
            return model(questions=questions)
        if name == "ChatTurn":
            return model(action="next", reply="Thank you. Let's move to the next question.")
        if name == "QuestionEvaluations":
            from ..schemas import CriterionRating, QuestionEvaluation
            import re
            ids = re.findall(r'"question_id"\s*:\s*"([^"]+)"', prompt)
            return model(evaluations=[
                QuestionEvaluation(
                    question_id=qid,
                    status="answered",
                    ratings=CriterionRating(knowledge=7, relevance=7, evidence=6, communication=7, evidence_quote=""),
                    worked="You gave a relevant answer.",
                    missing="Add a more concrete result.",
                    stronger_approach="State the context, action and measurable outcome.",
                ) for qid in ids
            ])
        if name == "InterviewSummary":
            return model(
                strengths=["Clear communication", "Relevant experience", "Structured examples"],
                improvements=["Add measurable outcomes", "Explain trade-offs", "Be more specific"],
            )
        return model()
