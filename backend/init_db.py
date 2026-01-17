#!/usr/bin/env python3
"""
Database initialization script for the stock analysis application.

This script creates the SQLite database file and all required tables.
It should be run once before starting the application for the first time.

Usage:
    python init_db.py

The script will:
1. Create the data directory if it doesn't exist
2. Initialize the SQLite database at data/stocks.db
3. Create all tables (stocks, portfolio, watchlist, profile)
"""

import asyncio
import os
import sys
from pathlib import Path

# Add the backend directory to Python path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


async def initialize_database():
    """
    Initialize the database by creating the data directory and all tables.

    This function:
    1. Ensures the data directory exists
    2. Calls init_db() to create all tables
    3. Provides clear feedback about the initialization process

    Raises:
        Exception: If database initialization fails
    """
    try:
        # Define the data directory path
        data_dir = Path("data")
        db_path = data_dir / "stocks.db"

        # Create data directory if it doesn't exist
        data_dir.mkdir(exist_ok=True)
        print(f"✓ Data directory ready: {data_dir.absolute()}")

        # Import database initialization function
        from database import init_db, engine

        # Initialize the database (create all tables)
        await init_db()
        print(f"✓ Database initialized: {db_path.absolute()}")

        # Verify the database file was created
        if db_path.exists():
            file_size = db_path.stat().st_size
            print(f"✓ Database file created successfully ({file_size} bytes)")
        else:
            print("⚠ Warning: Database file does not exist yet (will be created on first use)")

        # Import models to list created tables
        from models.database import Base

        tables = [table.name for table in Base.metadata.sorted_tables]
        print(f"✓ Created {len(tables)} tables: {', '.join(tables)}")

        print("\n✅ Database initialization complete!")
        print(f"   Database location: {db_path.absolute()}")

    except Exception as e:
        print(f"\n❌ Database initialization failed: {e}", file=sys.stderr)
        raise


async def verify_database():
    """
    Verify that the database was created successfully.

    Returns:
        bool: True if verification succeeds, False otherwise
    """
    try:
        from database import AsyncSessionLocal
        from sqlalchemy import text

        async with AsyncSessionLocal() as session:
            # Test database connection with a simple query
            result = await session.execute(text("SELECT name FROM sqlite_master WHERE type='table'"))
            tables = [row[0] for row in result.fetchall()]

            if tables:
                print(f"✓ Database verification: {len(tables)} tables found")
                return True
            else:
                print("⚠ Warning: No tables found in database")
                return False

    except Exception as e:
        print(f"❌ Database verification failed: {e}", file=sys.stderr)
        return False


async def main():
    """
    Main entry point for database initialization.

    This function:
    1. Initializes the database
    2. Verifies the initialization was successful
    3. Returns appropriate exit code
    """
    print("=" * 60)
    print("Stock Analysis Application - Database Initialization")
    print("=" * 60)
    print()

    # Initialize the database
    await initialize_database()
    print()

    # Verify the database
    success = await verify_database()
    print()

    if success:
        print("=" * 60)
        print("✅ All checks passed! Database is ready to use.")
        print("=" * 60)
        return 0
    else:
        print("=" * 60)
        print("⚠ Verification completed with warnings.")
        print("=" * 60)
        return 1


if __name__ == "__main__":
    """
    Execute the database initialization when run as a script.

    Exit codes:
        0: Success
        1: Failure or verification warnings
    """
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
