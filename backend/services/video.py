import time
from typing import Optional
import requests
from ..config import get_settings


class VideoUnavailable(Exception):
    pass


class FakeVideoProvider:
    def create_agent(self, name: str, role: str, questions: list[str], max_minutes: int) -> str:
        return "fake-agent-" + str(abs(hash(name + role)) % 100000)

    def poll_conversation(self, agent_id: str) -> Optional[str]:
        return "fake-conversation"

    def get_messages(self, conversation_id: str) -> list[dict]:
        return []

    def delete_agent(self, agent_id: str) -> bool:
        return True


class BeyondPresenceProvider:
    BASE = "https://api.bey.dev/v1"

    def __init__(self):
        settings = get_settings()
        self.key = settings.BEY_API_KEY
        self.avatar_id = settings.BEY_AVATAR_ID
        self.external_llm_id = settings.BEY_GROQ_API_ID
        self.headers = {"x-api-key": self.key, "Content-Type": "application/json"}

    def create_agent(self, name: str, role: str, questions: list[str], max_minutes: int) -> str:
        if not self.key:
            raise VideoUnavailable("Beyond Presence is not configured")
        settings = get_settings()
        question_text = "\n".join(f"{i}. {q}" for i, q in enumerate(questions, 1))
        body = {
            "name": "Rimjhim",
            "avatar_id": self.avatar_id,
            "language": "en",
            "greeting": f"Hi {name}, I'm Rimjhim, your interviewer today. Ready to begin?",
            "system_prompt": (
                f"You are Rimjhim, interviewing {name} for {role} in a call of under {max_minutes} minutes.\n"
                f"Ask these {len(questions)} questions in order, one at a time:\n{question_text}\n"
                "Speak in short, natural sentences. Do not use lists or markdown."
            )[:10000],
            "max_session_length_minutes": max_minutes,
        }
        if self.external_llm_id:
            body["llm"] = {
                "type": "openai_compatible",
                "api_id": self.external_llm_id,
                "model": settings.GROQ_MODEL_CHAT,
                "temperature": 0.4,
            }
        try:
            response = requests.post(f"{self.BASE}/agents", headers=self.headers, json=body, timeout=20)
            if response.status_code in (402, 429):
                raise VideoUnavailable("Video quota is unavailable")
            if response.status_code >= 400:
                raise VideoUnavailable(f"Video could not start (HTTP {response.status_code})")
            data = response.json()
            return data.get("id") or data.get("agent_id")
        except requests.RequestException as exc:
            raise VideoUnavailable("Video could not start") from exc

    def poll_conversation(self, agent_id: str) -> Optional[str]:
        for _ in range(12):
            try:
                response = requests.get(f"{self.BASE}/conversations", headers=self.headers, timeout=20)
                if response.ok:
                    for conversation in response.json():
                        if conversation.get("agent_id") == agent_id and conversation.get("status") == "completed":
                            return conversation.get("id") or conversation.get("conversation_id")
            except requests.RequestException:
                pass
            time.sleep(5)
        return None

    def get_messages(self, conversation_id: str) -> list[dict]:
        response = requests.get(
            f"{self.BASE}/conversations/{conversation_id}/messages",
            headers=self.headers,
            timeout=20,
        )
        response.raise_for_status()
        data = response.json()
        return data if isinstance(data, list) else data.get("messages", [])

    def delete_agent(self, agent_id: str) -> bool:
        if not agent_id:
            return True
        try:
            response = requests.delete(f"{self.BASE}/agents/{agent_id}", headers=self.headers, timeout=20)
            return response.status_code in (200, 204)
        except requests.RequestException:
            return False


def get_video_provider():
    settings = get_settings()
    return BeyondPresenceProvider() if settings.VIDEO_PROVIDER.lower() == "bey" else FakeVideoProvider()
