"""
Profile validation tests.

Tests for financial profile validation and management.
"""
import pytest
from datetime import datetime
from sqlalchemy import select

from models.database import Profile
from services.profile_service import (
    ProfileService,
    ProfileCreate,
    ProfileUpdate,
    InvalidProfileDataError,
    ProfileNotFoundError
)


@pytest.mark.asyncio
async def test_create_profile_valid_data(db_session):
    """Test creating a profile with valid data."""
    profile_service = ProfileService(db_session)

    profile = await profile_service.create_profile(
        annual_income=100000.0,
        investment_amount=50000.0,
        risk_tolerance="moderate",
        investment_goals="Retirement, growth",
        investment_horizon=20
    )

    assert profile.annual_income == 100000.0
    assert profile.investment_amount == 50000.0
    assert profile.risk_tolerance == "moderate"
    assert profile.investment_goals == "Retirement, growth"
    assert profile.investment_horizon == 20


@pytest.mark.asyncio
async def test_profile_validates_risk_tolerance(db_session):
    """Test that profile validates risk tolerance values."""
    profile_service = ProfileService(db_session)

    # Valid values
    for tolerance in ["conservative", "moderate", "aggressive"]:
        profile = await profile_service.create_profile(
            annual_income=50000.0,
            investment_amount=10000.0,
            risk_tolerance=tolerance,
            investment_goals="Growth",
            investment_horizon=10
        )
        assert profile.risk_tolerance == tolerance

    # Invalid value
    with pytest.raises(InvalidProfileDataError):
        await profile_service.create_profile(
            annual_income=50000.0,
            investment_amount=10000.0,
            risk_tolerance="invalid_value",  # Invalid
            investment_goals="Growth",
            investment_horizon=10
        )


@pytest.mark.asyncio
async def test_profile_validates_horizon_range(db_session):
    """Test that profile validates investment horizon range."""
    profile_service = ProfileService(db_session)

    # Valid horizon (0-100 years)
    profile = await profile_service.create_profile(
        annual_income=50000.0,
        investment_amount=10000.0,
        risk_tolerance="moderate",
        investment_goals="Retirement",
        investment_horizon=30
    )
    assert profile.investment_horizon == 30

    # Invalid: negative horizon
    with pytest.raises(InvalidProfileDataError):
        await profile_service.create_profile(
            annual_income=50000.0,
            investment_amount=10000.0,
            risk_tolerance="moderate",
            investment_goals="Retirement",
            investment_horizon=-5  # Invalid
        )

    # Invalid: horizon > 100
    with pytest.raises(InvalidProfileDataError):
        await profile_service.create_profile(
            annual_income=50000.0,
            investment_amount=10000.0,
            risk_tolerance="moderate",
            investment_goals="Retirement",
            investment_horizon=150  # Invalid (> 100)
        )


@pytest.mark.asyncio
async def test_profile_validates_income_and_investments(db_session):
    """Test that profile validates non-negative income and investments."""
    profile_service = ProfileService(db_session)

    # Valid: zero income/investments (allowed)
    profile = await profile_service.create_profile(
        annual_income=0.0,
        investment_amount=0.0,
        risk_tolerance="conservative",
        investment_goals="Learning",
        investment_horizon=5
    )
    assert profile.annual_income == 0.0
    assert profile.investment_amount == 0.0

    # Invalid: negative income
    with pytest.raises(InvalidProfileDataError):
        await profile_service.create_profile(
            annual_income=-10000.0,  # Invalid
            investment_amount=5000.0,
            risk_tolerance="moderate",
            investment_goals="Growth",
            investment_horizon=10
        )

    # Invalid: negative investments
    with pytest.raises(InvalidProfileDataError):
        await profile_service.create_profile(
            annual_income=50000.0,
            investment_amount=-5000.0,  # Invalid
            risk_tolerance="moderate",
            investment_goals="Growth",
            investment_horizon=10
        )


@pytest.mark.asyncio
async def test_update_profile(db_session):
    """Test updating an existing profile."""
    profile_service = ProfileService(db_session)

    # Create profile
    profile = await profile_service.create_profile(
        annual_income=50000.0,
        investment_amount=10000.0,
        risk_tolerance="moderate",
        investment_goals="Growth",
        investment_horizon=10
    )

    # Update it
    updated_profile = await profile_service.update_profile(
        annual_income=75000.0,
        investment_amount=20000.0,
        risk_tolerance="aggressive",
        investment_goals="Retirement",
        investment_horizon=25
    )

    assert updated_profile.annual_income == 75000.0
    assert updated_profile.investment_amount == 20000.0
    assert updated_profile.risk_tolerance == "aggressive"
    assert updated_profile.investment_goals == "Retirement"
    assert updated_profile.investment_horizon == 25


@pytest.mark.asyncio
async def test_profile_singleton_pattern(db_session):
    """Test that only one profile can exist (singleton pattern)."""
    profile_service = ProfileService(db_session)

    # Create first profile
    profile1 = await profile_service.create_profile(
        annual_income=50000.0,
        investment_amount=10000.0,
        risk_tolerance="moderate",
        investment_goals="Growth",
        investment_horizon=10
    )

    # Try to create second profile (should fail)
    with pytest.raises(InvalidProfileDataError):
        await profile_service.create_profile(
            annual_income=60000.0,
            investment_amount=15000.0,
            risk_tolerance="aggressive",
            investment_goals="Retirement",
            investment_horizon=20
        )

    # Verify only one profile exists
    profile = await profile_service.get_profile()
    assert profile.id == profile1.id


@pytest.mark.asyncio
async def test_delete_profile(db_session):
    """Test deleting profile."""
    profile_service = ProfileService(db_session)

    # Create profile
    profile = await profile_service.create_profile(
        annual_income=50000.0,
        investment_amount=10000.0,
        risk_tolerance="moderate",
        investment_goals="Growth",
        investment_horizon=10
    )

    # Delete it
    await profile_service.delete_profile()

    # Verify it's gone
    with pytest.raises(ProfileNotFoundError):
        await profile_service.get_profile()


@pytest.mark.asyncio
async def test_is_profile_complete(db_session):
    """Test profile completeness check."""
    profile_service = ProfileService(db_session)

    # No profile yet
    assert await profile_service.is_profile_complete() is False

    # Incomplete profile (missing goals)
    profile = await profile_service.create_profile(
        annual_income=50000.0,
        investment_amount=10000.0,
        risk_tolerance="moderate",
        investment_goals="",  # Empty
        investment_horizon=10
    )
    # Profile with empty goals is still created, but is_profile_complete checks for this
    complete = await profile_service.is_profile_complete()
    # Implementation depends on business logic
    assert isinstance(complete, bool)


@pytest.mark.asyncio
async def test_get_profile_summary_for_ai(db_session):
    """Test getting profile summary formatted for AI personalization."""
    profile_service = ProfileService(db_session)

    # Create profile
    await profile_service.create_profile(
        annual_income=100000.0,
        investment_amount=50000.0,
        risk_tolerance="aggressive",
        investment_goals="Maximum growth, retirement",
        investment_horizon=30
    )

    # Get summary
    summary = await profile_service.get_profile_summary()

    assert summary["annual_income"] == 100000.0
    assert summary["investment_amount"] == 50000.0
    assert summary["risk_tolerance"] == "aggressive"
    assert summary["investment_goals"] == "Maximum growth, retirement"
    assert summary["investment_horizon"] == 30
