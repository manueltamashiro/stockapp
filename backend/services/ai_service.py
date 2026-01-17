"""
AI service for generating stock insights using GLM 4.7.

This service provides AI-powered stock analysis and recommendations
using the zai-sdk for GLM 4.7 integration.

Key features:
- Generate stock insights based on financial data and user profile
- Provide buy/sell/hold recommendations
- Analyze portfolio allocation and diversification
- Personalize insights based on user's financial profile
"""

import logging
import os
from typing import Optional, Dict, Any, List
from datetime import datetime
from pydantic import BaseModel, Field, ValidationError
from zai import ZAI

# Configure logging
logger = logging.getLogger(__name__)


class StockInsightRequest(BaseModel):
    """Schema for requesting stock insights."""
    symbol: str = Field(..., description="Stock symbol (e.g., AAPL)")
    company_name: Optional[str] = Field(None, description="Company name")
    current_price: Optional[float] = Field(None, description="Current stock price")
    change: Optional[float] = Field(None, description="Price change")
    change_percent: Optional[float] = Field(None, description="Percentage change")
    include_profile: bool = Field(
        default=False,
        description="Whether to include user's financial profile in analysis"
    )


class StockInsight(BaseModel):
    """Schema for stock insight response."""
    symbol: str = Field(..., description="Stock symbol")
    recommendation: str = Field(..., description="Buy/Sell/Hold recommendation")
    confidence: str = Field(..., description="Confidence level (High/Medium/Low)")
    analysis: str = Field(..., description="Detailed analysis text")
    key_points: List[str] = Field(..., description="Key investment points")
    risks: List[str] = Field(..., description="Risk factors")
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class PortfolioAnalysis(BaseModel):
    """Schema for portfolio analysis response."""
    total_stocks: int = Field(..., description="Number of stocks in portfolio")
    diversification_score: str = Field(..., description="Diversification assessment")
    allocation_analysis: str = Field(..., description="Sector/asset allocation analysis")
    recommendations: List[str] = Field(..., description="Portfolio recommendations")
    generated_at: datetime = Field(default_factory=datetime.utcnow)


class AIServiceError(Exception):
    """Base exception for AI service errors."""
    pass


class APIKeyNotFoundError(AIServiceError):
    """Raised when ZAI_API_KEY is not configured."""
    pass


class APIConnectionError(AIServiceError):
    """Raised when connection to AI API fails."""
    pass


class InvalidRequestError(AIServiceError):
    """Raised when the AI request is invalid."""
    pass


class RateLimitError(AIServiceError):
    """Raised when API rate limit is exceeded."""
    pass


