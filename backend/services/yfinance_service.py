"""
YFinance service for fetching stock market data.

This service provides an abstraction layer over the yfinance library,
allowing for easy swapping to other data sources (Alpha Vantage, Polygon, etc.)
in the future.

Key features:
- Fetch stock information and pricing data
- Handle errors gracefully with user-friendly messages
- Provide consistent data format across different data sources
- Support batch fetching for performance optimization
"""

import logging
from typing import Optional, Dict, Any, List
from datetime import datetime
import yfinance as yf
from pydantic import BaseModel, Field, ValidationError

# Configure logging
logger = logging.getLogger(__name__)


class StockInfo(BaseModel):
    """
    Standardized stock information model.

    This abstraction layer allows swapping data sources without
    changing downstream code.
    """
    symbol: str = Field(..., description="Stock symbol (e.g., AAPL)")
    company_name: Optional[str] = Field(None, description="Full company name")
    current_price: Optional[float] = Field(None, description="Current stock price")
    change: Optional[float] = Field(None, description="Price change from previous close")
    change_percent: Optional[float] = Field(None, description="Percentage change from previous close")
    previous_close: Optional[float] = Field(None, description="Previous day's closing price")
    day_high: Optional[float] = Field(None, description="Day's high price")
    day_low: Optional[float] = Field(None, description="Day's low price")
    volume: Optional[int] = Field(None, description="Trading volume")
    market_cap: Optional[int] = Field(None, description="Market capitalization")
    last_updated: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class YFinanceServiceError(Exception):
    """Base exception for YFinance service errors."""
    pass


class InvalidSymbolError(YFinanceServiceError):
    """Raised when a stock symbol is invalid or not found."""
    pass


class RateLimitError(YFinanceServiceError):
    """Raised when rate limit is exceeded."""
    pass


