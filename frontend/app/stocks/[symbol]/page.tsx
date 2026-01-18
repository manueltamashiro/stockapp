import { AIInsights } from '@/components/AIInsights';
import { api, APIErrorClass } from '@/lib/api';
import type { StockInfo } from '@/lib/types';
import Link from 'next/link';
import { cn } from '@/lib/utils';

interface StockPageProps {
  params: Promise<{
    symbol: string;
  }>;
}

/**
 * Stock detail page - Comprehensive view with stock information and AI insights.
 *
 * Server Component that fetches stock data on the server and displays:
 * - Detailed stock information with price, change, and metrics
 * - AI-powered insights and recommendations
 * - Navigation to portfolio and other sections
 *
 * Follows Next.js 15 Server Component pattern - no 'use client' directive,
 * fetches data directly in the component, passes data to child components.
 */
export default async function StockPage({ params }: StockPageProps) {
  const { symbol } = await params;
  const normalizedSymbol = symbol.toUpperCase();

  let stockInfo: StockInfo | null = null;
  let stockError: string | null = null;

  // Fetch stock data on the server
  try {
    stockInfo = await api.stocks.getInfo(normalizedSymbol);
  } catch (error) {
    if (error instanceof APIErrorClass) {
      stockError = error.detail;
    } else {
      stockError = 'Failed to load stock information';
    }
  }

  // Format currency
  const formatCurrency = (value: number | null): string => {
    if (value === null) return 'N/A';
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(value);
  };

  // Format percentage
  const formatPercentage = (value: number | null): string => {
    if (value === null) return 'N/A';
    const sign = value > 0 ? '+' : '';
    return `${sign}${value.toFixed(2)}%`;
  };

  // Format large numbers (volume, market cap)
  const formatLargeNumber = (value: number | null): string => {
    if (value === null) return 'N/A';
    if (value >= 1_000_000_000) {
      return `${(value / 1_000_000_000).toFixed(2)}B`;
    }
    if (value >= 1_000_000) {
      return `${(value / 1_000_000).toFixed(2)}M`;
    }
    if (value >= 1_000) {
      return `${(value / 1_000).toFixed(2)}K`;
    }
    return value.toString();
  };

  // Get change color class
  const getChangeColorClass = (value: number | null): string => {
    if (value === null) return 'text-gray-400';
    if (value > 0) return 'text-green-500';
    if (value < 0) return 'text-red-500';
    return 'text-gray-400';
  };

  // Get background gradient based on performance
  const getCardBackgroundClass = (value: number | null): string => {
    if (value === null) return 'from-gray-900/50 to-transparent';
    if (value > 0) return 'from-green-950/20 to-transparent';
    if (value < 0) return 'from-red-950/20 to-transparent';
    return 'from-gray-900/50 to-transparent';
  };

  // Determine if stock is up or down
  const isPositive = stockInfo?.change !== null && stockInfo.change > 0;
  const isNegative = stockInfo?.change !== null && stockInfo.change < 0;
  const isNeutral = stockInfo?.change === null || stockInfo.change === 0;

  return (
    <main className="min-h-screen bg-gradient-to-br from-gray-950 via-gray-900 to-gray-950">
      {/* Header */}
      <header className="border-b border-gray-800 bg-gray-900/50 backdrop-blur-sm sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-white tracking-tight">
                Stock Analysis App
              </h1>
              <p className="text-sm text-gray-400 mt-1">
                AI-powered stock analysis and insights
              </p>
            </div>

            {/* Navigation */}
            <nav className="flex gap-4">
              <Link
                href="/"
                className="px-4 py-2 text-sm font-medium text-gray-300 hover:text-white hover:bg-gray-800 rounded-lg transition-colors"
              >
                Dashboard
              </Link>
              <Link
                href="/portfolio"
                className="px-4 py-2 text-sm font-medium text-gray-300 hover:text-white hover:bg-gray-800 rounded-lg transition-colors"
              >
                Portfolio
              </Link>
              <Link
                href="/watchlist"
                className="px-4 py-2 text-sm font-medium text-gray-300 hover:text-white hover:bg-gray-800 rounded-lg transition-colors"
              >
                Watchlist
              </Link>
              <Link
                href="/profile"
                className="px-4 py-2 text-sm font-medium text-gray-300 hover:text-white hover:bg-gray-800 rounded-lg transition-colors"
              >
                Profile
              </Link>
            </nav>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="space-y-8">
          {stockError ? (
            /* Error State */
            <div className="rounded-lg border border-red-800 bg-red-950/30 p-6">
              <div className="flex items-center gap-3">
                <svg
                  className="w-6 h-6 text-red-400 flex-shrink-0"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
                  />
                </svg>
                <div>
                  <h3 className="text-lg font-semibold text-red-400">
                    Stock Not Found
                  </h3>
                  <p className="text-sm text-red-300 mt-1">{stockError}</p>
                </div>
              </div>
              <Link
                href="/"
                className="mt-4 inline-block px-4 py-2 bg-red-600 hover:bg-red-700 text-white font-medium rounded-lg transition-colors"
              >
                Back to Dashboard
              </Link>
            </div>
          ) : stockInfo ? (
            <>
              {/* Stock Information Card */}
              <div
                className={cn(
                  'relative overflow-hidden rounded-lg border border-gray-800 bg-gradient-to-br p-6 shadow-lg',
                  getCardBackgroundClass(stockInfo.change)
                )}
              >
                {/* Header: Symbol and Company Name */}
                <div className="flex items-start justify-between mb-6">
                  <div>
                    <h2 className="text-4xl font-bold text-white tracking-tight mb-2">
                      {stockInfo.symbol}
                    </h2>
                    {stockInfo.company_name && (
                      <p className="text-lg text-gray-400">
                        {stockInfo.company_name}
                      </p>
                    )}
                  </div>
                  {stockInfo.last_updated && (
                    <div className="text-right">
                      <p className="text-xs text-gray-500">Last Updated</p>
                      <p className="text-xs text-gray-400">
                        {new Date(stockInfo.last_updated).toLocaleString()}
                      </p>
                    </div>
                  )}
                </div>

                {/* Current Price */}
                <div className="mb-6">
                  <p className="text-sm text-gray-400 mb-2">Current Price</p>
                  <p className="text-5xl font-bold text-white tracking-tight">
                    {formatCurrency(stockInfo.current_price)}
                  </p>
                </div>

                {/* Price Change */}
                <div className="mb-8">
                  <div
                    className={cn(
                      'flex items-center gap-3',
                      getChangeColorClass(stockInfo.change)
                    )}
                  >
                    <svg
                      className={cn(
                        'w-6 h-6 transition-transform',
                        isPositive ? 'rotate-0' : isNegative ? 'rotate-180' : ''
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
                    <span className="text-2xl font-semibold">
                      {stockInfo.change !== null
                        ? formatCurrency(stockInfo.change)
                        : 'N/A'}
                    </span>
                    <span className="text-lg font-medium">
                      ({formatPercentage(stockInfo.change_percent)})
                    </span>
                  </div>
                </div>

                {/* Stock Metrics Grid */}
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 pt-6 border-t border-gray-800">
                  {stockInfo.day_high !== null && (
                    <div className="space-y-2">
                      <p className="text-sm text-gray-400 font-medium">
                        Day High
                      </p>
                      <p className="text-xl font-bold text-gray-300 tracking-tight">
                        {formatCurrency(stockInfo.day_high)}
                      </p>
                    </div>
                  )}
                  {stockInfo.day_low !== null && (
                    <div className="space-y-2">
                      <p className="text-sm text-gray-400 font-medium">
                        Day Low
                      </p>
                      <p className="text-xl font-bold text-gray-300 tracking-tight">
                        {formatCurrency(stockInfo.day_low)}
                      </p>
                    </div>
                  )}
                  {stockInfo.previous_close !== null && (
                    <div className="space-y-2">
                      <p className="text-sm text-gray-400 font-medium">
                        Previous Close
                      </p>
                      <p className="text-xl font-bold text-gray-300 tracking-tight">
                        {formatCurrency(stockInfo.previous_close)}
                      </p>
                    </div>
                  )}
                  {stockInfo.volume !== null && (
                    <div className="space-y-2">
                      <p className="text-sm text-gray-400 font-medium">
                        Volume
                      </p>
                      <p className="text-xl font-bold text-gray-300 tracking-tight">
                        {formatLargeNumber(stockInfo.volume)}
                      </p>
                    </div>
                  )}
                  {stockInfo.market_cap !== null && (
                    <div className="space-y-2 lg:col-span-2">
                      <p className="text-sm text-gray-400 font-medium">
                        Market Cap
                      </p>
                      <p className="text-xl font-bold text-gray-300 tracking-tight">
                        {formatLargeNumber(stockInfo.market_cap)}
                      </p>
                    </div>
                  )}
                </div>

                {/* Decorative gradient overlay */}
                <div
                  className={cn(
                    'absolute inset-0 pointer-events-none opacity-10 bg-gradient-to-br from-transparent via-transparent to-current',
                    isPositive ? 'text-green-500' : isNegative ? 'text-red-500' : 'text-gray-600'
                  )}
                />

                {/* Bottom accent line */}
                <div
                  className={cn(
                    'absolute bottom-0 left-0 right-0 h-1',
                    isPositive
                      ? 'bg-gradient-to-r from-transparent via-green-500 to-transparent'
                      : isNegative
                      ? 'bg-gradient-to-r from-transparent via-red-500 to-transparent'
                      : 'bg-gradient-to-r from-transparent via-gray-600 to-transparent'
                  )}
                />
              </div>

              {/* AI Insights Section */}
              <AIInsights symbol={normalizedSymbol} stockInfo={stockInfo} />
            </>
          ) : (
            /* Loading State */
            <div className="rounded-lg border border-gray-800 bg-gray-900/30 p-12 text-center">
              <div className="inline-block h-12 w-12 animate-spin rounded-full border-4 border-solid border-blue-600 border-r-transparent"></div>
              <p className="mt-4 text-gray-400">Loading stock information...</p>
            </div>
          )}
        </div>
      </div>

      {/* Footer */}
      <footer className="border-t border-gray-800 bg-gray-900/50 mt-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <p className="text-center text-sm text-gray-400">
            Powered by AI • Stock data provided by yfinance • Not financial advice
          </p>
        </div>
      </footer>
    </main>
  );
}
