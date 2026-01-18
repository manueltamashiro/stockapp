#!/usr/bin/env python3
"""
Data Persistence Verification Script for Stock Analysis Application

This script verifies that data persists correctly across application restarts by:
1. Initializing the database if it doesn't exist
2. Adding test data to portfolio, watchlist, and profile tables
3. Verifying data exists
4. Simulating application restart by re-querying the database
5. Confirming data integrity and persistence

Usage:
    python verify_data_persistence.py

Expected output:
    ✓ Database exists and is accessible
    ✓ Test data inserted successfully
    ✓ Data verified in all tables
    ✓ Data persistence confirmed across restart simulation
"""

import asyncio
import sys
from pathlib import Path
from datetime import date
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from database import AsyncSessionLocal, init_db, engine
from models.database import Portfolio, Watchlist, Profile, Stock


async def check_database_exists() -> bool:
    """Check if database file exists."""
    db_path = Path(__file__).parent / "data" / "stocks.db"
    return db_path.exists()


async def verify_table_counts() -> dict[str, int]:
    """Get row counts from all tables."""
    async with AsyncSessionLocal() as db:
        counts = {}

        # Count portfolio items
        result = await db.execute(select(Portfolio))
        counts['portfolio'] = len(result.scalars().all())

        # Count watchlist items
        result = await db.execute(select(Watchlist))
        counts['watchlist'] = len(result.scalars().all())

        # Count profile items
        result = await db.execute(select(Profile))
        counts['profile'] = len(result.scalars().all())

        # Count stock items
        result = await db.execute(select(Stock))
        counts['stocks'] = len(result.scalars().all())

        return counts


async def insert_test_data() -> bool:
    """Insert test data for persistence verification."""
    async with AsyncSessionLocal() as db:
        try:
            # Check if test stock already exists
            result = await db.execute(select(Stock).where(Stock.symbol == "AAPL"))
            aapl_stock = result.scalar_one_or_none()

            if not aapl_stock:
                # Create test stock
                aapl_stock = Stock(
                    symbol="AAPL",
                    company_name="Apple Inc.",
                    current_price=185.50,
                    change=2.50,
                    change_percent=1.36,
                )
                db.add(aapl_stock)
                await db.flush()

            # Check if portfolio item exists
            result = await db.execute(select(Portfolio))
            existing_portfolio = result.scalars().first()

            if not existing_portfolio:
                # Create test portfolio item
                portfolio_item = Portfolio(
                    symbol="AAPL",
                    shares=10,
                    purchase_price=175.00,
                    purchase_date=date.today(),
                    notes="Test portfolio item for data persistence verification",
                )
                db.add(portfolio_item)

            # Check if watchlist item exists
            result = await db.execute(select(Watchlist))
            existing_watchlist = result.scalars().first()

            if not existing_watchlist:
                # Create test watchlist item
                watchlist_item = Watchlist(
                    symbol="MSFT",
                    target_price=400.00,
                    notes="Test watchlist item for data persistence verification",
                )
                db.add(watchlist_item)

            # Check if profile exists
            result = await db.execute(select(Profile))
            existing_profile = result.scalar_one_or_none()

            if not existing_profile:
                # Create test profile
                profile = Profile(
                    annual_income=100000,
                    investment_amount=50000,
                    risk_tolerance="moderate",
                    investment_goals="Long-term growth for retirement",
                    investment_horizon=20,
                )
                db.add(profile)

            await db.commit()
            return True

        except Exception as e:
            await db.rollback()
            print(f"✗ Error inserting test data: {e}")
            return False