class AIService:
    """
    Service for generating AI-powered stock insights using GLM 4.7.

    This service uses the zai-sdk to interact with the GLM 4.7 model
    for generating financial insights and recommendations.
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the AI service.

        Args:
            api_key: ZAI API key (uses ZAI_API_KEY env var if not provided)

        Raises:
            APIKeyNotFoundError: If API key is not provided or found in environment
        """
        self.api_key = api_key or os.getenv("ZAI_API_KEY")

        if not self.api_key:
            logger.error("ZAI_API_KEY not provided")
            raise APIKeyNotFoundError(
                "ZAI_API_KEY environment variable must be set. "
                "Get your API key from https://open.bigmodel.cn/"
            )

        try:
            # Initialize ZAI client
            self.client = ZAI(api_key=self.api_key)
            logger.info("AIService initialized with GLM 4.7")
        except Exception as e:
            logger.error(f"Failed to initialize ZAI client: {str(e)}")
            raise APIConnectionError(
                f"Failed to connect to ZAI API: {str(e)}"
            )

    def generate_stock_insight(
        self,
        request: StockInsightRequest,
        profile: Optional[Dict[str, Any]] = None
    ) -> StockInsight:
        """
        Generate AI-powered insights for a specific stock.

        Args:
            request: Stock insight request with symbol and market data
            profile: Optional user's financial profile for personalized insights

        Returns:
            StockInsight with AI-generated analysis

        Raises:
            APIConnectionError: If API call fails
            InvalidRequestError: If request is invalid
            RateLimitError: If rate limit is exceeded
        """
        try:
            symbol = request.symbol.upper().strip()
            logger.info(f"Generating AI insight for {symbol}")

            # Build the prompt for GLM 4.7
            prompt = self._build_stock_prompt(request, profile)

            # Call GLM 4.7 API
            try:
                response = self.client.chat.completions.create(
                    model="glm-4-plus",
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an expert financial analyst providing stock investment insights. Always base your analysis on the provided data and give clear, actionable recommendations."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0.7,
                    max_tokens=2000
                )
            except Exception as e:
                error_msg = str(e)
                logger.error(f"ZAI API error: {error_msg}")

                if "rate limit" in error_msg.lower():
                    raise RateLimitError("API rate limit exceeded. Please try again later.")
                elif "connection" in error_msg.lower() or "network" in error_msg.lower():
                    raise APIConnectionError(f"Failed to connect to AI service: {error_msg}")
                else:
                    raise APIConnectionError(f"API call failed: {error_msg}")

            # Extract and parse response
            content = response.choices[0].message.content
            insight = self._parse_stock_insight(symbol, content)

            logger.info(f"Successfully generated insight for {symbol}")
            return insight

        except (RateLimitError, APIConnectionError):
            raise
        except Exception as e:
            logger.error(f"Error generating stock insight: {str(e)}")
            raise InvalidRequestError(f"Failed to generate stock insight: {str(e)}")

    def analyze_portfolio(
        self,
        portfolio_stocks: List[Dict[str, Any]],
        profile: Optional[Dict[str, Any]] = None
    ) -> PortfolioAnalysis:
        """
        Analyze portfolio diversification and allocation.

        Args:
            portfolio_stocks: List of stocks in the portfolio
            profile: Optional user's financial profile

        Returns:
            PortfolioAnalysis with AI-generated portfolio insights

        Raises:
            APIConnectionError: If API call fails
            InvalidRequestError: If request is invalid
        """
        try:
            logger.info(f"Analyzing portfolio with {len(portfolio_stocks)} stocks")

            # Build the prompt for portfolio analysis
            prompt = self._build_portfolio_prompt(portfolio_stocks, profile)

            # Call GLM 4.7 API
            try:
                response = self.client.chat.completions.create(
                    model="glm-4-plus",
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an expert financial advisor specializing in portfolio management and diversification. Provide clear, actionable portfolio recommendations."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0.7,
                    max_tokens=2000
                )
            except Exception as e:
                error_msg = str(e)
                logger.error(f"ZAI API error: {error_msg}")

                if "rate limit" in error_msg.lower():
                    raise RateLimitError("API rate limit exceeded. Please try again later.")
                elif "connection" in error_msg.lower() or "network" in error_msg.lower():
                    raise APIConnectionError(f"Failed to connect to AI service: {error_msg}")
                else:
                    raise APIConnectionError(f"API call failed: {error_msg}")

            # Extract and parse response
            content = response.choices[0].message.content
            analysis = self._parse_portfolio_analysis(content, len(portfolio_stocks))

            logger.info("Successfully generated portfolio analysis")
            return analysis

        except (RateLimitError, APIConnectionError):
            raise
        except Exception as e:
            logger.error(f"Error analyzing portfolio: {str(e)}")
            raise InvalidRequestError(f"Failed to analyze portfolio: {str(e)}")

    def _build_stock_prompt(
        self,
        request: StockInsightRequest,
        profile: Optional[Dict[str, Any]]
    ) -> str:
        """
        Build the prompt for stock analysis.

        Args:
            request: Stock insight request
            profile: User's financial profile

        Returns:
            Formatted prompt string
        """
        prompt = f"""Analyze the following stock and provide investment recommendations:

**Stock: {request.symbol}**
**Company Name:** {request.company_name or 'N/A'}
**Current Price:** ${request.current_price or 'N/A'}
**Price Change:** {request.change or 'N/A'} ({request.change_percent or 'N/A'}%)

Please provide:
1. A clear recommendation (Buy/Sell/Hold)
2. Your confidence level (High/Medium/Low)
3. Detailed analysis (2-3 paragraphs)
4. 3-5 key investment points
5. 2-3 risk factors

"""

        if profile and request.include_profile:
            prompt += f"""**User's Financial Profile:**
**Risk Tolerance:** {profile.get('risk_tolerance', 'N/A')}
**Investment Goals:** {profile.get('investment_goals', 'N/A')}
**Investment Experience:** {profile.get('investment_experience', 'N/A')}
**Time Horizon:** {profile.get('time_horizon', 'N/A')}

Tailor your analysis to match this investor's profile.
"""

        prompt += """
Please format your response clearly with the following structure:

**RECOMMENDATION:** [Buy/Sell/Hold]
**CONFIDENCE:** [High/Medium/Low]

**ANALYSIS:**
[Your detailed analysis here]

**KEY POINTS:**
- [Point 1]
- [Point 2]
- [Point 3]

**RISKS:**
- [Risk 1]
- [Risk 2]
"""
        return prompt

    def _build_portfolio_prompt(
        self,
        portfolio_stocks: List[Dict[str, Any]],
        profile: Optional[Dict[str, Any]]
    ) -> str:
        """
        Build the prompt for portfolio analysis.

        Args:
            portfolio_stocks: List of stocks in portfolio
            profile: User's financial profile

        Returns:
            Formatted prompt string
        """
        stocks_text = "\n".join([
            f"- {stock.get('symbol', 'N/A')}: {stock.get('shares', 'N/A')} shares @ ${stock.get('purchase_price', 'N/A')}"
            for stock in portfolio_stocks
        ])

        prompt = f"""Analyze the following investment portfolio:

**Portfolio Holdings:**
{stocks_text}

Total number of stocks: {len(portfolio_stocks)}

Please provide:
1. A diversification assessment (Excellent/Good/Adequate/Poor)
2. Analysis of sector/asset allocation
3. 3-5 specific recommendations to improve the portfolio
"""

        if profile:
            prompt += f"""**Investor Profile:**
**Risk Tolerance:** {profile.get('risk_tolerance', 'N/A')}
**Investment Goals:** {profile.get('investment_goals', 'N/A')}
**Time Horizon:** {profile.get('time_horizon', 'N/A')}

Consider this profile when making recommendations.
"""

        return prompt

    def _parse_stock_insight(self, symbol: str, content: str) -> StockInsight:
        """
        Parse AI response into StockInsight model.

        Args:
            symbol: Stock symbol
            content: AI-generated content

        Returns:
            StockInsight object
        """
        # Default values if parsing fails
        recommendation = "Hold"
        confidence = "Medium"
        analysis = content
        key_points = ["Review market conditions", "Monitor company performance"]
        risks = ["Market volatility", "Company-specific risks"]

        # Try to extract structured data from response
        lines = content.split('\n')
        current_section = None

        for line in lines:
            line_upper = line.strip().upper()

            if 'RECOMMENDATION:' in line_upper or '**RECOMMENDATION:**' in line_upper:
                value = line.split(':', 1)[1].strip().replace('*', '').strip()
                if value in ['Buy', 'Sell', 'Hold']:
                    recommendation = value
            elif 'CONFIDENCE:' in line_upper or '**CONFIDENCE:**' in line_upper:
                value = line.split(':', 1)[1].strip().replace('*', '').strip()
                if value in ['High', 'Medium', 'Low']:
                    confidence = value
            elif 'ANALYSIS:' in line_upper or '**ANALYSIS:**' in line_upper:
                current_section = 'analysis'
            elif 'KEY POINTS:' in line_upper or '**KEY POINTS:**' in line_upper:
                current_section = 'key_points'
                key_points = []
            elif 'RISKS:' in line_upper or '**RISKS:**' in line_upper:
                current_section = 'risks'
                risks = []
            elif current_section == 'key_points' and line.strip().startswith('-'):
                key_points.append(line.strip().lstrip('-').strip())
            elif current_section == 'risks' and line.strip().startswith('-'):
                risks.append(line.strip().lstrip('-').strip())

        return StockInsight(
            symbol=symbol,
            recommendation=recommendation,
            confidence=confidence,
            analysis=analysis,
            key_points=key_points[:5] if key_points else ["Review investment strategy"],
            risks=risks[:5] if risks else ["Market risk", "Sector risk"],
            generated_at=datetime.utcnow()
        )

    def _parse_portfolio_analysis(
        self,
        content: str,
        stock_count: int
    ) -> PortfolioAnalysis:
        """
        Parse AI response into PortfolioAnalysis model.

        Args:
            content: AI-generated content
            stock_count: Number of stocks in portfolio

        Returns:
            PortfolioAnalysis object
        """
        # Default values
        diversification_score = "Adequate"
        allocation_analysis = content
        recommendations = [
            "Review portfolio diversification",
            "Consider rebalancing",
            "Monitor sector exposure"
        ]

        # Try to extract structured data from response
        lines = content.split('\n')
        current_section = None

        for line in lines:
            line_upper = line.strip().upper()

            if 'DIVERSIFICATION' in line_upper:
                # Try to extract assessment
                for level in ['Excellent', 'Good', 'Adequate', 'Poor']:
                    if level in line:
                        diversification_score = level
                        break
            elif 'RECOMMENDATIONS:' in line_upper or '**RECOMMENDATIONS**' in line_upper:
                current_section = 'recommendations'
                recommendations = []
            elif current_section == 'recommendations' and line.strip().startswith('-'):
                recommendations.append(line.strip().lstrip('-').strip())

        return PortfolioAnalysis(
            total_stocks=stock_count,
            diversification_score=diversification_score,
            allocation_analysis=allocation_analysis,
            recommendations=recommendations[:5] if recommendations else ["Review portfolio"],
            generated_at=datetime.utcnow()
        )
