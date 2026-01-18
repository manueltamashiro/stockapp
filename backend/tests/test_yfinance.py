"""
yfinance service tests.

Tests for yfinance data fetching and parsing with mocking.
"""
import pytest
from unittest.mock import Mock, patch
from datetime import datetime

from services.yfinance_service import (
    YFinanceService,
    StockInfo,
    InvalidSymbolError,
    RateLimitError,
    YFinanceServiceError
)


@pytest.mark.asyncio
async def test_yfinance_service_initialization():
    """Test YFinanceService initializes correctly."""
    service = YFinanceService()
    assert service is not None
    assert service.cache_ttl == 300  # 5 minutes


@pytest.mark.asyncio
@patch('services.yfinance_service.yf.Ticker')
async def test_get_stock_info_success(mock_ticker):
    """Test successful stock info retrieval."""
    # Mock yfinance Ticker response
    mock_ticker_instance = Mock()
    mock_ticker_instance.info = {
        'currentPrice': 150.0,
        'previousClose': 147.5,
        'dayHigh': 152.0,
        'dayLow': 148.0,
        'volume': 50000000,
        'marketCap': 2500000000000,
        '52WeekChange': 15.5,
        'symbol': 'AAPL',
        'longName': 'Apple Inc.'
    }
    mock_ticker.return_value = mock_ticker_instance

    service = YFinanceService()
    stock_info = await service.get_stock_info("AAPL")

    assert stock_info.symbol == "AAPL"
    assert stock_info.company_name == "Apple Inc."
    assert stock_info.current_price == 150.0
    assert stock_info.previous_close == 147.5


@pytest.mark.asyncio
@patch('services.yfinance_service.yf.Ticker')
async def test_get_stock_info_invalid_symbol(mock_ticker):
    """Test handling of invalid stock symbol."""
    # Mock yfinance to return empty dict (invalid symbol)
    mock_ticker_instance = Mock()
    mock_ticker_instance.info = {}
    mock_ticker.return_value = mock_ticker_instance

    service = YFinanceService()

    with pytest.raises(InvalidSymbolError):
        await service.get_stock_info("INVALID123")


@pytest.mark.asyncio
async def test_stock_info_validation():
    """Test StockInfo Pydantic model validation."""
    # Valid data
    stock_info = StockInfo(
        symbol="AAPL",
        company_name="Apple Inc.",
        current_price=150.0,
        change=2.5,
        change_percent=1.69
    )
    assert stock_info.symbol == "AAPL"

    # Invalid data (negative price)
    with pytest.raises(Exception):  # Pydantic ValidationError
        StockInfo(
            symbol="AAPL",
            company_name="Apple Inc.",
            current_price=-50.0  # Invalid
        )


@pytest.mark.asyncio
@patch('services.yfinance_service.yf.Ticker')
async def test_get_batch_stock_info(mock_ticker):
    """Test batch stock info retrieval."""
    # Mock multiple tickers
    def create_mock_ticker(symbol):
        mock_instance = Mock()
        mock_instance.info = {
            'symbol': symbol,
            'currentPrice': 150.0,
            'previousClose': 147.5,
            'longName': f'{symbol} Corp'
        }
        return mock_instance

    mock_ticker.side_effect = create_mock_ticker

    service = YFinanceService()
    stocks = await service.get_batch_stock_info(["AAPL", "GOOGL", "MSFT"])

    assert len(stocks) == 3
    assert stocks[0].symbol == "AAPL"
    assert stocks[1].symbol == "GOOGL"
    assert stocks[2].symbol == "MSFT"


@pytest.mark.asyncio
@patch('services.yfinance_service.yf.Ticker')
async def test_validate_symbol(mock_ticker):
    """Test symbol validation."""
    # Valid symbol
    mock_ticker_instance = Mock()
    mock_ticker_instance.info = {'symbol': 'AAPL'}
    mock_ticker.return_value = mock_ticker_instance

    service = YFinanceService()
    assert await service.validate_symbol("AAPL") is True

    # Invalid symbol
    mock_ticker_instance.info = {}
    assert await service.validate_symbol("INVALID") is False
