from datetime import date, datetime, timedelta, timezone
import httpx
import pandas as pd
from openvc_ai.config.settings import settings
from openvc_ai.domain.models import NewsItem, PricePoint


class AlphaVantageMarketDataAdapter:
    async def daily_prices(self, ticker: str, outputsize: str = "compact") -> list[PricePoint]:
        if not settings.alpha_vantage_api_key:
            raise RuntimeError("ALPHA_VANTAGE_API_KEY is not configured")
        params = {
            "function": "TIME_SERIES_DAILY",
            "symbol": ticker.upper(),
            "outputsize": outputsize,
            "apikey": settings.alpha_vantage_api_key,
        }
        async with httpx.AsyncClient(timeout=settings.request_timeout_seconds) as client:
            response = await client.get("https://www.alphavantage.co/query", params=params)
            response.raise_for_status()
            data = response.json()

        series = data.get("Time Series (Daily)")
        if not series:
            message = data.get("Note") or data.get("Error Message") or str(data)[:300]
            raise RuntimeError(f"Alpha Vantage returned no daily series: {message}")

        points = []
        for day, values in series.items():
            points.append(PricePoint(timestamp=date.fromisoformat(day), close=float(values["4. close"])))
        return sorted(points, key=lambda p: p.timestamp)


class FinnhubNewsAdapter:
    async def company_news(self, ticker: str, days_back: int = 14) -> list[NewsItem]:
        if not settings.finnhub_api_key:
            raise RuntimeError("FINNHUB_API_KEY is not configured")
        today = datetime.now(timezone.utc).date()
        params = {
            "symbol": ticker.upper(),
            "from": (today - timedelta(days=days_back)).isoformat(),
            "to": today.isoformat(),
            "token": settings.finnhub_api_key,
        }
        async with httpx.AsyncClient(timeout=settings.request_timeout_seconds) as client:
            response = await client.get("https://finnhub.io/api/v1/company-news", params=params)
            response.raise_for_status()
            data = response.json()

        items = []
        for item in data[:20]:
            published_at = None
            if item.get("datetime"):
                published_at = datetime.fromtimestamp(item["datetime"], tz=timezone.utc)
            items.append(
                NewsItem(
                    headline=item.get("headline", ""),
                    summary=item.get("summary"),
                    source=item.get("source"),
                    url=item.get("url"),
                    published_at=published_at,
                )
            )
        return items


def price_points_to_frame(points: list[PricePoint]) -> pd.DataFrame:
    return pd.DataFrame([{"date": p.timestamp, "close": p.close} for p in points]).sort_values("date")
