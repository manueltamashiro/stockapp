import { PortfolioOverview } from '@/components/PortfolioOverview';
import { api, APIErrorClass } from '@/lib/api';
import type { PortfolioItemResponse, PortfolioSummary } from '@/lib/types';
import Link from 'next/link';

/**
 * Portfolio page - Detailed view of owned stocks with performance metrics.
 *
 * Server Component that fetches portfolio data on the server and displays:
 * - Portfolio overview with total value and gains/losses
 * - Detailed list of all owned stocks with performance data
 * - Individual stock performance with purchase price vs current price
 *
 * Follows Next.js 15 Server Component pattern - no 'use client' directive,
 * fetches data directly in the component, passes data to child components.
 */
export default async function PortfolioPage() {
  let portfolioItems: PortfolioItemResponse[] = [];
  let portfolioSummary: PortfolioSummary | null = null;
  let portfolioError: string | null = null;

  // Fetch portfolio data on the server
  try {
    // Fetch both portfolio items and summary in parallel
    const [items, summary] = await Promise.all([
      api.portfolio.get(),
      api.portfolio.getSummary().catch((error) => {
        // Handle 404 gracefully (empty portfolio)
        if (error instanceof APIErrorClass && error.status === 404) {
          return {
            total_value: 0,
            total_cost: 0,
            total_gain_loss: 0,
            total_gain_loss_percent: 0,
            item_count: 0,
          };
        }
        throw error;
      }),
    ]);

    portfolioItems = items;
    portfolioSummary = summary;
  } catch (error) {
    if (error instanceof APIErrorClass) {
      portfolioError = error.detail;
    } else {
      portfolioError = 'Failed to load portfolio data';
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
                AI-powered portfolio tracking and insights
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
                className="px-4 py-2 text-sm font-medium text-white bg-gray-800 rounded-lg transition-colors"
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
          {/* Page Header */}
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-3xl font-bold text-white tracking-tight">
                Portfolio
              </h2>
              <p className="text-gray-400 mt-1">
                Detailed view of your owned stocks and performance
              </p>
            </div>
          </div>

          {portfolioError ? (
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
                    Portfolio Error
                  </h3>
                  <p className="text-sm text-red-300 mt-1">{portfolioError}</p>
                </div>
              </div>
              <Link
                href="/"
                className="mt-4 inline-block px-4 py-2 bg-red-600 hover:bg-red-700 text-white font-medium rounded-lg transition-colors"
              >
                Back to Dashboard
              </Link>
            </div>
          ) : portfolioSummary && portfolioSummary.item_count > 0 ? (
            <>
              {/* Portfolio Overview */}
              <PortfolioOverview summary={portfolioSummary} />

              {/* Portfolio Items List */}
              <section>
                <div className="flex items-center justify-between mb-6">
                  <h3 className="text-2xl font-bold text-white tracking-tight">
                    Your Stocks
                  </h3>
                  <p className="text-sm text-gray-400">
                    {portfolioItems.length}{' '}
                    {portfolioItems.length === 1 ? 'stock' : 'stocks'}
                  </p>
                </div>

                <div className="grid grid-cols-1 gap-6">
                  {portfolioItems.map((item) => (
                    <div
                      key={item.id}
                      className={`relative overflow-hidden rounded-lg border border-gray-800 bg-gradient-to-br p-6 shadow-lg transition-all hover:shadow-xl hover:border-gray-700 ${getCardBackgroundClass(
                        item.gain_loss
                      )}`}
                    >
                      {/* Header: Symbol and Company Name */}
                      <div className="flex items-start justify-between mb-4">
                        <div className="flex-1">
                          <div className="flex items-center gap-3 mb-2">
                            <h4 className="text-2xl font-bold text-white tracking-tight">
                              {item.symbol}
                            </h4>
                            <Link
                              href={`/stocks/${item.symbol}`}
                              className="px-3 py-1 text-xs font-medium text-blue-400 bg-blue-950/30 border border-blue-800 rounded-full hover:bg-blue-950/50 transition-colors"
                            >
                              View Details
                            </Link>
                          </div>
                          {item.company_name && (
                            <p className="text-sm text-gray-400">
                              {item.company_name}
                            </p>
                          )}
                          {item.notes && (
                            <p className="text-xs text-gray-500 mt-1 italic">
                              {item.notes}
                            </p>
                          )}
                        </div>
                        <div className="text-right">
                          <p className="text-xs text-gray-500">
                            Purchased:{' '}
                            {new Date(item.purchase_date).toLocaleDateString()}
                          </p>
                        </div>
                      </div>

                      {/* Main Metrics Grid */}
                      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
                        {/* Shares */}
                        <div className="space-y-2">
                          <p className="text-sm text-gray-400 font-medium">
                            Shares Owned
                          </p>
                          <p className="text-2xl font-bold text-white tracking-tight">
                            {item.shares}
                          </p>
                        </div>

                        {/* Purchase Price */}
                        <div className="space-y-2">
                          <p className="text-sm text-gray-400 font-medium">
                            Purchase Price
                          </p>
                          <p className="text-2xl font-bold text-gray-300 tracking-tight">
                            {formatCurrency(item.purchase_price)}
                          </p>
                        </div>

                        {/* Current Price / Market Value */}
                        <div className="space-y-2">
                          <p className="text-sm text-gray-400 font-medium">
                            Current Price / Market Value
                          </p>
                          <div className="flex flex-col">
                            <p className="text-xl font-bold text-white tracking-tight">
                              {formatCurrency(item.current_price)}
                            </p>
                            <p className="text-sm font-semibold text-gray-300">
                              {formatCurrency(item.market_value)} total
                            </p>
                          </div>
                        </div>

                        {/* Gain/Loss */}
                        <div className="space-y-2">
                          <p className="text-sm text-gray-400 font-medium">
                            Gain / Loss
                          </p>
                          <div className="flex flex-col">
                            <p
                              className={`text-2xl font-bold tracking-tight ${getChangeColorClass(
                                item.gain_loss
                              )}`}
                            >
                              {item.gain_loss !== null
                                ? (item.gain_loss > 0 ? '+' : '') +
                                  formatCurrency(item.gain_loss)
                                : 'N/A'}
                            </p>
                            <p
                              className={`text-sm font-semibold ${getChangeColorClass(
                                item.gain_loss
                              )}`}
                            >
                              ({formatPercentage(item.gain_loss_percent)})
                            </p>
                          </div>
                        </div>
                      </div>

                      {/* Decorative gradient overlay */}
                      <div
                        className={`absolute inset-0 pointer-events-none opacity-10 bg-gradient-to-br from-transparent via-transparent to-current ${
                          item.gain_loss && item.gain_loss > 0
                            ? 'text-green-500'
                            : item.gain_loss && item.gain_loss < 0
                            ? 'text-red-500'
                            : 'text-gray-600'
                        }`}
                      />
                    </div>
                  ))}
                </div>
              </section>
            </>
          ) : (
            /* Empty Portfolio State */
            <div className="rounded-lg border border-gray-800 bg-gray-900/30 p-12 text-center">
              <svg
                className="mx-auto h-16 w-16 text-gray-600"
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"
                />
              </svg>
              <h3 className="mt-4 text-xl font-semibold text-white">
                Your portfolio is empty
              </h3>
              <p className="mt-2 text-sm text-gray-400 max-w-md mx-auto">
                Start building your investment portfolio by adding stocks you own.
                Track their performance and get AI-powered insights.
              </p>
              <Link
                href="/"
                className="mt-6 inline-block px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white font-medium rounded-lg transition-colors"
              >
                Add Stocks to Portfolio
              </Link>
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
