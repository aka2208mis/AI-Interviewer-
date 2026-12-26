from typing import Iterable
from sqlmodel import Session
from ..schemas import QuestionEvaluations
from .llm import GroqClient
from ..prompts import EVALUATOR, SUMMARY_WRITER


def calculate_score(criteria: dict[str, float], asked_count: int, planned_count: int, time_limited: bool = False) -> int | None:
    if asked_count < 2:
        return None
    raw = 10 * (
        0.40 * criteria["knowledge"]
        + 0.25 * criteria["relevance"]
        + 0.20 * criteria["evidence"]
        + 0.15 * criteria["communication"]
    )
    return max(0, min(100, round(raw)))


def average_ratings(evaluations: Iterable[dict]) -> dict[str, float]:
    items = list(evaluations)
    names = ("knowledge", "relevance", "evidence", "communication")
    if not items:
        return {name: 0.0 for name in names}
    return {
        name: sum(item["ratings"][name] for item in items) / len(items)
        for name in names
    }


def score_batches(client: GroqClient, batches: list[list[dict]], previous: list[dict] | None = None) -> list[dict]:
    results = previous or []
    for batch in batches:
        prompt_items = [
            {
                "question_id": item["question_id"],
                "question": item["question"],
                "answer": item["answer"],
                "status": item["status"],
            }
            for item in batch
        ]
        prompt = EVALUATOR.format(items=__import__("json").dumps(prompt_items, ensure_ascii=False))
        output: QuestionEvaluations = client.structured(prompt, QuestionEvaluations)
        for evaluation in output.evaluations:
            item = evaluation.model_dump()
            if item["ratings"]["evidence_quote"]:
                answer = next((b["answer"] for b in batch if b["question_id"] == item["question_id"]), "")
                if item["ratings"]["evidence_quote"].lower() not in answer.lower():
                    item["ratings"]["evidence_quote"] = ""
            results.append(item)
    return results


def score_label(score: int) -> str:
    if score >= 85:
        return "Excellent"
    if score >= 70:
        return "Strong"
    if score >= 50:
        return "Developing"
    return "Needs practice"
