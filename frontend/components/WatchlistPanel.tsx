'use client';

import { useState, useEffect } from 'react';
import { WatchlistItemResponse, WatchlistItemCreate } from '@/lib/types';
import { api, APIError } from '@/lib/api';
import { cn } from '@/lib/utils';

interface WatchlistPanelProps {
  className?: string;
}

/**
 * WatchlistPanel component - Client Component for managing watchlist.
 *
 * Provides functionality to:
 * - Display all watchlist items with real-time prices
 * - Add new stocks to watchlist
 * - Remove stocks from watchlist
 *
 * Uses 'use client' directive because it requires React hooks (useState, useEffect)
 * for state management and interactivity.
 */
export function WatchlistPanel({ className }: WatchlistPanelProps) {
  const [watchlist, setWatchlist] = useState<WatchlistItemResponse[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [symbolInput, setSymbolInput] = useState('');
  const [targetPriceInput, setTargetPriceInput] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [addError, setAddError] = useState<string | null>(null);

  // Fetch watchlist on component mount
  useEffect(() => {
    fetchWatchlist();
  }, []);

  /**
   * Fetch the user's watchlist from the backend API.
   */
  const fetchWatchlist = async () => {
    try {
      setIsLoading(true);
      setError(null);
      const data = await api.watchlist.get();
      setWatchlist(data);
    } catch (err) {
      const message = err instanceof APIError ? err.detail : 'Failed to fetch watchlist';
      setError(message);
    } finally {
      setIsLoading(false);
    }
  };

  /**
   * Add a stock to the watchlist.
   */
  const handleAddStock = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!symbolInput.trim()) {
      setAddError('Please enter a stock symbol');
      return;
    }

    try {
      setIsSubmitting(true);
      setAddError(null);

      const itemData: WatchlistItemCreate = {
        symbol: symbolInput.trim().toUpperCase(),
      };

      // Only add target price if provided
      if (targetPriceInput.trim()) {
        const targetPrice = parseFloat(targetPriceInput);
        if (isNaN(targetPrice) || targetPrice <= 0) {
          setAddError('Please enter a valid target price');
          setIsSubmitting(false);
          return;
        }
        itemData.target_price = targetPrice;
      }

      const newItem = await api.watchlist.add(itemData);
      setWatchlist((prev) => [...prev, newItem]);
      setSymbolInput('');
      setTargetPriceInput('');
    } catch (err) {
      const message = err instanceof APIError ? err.detail : 'Failed to add stock to watchlist';
      setAddError(message);
    } finally {
      setIsSubmitting(false);
    }
  };

  /**
   * Remove a stock from the watchlist.
   */
  const handleRemoveStock = async (itemId: number) => {
    try {
      await api.watchlist.remove(itemId);
      setWatchlist((prev) => prev.filter((item) => item.id !== itemId));
    } catch (err) {
      const message = err instanceof APIError ? err.detail : 'Failed to remove stock from watchlist';
      setError(message);
    }
  };

  /**
   * Format currency value.
   */
  const formatCurrency = (value: number | null): string => {
    if (value === null) return 'N/A';
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(value);
  };

  /**
   * Format percentage value.
   */
  const formatPercentage = (value: number | null): string => {
    if (value === null) return 'N/A';
    const sign = value > 0 ? '+' : '';
    return `${sign}${value.toFixed(2)}%`;
  };

  /**
   * Get color class for price change.
   */
  const getChangeColorClass = (change: number | null): string => {
    if (change === null || change === 0) return 'text-gray-400';
    return change > 0 ? 'text-green-500' : 'text-red-500';
  };

  /**
   * Get background gradient based on performance.
   */
  const getCardBackgroundClass = (change: number | null): string => {
    if (change === null || change === 0) return 'from-gray-900/50 to-transparent';
    return change > 0 ? 'from-green-950/20 to-transparent' : 'from-red-950/20 to-transparent';
  };

  return (
    <div className={cn('space-y-6', className)}>
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-xl sm:text-2xl font-bold text-white tracking-tight">Watchlist</h2>
          <p className="text-xs sm:text-sm text-gray-400 mt-1">
            {isLoading ? 'Loading...' : `${watchlist.length} stocks in watchlist`}
          </p>
        </div>
      </div>

      {/* Add Stock Form */}
      <div className="rounded-lg border border-gray-800 bg-gray-900/50 p-4 sm:p-6">
        <h3 className="text-base sm:text-lg font-semibold text-white mb-4">Add Stock to Watchlist</h3>
        <form onSubmit={handleAddStock} className="space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {/* Symbol Input */}
            <div>
              <label htmlFor="symbol" className="block text-sm font-medium text-gray-400 mb-2">
                Stock Symbol
              </label>
              <input
                id="symbol"
                type="text"
                value={symbolInput}
                onChange={(e) => setSymbolInput(e.target.value)}
                placeholder="e.g., AAPL"
                className="w-full px-4 py-2 bg-gray-800 border border-gray-700 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                disabled={isSubmitting}
              />
            </div>

            {/* Target Price Input (Optional) */}
            <div>
              <label htmlFor="targetPrice" className="block text-sm font-medium text-gray-400 mb-2">
                Target Price (Optional)
              </label>
              <input
                id="targetPrice"
                type="number"
                step="0.01"
                value={targetPriceInput}
                onChange={(e) => setTargetPriceInput(e.target.value)}
                placeholder="e.g., 150.00"
                className="w-full px-4 py-2 bg-gray-800 border border-gray-700 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                disabled={isSubmitting}
              />
            </div>

            {/* Submit Button */}
            <div className="flex items-end">
              <button
                type="submit"
                disabled={isSubmitting || !symbolInput.trim()}
                className="w-full px-6 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-700 disabled:cursor-not-allowed text-white font-medium rounded-lg transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 focus:ring-offset-gray-900"
              >
                {isSubmitting ? 'Adding...' : 'Add Stock'}
              </button>
            </div>
          </div>

          {/* Add Error Message */}
          {addError && (
            <div className="mt-4 p-3 bg-red-950/30 border border-red-800 rounded-lg">
              <p className="text-sm text-red-400">{addError}</p>
            </div>
          )}
        </form>
      </div>

      {/* Watchlist Items */}
      {isLoading ? (
        <div className="text-center py-12">
          <div className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-solid border-blue-600 border-r-transparent"></div>
          <p className="mt-4 text-gray-400">Loading watchlist...</p>
        </div>
      ) : error ? (
        <div className="rounded-lg border border-red-800 bg-red-950/30 p-6">
          <p className="text-red-400 text-center">{error}</p>
          <button
            onClick={fetchWatchlist}
            className="mt-4 w-full px-4 py-2 bg-red-600 hover:bg-red-700 text-white font-medium rounded-lg transition-colors"
          >
            Retry
          </button>
        </div>
      ) : watchlist.length === 0 ? (
        <div className="rounded-lg border border-gray-800 bg-gray-900/30 p-12 text-center">
          <svg
            className="mx-auto h-12 w-12 text-gray-600"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"
            />
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"
            />
          </svg>
          <h3 className="mt-4 text-lg font-semibold text-white">Your watchlist is empty</h3>
          <p className="mt-2 text-sm text-gray-400">
            Add stocks you're interested in to track their performance
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4">
          {watchlist.map((item) => (
            <div
              key={item.id}
              className={cn(
                'relative overflow-hidden rounded-lg border border-gray-800 bg-gradient-to-br p-4 sm:p-6 shadow-lg transition-all hover:shadow-xl hover:border-gray-700',
                getCardBackgroundClass(item.change)
              )}
            >
              <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-4">
                <div className="flex-1">
                  {/* Symbol and Company Name */}
                  <div className="flex items-start justify-between mb-4">
                    <div>
                      <h3 className="text-lg sm:text-xl font-bold text-white tracking-tight">
                        {item.symbol}
                      </h3>
                      {item.company_name && (
                        <p className="text-xs sm:text-sm text-gray-400 mt-1 line-clamp-1">
                          {item.company_name}
                        </p>
                      )}
                    </div>
                    <button
                      onClick={() => handleRemoveStock(item.id)}
                      className="p-2 text-gray-400 hover:text-red-400 hover:bg-red-950/30 rounded-lg transition-colors"
                      aria-label={`Remove ${item.symbol} from watchlist`}
                    >
                      <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={2}
                          d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
                        />
                      </svg>
                    </button>
                  </div>

                  {/* Price Information */}
                  <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                    {/* Current Price */}
                    <div>
                      <p className="text-xs text-gray-500 mb-1">Current Price</p>
                      <p className="text-xl sm:text-2xl font-bold text-white">
                        {formatCurrency(item.current_price)}
                      </p>
                    </div>

                    {/* Price Change */}
                    <div>
                      <p className="text-xs text-gray-500 mb-1">Change</p>
                      <div className={cn('flex items-center gap-2', getChangeColorClass(item.change))}>
                        <svg
                          className={cn(
                            'w-4 h-4 transition-transform',
                            item.change > 0 ? 'rotate-0' : item.change < 0 ? 'rotate-180' : ''
                          )}
                          fill="none"
                          stroke="currentColor"
                          viewBox="0 0 24 24"
                        >
                          <path
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            strokeWidth={2}
                            d="M5 15l7-7 7 7"
                          />
                        </svg>
                        <span className="text-base sm:text-lg font-semibold">
                          {item.change !== null ? formatCurrency(item.change) : 'N/A'}
                        </span>
                        <span className="text-xs sm:text-sm font-medium">
                          ({formatPercentage(item.change_percent)})
                        </span>
                      </div>
                    </div>

                    {/* Target Price */}
                    <div>
                      <p className="text-xs text-gray-500 mb-1">Target Price</p>
                      <p className="text-xl sm:text-2xl font-bold text-blue-400">
                        {formatCurrency(item.target_price)}
                      </p>
                    </div>
                  </div>

                  {/* Notes */}
                  {item.notes && (
                    <div className="mt-4 pt-4 border-t border-gray-800">
                      <p className="text-xs sm:text-sm text-gray-400">{item.notes}</p>
                    </div>
                  )}

                  {/* Added Date */}
                  <p className="mt-4 text-xs text-gray-500">
                    Added {new Date(item.added_date).toLocaleDateString()}
                  </p>
                </div>
              </div>

              {/* Decorative gradient overlay */}
              <div
                className={cn(
                  'absolute inset-0 pointer-events-none opacity-10 bg-gradient-to-br from-transparent via-transparent to-current',
                  item.change > 0
                    ? 'text-green-500'
                    : item.change < 0
                    ? 'text-red-500'
                    : 'text-gray-600'
                )}
              />
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
