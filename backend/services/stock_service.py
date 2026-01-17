"""
Stock service for portfolio and watchlist CRUD operations.

This service provides business logic for managing stocks in the portfolio
and watchlist, including:
- Adding/removing stocks from portfolio
- Adding/removing stocks from watchlist
- Fetching and updating stock prices
- Calculating portfolio metrics (total value, gains/losses)
"""

import logging
from typing import Optional, List, Dict, Any
from datetime import datetime
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from pydantic import BaseModel, Field, ValidationError

from models.database import Stock, Portfolio, Watchlist
from services.yfinance_service import YFinanceService, StockInfo, YFinanceServiceError

# Configure logging
logger = logging.getLogger(__name__)


# Pydantic schemas for request/response models
class PortfolioItemCreate(BaseModel):
    """Schema for creating a portfolio item."""
    symbol: str = Field(..., description="Stock symbol (e.g., AAPL)")
    shares: float = Field(..., gt=0, description="Number of shares owned")
    purchase_price: float = Field(..., gt=0, description="Purchase price per share")
    notes: Optional[str] = Field(None, description="Optional notes about this holding")


class PortfolioItemUpdate(BaseModel):
    """Schema for updating a portfolio item."""
    shares: Optional[float] = Field(None, gt=0, description="Number of shares owned")
    purchase_price: Optional[float] = Field(None, gt=0, description="Purchase price per share")
    notes: Optional[str] = Field(None, description="Optional notes about this holding")


class PortfolioItemResponse(BaseModel):
    """Schema for portfolio item response."""
    id: int
    symbol: str
    company_name: Optional[str] = None
    shares: float
    purchase_price: float
    current_price: Optional[float] = None
    market_value: Optional[float] = None
    gain_loss: Optional[float] = None
    gain_loss_percent: Optional[float] = None
    purchase_date: datetime
    notes: Optional[str] = None

    class Config:
        from_attributes = True


class PortfolioSummary(BaseModel):
    """Schema for portfolio summary."""
    total_value: float = Field(..., description="Total market value of portfolio")
    total_cost: float = Field(..., description="Total cost basis of portfolio")
    total_gain_loss: float = Field(..., description="Total gain/loss in currency")
    total_gain_loss_percent: float = Field(..., description="Total gain/loss percentage")
    item_count: int = Field(..., description="Number of stocks in portfolio")


class WatchlistItemCreate(BaseModel):
    """Schema for creating a watchlist item."""
    symbol: str = Field(..., description="Stock symbol (e.g., AAPL)")
    target_price: Optional[float] = Field(None, gt=0, description="Target buy price")
    notes: Optional[str] = Field(None, description="Notes about why this stock is being watched")


class WatchlistItemUpdate(BaseModel):
    """Schema for updating a watchlist item."""
    target_price: Optional[float] = Field(None, gt=0, description="Target buy price")
    notes: Optional[str] = Field(None, description="Notes about why this stock is being watched")


class WatchlistItemResponse(BaseModel):
    """Schema for watchlist item response."""
    id: int
    symbol: str
    company_name: Optional[str] = None
    current_price: Optional[float] = None
    target_price: Optional[float] = None
    change: Optional[float] = None
    change_percent: Optional[float] = None
    added_date: datetime
    notes: Optional[str] = None

    class Config:
        from_attributes = True


class StockServiceError(Exception):
    """Base exception for Stock service errors."""
    pass


class StockNotFoundError(StockServiceError):
    """Raised when a stock is not found."""
    pass


class DuplicateStockError(StockServiceError):
    """Raised when trying to add a duplicate stock."""
    pass


class InvalidStockDataError(StockServiceError):
    """Raised when stock data is invalid."""
    pass


