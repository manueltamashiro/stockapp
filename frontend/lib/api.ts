/**
 * API client for communicating with the backend.
 *
 * This module provides a type-safe API client for all backend endpoints.
 * Follows error handling patterns and uses TypeScript strict types.
 */

import type {
  StockInfo,
  StockHistoryPoint,
  StockSearchResult,
  BatchStockResponse,
  PortfolioItemCreate,
  PortfolioItemUpdate,
  PortfolioItemResponse,
  PortfolioSummary,
  WatchlistItemCreate,
  WatchlistItemUpdate,
  WatchlistItemResponse,
  ProfileCreate,
  ProfileUpdate,
  ProfileResponse,
  StockInsight,
  StockInsightRequest,
  HealthResponse,
  APIError,
  StockHistoryPeriod,
} from './types';

/**
 * Get the backend API URL from environment variables.
 * Falls back to localhost:8000 for development.
 */
const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

/**
 * Custom API error class that includes status code and details.
 */
export class APIErrorClass extends Error {
  status: number;
  detail: string;
  userMessage: string;

  constructor(status: number, detail: string) {
    super(detail);
    this.name = 'APIError';
    this.status = status;
    this.detail = detail;
    this.userMessage = getUserFriendlyErrorMessage(status, detail);
  }
}

/**
 * Map technical error messages to user-friendly messages.
 *
 * @param status - HTTP status code
 * @param detail - Raw error detail from API
 * @returns User-friendly error message
 */
function getUserFriendlyErrorMessage(status: number, detail: string): string {
  // Network errors (status 0)
  if (status === 0) {
    return 'Unable to connect to the server. Please check your internet connection.';
  }

  // 400 Bad Request
  if (status === 400) {
    if (detail.toLowerCase().includes('invalid') && detail.toLowerCase().includes('symbol')) {
      return 'Invalid stock symbol. Please check the symbol and try again.';
    }
    if (detail.toLowerCase().includes('validation')) {
      return 'Please check your input and try again.';
    }
    return 'Invalid request. Please try again.';
  }

  // 404 Not Found
  if (status === 404) {
    if (detail.toLowerCase().includes('stock') || detail.toLowerCase().includes('symbol')) {
      return 'Stock not found. Please verify the symbol is correct.';
    }
    if (detail.toLowerCase().includes('portfolio')) {
      return 'Portfolio not found. Start by adding stocks to your portfolio.';
    }
    if (detail.toLowerCase().includes('watchlist')) {
      return 'Watchlist item not found.';
    }
    if (detail.toLowerCase().includes('profile')) {
      return 'Profile not found. Please complete your financial profile.';
    }
    return 'Resource not found. Please refresh and try again.';
  }

  // 429 Too Many Requests
  if (status === 429) {
    return 'Too many requests. Please wait a moment and try again.';
  }

  // 500 Internal Server Error
  if (status === 500) {
    if (detail.toLowerCase().includes('stock') || detail.toLowerCase().includes('yfinance')) {
      return 'Unable to fetch stock data. Please try again in a moment.';
    }
    if (detail.toLowerCase().includes('ai') || detail.toLowerCase().includes('insight')) {
      return 'Unable to generate AI insights. Please try again later.';
    }
    return 'Server error. Please try again later.';
  }

  // 503 Service Unavailable
  if (status === 503) {
    if (detail.toLowerCase().includes('rate limit') || detail.toLowerCase().includes('quota')) {
      return 'Service temporarily unavailable due to rate limiting. Please wait and try again.';
    }
    return 'Service temporarily unavailable. Please try again later.';
  }

  // Default fallback
  return 'An unexpected error occurred. Please try again.';
}

/**
 * Helper function to handle fetch responses and errors.
 *
 * @param url - The URL to fetch
 * @param options - Fetch options
 * @returns Parsed JSON response
 * @throws APIErrorClass if the response is not ok
 */
