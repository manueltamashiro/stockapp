"""
Watchlist management API endpoints.

This module provides endpoints for managing the user's stock watchlist,
including adding, updating, removing, and listing watchlist items.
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
    DuplicateStockError,
    WatchlistItemCreate,
    WatchlistItemUpdate,
    WatchlistItemResponse
)

# Configure logging
logger = logging.getLogger(__name__)

# Create router for watchlist endpoints
router = APIRouter(
    prefix="/api/watchlist",
    tags=["watchlist"]
)


@router.get("", response_model=List[WatchlistItemResponse])
async def get_watchlist(
    db: AsyncSession = Depends(get_db)
):
    """
    Get all items in the user's watchlist.

    Returns a list of all stocks the user is watching with current prices,
    target prices, and price changes.

    Args:
        db: Async database session

    Returns:
        List of watchlist items with current stock data

    Raises:
        HTTPException 500: For server errors
    """
    try:
        logger.info("Fetching user watchlist")

        # Initialize service
        stock_service = StockService(db)

        # Get watchlist items
        watchlist = await stock_service.get_watchlist()

        logger.info(f"Successfully fetched {len(watchlist)} watchlist items")
        return watchlist

    except StockServiceError as e:
        logger.error(f"Stock service error fetching watchlist: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch watchlist: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching watchlist: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while fetching watchlist"
        )


@router.get("/{item_id}", response_model=WatchlistItemResponse)
async def get_watchlist_item(
    item_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific watchlist item by ID.

    Returns detailed information about a single watchlist item including
    current stock data and target price.

    Args:
        item_id: Watchlist item ID
        db: Async database session

    Returns:
        Watchlist item details with current stock information

    Raises:
        HTTPException 404: If watchlist item not found
        HTTPException 500: For server errors
    """
    try:
        logger.info(f"Fetching watchlist item: {item_id}")

        # Initialize service
        stock_service = StockService(db)

        # Get watchlist item
        item = await stock_service.get_watchlist_item(item_id)

        logger.info(f"Successfully fetched watchlist item: {item_id}")
        return item

    except StockNotFoundError as e:
        logger.warning(f"Watchlist item not found: {item_id}")
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )
    except StockServiceError as e:
        logger.error(f"Stock service error fetching watchlist item {item_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch watchlist item: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching watchlist item {item_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while fetching watchlist item"
        )


@router.post("", response_model=WatchlistItemResponse, status_code=201)
async def add_to_watchlist(
    item_data: WatchlistItemCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Add a stock to the user's watchlist.

    Creates a new watchlist item for tracking a potential stock purchase.
    Fetches real-time stock data for validation.

    Args:
        item_data: Watchlist item creation data (symbol, target_price, notes)
        db: Async database session

    Returns:
        Created watchlist item with current stock information

    Raises:
        HTTPException 400: If stock symbol is invalid or already in watchlist
        HTTPException 500: For server errors
    """
    try:
        logger.info(f"Adding stock to watchlist: {item_data.symbol}")

        # Initialize service
        stock_service = StockService(db)

        # Add to watchlist
        item = await stock_service.add_to_watchlist(item_data)

        logger.info(f"Successfully added {item_data.symbol} to watchlist")
        return item

    except DuplicateStockError as e:
        logger.warning(f"Duplicate stock in watchlist: {item_data.symbol}")
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
    except StockServiceError as e:
        logger.error(f"Stock service error adding to watchlist: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f"Failed to add stock to watchlist: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error adding to watchlist: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while adding stock to watchlist"
        )


@router.put("/{item_id}", response_model=WatchlistItemResponse)
async def update_watchlist_item(
    item_id: int,
    item_data: WatchlistItemUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Update a watchlist item.

    Updates target price or notes for an existing watchlist item.
    Only updates fields that are provided in the request.

    Args:
        item_id: Watchlist item ID
        item_data: Watchlist item update data (target_price, notes)
        db: Async database session

    Returns:
        Updated watchlist item with current stock information

    Raises:
        HTTPException 404: If watchlist item not found
        HTTPException 400: If update data is invalid
        HTTPException 500: For server errors
    """
    try:
        logger.info(f"Updating watchlist item: {item_id}")

        # Initialize service
        stock_service = StockService(db)

        # Update watchlist item
        item = await stock_service.update_watchlist_item(item_id, item_data)

        logger.info(f"Successfully updated watchlist item: {item_id}")
        return item

    except StockNotFoundError as e:
        logger.warning(f"Watchlist item not found: {item_id}")
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )
    except StockServiceError as e:
        logger.error(f"Stock service error updating watchlist item {item_id}: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f"Failed to update watchlist item: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error updating watchlist item {item_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while updating watchlist item"
        )


@router.delete("/{item_id}", status_code=204)
async def remove_from_watchlist(
    item_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Remove a stock from the user's watchlist.

    Deletes the specified watchlist item. This action cannot be undone.

    Args:
        item_id: Watchlist item ID
        db: Async database session

    Returns:
        No content on success

    Raises:
        HTTPException 404: If watchlist item not found
        HTTPException 500: For server errors
    """
    try:
        logger.info(f"Removing watchlist item: {item_id}")

        # Initialize service
        stock_service = StockService(db)

        # Remove from watchlist
        await stock_service.remove_from_watchlist(item_id)

        logger.info(f"Successfully removed watchlist item: {item_id}")
        return

    except StockNotFoundError as e:
        logger.warning(f"Watchlist item not found: {item_id}")
        raise HTTPException(
            status_code=404,
            detail=str(e)
        )
    except StockServiceError as e:
        logger.error(f"Stock service error removing watchlist item {item_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to remove watchlist item: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error removing watchlist item {item_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while removing watchlist item"
        )