class StockService:
    """
    Service for managing stock portfolio and watchlist operations.

    This service provides a high-level interface for portfolio and watchlist
    management, integrating with the YFinance service for real-time data.
    """

    def __init__(self, db: AsyncSession):
        """
        Initialize the StockService.

        Args:
            db: Async SQLAlchemy database session
        """
        self.db = db
        self.yfinance_service = YFinanceService()
        logger.info("StockService initialized")

    # ==================== Stock Data Operations ====================

    async def get_or_create_stock(self, symbol: str) -> Stock:
        """
        Get a stock from the database or create it if it doesn't exist.

        This method fetches stock data from yfinance if the stock doesn't
        exist in the database, ensuring we always have up-to-date information.

        Args:
            symbol: Stock symbol

        Returns:
            Stock database model

        Raises:
            StockServiceError: If stock cannot be fetched or created
        """
        try:
            symbol = symbol.strip().upper()
            logger.info(f"Getting or creating stock: {symbol}")

            # Try to get existing stock
            result = await self.db.execute(
                select(Stock).where(Stock.symbol == symbol)
            )
            stock = result.scalar_one_or_none()

            # If stock exists and was updated recently (within 5 minutes), return it
            if stock:
                if stock.last_updated:
                    age = (datetime.utcnow() - stock.last_updated).total_seconds()
                    if age < 300:  # 5 minutes
                        logger.info(f"Returning cached stock data for {symbol}")
                        return stock

                # Update existing stock with fresh data
                logger.info(f"Updating stale stock data for {symbol}")
                stock_info = self.yfinance_service.get_stock_info(symbol)
                await self._update_stock_from_info(stock, stock_info)
                await self.db.commit()
                await self.db.refresh(stock)
                return stock

            # Stock doesn't exist, fetch from yfinance and create
            logger.info(f"Creating new stock record for {symbol}")
            stock_info = self.yfinance_service.get_stock_info(symbol)

            stock = Stock(
                symbol=stock_info.symbol,
                company_name=stock_info.company_name,
                current_price=stock_info.current_price,
                change=stock_info.change,
                change_percent=stock_info.change_percent,
                last_updated=stock_info.last_updated
            )

            self.db.add(stock)
            await self.db.commit()
            await self.db.refresh(stock)

            logger.info(f"Successfully created stock: {symbol}")
            return stock

        except YFinanceServiceError as e:
            logger.error(f"YFinance error for {symbol}: {str(e)}")
            raise StockServiceError(f"Failed to fetch stock data for '{symbol}': {str(e)}")
        except Exception as e:
            logger.error(f"Error getting or creating stock {symbol}: {str(e)}")
            await self.db.rollback()
            raise StockServiceError(f"Failed to get or create stock '{symbol}': {str(e)}")

    async def _update_stock_from_info(self, stock: Stock, stock_info: StockInfo) -> None:
        """
        Update a Stock model from StockInfo data.

        Args:
            stock: Stock database model to update
            stock_info: StockInfo from yfinance
        """
        stock.company_name = stock_info.company_name
        stock.current_price = stock_info.current_price
        stock.change = stock_info.change
        stock.change_percent = stock_info.change_percent
        stock.last_updated = stock_info.last_updated

    async def update_stock_prices(self, symbols: List[str]) -> Dict[str, bool]:
        """
        Update stock prices for multiple symbols.

        Args:
            symbols: List of stock symbols to update

        Returns:
            Dictionary mapping symbols to success status
        """
        results = {}

        for symbol in symbols:
            try:
                stock = await self.get_or_create_stock(symbol)
                results[symbol] = True
            except StockServiceError:
                results[symbol] = False
                logger.warning(f"Failed to update price for {symbol}")

        return results

    # ==================== Portfolio Operations ====================

    async def add_to_portfolio(self, item_data: PortfolioItemCreate) -> PortfolioItemResponse:
        """
        Add a stock to the portfolio.

        Args:
            item_data: Portfolio item creation data

        Returns:
            PortfolioItemResponse with stock data

        Raises:
            DuplicateStockError: If stock already exists in portfolio
            StockServiceError: For other errors
        """
        try:
            symbol = item_data.symbol.strip().upper()
            logger.info(f"Adding {symbol} to portfolio")

            # Check if stock already exists in portfolio
            existing = await self.db.execute(
                select(Portfolio).where(Portfolio.symbol == symbol)
            )
            if existing.scalar_one_or_none():
                logger.warning(f"Stock {symbol} already exists in portfolio")
                raise DuplicateStockError(
                    f"Stock '{symbol}' is already in your portfolio. "
                    "Update the existing entry instead."
                )

            # Get or create stock with current price data
            stock = await self.get_or_create_stock(symbol)

            # Create portfolio item
            portfolio_item = Portfolio(
                symbol=stock.symbol,
                shares=item_data.shares,
                purchase_price=item_data.purchase_price,
                notes=item_data.notes
            )

            self.db.add(portfolio_item)
            await self.db.commit()
            await self.db.refresh(portfolio_item)

            # Build response
            response = await self._build_portfolio_response(portfolio_item, stock)
            logger.info(f"Successfully added {symbol} to portfolio")
            return response

        except DuplicateStockError:
            raise
        except Exception as e:
            logger.error(f"Error adding to portfolio: {str(e)}")
            await self.db.rollback()
            raise StockServiceError(f"Failed to add stock to portfolio: {str(e)}")

    async def get_portfolio(self) -> List[PortfolioItemResponse]:
        """
        Get all items in the portfolio with current stock data.

        Returns:
            List of PortfolioItemResponse objects

        Raises:
            StockServiceError: For database errors
        """
        try:
            logger.info("Fetching portfolio")

            # Get all portfolio items
            result = await self.db.execute(select(Portfolio))
            portfolio_items = result.scalars().all()

            # Build responses with current stock data
            responses = []
            for item in portfolio_items:
                try:
                    stock = await self.get_or_create_stock(item.symbol)
                    response = await self._build_portfolio_response(item, stock)
                    responses.append(response)
                except StockServiceError as e:
                    logger.warning(f"Failed to get stock data for {item.symbol}: {str(e)}")
                    # Add item with null stock data if fetch fails
                    response = PortfolioItemResponse(
                        id=item.id,
                        symbol=item.symbol,
                        company_name=None,
                        shares=item.shares,
                        purchase_price=item.purchase_price,
                        current_price=None,
                        market_value=None,
                        gain_loss=None,
                        gain_loss_percent=None,
                        purchase_date=item.purchase_date,
                        notes=item.notes
                    )
                    responses.append(response)

            logger.info(f"Retrieved {len(responses)} portfolio items")
            return responses

        except Exception as e:
            logger.error(f"Error fetching portfolio: {str(e)}")
            raise StockServiceError(f"Failed to fetch portfolio: {str(e)}")

    async def get_portfolio_item(self, item_id: int) -> PortfolioItemResponse:
        """
        Get a specific portfolio item by ID.

        Args:
            item_id: Portfolio item ID

        Returns:
            PortfolioItemResponse

        Raises:
            StockNotFoundError: If item not found
            StockServiceError: For other errors
        """
        try:
            result = await self.db.execute(
                select(Portfolio).where(Portfolio.id == item_id)
            )
            item = result.scalar_one_or_none()

            if not item:
                logger.warning(f"Portfolio item {item_id} not found")
                raise StockNotFoundError(f"Portfolio item not found")

            stock = await self.get_or_create_stock(item.symbol)
            return await self._build_portfolio_response(item, stock)

        except StockNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error fetching portfolio item {item_id}: {str(e)}")
            raise StockServiceError(f"Failed to fetch portfolio item: {str(e)}")

    async def update_portfolio_item(
        self,
        item_id: int,
        item_data: PortfolioItemUpdate
    ) -> PortfolioItemResponse:
        """
        Update a portfolio item.

        Args:
            item_id: Portfolio item ID
            item_data: Updated portfolio data

        Returns:
            Updated PortfolioItemResponse

        Raises:
            StockNotFoundError: If item not found
            StockServiceError: For other errors
        """
        try:
            result = await self.db.execute(
                select(Portfolio).where(Portfolio.id == item_id)
            )
            item = result.scalar_one_or_none()

            if not item:
                logger.warning(f"Portfolio item {item_id} not found")
                raise StockNotFoundError(f"Portfolio item not found")

            # Update fields if provided
            if item_data.shares is not None:
                item.shares = item_data.shares
            if item_data.purchase_price is not None:
                item.purchase_price = item_data.purchase_price
            if item_data.notes is not None:
                item.notes = item_data.notes

            await self.db.commit()
            await self.db.refresh(item)

            stock = await self.get_or_create_stock(item.symbol)
            response = await self._build_portfolio_response(item, stock)

            logger.info(f"Updated portfolio item {item_id}")
            return response

        except StockNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error updating portfolio item {item_id}: {str(e)}")
            await self.db.rollback()
            raise StockServiceError(f"Failed to update portfolio item: {str(e)}")

    async def remove_from_portfolio(self, item_id: int) -> bool:
        """
        Remove a stock from the portfolio.

        Args:
            item_id: Portfolio item ID

        Returns:
            True if successfully removed

        Raises:
            StockNotFoundError: If item not found
            StockServiceError: For other errors
        """
        try:
            result = await self.db.execute(
                select(Portfolio).where(Portfolio.id == item_id)
            )
            item = result.scalar_one_or_none()

            if not item:
                logger.warning(f"Portfolio item {item_id} not found")
                raise StockNotFoundError(f"Portfolio item not found")

            await self.db.delete(item)
            await self.db.commit()

            logger.info(f"Removed portfolio item {item_id}")
            return True

        except StockNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error removing from portfolio: {str(e)}")
            await self.db.rollback()
            raise StockServiceError(f"Failed to remove stock from portfolio: {str(e)}")

    async def get_portfolio_summary(self) -> PortfolioSummary:
        """
        Calculate portfolio summary metrics.

        Returns:
            PortfolioSummary with total value, cost, and gain/loss

        Raises:
            StockServiceError: For database errors
        """
        try:
            logger.info("Calculating portfolio summary")

            portfolio = await self.get_portfolio()

            total_cost = sum(item.shares * item.purchase_price for item in portfolio)
            total_value = sum(
                item.market_value for item in portfolio
                if item.market_value is not None
            )
            total_gain_loss = total_value - total_cost
            total_gain_loss_percent = (
                (total_gain_loss / total_cost * 100) if total_cost > 0 else 0
            )

            summary = PortfolioSummary(
                total_value=round(total_value, 2),
                total_cost=round(total_cost, 2),
                total_gain_loss=round(total_gain_loss, 2),
                total_gain_loss_percent=round(total_gain_loss_percent, 2),
                item_count=len(portfolio)
            )

            logger.info(f"Portfolio summary calculated: {summary.total_value}")
            return summary

        except Exception as e:
            logger.error(f"Error calculating portfolio summary: {str(e)}")
            raise StockServiceError(f"Failed to calculate portfolio summary: {str(e)}")

    async def _build_portfolio_response(
        self,
        item: Portfolio,
        stock: Stock
    ) -> PortfolioItemResponse:
        """
        Build a PortfolioItemResponse from database models.

        Args:
            item: Portfolio database model
            stock: Stock database model

        Returns:
            PortfolioItemResponse
        """
        market_value = None
        gain_loss = None
        gain_loss_percent = None

        if stock.current_price is not None:
            market_value = item.shares * stock.current_price
            gain_loss = market_value - (item.shares * item.purchase_price)
            if item.purchase_price > 0:
                gain_loss_percent = ((stock.current_price - item.purchase_price) / item.purchase_price) * 100

        return PortfolioItemResponse(
            id=item.id,
            symbol=item.symbol,
            company_name=stock.company_name,
            shares=item.shares,
            purchase_price=item.purchase_price,
            current_price=stock.current_price,
            market_value=round(market_value, 2) if market_value is not None else None,
            gain_loss=round(gain_loss, 2) if gain_loss is not None else None,
            gain_loss_percent=round(gain_loss_percent, 2) if gain_loss_percent is not None else None,
            purchase_date=item.purchase_date,
            notes=item.notes
        )

    # ==================== Watchlist Operations ====================

    async def add_to_watchlist(self, item_data: WatchlistItemCreate) -> WatchlistItemResponse:
        """
        Add a stock to the watchlist.

        Args:
            item_data: Watchlist item creation data

        Returns:
            WatchlistItemResponse with stock data

        Raises:
            DuplicateStockError: If stock already exists in watchlist
            StockServiceError: For other errors
        """
        try:
            symbol = item_data.symbol.strip().upper()
            logger.info(f"Adding {symbol} to watchlist")

            # Check if stock already exists in watchlist
            existing = await self.db.execute(
                select(Watchlist).where(Watchlist.symbol == symbol)
            )
            if existing.scalar_one_or_none():
                logger.warning(f"Stock {symbol} already exists in watchlist")
                raise DuplicateStockError(
                    f"Stock '{symbol}' is already in your watchlist. "
                    "Update the existing entry instead."
                )

            # Get or create stock with current price data
            stock = await self.get_or_create_stock(symbol)

            # Create watchlist item
            watchlist_item = Watchlist(
                symbol=stock.symbol,
                target_price=item_data.target_price,
                notes=item_data.notes
            )

            self.db.add(watchlist_item)
            await self.db.commit()
            await self.db.refresh(watchlist_item)

            # Build response
            response = await self._build_watchlist_response(watchlist_item, stock)
            logger.info(f"Successfully added {symbol} to watchlist")
            return response

        except DuplicateStockError:
            raise
        except Exception as e:
            logger.error(f"Error adding to watchlist: {str(e)}")
            await self.db.rollback()
            raise StockServiceError(f"Failed to add stock to watchlist: {str(e)}")

    async def get_watchlist(self) -> List[WatchlistItemResponse]:
        """
        Get all items in the watchlist with current stock data.

        Returns:
            List of WatchlistItemResponse objects

        Raises:
            StockServiceError: For database errors
        """
        try:
            logger.info("Fetching watchlist")

            # Get all watchlist items
            result = await self.db.execute(select(Watchlist))
            watchlist_items = result.scalars().all()

            # Build responses with current stock data
            responses = []
            for item in watchlist_items:
                try:
                    stock = await self.get_or_create_stock(item.symbol)
                    response = await self._build_watchlist_response(item, stock)
                    responses.append(response)
                except StockServiceError as e:
                    logger.warning(f"Failed to get stock data for {item.symbol}: {str(e)}")
                    # Add item with null stock data if fetch fails
                    response = WatchlistItemResponse(
                        id=item.id,
                        symbol=item.symbol,
                        company_name=None,
                        current_price=None,
                        target_price=item.target_price,
                        change=None,
                        change_percent=None,
                        added_date=item.added_date,
                        notes=item.notes
                    )
                    responses.append(response)

            logger.info(f"Retrieved {len(responses)} watchlist items")
            return responses

        except Exception as e:
            logger.error(f"Error fetching watchlist: {str(e)}")
            raise StockServiceError(f"Failed to fetch watchlist: {str(e)}")

    async def get_watchlist_item(self, item_id: int) -> WatchlistItemResponse:
        """
        Get a specific watchlist item by ID.

        Args:
            item_id: Watchlist item ID

        Returns:
            WatchlistItemResponse

        Raises:
            StockNotFoundError: If item not found
            StockServiceError: For other errors
        """
        try:
            result = await self.db.execute(
                select(Watchlist).where(Watchlist.id == item_id)
            )
            item = result.scalar_one_or_none()

            if not item:
                logger.warning(f"Watchlist item {item_id} not found")
                raise StockNotFoundError(f"Watchlist item not found")

            stock = await self.get_or_create_stock(item.symbol)
            return await self._build_watchlist_response(item, stock)

        except StockNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error fetching watchlist item {item_id}: {str(e)}")
            raise StockServiceError(f"Failed to fetch watchlist item: {str(e)}")

    async def update_watchlist_item(
        self,
        item_id: int,
        item_data: WatchlistItemUpdate
    ) -> WatchlistItemResponse:
        """
        Update a watchlist item.

        Args:
            item_id: Watchlist item ID
            item_data: Updated watchlist data

        Returns:
            Updated WatchlistItemResponse

        Raises:
            StockNotFoundError: If item not found
            StockServiceError: For other errors
        """
        try:
            result = await self.db.execute(
                select(Watchlist).where(Watchlist.id == item_id)
            )
            item = result.scalar_one_or_none()

            if not item:
                logger.warning(f"Watchlist item {item_id} not found")
                raise StockNotFoundError(f"Watchlist item not found")

            # Update fields if provided
            if item_data.target_price is not None:
                item.target_price = item_data.target_price
            if item_data.notes is not None:
                item.notes = item_data.notes

            await self.db.commit()
            await self.db.refresh(item)

            stock = await self.get_or_create_stock(item.symbol)
            response = await self._build_watchlist_response(item, stock)

            logger.info(f"Updated watchlist item {item_id}")
            return response

        except StockNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error updating watchlist item {item_id}: {str(e)}")
            await self.db.rollback()
            raise StockServiceError(f"Failed to update watchlist item: {str(e)}")

    async def remove_from_watchlist(self, item_id: int) -> bool:
        """
        Remove a stock from the watchlist.

        Args:
            item_id: Watchlist item ID

        Returns:
            True if successfully removed

        Raises:
            StockNotFoundError: If item not found
            StockServiceError: For other errors
        """
        try:
            result = await self.db.execute(
                select(Watchlist).where(Watchlist.id == item_id)
            )
            item = result.scalar_one_or_none()

            if not item:
                logger.warning(f"Watchlist item {item_id} not found")
                raise StockNotFoundError(f"Watchlist item not found")

            await self.db.delete(item)
            await self.db.commit()

            logger.info(f"Removed watchlist item {item_id}")
            return True

        except StockNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error removing from watchlist: {str(e)}")
            await self.db.rollback()
            raise StockServiceError(f"Failed to remove stock from watchlist: {str(e)}")

    async def _build_watchlist_response(
        self,
        item: Watchlist,
        stock: Stock
    ) -> WatchlistItemResponse:
        """
        Build a WatchlistItemResponse from database models.

        Args:
            item: Watchlist database model
            stock: Stock database model

        Returns:
            WatchlistItemResponse
        """
        return WatchlistItemResponse(
            id=item.id,
            symbol=item.symbol,
            company_name=stock.company_name,
            current_price=stock.current_price,
            target_price=item.target_price,
            change=stock.change,
            change_percent=stock.change_percent,
            added_date=item.added_date,
            notes=item.notes
        )
