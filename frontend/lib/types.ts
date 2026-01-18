/**
 * TypeScript type definitions for the stock analysis application.
 *
 * This file contains all TypeScript types for API requests and responses,
 * matching the backend Pydantic schemas.
 */

// ==================== Stock Types ====================

/**
 * Stock information returned from the backend.
 */
export interface StockInfo {
  symbol: string;
  company_name: string | null;
  current_price: number | null;
  change: number | null;
  change_percent: number | null;
  previous_close: number | null;
  day_high: number | null;
  day_low: number | null;
  volume: number | null;
  market_cap: number | null;
  last_updated: string | null;
}

/**
 * Historical stock data point.
 */
export interface StockHistoryPoint {
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
  adj_close: number;
}

/**
 * Stock search result.
 */
export interface StockSearchResult {
  symbol: string;
  name: string;
}

/**
 * Batch stock fetch response.
 */
export interface BatchStockResponse {
  successful: StockInfo[];
  failed: Array<{
    symbol: string;
    error: string;
  }>;
}

// ==================== Portfolio Types ====================

/**
 * Request payload for creating a portfolio item.
 */
export interface PortfolioItemCreate {
  symbol: string;
  shares: number;
  purchase_price: number;
  notes?: string;
}

/**
 * Request payload for updating a portfolio item.
 * All fields are optional - only provided fields will be updated.
 */
export interface PortfolioItemUpdate {
  shares?: number;
  purchase_price?: number;
  notes?: string;
}

/**
 * Portfolio item response with calculated metrics.
 */
export interface PortfolioItemResponse {
  id: number;
  symbol: string;
  company_name: string | null;
  shares: number;
  purchase_price: number;
  current_price: number | null;
  market_value: number | null;
  gain_loss: number | null;
  gain_loss_percent: number | null;
  purchase_date: string;
  notes: string | null;
}

/**
 * Portfolio summary with aggregate metrics.
 */
export interface PortfolioSummary {
  total_value: number;
  total_cost: number;
  total_gain_loss: number;
  total_gain_loss_percent: number;
  item_count: number;
}

// ==================== Watchlist Types ====================

/**
 * Request payload for creating a watchlist item.
 */
export interface WatchlistItemCreate {
  symbol: string;
  target_price?: number;
  notes?: string;
}

/**
 * Request payload for updating a watchlist item.
 * All fields are optional - only provided fields will be updated.
 */
export interface WatchlistItemUpdate {
  target_price?: number;
  notes?: string;
}

/**
 * Watchlist item response with current stock data.
 */
export interface WatchlistItemResponse {
  id: number;
  symbol: string;
  company_name: string | null;
  current_price: number | null;
  target_price: number | null;
  change: number | null;
  change_percent: number | null;
  added_date: string;
  notes: string | null;
}

// ==================== Profile Types ====================

/**
 * Risk tolerance levels.
 */
export type RiskTolerance = 'conservative' | 'moderate' | 'aggressive';

/**
 * Request payload for creating a profile.
 */
export interface ProfileCreate {
  annual_income?: number;
  investment_amount?: number;
  risk_tolerance?: RiskTolerance;
  investment_goals?: string;
  investment_horizon?: number;
}

/**
 * Request payload for updating a profile.
 * All fields are optional - only provided fields will be updated.
 */
export interface ProfileUpdate {
  annual_income?: number;
  investment_amount?: number;
  risk_tolerance?: RiskTolerance;
  investment_goals?: string;
  investment_horizon?: number;
}

/**
 * Profile response.
 */
export interface ProfileResponse {
  id: number;
  annual_income: number | null;
  investment_amount: number | null;
  risk_tolerance: RiskTolerance | null;
  investment_goals: string | null;
  investment_horizon: number | null;
  created_at: string | null;
  updated_at: string | null;
}

// ==================== AI Insights Types ====================

/**
 * Request payload for generating stock insights.
 */
export interface StockInsightRequest {
  symbol: string;
  company_name?: string;
  current_price?: number;
  change?: number;
  change_percent?: number;
  include_profile?: boolean;
}

/**
 * Stock insight response from AI.
 */
export interface StockInsight {
  symbol: string;
  recommendation: 'Buy' | 'Sell' | 'Hold';
  confidence: 'High' | 'Medium' | 'Low';
  analysis: string;
  key_points: string[];
  risks: string[];
  generated_at: string;
}

// ==================== Common Types ====================

/**
 * Standard API error response.
 */
export interface APIError {
  detail: string;
  status?: number;
}

/**
 * Health check response.
 */
export interface HealthResponse {
  status: string;
  timestamp: string;
}

// ==================== Utility Types ====================

/**
 * Helper type for API responses that can be data or an error.
 */
export type APIResponse<T> = Promise<T>;

/**
 * Time period options for stock history.
 */
export type StockHistoryPeriod =
  | '1d'
  | '5d'
  | '1mo'
  | '3mo'
  | '6mo'
  | '1y'
  | '2y'
  | '5y'
  | '10y'
  | 'ytd'
  | 'max';
