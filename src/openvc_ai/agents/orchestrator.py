from openvc_ai.adapters.market_data import (
    AlphaVantageMarketDataAdapter,
    FinnhubNewsAdapter,
    price_points_to_frame,
)
from openvc_ai.agents.forecasting import QuantForecastAgent
from openvc_ai.agents.news import NewsAnalysisAgent
from openvc_ai.domain.models import ForecastRequest, ForecastResult
from datetime import timedelta


class CentralA2AOrchestrator:
    """
    A2A-style central coordinator.
    In a full A2A implementation, each agent can be remote and discovered by agent card.
    This MVP keeps agents local but preserves the same separation of responsibilities.
    """

    def __init__(
        self,
        market_data: AlphaVantageMarketDataAdapter,
        news_data: FinnhubNewsAdapter,
        quant_agent: QuantForecastAgent,
        news_agent: NewsAnalysisAgent,
    ):
        self.market_data = market_data
        self.news_data = news_data
        self.quant_agent = quant_agent
        self.news_agent = news_agent

    async def forecast_stock(self, request: ForecastRequest) -> ForecastResult:
        notes: list[str] = []
        news_analysis = "News analysis was not requested."
        news_items = []

        prices = await self.market_data.daily_prices(request.ticker, outputsize="compact")
        price_frame = price_points_to_frame(prices)
        quant = self.quant_agent.forecast(price_frame, request.horizon_days)

        # Build forecast series from the quantitative agent's per-day percentiles if available
        forecast_series = None
        forecast_paths = None
        try:
            last_date = price_frame["date"].iloc[-1]
        except Exception:
            last_date = None

        per_day = quant.get("per_day_percentiles")
        if last_date is not None and per_day:
            forecast_series = []
            for i, p in enumerate(per_day, start=1):
                d = last_date + timedelta(days=i)
                forecast_series.append({
                    "date": d.isoformat(),
                    "p10": p.get("p10"),
                    "p50": p.get("p50"),
                    "p90": p.get("p90"),
                })

        # include sampled simulation paths for visualization if present
        sample_paths = quant.get("sample_paths")
        if sample_paths:
            # annotate paths with dates on the frontend; here just pass numeric arrays
            forecast_paths = sample_paths

        if request.include_news:
            try:
                news_items = await self.news_data.company_news(request.ticker)
                news_analysis = await self.news_agent.analyze(request.ticker, news_items)
            except Exception as exc:
                notes.append(f"News analysis unavailable: {exc}")

        explanation = (
            f"Baseline forecast uses historical daily log returns and Monte Carlo simulation. "
            f"Estimated daily drift: {quant['drift']:.6f}; daily volatility: {quant['volatility']:.6f}.\n\n"
            f"Recent-news interpretation:\n{news_analysis}"
        )
        risks = [
            "This is a statistical forecast, not a guaranteed prediction.",
            "Historical returns may not represent future behavior.",
            "News APIs may miss relevant events or include noisy information.",
            "Earnings, macro shocks, liquidity, and regulatory events can dominate model outputs.",
        ]
        if not news_items and request.include_news:
            risks.append("No recent Finnhub news items were available or news retrieval failed.")

        return ForecastResult(
            ticker=request.ticker.upper(),
            horizon_days=request.horizon_days,
            current_price=quant["current_price"],
            expected_price=quant["expected_price"],
            lower_bound=quant["lower_bound"],
            upper_bound=quant["upper_bound"],
            confidence=quant["confidence"],
            explanation=explanation,
            risks=risks,
            data_notes=notes,
            price_history=prices,
            forecast_series=forecast_series,
            forecast_paths=forecast_paths,
        )