async def verify_data_integrity() -> dict[str, bool]:
    """Verify data integrity in all tables."""
    async with AsyncSessionLocal() as db:
        integrity = {
            'portfolio': False,
            'watchlist': False,
            'profile': False,
            'stocks': False,
        }

        try:
            # Verify portfolio
            result = await db.execute(select(Portfolio))
            portfolio_items = result.scalars().all()
            integrity['portfolio'] = len(portfolio_items) > 0
            if integrity['portfolio']:
                item = portfolio_items[0]
                assert item.symbol is not None
                assert item.shares > 0
                assert item.purchase_price >= 0

            # Verify watchlist
            result = await db.execute(select(Watchlist))
            watchlist_items = result.scalars().all()
            integrity['watchlist'] = len(watchlist_items) > 0
            if integrity['watchlist']:
                item = watchlist_items[0]
                assert item.symbol is not None

            # Verify profile
            result = await db.execute(select(Profile))
            profile = result.scalar_one_or_none()
            integrity['profile'] = profile is not None
            if integrity['profile']:
                assert profile.annual_income >= 0
                assert profile.investment_amount >= 0
                assert profile.risk_tolerance in ['conservative', 'moderate', 'aggressive']

            # Verify stocks
            result = await db.execute(select(Stock).where(Stock.symbol == "AAPL"))
            stock = result.scalar_one_or_none()
            integrity['stocks'] = stock is not None
            if integrity['stocks']:
                assert stock.symbol == "AAPL"
                assert stock.current_price > 0

        except Exception as e:
            print(f"✗ Data integrity check failed: {e}")
            return {k: False for k in integrity}

        return integrity


async def simulate_restart_and_verify() -> bool:
    """Simulate application restart and verify data persists."""
    # Close all connections
    await engine.dispose()

    # Reconnect (simulates restart)
    from database import init_db
    await init_db()

    # Verify data still exists
    counts = await verify_table_counts()
    integrity = await verify_data_integrity()

    return all(integrity.values()) and all(count > 0 for count in counts.values())


async def main():
    """Main verification workflow."""
    print("=" * 80)
    print("Data Persistence Verification for Stock Analysis Application")
    print("=" * 80)
    print()

    # Step 1: Check database exists
    print("Step 1: Checking database existence...")
    db_exists = await check_database_exists()

    if not db_exists:
        print("  Database does not exist. Initializing...")
        try:
            await init_db()
            print("  ✓ Database initialized successfully")
        except Exception as e:
            print(f"  ✗ Failed to initialize database: {e}")
            return 1
    else:
        print("  ✓ Database file exists")

    # Step 2: Insert test data
    print("\nStep 2: Inserting test data...")
    data_inserted = await insert_test_data()
    if not data_inserted:
        print("  ✗ Failed to insert test data")
        return 1
    print("  ✓ Test data inserted successfully")

    # Step 3: Verify data exists
    print("\nStep 3: Verifying data in all tables...")
    counts = await verify_table_counts()
    print(f"  Portfolio items: {counts['portfolio']}")
    print(f"  Watchlist items: {counts['watchlist']}")
    print(f"  Profile items: {counts['profile']}")
    print(f"  Stock items: {counts['stocks']}")

    if all(count > 0 for count in counts.values()):
        print("  ✓ Data exists in all tables")
    else:
        print("  ✗ Some tables are empty")
        return 1

    # Step 4: Verify data integrity
    print("\nStep 4: Verifying data integrity...")
    integrity = await verify_data_integrity()
    for table, valid in integrity.items():
        status = "✓" if valid else "✗"
        print(f"  {status} {table}: {'valid' if valid else 'invalid'}")

    if not all(integrity.values()):
        print("  ✗ Data integrity check failed")
        return 1
    print("  ✓ All data integrity checks passed")

    # Step 5: Simulate restart and verify persistence
    print("\nStep 5: Simulating application restart...")
    persists = await simulate_restart_and_verify()
    if persists:
        print("  ✓ Data persistence confirmed across restart simulation")
    else:
        print("  ✗ Data did not persist after restart simulation")
        return 1

    # Final summary
    print("\n" + "=" * 80)
    print("VERIFICATION SUCCESSFUL")
    print("=" * 80)
    print("\n✓ Database exists and is accessible")
    print("✓ Test data inserted successfully")
    print("✓ Data verified in all tables")
    print("✓ Data integrity confirmed")
    print("✓ Data persistence confirmed across application restart")
    print("\nDatabase location: backend/data/stocks.db")
    print(f"Portfolio items: {counts['portfolio']}")
    print(f"Watchlist items: {counts['watchlist']}")
    print(f"Profile items: {counts['profile']}")
    print(f"Stock items: {counts['stocks']}")
    print()

    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
