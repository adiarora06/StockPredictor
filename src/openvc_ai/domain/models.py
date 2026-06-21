from datetime import date, datetime
from pydantic import BaseModel, Field


class AgentCard(BaseModel):
    name: str
    description: str
    capabilities: list[str]
    version: str = "0.1.0"


class ChatMessage(BaseModel):
    role: str
    content: str


class LLMRequest(BaseModel):
    messages: list[ChatMessage]
    temperature: float = 0.2
    max_tokens: int = 1200


class LLMResponse(BaseModel):
    provider: str
    model: str
    content: str


class PricePoint(BaseModel):
    timestamp: date
    close: float


class NewsItem(BaseModel):
    headline: str
    summary: str | None = None
    source: str | None = None
    url: str | None = None
    published_at: datetime | None = None


class ForecastRequest(BaseModel):
    ticker: str = Field(..., examples=["NVDA"])
    horizon_days: int = Field(30, ge=1, le=3650)
    include_news: bool = True


class ForecastResult(BaseModel):
    ticker: str
    horizon_days: int
    current_price: float | None
    expected_price: float | None
    lower_bound: float | None
    upper_bound: float | None
    confidence: float
    explanation: str
    risks: list[str]
    data_notes: list[str]
    # Optional series data used by the frontend dashboard
    price_history: list[PricePoint] | None = None
    # forecast_series is a list of dicts with keys: date (ISO), expected, lower, upper
    forecast_series: list[dict] | None = None
    # sampled simulation paths for visualization: list of lists (each inner list is prices for days 1..horizon)
    forecast_paths: list[list[float]] | None = None
