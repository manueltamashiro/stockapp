"""
Portfolio calculation tests.

These tests verify that portfolio financial calculations are accurate,
which is critical for a financial application.
"""
import pytest
from datetime import datetime
from sqlalchemy import select
from decimal import Decimal

from models.database import Portfolio, Stock
from services.stock_service import StockService, PortfolioItemCreate


@pytest.mark.asyncio
async def test_portfolio_total_value_calculation(db_session):
    """
    Test that portfolio total value is calculated correctly.

    CRITICAL TEST: Financial accuracy is essential.
    """
    stock_service = StockService(db_session)

    # Create test stock in database (mock yfinance call)
    test_stock = Stock(
        symbol="AAPL",
        company_name="Apple Inc.",
        current_price=150.0,
        last_updated=datetime.now()
    )
    db_session.add(test_stock)
    await db_session.commit()

    # Add AAPL: 10 shares at $150 = $1500 cost, $1500 market value
    await stock_service.add_to_portfolio(
        symbol="AAPL",
        shares=10,
        purchase_price=150.0
    )

    # Add GOOGL: 5 shares at $100 = $500 cost, $500 market value
    test_stock2 = Stock(
        symbol="GOOGL",
        company_name="Alphabet Inc.",
        current_price=100.0,
        last_updated=datetime.now()
    )
    db_session.add(test_stock2)
    await db_session.commit()

    await stock_service.add_to_portfolio(
        symbol="GOOGL",
        shares=5,
        purchase_price=100.0
    )

    # Get summary
    summary = await stock_service.get_portfolio_summary()

    # Verify total cost: $1500 + $500 = $2000
    assert summary.total_cost == 2000.0, f"Expected total_cost $2000, got ${summary.total_cost}"

    # Verify total value: 10 * $150 + 5 * $100 = $2000
    assert summary.total_value == 2000.0, f"Expected total_value $2000, got ${summary.total_value}"

    # Verify item count
    assert summary.item_count == 2, f"Expected 2 items, got {summary.item_count}"


@pytest.mark.asyncio
async def test_portfolio_gains_losses_calculation(db_session):
    """
    Test that gains/losses are calculated correctly.

    CRITICAL TEST: Users need accurate profit/loss information.
    """
    stock_service = StockService(db_session)

    # Create test stock with current price different from purchase price
    test_stock = Stock(
        symbol="AAPL",
        company_name="Apple Inc.",
        current_price=175.0,  # Current price higher than purchase
        last_updated=datetime.now()
    )
    db_session.add(test_stock)
    await db_session.commit()

    # Add AAPL: 10 shares at $150, now worth $175
    await stock_service.add_to_portfolio(
        symbol="AAPL",
        shares=10,
        purchase_price=150.0
    )

    # Get portfolio
    portfolio = await stock_service.get_portfolio()

    # Verify calculations
    assert len(portfolio) == 1
    item = portfolio[0]

    assert item["shares"] == 10
    assert item["purchase_price"] == 150.0
    assert item["current_price"] == 175.0

    # Market value: 10 * $175 = $1750
    assert item["market_value"] == 1750.0, f"Expected market_value $1750, got ${item['market_value']}"

    # Gain: ($175 - $150) * 10 = $250
    assert item["gain_loss"] == 250.0, f"Expected gain_loss $250, got ${item['gain_loss']}"

    # Gain percent: ($175 - $150) / $150 * 100 = 16.67%
    expected_percent = round(((175.0 - 150.0) / 150.0) * 100, 2)
    assert item["gain_loss_percent"] == expected_percent, \
        f"Expected gain_loss_percent {expected_percent}%, got {item['gain_loss_percent']}%"


@pytest.mark.asyncio
async def test_portfolio_loss_calculation(db_session):
    """
    Test that losses are calculated correctly (negative values).

    CRITICAL TEST: Must handle losses properly.
    """
    stock_service = StockService(db_session)

    # Create test stock with current price lower than purchase price
    test_stock = Stock(
        symbol="MSFT",
        company_name="Microsoft Corp.",
        current_price=125.0,  # Current price lower than purchase
        last_updated=datetime.now()
    )
    db_session.add(test_stock)
    await db_session.commit()

    # Add MSFT: 10 shares at $150, now worth $125 (loss)
    await stock_service.add_to_portfolio(
        symbol="MSFT",
        shares=10,
        purchase_price=150.0
    )

    # Get portfolio
    portfolio = await stock_service.get_portfolio()

    # Verify loss calculation
    item = portfolio[0]

    # Market value: 10 * $125 = $1250
    assert item["market_value"] == 1250.0

    # Loss: ($125 - $150) * 10 = -$250
    assert item["gain_loss"] == -250.0, f"Expected loss of $-250, got ${item['gain_loss']}"

    # Loss percent: ($125 - $150) / $150 * 100 = -16.67%
    expected_percent = round(((125.0 - 150.0) / 150.0) * 100, 2)
    assert item["gain_loss_percent"] == expected_percent


