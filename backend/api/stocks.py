"""
Stock data API endpoints.

This module provides endpoints for fetching stock information and searching stocks.
Uses async/await pattern with YFinanceService for data retrieval.
"""

import logging
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from services.yfinance_service import YFinanceService, YFinanceServiceError, InvalidSymbolError, StockInfo
from services.stock_service import StockService, StockServiceError

# Configure logging
logger = logging.getLogger(__name__)

# Create router for stock endpoints
router = APIRouter(
    prefix="/api/stocks",
    tags=["stocks"]
)


@router.get("/{symbol}", response_model=Dict[str, Any])
async def get_stock_info(
    symbol: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get stock information for a given symbol.

    Fetches real-time stock data including price, change, volume, and market cap.
    Uses database caching to reduce API calls.

    Args:
        symbol: Stock symbol (e.g., AAPL, GOOGL, MSFT)
        db: Async database session

    Returns:
        Dictionary with stock information

    Raises:
        HTTPException 404: If stock symbol is invalid
        HTTPException 500: For server errors
    """
    try:
        logger.info(f"Fetching stock info for symbol: {symbol}")

        # Initialize services
        stock_service = StockService(db)

        # Normalize symbol
        symbol = symbol.strip().upper()

        # Get or create stock (handles caching automatically)
        stock = await stock_service.get_or_create_stock(symbol)

        # Build response
        response = {
            "symbol": stock.symbol,
            "company_name": stock.company_name,
            "current_price": stock.current_price,
            "change": stock.change,
            "change_percent": stock.change_percent,
            "previous_close": None,  # Not stored in DB
            "day_high": None,        # Not stored in DB
            "day_low": None,         # Not stored in DB
            "volume": None,          # Not stored in DB
            "market_cap": None,      # Not stored in DB
            "last_updated": stock.last_updated.isoformat() if stock.last_updated else None
        }

        logger.info(f"Successfully fetched stock info for {symbol}")
        return response

    except InvalidSymbolError as e:
        logger.warning(f"Invalid stock symbol: {symbol}")
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )
    except StockServiceError as e:
        logger.error(f"Stock service error for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch stock information: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching stock info for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while fetching stock information"
        )


@router.get("/search", response_model=List[Dict[str, str]])
async def search_stocks(
    q: str = Query(..., description="Search query (company name or symbol)", min_length=1)
):
    """
    Search for stocks by company name or symbol.

    Note: This is a simplified search that works with exact symbol matches.
    For a production application, consider integrating with a dedicated search API.

    Args:
        q: Search query

    Returns:
        List of matching stocks with symbol and name

    Raises:
        HTTPException 500: For server errors
    """
    try:
        logger.info(f"Searching stocks with query: {q}")

        # Initialize YFinance service
        yfinance_service = YFinanceService()

        # Search for stocks
        results = yfinance_service.search_stocks(q)

        logger.info(f"Found {len(results)} results for query: {q}")
        return results

    except YFinanceServiceError as e:
        logger.error(f"YFinance service error during search: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to search stocks: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error during stock search: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while searching stocks"
        )


@router.get("/{symbol}/history", response_model=List[Dict[str, Any]])
async def get_stock_history(
    symbol: str,
    period: str = Query("1mo", description="Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get historical stock data for a given symbol.

    Fetches historical price data including open, high, low, close, and volume.

    Args:
        symbol: Stock symbol (e.g., AAPL, GOOGL, MSFT)
        period: Time period for historical data
        db: Async database session

    Returns:
        List of historical data dictionaries

    Raises:
        HTTPException 404: If stock symbol is invalid
        HTTPException 500: For server errors
    """
    try:
        logger.info(f"Fetching stock history for {symbol} with period {period}")

        # Initialize YFinance service
        yfinance_service = YFinanceService()

        # Normalize symbol
        symbol = symbol.strip().upper()

        # Get historical data
        history = yfinance_service.get_stock_history(symbol, period)

        logger.info(f"Successfully fetched {len(history)} historical records for {symbol}")
        return history

    except InvalidSymbolError as e:
        logger.warning(f"Invalid stock symbol: {symbol}")
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )
    except YFinanceServiceError as e:
        logger.error(f"YFinance service error for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch historical data: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching history for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while fetching historical data"
        )


@router.get("/batch", response_model=Dict[str, Any])
async def get_batch_stock_info(
    symbols: str = Query(..., description="Comma-separated list of stock symbols", min_length=1),
    db: AsyncSession = Depends(get_db)
):
    """
    Get stock information for multiple symbols at once.

    Fetches real-time stock data for multiple stocks in a single request.

    Args:
        symbols: Comma-separated list of stock symbols (e.g., "AAPL,GOOGL,MSFT")
        db: Async database session

    Returns:
        Dictionary with successful and failed fetches

    Raises:
        HTTPException 500: For server errors
    """
    try:
        logger.info(f"Fetching batch stock info for symbols: {symbols}")

        # Parse symbols
        symbol_list = [s.strip().upper() for s in symbols.split(",") if s.strip()]

        if not symbol_list:
            raise HTTPException(
                status_code=400,
                detail="No valid symbols provided"
            )

        # Initialize services
        stock_service = StockService(db)

        # Fetch all stocks
        results = {
            "successful": [],
            "failed": []
        }

        for symbol in symbol_list:
            try:
                stock = await stock_service.get_or_create_stock(symbol)
                results["successful"].append({
                    "symbol": stock.symbol,
                    "company_name": stock.company_name,
                    "current_price": stock.current_price,
                    "change": stock.change,
                    "change_percent": stock.change_percent,
                    "last_updated": stock.last_updated.isoformat() if stock.last_updated else None
                })
            except StockServiceError as e:
                logger.warning(f"Failed to fetch data for {symbol}: {str(e)}")
                results["failed"].append({
                    "symbol": symbol,
                    "error": str(e)
                })

        logger.info(f"Batch fetch complete: {len(results['successful'])} successful, {len(results['failed'])} failed")
        return results

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error during batch fetch: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while fetching batch stock information"
        )
