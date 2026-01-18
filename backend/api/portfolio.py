"""
Portfolio management API endpoints.

This module provides endpoints for managing the user's stock portfolio,
including adding, updating, removing, and listing portfolio items.
Uses async/await pattern with StockService for business logic.
"""

import logging
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from services.stock_service import (
    StockService,
    StockServiceError,
    StockNotFoundError,
    PortfolioItemCreate,
    PortfolioItemUpdate,
    PortfolioItemResponse,
    PortfolioSummary
)

# Configure logging
logger = logging.getLogger(__name__)

# Create router for portfolio endpoints
router = APIRouter(
    prefix="/api/portfolio",
    tags=["portfolio"]
)


@router.get("", response_model=List[PortfolioItemResponse])
async def get_portfolio(
    db: AsyncSession = Depends(get_db)
):
    """
    Get all items in the user's portfolio.

    Returns a list of all stocks owned by the user with current prices,
    market values, and gains/losses.

    Args:
        db: Async database session

    Returns:
        List of portfolio items with calculated metrics

    Raises:
        HTTPException 500: For server errors
    """
    try:
        logger.info("Fetching user portfolio")

        # Initialize service
        stock_service = StockService(db)

        # Get portfolio items
        portfolio = await stock_service.get_portfolio()

        logger.info(f"Successfully fetched {len(portfolio)} portfolio items")
        return portfolio

    except StockServiceError as e:
        logger.error(f"Stock service error fetching portfolio: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch portfolio: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching portfolio: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while fetching portfolio"
        )


@router.get("/summary", response_model=PortfolioSummary)
async def get_portfolio_summary(
    db: AsyncSession = Depends(get_db)
):
    """
    Get portfolio summary with total value and gains/losses.

    Calculates aggregate metrics for the entire portfolio including
    total market value, total cost basis, and overall gains/losses.

    Args:
        db: Async database session

    Returns:
        Portfolio summary with calculated metrics

    Raises:
        HTTPException 500: For server errors
    """
    try:
        logger.info("Fetching portfolio summary")

        # Initialize service
        stock_service = StockService(db)

        # Get portfolio summary
        summary = await stock_service.get_portfolio_summary()

        logger.info(f"Successfully fetched portfolio summary: {summary.total_value:.2f}")
        return summary

    except StockServiceError as e:
        logger.error(f"Stock service error fetching portfolio summary: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch portfolio summary: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching portfolio summary: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while fetching portfolio summary"
        )


@router.get("/{item_id}", response_model=PortfolioItemResponse)
async def get_portfolio_item(
    item_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific portfolio item by ID.

    Returns detailed information about a single portfolio holding.

    Args:
        item_id: Portfolio item ID
        db: Async database session

    Returns:
        Portfolio item details

    Raises:
        HTTPException 404: If portfolio item not found
        HTTPException 500: For server errors
    """
    try:
        logger.info(f"Fetching portfolio item: {item_id}")

        # Initialize service
        stock_service = StockService(db)

        # Get portfolio item
        item = await stock_service.get_portfolio_item(item_id)

        logger.info(f"Successfully fetched portfolio item: {item_id}")
        return item

    except StockNotFoundError as e:
        logger.warning(f"Portfolio item not found: {item_id}")
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )
    except StockServiceError as e:
        logger.error(f"Stock service error fetching portfolio item {item_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch portfolio item: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching portfolio item {item_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while fetching portfolio item"
        )


@router.post("", response_model=PortfolioItemResponse, status_code=201)
async def add_to_portfolio(
    item_data: PortfolioItemCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Add a stock to the user's portfolio.

    Creates a new portfolio holding with the specified number of shares
    at the given purchase price. Fetches real-time stock data for validation.

    Args:
        item_data: Portfolio item creation data (symbol, shares, purchase_price, notes)
        db: Async database session

    Returns:
        Created portfolio item with current stock information

    Raises:
        HTTPException 400: If stock symbol is invalid
        HTTPException 500: For server errors
    """
    try:
        logger.info(f"Adding stock to portfolio: {item_data.symbol}")

        # Initialize service
        stock_service = StockService(db)

        # Add to portfolio
        item = await stock_service.add_to_portfolio(item_data)

        logger.info(f"Successfully added {item_data.symbol} to portfolio")
        return item

    except StockServiceError as e:
        logger.error(f"Stock service error adding to portfolio: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f"Failed to add stock to portfolio: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error adding to portfolio: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while adding stock to portfolio"
        )


@router.put("/{item_id}", response_model=PortfolioItemResponse)
async def update_portfolio_item(
    item_id: int,
    item_data: PortfolioItemUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Update a portfolio item.

    Updates shares, purchase price, or notes for an existing portfolio holding.
    Only updates fields that are provided in the request.

    Args:
        item_id: Portfolio item ID
        item_data: Portfolio item update data (shares, purchase_price, notes)
        db: Async database session

    Returns:
        Updated portfolio item

    Raises:
        HTTPException 404: If portfolio item not found
        HTTPException 400: If update data is invalid
        HTTPException 500: For server errors
    """
    try:
        logger.info(f"Updating portfolio item: {item_id}")

        # Initialize service
        stock_service = StockService(db)

        # Update portfolio item
        item = await stock_service.update_portfolio_item(item_id, item_data)

        logger.info(f"Successfully updated portfolio item: {item_id}")
        return item

    except StockNotFoundError as e:
        logger.warning(f"Portfolio item not found: {item_id}")
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )
    except StockServiceError as e:
        logger.error(f"Stock service error updating portfolio item {item_id}: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f"Failed to update portfolio item: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error updating portfolio item {item_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while updating portfolio item"
        )


@router.delete("/{item_id}", status_code=204)
async def remove_from_portfolio(
    item_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Remove a stock from the user's portfolio.

    Deletes the specified portfolio holding. This action cannot be undone.

    Args:
        item_id: Portfolio item ID
        db: Async database session

    Returns:
        No content on success

    Raises:
        HTTPException 404: If portfolio item not found
        HTTPException 500: For server errors
    """
    try:
        logger.info(f"Removing portfolio item: {item_id}")

        # Initialize service
        stock_service = StockService(db)

        # Remove from portfolio
        await stock_service.remove_from_portfolio(item_id)

        logger.info(f"Successfully removed portfolio item: {item_id}")
        return

    except StockNotFoundError as e:
        logger.warning(f"Portfolio item not found: {item_id}")
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )
    except StockServiceError as e:
        logger.error(f"Stock service error removing portfolio item {item_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to remove portfolio item: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error removing portfolio item {item_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while removing portfolio item"
        )
