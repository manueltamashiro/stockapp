"""
Profile management API endpoints.

This module provides endpoints for managing the user's financial profile,
including retrieving and updating profile information for personalized insights.
Uses async/await pattern with database operations.
"""

import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field

from database import get_db
from models.database import Profile

# Configure logging
logger = logging.getLogger(__name__)

# Create router for profile endpoints
router = APIRouter(
    prefix="/api/profile",
    tags=["profile"]
)


# Pydantic schemas for request/response models
class ProfileCreate(BaseModel):
    """Schema for creating a profile."""
    annual_income: Optional[float] = Field(None, ge=0, description="User's annual income")
    investment_amount: Optional[float] = Field(None, ge=0, description="Current investment amount")
    risk_tolerance: Optional[str] = Field(
        None,
        description="Risk tolerance level (conservative, moderate, aggressive)"
    )
    investment_goals: Optional[str] = Field(None, description="User's investment goals")
    investment_horizon: Optional[int] = Field(
        None,
        ge=0,
        description="Investment time horizon in years"
    )


class ProfileUpdate(BaseModel):
    """Schema for updating a profile."""
    annual_income: Optional[float] = Field(None, ge=0, description="User's annual income")
    investment_amount: Optional[float] = Field(None, ge=0, description="Current investment amount")
    risk_tolerance: Optional[str] = Field(
        None,
        description="Risk tolerance level (conservative, moderate, aggressive)"
    )
    investment_goals: Optional[str] = Field(None, description="User's investment goals")
    investment_horizon: Optional[int] = Field(
        None,
        ge=0,
        description="Investment time horizon in years"
    )


class ProfileResponse(BaseModel):
    """Schema for profile response."""
    id: int
    annual_income: Optional[float] = None
    investment_amount: Optional[float] = None
    risk_tolerance: Optional[str] = None
    investment_goals: Optional[str] = None
    investment_horizon: Optional[int] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    class Config:
        from_attributes = True


class ProfileServiceError(Exception):
    """Base exception for Profile service errors."""
    pass


class ProfileNotFoundError(ProfileServiceError):
    """Raised when a profile is not found."""
    pass


@router.get("", response_model=ProfileResponse)
async def get_profile(
    db: AsyncSession = Depends(get_db)
):
    """
    Get the user's financial profile.

    Returns the user's financial profile information including income,
    investment amount, risk tolerance, goals, and time horizon.

    Args:
        db: Async database session

    Returns:
        Profile response with user's financial information

    Raises:
        HTTPException 404: If profile not found
        HTTPException 500: For server errors
    """
    try:
        logger.info("Fetching user profile")

        # Get the first (and only) profile record
        from sqlalchemy import select
        result = await db.execute(select(Profile).order_by(Profile.id))
        profile = result.scalar_one_or_none()

        if not profile:
            logger.warning("Profile not found")
            raise HTTPException(
                status_code=404,
                detail="Profile not found. Please create a profile first."
            )

        logger.info("Successfully fetched user profile")
        return profile

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error fetching profile: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while fetching profile"
        )


@router.put("", response_model=ProfileResponse)
async def update_profile(
    profile_data: ProfileUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Update the user's financial profile.

    Updates the user's financial profile with the provided data.
    If no profile exists, a new one will be created.
    Only updates fields that are provided in the request.

    Args:
        profile_data: Profile update data
        db: Async database session

    Returns:
        Updated profile response

    Raises:
        HTTPException 500: For server errors
    """
    try:
        logger.info("Updating user profile")

        from sqlalchemy import select

        # Get the first (and only) profile record
        result = await db.execute(select(Profile).order_by(Profile.id))
        profile = result.scalar_one_or_none()

        # If no profile exists, create one
        if not profile:
            logger.info("No profile found, creating new profile")
            profile = Profile()
            db.add(profile)

        # Update fields if provided
        if profile_data.annual_income is not None:
            profile.annual_income = profile_data.annual_income
        if profile_data.investment_amount is not None:
            profile.investment_amount = profile_data.investment_amount
        if profile_data.risk_tolerance is not None:
            # Validate risk tolerance
            valid_tolerances = ["conservative", "moderate", "aggressive"]
            if profile_data.risk_tolerance not in valid_tolerances:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid risk tolerance. Must be one of: {', '.join(valid_tolerances)}"
                )
            profile.risk_tolerance = profile_data.risk_tolerance
        if profile_data.investment_goals is not None:
            profile.investment_goals = profile_data.investment_goals
        if profile_data.investment_horizon is not None:
            profile.investment_horizon = profile_data.investment_horizon

        await db.commit()
        await db.refresh(profile)

        logger.info("Successfully updated user profile")
        return profile

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error updating profile: {str(e)}")
        await db.rollback()
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while updating profile"
        )


@router.post("", response_model=ProfileResponse, status_code=201)
async def create_profile(
    profile_data: ProfileCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new financial profile.

    Creates a new financial profile for the user. Only one profile
    should exist per user.

    Args:
        profile_data: Profile creation data
        db: Async database session

    Returns:
        Created profile response

    Raises:
        HTTPException 400: If profile already exists or data is invalid
        HTTPException 500: For server errors
    """
    try:
        logger.info("Creating new user profile")

        from sqlalchemy import select

        # Check if profile already exists
        result = await db.execute(select(Profile).order_by(Profile.id))
        existing_profile = result.scalar_one_or_none()

        if existing_profile:
            logger.warning("Profile already exists")
            raise HTTPException(
                status_code=400,
                detail="Profile already exists. Use PUT to update the existing profile."
            )

        # Validate risk tolerance if provided
        if profile_data.risk_tolerance:
            valid_tolerances = ["conservative", "moderate", "aggressive"]
            if profile_data.risk_tolerance not in valid_tolerances:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid risk tolerance. Must be one of: {', '.join(valid_tolerances)}"
                )

        # Create new profile
        profile = Profile(
            annual_income=profile_data.annual_income,
            investment_amount=profile_data.investment_amount,
            risk_tolerance=profile_data.risk_tolerance,
            investment_goals=profile_data.investment_goals,
            investment_horizon=profile_data.investment_horizon
        )

        db.add(profile)
        await db.commit()
        await db.refresh(profile)

        logger.info("Successfully created user profile")
        return profile

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error creating profile: {str(e)}")
        await db.rollback()
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while creating profile"
        )


@router.delete("", status_code=204)
async def delete_profile(
    db: AsyncSession = Depends(get_db)
):
    """
    Delete the user's financial profile.

    Deletes the user's financial profile. This action cannot be undone.

    Args:
        db: Async database session

    Returns:
        No content on success

    Raises:
        HTTPException 404: If profile not found
        HTTPException 500: For server errors
    """
    try:
        logger.info("Deleting user profile")

        from sqlalchemy import select

        # Get the first (and only) profile record
        result = await db.execute(select(Profile).order_by(Profile.id))
        profile = result.scalar_one_or_none()

        if not profile:
            logger.warning("Profile not found")
            raise HTTPException(
                status_code=404,
                detail="Profile not found"
            )

        await db.delete(profile)
        await db.commit()

        logger.info("Successfully deleted user profile")
        return

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error deleting profile: {str(e)}")
        await db.rollback()
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while deleting profile"
        )
