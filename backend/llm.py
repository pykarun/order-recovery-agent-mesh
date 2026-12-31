import httpx
from pydantic_settings import BaseSettings, SettingsConfigDict


class OpenAISettings(BaseSettings):
    openai_api_key: str = ""
    openai_model: str = "gpt-4.1-mini"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


class OpenAIAdapter:
    """Optional explanation adapter. The deterministic workflow never depends on it."""

    def __init__(self) -> None:
        settings = OpenAISettings()
        self.api_key = settings.openai_api_key
        self.model = settings.openai_model

    @property
    def enabled(self) -> bool:
        return bool(self.api_key)

    def explain(self, evidence: dict[str, object], recommendation: str) -> str:
        if not self.api_key:
            raise RuntimeError("OPENAI_API_KEY is not configured")
        response = httpx.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={
                "model": self.model,
                "temperature": 0.1,
                "messages": [
                    {
                        "role": "system",
                        "content": "Explain an order-resolution recommendation. Do not invent evidence or change the decision.",
                    },
                    {"role": "user", "content": f"Evidence: {evidence}\nRecommendation: {recommendation}"},
                ],
            },
            timeout=20.0,
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
