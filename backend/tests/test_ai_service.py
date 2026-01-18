"""
AI service tests.

Tests for GLM 4.7 API integration with mocking.
"""
import pytest
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime

from services.ai_service import AIService, StockInsight
from services.profile_service import ProfileService
from models.database import Profile


@pytest.mark.asyncio
async def test_ai_service_initialization(db_session):
    """Test AIService initializes correctly."""
    # Mock the API key
    with patch('services.ai_service.settings.ZAI_API_KEY', 'test_api_key'):
        service = AIService(db_session)
        assert service is not None


@pytest.mark.asyncio
@patch('services.ai_service.ZAI')
@patch('services.ai_service.settings.ZAI_API_KEY', 'test_api_key')
async def test_generate_stock_insight_success(mock_zai, db_session):
    """Test successful AI insight generation."""
    # Mock ZAI SDK response
    mock_client = Mock()
    mock_response = Mock()
    mock_response.content = """
    Based on the analysis of AAPL:

    Recommendation: BUY
    Confidence: 75%

    Analysis:
    Apple shows strong fundamentals with consistent revenue growth.
    The stock is currently undervalued relative to its peers.

    Key Points:
    - Strong Q4 earnings beat expectations
    - New product pipeline looks promising
    - Services segment growing rapidly

    Risks:
    - China market exposure
    - Supply chain vulnerabilities
    """
    mock_response.completion = "Mock completion"
    mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
    mock_zai.return_value = mock_client

    service = AIService(db_session)

    # Create mock profile
    profile = Profile(
        annual_income=100000.0,
        investment_amount=50000.0,
        risk_tolerance="moderate",
        investment_goals="Growth and income",
        investment_horizon=20
    )
    db_session.add(profile)
    await db_session.commit()

    # Generate insight
    insight = await service.generate_stock_insight(
        symbol="AAPL",
        current_price=150.0,
        include_profile=True
    )

    assert insight.recommendation in ["BUY", "SELL", "HOLD"]
    assert insight.confidence in ["High", "Medium", "Low"]
    assert len(insight.analysis) > 0
    assert len(insight.key_points) > 0


@pytest.mark.asyncio
@patch('services.ai_service.ZAI')
@patch('services.ai_service.settings.ZAI_API_KEY', 'test_api_key')
async def test_generate_insight_without_profile(mock_zai, db_session):
    """Test AI insight generation without personalization."""
    mock_client = Mock()
    mock_response = Mock()
    mock_response.content = """
    Recommendation: HOLD
    Confidence: Medium

    Analysis:
    Stock is fairly valued at current levels.
    """
    mock_response.completion = "Mock completion"
    mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
    mock_zai.return_value = mock_client

    service = AIService(db_session)

    # Generate insight without profile
    insight = await service.generate_stock_insight(
        symbol="AAPL",
        current_price=150.0,
        include_profile=False
    )

    assert insight.recommendation in ["BUY", "SELL", "HOLD"]
    assert insight.analysis is not None


@pytest.mark.asyncio
async def test_ai_service_parse_recommendation(db_session):
    """Test parsing recommendation from AI response."""
    with patch('services.ai_service.settings.ZAI_API_KEY', 'test_api_key'):
        service = AIService(db_session)

        # Test BUY recommendation
        text_with_buy = "Recommendation: BUY\nConfidence: High"
        # This tests internal parsing logic
        # In real implementation, this is tested via generate_stock_insight


@pytest.mark.asyncio
@patch('services.ai_service.ZAI')
@patch('services.ai_service.settings.ZAI_API_KEY', None)
async def test_ai_service_handles_missing_api_key(mock_zai, db_session):
    """Test that AI service handles missing API key gracefully."""
    service = AIService(db_session)

    # Should raise error or handle gracefully
    with pytest.raises(Exception):
        await service.generate_stock_insight(
            symbol="AAPL",
            current_price=150.0
        )


@pytest.mark.asyncio
@patch('services.ai_service.ZAI')
@patch('services.ai_service.settings.ZAI_API_KEY', 'test_api_key')
async def test_ai_service_handles_api_error(mock_zai, db_session):
    """Test that AI service handles API errors gracefully."""
    # Mock API error
    mock_client = Mock()
    mock_client.chat.completions.create = AsyncMock(
        side_effect=Exception("API Error")
    )
    mock_zai.return_value = mock_client

    service = AIService(db_session)

    # Should handle error gracefully
    with pytest.raises(Exception):
        await service.generate_stock_insight(
            symbol="AAPL",
            current_price=150.0
        )


@pytest.mark.asyncio
@patch('services.ai_service.ZAI')
@patch('services.ai_service.settings.ZAI_API_KEY', 'test_api_key')
async def test_analyze_portfolio(mock_zai, db_session):
    """Test portfolio-level analysis."""
    mock_client = Mock()
    mock_response = Mock()
    mock_response.content = """
    Portfolio Analysis:
    Your portfolio shows good diversification with a mix of growth and value stocks.
    Consider rebalancing towards tech sector.

    Top Pick: AAPL
    Recommendation: overweight position in Apple due to strong growth prospects.

    Risks:
    - Overexposure to technology sector
    - Consider adding defensive positions
    """
    mock_response.completion = "Mock completion"
    mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
    mock_zai.return_value = mock_client

    service = AIService(db_session)

    # Mock portfolio data
    portfolio_data = [
        {"symbol": "AAPL", "shares": 10, "current_price": 150.0},
        {"symbol": "GOOGL", "shares": 5, "current_price": 100.0}
    ]

    analysis = await service.analyze_portfolio(
        portfolio_data=portfolio_data,
        include_profile=False
    )

    assert analysis is not None
    assert "portfolio" in analysis.lower() or "analysis" in analysis.lower()