class YFinanceService:
    """
    Service for fetching stock data using yfinance library.

    This service implements the API abstraction pattern, allowing
    easy substitution with other data providers in the future.
    """

    def __init__(self, timeout: int = 10):
        """
        Initialize the YFinance service.

        Args:
            timeout: Request timeout in seconds
        """
        self.timeout = timeout
        logger.info("YFinanceService initialized")

    def get_stock_info(self, symbol: str) -> StockInfo:
        """
        Fetch comprehensive stock information for a given symbol.

        Args:
            symbol: Stock symbol (e.g., AAPL, GOOGL, MSFT)

        Returns:
            StockInfo object with stock data

        Raises:
            InvalidSymbolError: If symbol is invalid or not found
            YFinanceServiceError: For other API-related errors
        """
        try:
            logger.info(f"Fetching stock info for symbol: {symbol}")

            # Normalize symbol (uppercase, strip whitespace)
            symbol = symbol.strip().upper()

            # Create ticker object
            ticker = yf.Ticker(symbol)

            # Fetch stock info
            info = ticker.info

            # Check if symbol is valid (info will be empty for invalid symbols)
            if not info or 'regularMarketPrice' not in info:
                logger.warning(f"Invalid symbol or no data available: {symbol}")
                raise InvalidSymbolError(
                    f"Stock symbol '{symbol}' is invalid or no data is available"
                )

            # Extract relevant data
            stock_info = StockInfo(
                symbol=symbol,
                company_name=info.get('longName') or info.get('shortName'),
                current_price=info.get('regularMarketPrice') or info.get('currentPrice'),
                change=info.get('regularMarketChange') or info.get('previousClose') and (
                    info.get('regularMarketPrice', 0) - info.get('previousClose', 0)
                ),
                change_percent=info.get('regularMarketChangePercent'),
                previous_close=info.get('previousClose'),
                day_high=info.get('dayHigh'),
                day_low=info.get('dayLow'),
                volume=info.get('regularMarketVolume') or info.get('volume'),
                market_cap=info.get('marketCap'),
                last_updated=datetime.utcnow()
            )

            logger.info(f"Successfully fetched stock info for {symbol}")
            return stock_info

        except InvalidSymbolError:
            raise
        except Exception as e:
            logger.error(f"Error fetching stock info for {symbol}: {str(e)}")
            raise YFinanceServiceError(
                f"Failed to fetch stock information for '{symbol}': {str(e)}"
            )

    def get_batch_stock_info(self, symbols: List[str]) -> Dict[str, StockInfo]:
        """
        Fetch stock information for multiple symbols at once.

        Args:
            symbols: List of stock symbols

        Returns:
            Dictionary mapping symbols to StockInfo objects
        """
        results = {}

        for symbol in symbols:
            try:
                stock_info = self.get_stock_info(symbol)
                results[symbol] = stock_info
            except YFinanceServiceError as e:
                logger.warning(f"Failed to fetch data for {symbol}: {str(e)}")
                # Continue with other symbols even if one fails
                continue

        return results

    def get_stock_history(self, symbol: str, period: str = "1mo") -> List[Dict[str, Any]]:
        """
        Fetch historical stock data.

        Args:
            symbol: Stock symbol
            period: Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)

        Returns:
            List of historical data dictionaries

        Raises:
            InvalidSymbolError: If symbol is invalid
            YFinanceServiceError: For other errors
        """
        try:
            symbol = symbol.strip().upper()
            logger.info(f"Fetching stock history for {symbol} with period {period}")

            ticker = yf.Ticker(symbol)
            hist = ticker.history(period=period)

            if hist.empty:
                raise InvalidSymbolError(f"No historical data available for '{symbol}'")

            # Convert to list of dictionaries
            history_data = []
            for date, row in hist.iterrows():
                history_data.append({
                    'date': date.isoformat(),
                    'open': float(row['Open']) if row['Open'] else None,
                    'high': float(row['High']) if row['High'] else None,
                    'low': float(row['Low']) if row['Low'] else None,
                    'close': float(row['Close']) if row['Close'] else None,
                    'volume': int(row['Volume']) if row['Volume'] else None
                })

            logger.info(f"Successfully fetched {len(history_data)} historical records for {symbol}")
            return history_data

        except InvalidSymbolError:
            raise
        except Exception as e:
            logger.error(f"Error fetching stock history for {symbol}: {str(e)}")
            raise YFinanceServiceError(
                f"Failed to fetch historical data for '{symbol}': {str(e)}"
            )

    def search_stocks(self, query: str) -> List[Dict[str, str]]:
        """
        Search for stocks by company name or symbol.

        Note: yfinance doesn't have a built-in search API, so this
        is a simplified implementation that works with exact matches.

        For a production application, consider using a dedicated search API
        or implementing a local cache of searchable stocks.

        Args:
            query: Search query (company name or symbol)

        Returns:
            List of matching stocks with symbol and name
        """
        try:
            query = query.strip().upper()
            logger.info(f"Searching for stocks with query: {query}")

            # Try to fetch stock info directly
            # This works for exact symbol matches
            try:
                stock_info = self.get_stock_info(query)
                return [{
                    'symbol': stock_info.symbol,
                    'name': stock_info.company_name or query
                }]
            except InvalidSymbolError:
                # If direct match fails, return empty results
                # In production, you might integrate with a search API
                logger.warning(f"No exact match found for query: {query}")
                return []

        except Exception as e:
            logger.error(f"Error searching stocks: {str(e)}")
            raise YFinanceServiceError(f"Failed to search stocks: {str(e)}")

    def validate_symbol(self, symbol: str) -> bool:
        """
        Validate if a stock symbol exists.

        Args:
            symbol: Stock symbol to validate

        Returns:
            True if symbol is valid, False otherwise
        """
        try:
            self.get_stock_info(symbol)
            return True
        except InvalidSymbolError:
            return False
        except YFinanceServiceError:
            # If there's a network or API error, we can't validate
            # Return False to be safe
            return False
