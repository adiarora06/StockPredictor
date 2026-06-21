from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from openvc_ai.adapters.market_data import AlphaVantageMarketDataAdapter, FinnhubNewsAdapter
from openvc_ai.agents.forecasting import QuantForecastAgent
from openvc_ai.agents.news import NewsAnalysisAgent
from openvc_ai.agents.orchestrator import CentralA2AOrchestrator
from openvc_ai.agents.registry import default_registry
from openvc_ai.config.settings import settings
from openvc_ai.domain.models import ForecastRequest
from openvc_ai.llm.adapters import FallbackLLMRouter, GroqLLMAdapter, OpenAILLMAdapter

app = FastAPI(title="OpenVC-AI", version="0.1.0")

# Serve a simple frontend from the `src/openvc_ai/api/static` directory
app.mount("/static", StaticFiles(directory="src/openvc_ai/api/static"), name="static")


@app.get("/", response_class=HTMLResponse)
async def index() -> FileResponse:
    """Return the single-page frontend."""
    return FileResponse("src/openvc_ai/api/static/index.html")


def build_llm_router() -> FallbackLLMRouter:
    primary = GroqLLMAdapter()
    fallback = OpenAILLMAdapter() if settings.openai_api_key else None
    return FallbackLLMRouter(primary=primary, fallback=fallback)


def build_orchestrator() -> CentralA2AOrchestrator:
    llm = build_llm_router()
    return CentralA2AOrchestrator(
        market_data=AlphaVantageMarketDataAdapter(),
        news_data=FinnhubNewsAdapter(),
        quant_agent=QuantForecastAgent(),
        news_agent=NewsAnalysisAgent(llm),
    )


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "primary_llm_provider": settings.primary_llm_provider}


@app.get("/agents")
async def agents() -> list[dict]:
    return [card.model_dump() for card in default_registry().list_cards()]


@app.post("/forecast")
async def forecast(request: ForecastRequest) -> dict:
    result = await build_orchestrator().forecast_stock(request)
    return result.model_dump()


@app.get("/quote")
async def quote(ticker: str) -> dict:
    """Return a lightweight quote: latest close and previous close (if available)."""
    adapter = AlphaVantageMarketDataAdapter()
    try:
        points = await adapter.daily_prices(ticker, outputsize="compact")
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))

    if not points:
        raise HTTPException(status_code=404, detail="No price data")

    latest = points[-1].close
    previous = points[-2].close if len(points) > 1 else None
    return {"ticker": ticker.upper(), "current": latest, "previous": previous}
