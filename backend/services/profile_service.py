"""
Profile service for financial profile management.

This service provides business logic for managing the user's financial profile,
including:
- Creating and updating financial profile
- Validating profile data
- Providing profile data for AI personalization
"""

import logging
from typing import Optional, Dict, Any
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field, validator

from models.database import Profile

# Configure logging
logger = logging.getLogger(__name__)


# Pydantic schemas for request/response models
class ProfileCreate(BaseModel):
    """Schema for creating a profile."""
    annual_income: Optional[float] = Field(None, ge=0, description="Annual income")
    investment_amount: Optional[float] = Field(None, ge=0, description="Current investment amount")
    risk_tolerance: Optional[str] = Field(
        None,
        description="Risk tolerance level",
        regex="^(conservative|moderate|aggressive)$"
    )
    investment_goals: Optional[str] = Field(None, description="Investment goals")
    investment_horizon: Optional[int] = Field(
        None,
        ge=0,
        le=100,
        description="Investment time horizon in years"
    )

    @validator('risk_tolerance')
    def validate_risk_tolerance(cls, v):
        """Validate risk tolerance value."""
        if v and v not in ['conservative', 'moderate', 'aggressive']:
            raise ValueError("risk_tolerance must be 'conservative', 'moderate', or 'aggressive'")
        return v


class ProfileUpdate(BaseModel):
    """Schema for updating a profile."""
    annual_income: Optional[float] = Field(None, ge=0, description="Annual income")
    investment_amount: Optional[float] = Field(None, ge=0, description="Current investment amount")
    risk_tolerance: Optional[str] = Field(
        None,
        description="Risk tolerance level",
        regex="^(conservative|moderate|aggressive)$"
    )
    investment_goals: Optional[str] = Field(None, description="Investment goals")
    investment_horizon: Optional[int] = Field(
        None,
        ge=0,
        le=100,
        description="Investment time horizon in years"
    )

    @validator('risk_tolerance')
    def validate_risk_tolerance(cls, v):
        """Validate risk tolerance value."""
        if v and v not in ['conservative', 'moderate', 'aggressive']:
            raise ValueError("risk_tolerance must be 'conservative', 'moderate', or 'aggressive'")
        return v


