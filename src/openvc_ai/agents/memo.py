from openvc_ai.domain.models import ChatMessage, ForecastResult, LLMRequest
from openvc_ai.llm.ports import LLMPort


class InvestmentMemoAgent:
    def __init__(self, llm: LLMPort):
        self.llm = llm

    async def write_memo(self, forecast: ForecastResult, news_analysis: str) -> str:
        response = await self.llm.complete(
            LLMRequest(
                messages=[
                    ChatMessage(
                        role="system",
                        content=(
                            "You write cautious investment research memos. Include assumptions, risks, "
                            "and why the model may be wrong. This is not financial advice."
                        ),
                    ),
                    ChatMessage(
                        role="user",
                        content=(
                            f"Forecast object:\n{forecast.model_dump()}\n\n"
                            f"News analysis:\n{news_analysis}\n\n"
                            "Write a concise investment memo."
                        ),
                    ),
                ],
                temperature=0.2,
                max_tokens=1000,
            )
        )
        return response.content
