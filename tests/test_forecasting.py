from datetime import date, timedelta
import pandas as pd
from openvc_ai.agents.forecasting import QuantForecastAgent


def test_quant_forecast_returns_bounds():
    start = date(2024, 1, 1)
    prices = pd.DataFrame(
        [{"date": start + timedelta(days=i), "close": 100 + i * 0.25} for i in range(60)]
    )
    result = QuantForecastAgent().forecast(prices, horizon_days=10, simulations=100)
    assert result["current_price"] > 0
    assert result["lower_bound"] < result["upper_bound"]
    assert 0.0 < result["confidence"] <= 0.9
