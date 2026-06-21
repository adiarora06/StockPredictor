from openvc_ai.domain.models import AgentCard


class InMemoryAgentRegistry:
    def __init__(self):
        self._cards: dict[str, AgentCard] = {}

    def register(self, card: AgentCard) -> None:
        self._cards[card.name] = card

    def list_cards(self) -> list[AgentCard]:
        return list(self._cards.values())


def default_registry() -> InMemoryAgentRegistry:
    registry = InMemoryAgentRegistry()
    registry.register(AgentCard(
        name="QuantForecastAgent",
        description="Runs historical-return and Monte Carlo based stock forecasts.",
        capabilities=["price_forecast", "volatility_estimation", "monte_carlo"],
    ))
    registry.register(AgentCard(
        name="NewsAnalysisAgent",
        description="Summarizes recent market news and extracts bullish/bearish drivers.",
        capabilities=["news_summary", "sentiment_analysis", "risk_extraction"],
    ))
    registry.register(AgentCard(
        name="InvestmentMemoAgent",
        description="Combines quantitative forecast and news analysis into a research memo.",
        capabilities=["memo_generation", "reasoning", "risk_disclosure"],
    ))
    return registry
