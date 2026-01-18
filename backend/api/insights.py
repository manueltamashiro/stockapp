"""
AI insights API endpoints.

This module provides endpoints for generating AI-powered stock insights
using GLM 4.7. Supports personalized insights based on user's financial profile.
Uses async/await pattern with AIService and StockService.
"""

import logging
from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from services.ai_service import (
    AIService,
    AIServiceError,
    APIKeyNotFoundError,
    APIConnectionError,
    InvalidRequestError,
    RateLimitError,
    StockInsightRequest,
    StockInsight
)
from services.stock_service import StockService, StockServiceError
from services.profile_service import ProfileService, ProfileServiceError

# Configure logging
logger = logging.getLogger(__name__)

# Create router for insights endpoints
router = APIRouter(
    prefix="/api/insights",
    tags=["insights"]
)


@router.post("/{symbol}", response_model=StockInsight)
async def generate_stock_insights(
    symbol: str,
    include_profile: bool = Query(
        False,
        description="Whether to include user's financial profile in analysis"
    ),
    db: AsyncSession = Depends(get_db)
):
    """
    Generate AI-powered insights for a specific stock.

    Fetches stock data and generates comprehensive analysis including:
    - Buy/Sell/Hold recommendation
    - Confidence level
    - Detailed analysis
    - Key investment points
    - Risk factors

    Optionally includes user's financial profile for personalized recommendations.

    Args:
        symbol: Stock symbol (e.g., AAPL, GOOGL, MSFT)
        include_profile: Whether to include user's financial profile in analysis
        db: Async database session

    Returns:
        StockInsight with AI-generated analysis

    Raises:
        HTTPException 400: If stock symbol is invalid or request fails
        HTTPException 500: For server errors or AI service unavailability
        HTTPException 503: If AI service rate limit is exceeded
    """
    try:
        logger.info(f"Generating AI insights for symbol: {symbol}, include_profile: {include_profile}")

        # Normalize symbol
        symbol = symbol.strip().upper()

        # Initialize services
        stock_service = StockService(db)
        profile_service = ProfileService(db)

        # Get stock data
        stock = await stock_service.get_or_create_stock(symbol)

        # Build insight request with stock data
        insight_request = StockInsightRequest(
            symbol=stock.symbol,
            company_name=stock.company_name,
            current_price=stock.current_price,
            change=stock.change,
            change_percent=stock.change_percent,
            include_profile=include_profile
        )

        # Get user profile if requested
        profile_data = None
        if include_profile:
            try:
                profile_summary = await profile_service.get_profile_summary()
                profile_data = profile_summary.to_dict()
                logger.info("Including user profile in AI analysis")
            except ProfileServiceError as e:
                logger.warning(f"Failed to fetch profile for personalization: {str(e)}")
                # Continue without profile rather than failing

        # Initialize AI service and generate insights
        ai_service = AIService()
        insight = ai_service.generate_stock_insight(insight_request, profile_data)

        logger.info(f"Successfully generated AI insights for {symbol}")
        return insight

    except StockServiceError as e:
        logger.warning(f"Stock service error for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f"Failed to fetch stock data: {str(e)}"
        )
    except APIKeyNotFoundError as e:
        logger.error("AI API key not configured")
        raise HTTPException(
            status_code=500,
            detail="AI service not configured. Please contact administrator."
        )
    except RateLimitError as e:
        logger.warning(f"AI service rate limit exceeded for {symbol}")
        raise HTTPException(
            status_code=503,
            detail=f"AI service rate limit exceeded. Please try again later."
        )
    except APIConnectionError as e:
        logger.error(f"AI service connection error for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=503,
            detail="AI service temporarily unavailable. Please try again later."
        )
    except InvalidRequestError as e:
        logger.error(f"Invalid AI request for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f"Failed to generate insights: {str(e)}"
        )
    except AIServiceError as e:
        logger.error(f"AI service error for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate insights: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error generating insights for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while generating insights"
        )
