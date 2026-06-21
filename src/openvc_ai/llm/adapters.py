import httpx
from openvc_ai.config.settings import settings
from openvc_ai.domain.models import LLMRequest, LLMResponse
from openvc_ai.llm.ports import LLMPort


class GroqLLMAdapter(LLMPort):
    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.api_key = api_key or settings.groq_api_key
        self.model = model or settings.groq_model

    async def complete(self, request: LLMRequest) -> LLMResponse:
        if not self.api_key:
            raise RuntimeError("GROQ_API_KEY is not configured")

        payload = {
            "model": self.model,
            "messages": [m.model_dump() for m in request.messages],
            "temperature": request.temperature,
            "max_tokens": request.max_tokens,
        }
        headers = {"Authorization": f"Bearer {self.api_key}"}
        async with httpx.AsyncClient(timeout=settings.request_timeout_seconds) as client:
            response = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                json=payload,
                headers=headers,
            )
            response.raise_for_status()
            data = response.json()
        return LLMResponse(
            provider="groq",
            model=self.model,
            content=data["choices"][0]["message"]["content"],
        )


class OpenAILLMAdapter(LLMPort):
    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.api_key = api_key or settings.openai_api_key
        self.model = model or settings.openai_model

    async def complete(self, request: LLMRequest) -> LLMResponse:
        if not self.api_key:
            raise RuntimeError("OPENAI_API_KEY is not configured")

        payload = {
            "model": self.model,
            "messages": [m.model_dump() for m in request.messages],
            "temperature": request.temperature,
            "max_tokens": request.max_tokens,
        }
        headers = {"Authorization": f"Bearer {self.api_key}"}
        async with httpx.AsyncClient(timeout=settings.request_timeout_seconds) as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                json=payload,
                headers=headers,
            )
            response.raise_for_status()
            data = response.json()
        return LLMResponse(
            provider="openai",
            model=self.model,
            content=data["choices"][0]["message"]["content"],
        )


class FallbackLLMRouter(LLMPort):
    def __init__(self, primary: LLMPort, fallback: LLMPort | None = None):
        self.primary = primary
        self.fallback = fallback

    async def complete(self, request: LLMRequest) -> LLMResponse:
        try:
            return await self.primary.complete(request)
        except Exception as primary_error:
            if not self.fallback:
                raise primary_error
            try:
                return await self.fallback.complete(request)
            except Exception:
                raise primary_error