class ProfileResponse(BaseModel):
    """Schema for profile response."""
    id: int
    annual_income: Optional[float] = None
    investment_amount: Optional[float] = None
    risk_tolerance: Optional[str] = None
    investment_goals: Optional[str] = None
    investment_horizon: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ProfileSummary(BaseModel):
    """Schema for profile summary (for AI personalization)."""
    risk_tolerance: Optional[str] = None
    investment_goals: Optional[str] = None
    investment_horizon: Optional[int] = None
    annual_income: Optional[float] = None
    investment_amount: Optional[float] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for AI service."""
        return {
            'risk_tolerance': self.risk_tolerance,
            'investment_goals': self.investment_goals,
            'investment_horizon': self.investment_horizon,
            'annual_income': self.annual_income,
            'investment_amount': self.investment_amount
        }


class ProfileServiceError(Exception):
    """Base exception for Profile service errors."""
    pass


class ProfileNotFoundError(ProfileServiceError):
    """Raised when profile is not found."""
    pass


class InvalidProfileDataError(ProfileServiceError):
    """Raised when profile data is invalid."""
    pass


class ProfileService:
    """
    Service for managing user financial profile operations.

    This service provides a high-level interface for profile management,
    following a singleton pattern (only one profile should exist).
    """

    def __init__(self, db: AsyncSession):
        """
        Initialize the ProfileService.

        Args:
            db: Async SQLAlchemy database session
        """
        self.db = db
        logger.info("ProfileService initialized")

    async def get_or_create_profile(self) -> Profile:
        """
        Get the existing profile or create a new one if it doesn't exist.

        This method implements the singleton pattern for profiles - there should
        only be one profile record in the database.

        Returns:
            Profile database model

        Raises:
            ProfileServiceError: If profile cannot be fetched or created
        """
        try:
            logger.info("Getting or creating profile")

            # Try to get existing profile (should only be one)
            result = await self.db.execute(select(Profile).order_by(Profile.id))
            profile = result.scalar_one_or_none()

            if profile:
                logger.info(f"Found existing profile with id {profile.id}")
                return profile

            # Create new profile
            logger.info("Creating new profile")
            profile = Profile()
            self.db.add(profile)
            await self.db.commit()
            await self.db.refresh(profile)

            logger.info(f"Successfully created profile with id {profile.id}")
            return profile

        except Exception as e:
            logger.error(f"Error getting or creating profile: {str(e)}")
            await self.db.rollback()
            raise ProfileServiceError(f"Failed to get or create profile: {str(e)}")

    async def get_profile(self) -> ProfileResponse:
        """
        Get the user's financial profile.

        Returns:
            ProfileResponse with profile data

        Raises:
            ProfileNotFoundError: If profile doesn't exist
            ProfileServiceError: For other errors
        """
        try:
            logger.info("Fetching profile")

            profile = await self.get_or_create_profile()

            response = ProfileResponse(
                id=profile.id,
                annual_income=profile.annual_income,
                investment_amount=profile.investment_amount,
                risk_tolerance=profile.risk_tolerance,
                investment_goals=profile.investment_goals,
                investment_horizon=profile.investment_horizon,
                created_at=profile.created_at,
                updated_at=profile.updated_at
            )

            logger.info(f"Retrieved profile with id {profile.id}")
            return response

        except Exception as e:
            logger.error(f"Error fetching profile: {str(e)}")
            raise ProfileServiceError(f"Failed to fetch profile: {str(e)}")

    async def update_profile(self, profile_data: ProfileUpdate) -> ProfileResponse:
        """
        Update the user's financial profile.

        Args:
            profile_data: Updated profile data

        Returns:
            Updated ProfileResponse

        Raises:
            ProfileServiceError: For database errors
            InvalidProfileDataError: If data validation fails
        """
        try:
            logger.info("Updating profile")

            # Get existing profile
            profile = await self.get_or_create_profile()

            # Validate data
            try:
                if profile_data.risk_tolerance is not None:
                    if profile_data.risk_tolerance not in ['conservative', 'moderate', 'aggressive']:
                        raise InvalidProfileDataError(
                            "risk_tolerance must be 'conservative', 'moderate', or 'aggressive'"
                        )

                if profile_data.investment_horizon is not None:
                    if not (0 <= profile_data.investment_horizon <= 100):
                        raise InvalidProfileDataError(
                            "investment_horizon must be between 0 and 100 years"
                        )

                if profile_data.annual_income is not None and profile_data.annual_income < 0:
                    raise InvalidProfileDataError("annual_income cannot be negative")

                if profile_data.investment_amount is not None and profile_data.investment_amount < 0:
                    raise InvalidProfileDataError("investment_amount cannot be negative")

            except ValueError as e:
                logger.error(f"Validation error: {str(e)}")
                raise InvalidProfileDataError(str(e))

            # Update fields if provided
            if profile_data.annual_income is not None:
                profile.annual_income = profile_data.annual_income
            if profile_data.investment_amount is not None:
                profile.investment_amount = profile_data.investment_amount
            if profile_data.risk_tolerance is not None:
                profile.risk_tolerance = profile_data.risk_tolerance
            if profile_data.investment_goals is not None:
                profile.investment_goals = profile_data.investment_goals
            if profile_data.investment_horizon is not None:
                profile.investment_horizon = profile_data.investment_horizon

            # Update timestamp
            profile.updated_at = datetime.utcnow()

            await self.db.commit()
            await self.db.refresh(profile)

            response = ProfileResponse(
                id=profile.id,
                annual_income=profile.annual_income,
                investment_amount=profile.investment_amount,
                risk_tolerance=profile.risk_tolerance,
                investment_goals=profile.investment_goals,
                investment_horizon=profile.investment_horizon,
                created_at=profile.created_at,
                updated_at=profile.updated_at
            )

            logger.info(f"Successfully updated profile {profile.id}")
            return response

        except InvalidProfileDataError:
            raise
        except Exception as e:
            logger.error(f"Error updating profile: {str(e)}")
            await self.db.rollback()
            raise ProfileServiceError(f"Failed to update profile: {str(e)}")

    async def get_profile_summary(self) -> ProfileSummary:
        """
        Get a summary of the profile for AI personalization.

        Returns:
            ProfileSummary with key profile fields

        Raises:
            ProfileServiceError: For database errors
        """
        try:
            logger.info("Fetching profile summary for AI")

            profile = await self.get_or_create_profile()

            summary = ProfileSummary(
                risk_tolerance=profile.risk_tolerance,
                investment_goals=profile.investment_goals,
                investment_horizon=profile.investment_horizon,
                annual_income=profile.annual_income,
                investment_amount=profile.investment_amount
            )

            logger.info(f"Retrieved profile summary for profile {profile.id}")
            return summary

        except Exception as e:
            logger.error(f"Error fetching profile summary: {str(e)}")
            raise ProfileServiceError(f"Failed to fetch profile summary: {str(e)}")

    async def is_profile_complete(self) -> bool:
        """
        Check if the profile is complete (has all required fields).

        Returns:
            True if profile has all key fields filled

        Raises:
            ProfileServiceError: For database errors
        """
        try:
            profile = await self.get_or_create_profile()

            # Profile is considered complete if it has risk tolerance and goals
            is_complete = bool(
                profile.risk_tolerance and
                profile.investment_goals and
                profile.investment_horizon is not None
            )

            logger.info(f"Profile completeness check: {is_complete}")
            return is_complete

        except Exception as e:
            logger.error(f"Error checking profile completeness: {str(e)}")
            raise ProfileServiceError(f"Failed to check profile completeness: {str(e)}")

    async def delete_profile(self) -> bool:
        """
        Delete the user's profile.

        This is primarily used for testing or resetting the application.

        Returns:
            True if successfully deleted

        Raises:
            ProfileNotFoundError: If profile doesn't exist
            ProfileServiceError: For other errors
        """
        try:
            logger.info("Deleting profile")

            result = await self.db.execute(select(Profile).order_by(Profile.id))
            profile = result.scalar_one_or_none()

            if not profile:
                logger.warning("No profile found to delete")
                raise ProfileNotFoundError("Profile not found")

            await self.db.delete(profile)
            await self.db.commit()

            logger.info(f"Successfully deleted profile {profile.id}")
            return True

        except ProfileNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error deleting profile: {str(e)}")
            await self.db.rollback()
            raise ProfileServiceError(f"Failed to delete profile: {str(e)}")
