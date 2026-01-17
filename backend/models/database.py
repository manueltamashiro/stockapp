"""
SQLAlchemy async database models for the stock analysis application.

This module defines the database models using SQLAlchemy's async capabilities:
- Stock: Stock information and pricing data
- Portfolio: User's owned stocks with purchase information
- Watchlist: User's watchlist items for potential purchases
- Profile: User's financial profile for personalized insights
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import String, Float, Integer, Text, DateTime, Boolean
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.ext.asyncio import AsyncAttrs


class Base(AsyncAttrs, DeclarativeBase):
    """Base class for all database models with async support."""
    pass


class Stock(Base):
    """
    Stock model representing a stock with its pricing information.

    Attributes:
        id: Primary key
        symbol: Stock symbol (e.g., AAPL, GOOGL)
        company_name: Full company name
        current_price: Current stock price
        change: Price change from previous close
        change_percent: Percentage change from previous close
        last_updated: Timestamp of last price update
    """
    __tablename__ = "stocks"

    id: Mapped[int] = mapped_column(primary_key=True)
    symbol: Mapped[str] = mapped_column(String(10), unique=True, index=True)
    company_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    current_price: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    change: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    change_percent: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    last_updated: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    def __repr__(self) -> str:
        return f"<Stock(symbol={self.symbol}, price={self.current_price})>"


class Portfolio(Base):
    """
    Portfolio model representing stocks owned by the user.

    Attributes:
        id: Primary key
        symbol: Stock symbol (foreign key reference to Stock)
        shares: Number of shares owned
        purchase_price: Average purchase price per share
        purchase_date: Date of purchase
        notes: Optional notes about this holding
    """
    __tablename__ = "portfolio"

    id: Mapped[int] = mapped_column(primary_key=True)
    symbol: Mapped[str] = mapped_column(String(10), index=True)
    shares: Mapped[float] = mapped_column(Float)
    purchase_price: Mapped[float] = mapped_column(Float)
    purchase_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    def __repr__(self) -> str:
        return f"<Portfolio(symbol={self.symbol}, shares={self.shares})>"


class Watchlist(Base):
    """
    Watchlist model representing stocks the user is considering for purchase.

    Attributes:
        id: Primary key
        symbol: Stock symbol (foreign key reference to Stock)
        target_price: Optional target buy price
        notes: Optional notes about why this stock is being watched
        added_date: Date the stock was added to watchlist
    """
    __tablename__ = "watchlist"

    id: Mapped[int] = mapped_column(primary_key=True)
    symbol: Mapped[str] = mapped_column(String(10), unique=True, index=True)
    target_price: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    added_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<Watchlist(symbol={self.symbol}, target_price={self.target_price})>"


class Profile(Base):
    """
    Profile model representing the user's financial profile.

    Attributes:
        id: Primary key (singleton - only one profile record should exist)
        annual_income: User's annual income
        investment_amount: Current investment amount
        risk_tolerance: Risk tolerance level (conservative, moderate, aggressive)
        investment_goals: User's investment goals
        investment_horizon: Investment time horizon in years
        created_at: Profile creation timestamp
        updated_at: Profile last update timestamp
    """
    __tablename__ = "profile"

    id: Mapped[int] = mapped_column(primary_key=True)
    annual_income: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    investment_amount: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    risk_tolerance: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    investment_goals: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    investment_horizon: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    def __repr__(self) -> str:
        return f"<Profile(id={self.id}, risk_tolerance={self.risk_tolerance})>"
