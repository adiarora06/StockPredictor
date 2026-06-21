from abc import ABC, abstractmethod
from openvc_ai.domain.models import LLMRequest, LLMResponse


class LLMPort(ABC):
    @abstractmethod
    async def complete(self, request: LLMRequest) -> LLMResponse:
        """Generate a response from an LLM provider."""