async function fetchWithErrorHandling<T>(
  url: string,
  options?: RequestInit
): Promise<T> {
  try {
    const response = await fetch(`${API_URL}${url}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers,
      },
    });

    if (!response.ok) {
      const error: APIError = await response.json().catch(() => ({
        detail: response.statusText || 'An error occurred',
      }));
      throw new APIErrorClass(response.status, error.detail);
    }

    // Handle 204 No Content responses
    if (response.status === 204) {
      return undefined as T;
    }

    return response.json();
  } catch (error) {
    if (error instanceof APIErrorClass) {
      throw error;
    }

    // Handle network errors
    throw new APIErrorClass(
      0,
      error instanceof Error ? error.message : 'Network error occurred'
    );
  }
}

// ==================== Stock API ====================

/**
 * Get stock information for a given symbol.
 *
 * @param symbol - Stock symbol (e.g., AAPL, GOOGL, MSFT)
 * @returns Stock information with current price and changes
 */
export async function getStockInfo(symbol: string): Promise<StockInfo> {
  return fetchWithErrorHandling<StockInfo>(`/api/stocks/${symbol}`);
}

/**
 * Search for stocks by company name or symbol.
 *
 * @param query - Search query (company name or symbol)
 * @returns List of matching stocks
 */
export async function searchStocks(query: string): Promise<StockSearchResult[]> {
  const params = new URLSearchParams({ q: query });
  return fetchWithErrorHandling<StockSearchResult[]>(
    `/api/stocks/search?${params}`
  );
}

/**
 * Get historical stock data for a given symbol.
 *
 * @param symbol - Stock symbol
 * @param period - Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
 * @returns Historical price data
 */
export async function getStockHistory(
  symbol: string,
  period: StockHistoryPeriod = '1mo'
): Promise<StockHistoryPoint[]> {
  const params = new URLSearchParams({ period });
  return fetchWithErrorHandling<StockHistoryPoint[]>(
    `/api/stocks/${symbol}/history?${params}`
  );
}

/**
 * Get stock information for multiple symbols at once.
 *
 * @param symbols - Array of stock symbols
 * @returns Batch response with successful and failed fetches
 */
export async function getBatchStockInfo(
  symbols: string[]
): Promise<BatchStockResponse> {
  const params = new URLSearchParams({ symbols: symbols.join(',') });
  return fetchWithErrorHandling<BatchStockResponse>(
    `/api/stocks/batch?${params}`
  );
}

// ==================== Portfolio API ====================

/**
 * Get all items in the user's portfolio.
 *
 * @returns List of portfolio items with calculated metrics
 */
export async function getPortfolio(): Promise<PortfolioItemResponse[]> {
  return fetchWithErrorHandling<PortfolioItemResponse[]>('/api/portfolio');
}

/**
 * Get portfolio summary with total value and gains/losses.
 *
 * @returns Portfolio summary with aggregate metrics
 */
export async function getPortfolioSummary(): Promise<PortfolioSummary> {
  return fetchWithErrorHandling<PortfolioSummary>('/api/portfolio/summary');
}

/**
 * Get a specific portfolio item by ID.
 *
 * @param itemId - Portfolio item ID
 * @returns Portfolio item details
 */
export async function getPortfolioItem(
  itemId: number
): Promise<PortfolioItemResponse> {
  return fetchWithErrorHandling<PortfolioItemResponse>(
    `/api/portfolio/${itemId}`
  );
}

/**
 * Add a stock to the portfolio.
 *
 * @param itemData - Portfolio item creation data
 * @returns Created portfolio item with current stock information
 */
export async function addToPortfolio(
  itemData: PortfolioItemCreate
): Promise<PortfolioItemResponse> {
  return fetchWithErrorHandling<PortfolioItemResponse>('/api/portfolio', {
    method: 'POST',
    body: JSON.stringify(itemData),
  });
}

/**
 * Update a portfolio item.
 *
 * @param itemId - Portfolio item ID
 * @param itemData - Portfolio item update data
 * @returns Updated portfolio item
 */
export async function updatePortfolioItem(
  itemId: number,
  itemData: PortfolioItemUpdate
): Promise<PortfolioItemResponse> {
  return fetchWithErrorHandling<PortfolioItemResponse>(
    `/api/portfolio/${itemId}`,
    {
      method: 'PUT',
      body: JSON.stringify(itemData),
    }
  );
}

/**
 * Remove a stock from the portfolio.
 *
 * @param itemId - Portfolio item ID
 */
export async function removeFromPortfolio(itemId: number): Promise<void> {
  return fetchWithErrorHandling<void>(`/api/portfolio/${itemId}`, {
    method: 'DELETE',
  });
}

// ==================== Watchlist API ====================

/**
 * Get all items in the user's watchlist.
 *
 * @returns List of watchlist items with current stock data
 */
export async function getWatchlist(): Promise<WatchlistItemResponse[]> {
  return fetchWithErrorHandling<WatchlistItemResponse[]>('/api/watchlist');
}

/**
 * Get a specific watchlist item by ID.
 *
 * @param itemId - Watchlist item ID
 * @returns Watchlist item details
 */
export async function getWatchlistItem(
  itemId: number
): Promise<WatchlistItemResponse> {
  return fetchWithErrorHandling<WatchlistItemResponse>(
    `/api/watchlist/${itemId}`
  );
}

/**
 * Add a stock to the watchlist.
 *
 * @param itemData - Watchlist item creation data
 * @returns Created watchlist item with current stock information
 */
export async function addToWatchlist(
  itemData: WatchlistItemCreate
): Promise<WatchlistItemResponse> {
  return fetchWithErrorHandling<WatchlistItemResponse>('/api/watchlist', {
    method: 'POST',
    body: JSON.stringify(itemData),
  });
}

/**
 * Update a watchlist item.
 *
 * @param itemId - Watchlist item ID
 * @param itemData - Watchlist item update data
 * @returns Updated watchlist item
 */
export async function updateWatchlistItem(
  itemId: number,
  itemData: WatchlistItemUpdate
): Promise<WatchlistItemResponse> {
  return fetchWithErrorHandling<WatchlistItemResponse>(
    `/api/watchlist/${itemId}`,
    {
      method: 'PUT',
      body: JSON.stringify(itemData),
    }
  );
}

/**
 * Remove a stock from the watchlist.
 *
 * @param itemId - Watchlist item ID
 */
export async function removeFromWatchlist(itemId: number): Promise<void> {
  return fetchWithErrorHandling<void>(`/api/watchlist/${itemId}`, {
    method: 'DELETE',
  });
}

// ==================== Profile API ====================

/**
 * Get the user's financial profile.
 *
 * @returns User's financial profile
 */
export async function getProfile(): Promise<ProfileResponse> {
  return fetchWithErrorHandling<ProfileResponse>('/api/profile');
}

/**
 * Create a new financial profile.
 *
 * @param profileData - Profile creation data
 * @returns Created profile
 */
export async function createProfile(
  profileData: ProfileCreate
): Promise<ProfileResponse> {
  return fetchWithErrorHandling<ProfileResponse>('/api/profile', {
    method: 'POST',
    body: JSON.stringify(profileData),
  });
}

/**
 * Update the user's financial profile.
 * Creates a new profile if one doesn't exist.
 *
 * @param profileData - Profile update data
 * @returns Updated profile
 */
export async function updateProfile(
  profileData: ProfileUpdate
): Promise<ProfileResponse> {
  return fetchWithErrorHandling<ProfileResponse>('/api/profile', {
    method: 'PUT',
    body: JSON.stringify(profileData),
  });
}

/**
 * Delete the user's financial profile.
 */
export async function deleteProfile(): Promise<void> {
  return fetchWithErrorHandling<void>('/api/profile', {
    method: 'DELETE',
  });
}

// ==================== AI Insights API ====================

/**
 * Generate AI-powered insights for a specific stock.
 *
 * @param symbol - Stock symbol
 * @param includeProfile - Whether to include user's financial profile in analysis
 * @returns AI-generated stock insights
 */
export async function generateStockInsights(
  symbol: string,
  includeProfile: boolean = false
): Promise<StockInsight> {
  const params = new URLSearchParams({
    include_profile: includeProfile.toString(),
  });
  return fetchWithErrorHandling<StockInsight>(
    `/api/insights/${symbol}?${params}`,
    {
      method: 'POST',
    }
  );
}

// ==================== Health Check API ====================

/**
 * Check backend API health status.
 *
 * @returns Health status
 */
export async function getHealthStatus(): Promise<HealthResponse> {
  return fetchWithErrorHandling<HealthResponse>('/api/health');
}

// ==================== API Client Object ====================

/**
 * Organized API client object for easier imports.
 *
 * Usage:
 * ```ts
 * import { api } from '@/lib/api';
 *
 * // Get portfolio
 * const portfolio = await api.portfolio.get();
 *
 * // Add to portfolio
 * const item = await api.portfolio.add({ symbol: 'AAPL', shares: 10, purchase_price: 150 });
 * ```
 */
export const api = {
  stocks: {
    getInfo: getStockInfo,
    search: searchStocks,
    getHistory: getStockHistory,
    getBatch: getBatchStockInfo,
  },
  portfolio: {
    get: getPortfolio,
    getSummary: getPortfolioSummary,
    getItem: getPortfolioItem,
    add: addToPortfolio,
    update: updatePortfolioItem,
    remove: removeFromPortfolio,
  },
  watchlist: {
    get: getWatchlist,
    getItem: getWatchlistItem,
    add: addToWatchlist,
    update: updateWatchlistItem,
    remove: removeFromWatchlist,
  },
  profile: {
    get: getProfile,
    create: createProfile,
    update: updateProfile,
    delete: deleteProfile,
  },
  insights: {
    generate: generateStockInsights,
  },
  health: {
    getStatus: getHealthStatus,
  },
};

// Re-export APIError for convenience
export { APIErrorClass as APIError };