@pytest.mark.asyncio
async def test_portfolio_summary_aggregates_correctly(db_session):
    """
    Test that portfolio summary correctly aggregates multiple holdings.

    CRITICAL TEST: Summary must accurately reflect entire portfolio.
    """
    stock_service = StockService(db_session)

    # Stock 1: Profit
    test_stock1 = Stock(
        symbol="AAPL",
        company_name="Apple Inc.",
        current_price=175.0,
        last_updated=datetime.now()
    )
    db_session.add(test_stock1)

    # Stock 2: Loss
    test_stock2 = Stock(
        symbol="MSFT",
        company_name="Microsoft Corp.",
        current_price=125.0,
        last_updated=datetime.now()
    )
    db_session.add(test_stock2)

    # Stock 3: Break even
    test_stock3 = Stock(
        symbol="GOOGL",
        company_name="Alphabet Inc.",
        current_price=100.0,
        last_updated=datetime.now()
    )
    db_session.add(test_stock3)
    await db_session.commit()

    # Add holdings
    await stock_service.add_to_portfolio(symbol="AAPL", shares=10, purchase_price=150.0)  # +$250 gain
    await stock_service.add_to_portfolio(symbol="MSFT", shares=10, purchase_price=150.0)  # -$250 loss
    await stock_service.add_to_portfolio(symbol="GOOGL", shares=5, purchase_price=100.0)  # $0 gain/loss

    # Get summary
    summary = await stock_service.get_portfolio_summary()

    # Total cost: (10*150) + (10*150) + (5*100) = $1500 + $1500 + $500 = $3500
    assert summary.total_cost == 3500.0

    # Total value: (10*175) + (10*125) + (5*100) = $1750 + $1250 + $500 = $3500
    assert summary.total_value == 3500.0

    # Total gain/loss: $250 + (-$250) + $0 = $0
    assert summary.total_gain_loss == 0.0

    # Total gain/loss percent: $0 / $3500 * 100 = 0%
    assert summary.total_gain_loss_percent == 0.0

    # Item count
    assert summary.item_count == 3


@pytest.mark.asyncio
async def test_add_to_portfolio_validates_input(db_session):
    """
    Test that portfolio addition validates input correctly.
    """
    stock_service = StockService(db_session)

    # Create test stock
    test_stock = Stock(
        symbol="AAPL",
        company_name="Apple Inc.",
        current_price=150.0,
        last_updated=datetime.now()
    )
    db_session.add(test_stock)
    await db_session.commit()

    # Test invalid: negative shares
    with pytest.raises(Exception):  # ValidationError from Pydantic
        await stock_service.add_to_portfolio(
            symbol="AAPL",
            shares=-5,
            purchase_price=150.0
        )

    # Test invalid: zero shares
    with pytest.raises(Exception):
        await stock_service.add_to_portfolio(
            symbol="AAPL",
            shares=0,
            purchase_price=150.0
        )

    # Test invalid: negative purchase price
    with pytest.raises(Exception):
        await stock_service.add_to_portfolio(
            symbol="AAPL",
            shares=10,
            purchase_price=-50.0
        )


@pytest.mark.asyncio
async def test_empty_portfolio_summary(db_session):
    """
    Test that empty portfolio returns zero values.
    """
    stock_service = StockService(db_session)

    # Get summary of empty portfolio
    summary = await stock_service.get_portfolio_summary()

    # All zeros
    assert summary.total_cost == 0.0
    assert summary.total_value == 0.0
    assert summary.total_gain_loss == 0.0
    assert summary.total_gain_loss_percent == 0.0
    assert summary.item_count == 0


@pytest.mark.asyncio
async def test_remove_from_portfolio(db_session):
    """
    Test removing stocks from portfolio.
    """
    stock_service = StockService(db_session)

    # Create test stock
    test_stock = Stock(
        symbol="AAPL",
        company_name="Apple Inc.",
        current_price=150.0,
        last_updated=datetime.now()
    )
    db_session.add(test_stock)
    await db_session.commit()

    # Add to portfolio
    item = await stock_service.add_to_portfolio(
        symbol="AAPL",
        shares=10,
        purchase_price=150.0
    )

    # Verify it's there
    portfolio = await stock_service.get_portfolio()
    assert len(portfolio) == 1

    # Remove it
    await stock_service.remove_from_portfolio(item["id"])

    # Verify it's gone
    portfolio = await stock_service.get_portfolio()
    assert len(portfolio) == 0


@pytest.mark.asyncio
async def test_update_portfolio_item(db_session):
    """
    Test updating portfolio item.
    """
    stock_service = StockService(db_session)

    # Create test stock
    test_stock = Stock(
        symbol="AAPL",
        company_name="Apple Inc.",
        current_price=150.0,
        last_updated=datetime.now()
    )
    db_session.add(test_stock)
    await db_session.commit()

    # Add to portfolio
    item = await stock_service.add_to_portfolio(
        symbol="AAPL",
        shares=10,
        purchase_price=150.0,
        notes="Original notes"
    )

    # Update it
    updated_item = await stock_service.update_portfolio_item(
        item_id=item["id"],
        shares=20,
        purchase_price=140.0,
        notes="Updated notes"
    )

    # Verify updates
    assert updated_item["shares"] == 20
    assert updated_item["purchase_price"] == 140.0
    assert updated_item["notes"] == "Updated notes"
