import { PortfolioOverview } from '@/components/PortfolioOverview';
import { WatchlistPanel } from '@/components/WatchlistPanel';
import { api, APIErrorClass } from '@/lib/api';
import type { PortfolioSummary } from '@/lib/types';
import Link from 'next/link';

/**
 * Home page - Main dashboard for the stock analysis application.
 *
 * Server Component that fetches portfolio summary on the server and displays:
 * - Portfolio overview with total value and gains/losses
 * - Watchlist panel for managing potential stock purchases
 * - Navigation links to other pages
 *
 * Follows Next.js 15 Server Component pattern - no 'use client' directive,
 * fetches data directly in the component, passes data to child components.
 */
export default async function Home() {
  let portfolioSummary: PortfolioSummary | null = null;
  let portfolioError: string | null = null;

  // Fetch portfolio summary on the server
  try {
    portfolioSummary = await api.portfolio.getSummary();
  } catch (error) {
    if (error instanceof APIErrorClass) {
      // Handle 404 gracefully (empty portfolio)
      if (error.status === 404) {
        portfolioSummary = {
          total_value: 0,
          total_cost: 0,
          total_gain_loss: 0,
          total_gain_loss_percent: 0,
          item_count: 0,
        };
      } else {
        // Use user-friendly error message
        portfolioError = error.userMessage;
      }
    } else {
      portfolioError = 'Failed to load portfolio data. Please try again.';
    }
  }

  return (
    <main className="min-h-screen bg-gradient-to-br from-gray-950 via-gray-900 to-gray-950">
      {/* Header */}
      <header className="border-b border-gray-800 bg-gray-900/50 backdrop-blur-sm sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
            <div>
              <h1 className="text-xl sm:text-2xl font-bold text-white tracking-tight">
                Stock Analysis App
              </h1>
              <p className="text-xs sm:text-sm text-gray-400 mt-1">
                AI-powered portfolio tracking and insights
              </p>
            </div>

            {/* Navigation */}
            <nav className="flex flex-wrap gap-2 sm:gap-4">
              <Link
                href="/portfolio"
                className="px-3 sm:px-4 py-2 text-xs sm:text-sm font-medium text-gray-300 hover:text-white hover:bg-gray-800 rounded-lg transition-colors"
              >
                Portfolio
              </Link>
              <Link
                href="/watchlist"
                className="px-3 sm:px-4 py-2 text-xs sm:text-sm font-medium text-gray-300 hover:text-white hover:bg-gray-800 rounded-lg transition-colors"
              >
                Watchlist
              </Link>
              <Link
                href="/profile"
                className="px-3 sm:px-4 py-2 text-xs sm:text-sm font-medium text-gray-300 hover:text-white hover:bg-gray-800 rounded-lg transition-colors"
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
          {/* Portfolio Overview Section */}
          <section>
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-6">
              <div>
                <h2 className="text-2xl sm:text-3xl font-bold text-white tracking-tight">
                  Dashboard
                </h2>
                <p className="text-sm text-gray-400 mt-1">
                  Overview of your portfolio and watchlist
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
                      Unable to Load Portfolio
                    </h3>
                    <p className="text-sm text-red-300 mt-1">{portfolioError}</p>
                  </div>
                </div>
                <div className="mt-4 flex gap-3">
                  <Link
                    href="/portfolio"
                    className="inline-block px-4 py-2 bg-red-600 hover:bg-red-700 text-white font-medium rounded-lg transition-colors"
                  >
                    Go to Portfolio
                  </Link>
                  <button
                    onClick={() => window.location.reload()}
                    className="inline-block px-4 py-2 bg-gray-700 hover:bg-gray-600 text-white font-medium rounded-lg transition-colors"
                  >
                    Refresh Page
                  </button>
                </div>
              </div>
            ) : portfolioSummary && portfolioSummary.item_count > 0 ? (
              /* Portfolio Overview with Data */
              <PortfolioOverview summary={portfolioSummary} />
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
                  Start building your investment portfolio by adding stocks you own. Track
                  their performance and get AI-powered insights.
                </p>
                <Link
                  href="/portfolio"
                  className="mt-6 inline-block px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white font-medium rounded-lg transition-colors"
                >
                  Add Stocks to Portfolio
                </Link>
              </div>
            )}
          </section>

          {/* Watchlist Section */}
          <section>
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-6">
              <div>
                <h3 className="text-xl sm:text-2xl font-bold text-white tracking-tight">
                  Watchlist
                </h3>
                <p className="text-sm text-gray-400 mt-1">
                  Stocks you're tracking for potential investment
                </p>
              </div>
              <Link
                href="/watchlist"
                className="px-4 py-2 text-sm font-medium text-blue-400 hover:text-blue-300 hover:bg-blue-950/30 rounded-lg transition-colors self-start"
              >
                Manage Watchlist →
              </Link>
            </div>

            {/* Watchlist Panel - Client Component handles its own data fetching */}
            <div className="rounded-lg border border-gray-800 bg-gray-900/50 p-6">
              <WatchlistPanel />
            </div>
          </section>

          {/* Quick Actions */}
          <section>
            <h3 className="text-xl sm:text-2xl font-bold text-white tracking-tight mb-6">
              Quick Actions
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <Link
                href="/portfolio"
                className="group relative overflow-hidden rounded-lg border border-gray-800 bg-gradient-to-br from-blue-950/30 to-transparent p-6 transition-all hover:shadow-xl hover:border-blue-700"
              >
                <div className="relative z-10">
                  <div className="flex items-center gap-3 mb-3">
                    <div className="p-2 bg-blue-600/20 rounded-lg">
                      <svg
                        className="w-6 h-6 text-blue-400"
                        fill="none"
                        viewBox="0 0 24 24"
                        stroke="currentColor"
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={2}
                          d="M12 6v6m0 0v6m0-6h6m-6 0H6"
                        />
                      </svg>
                    </div>
                    <h4 className="text-lg font-semibold text-white">Add Stock</h4>
                  </div>
                  <p className="text-sm text-gray-400">
                    Add stocks to your portfolio and track performance
                  </p>
                </div>
                <div className="absolute inset-0 pointer-events-none opacity-5 bg-gradient-to-br from-transparent via-transparent to-blue-500 group-hover:opacity-10 transition-opacity" />
              </Link>

              <Link
                href="/watchlist"
                className="group relative overflow-hidden rounded-lg border border-gray-800 bg-gradient-to-br from-green-950/30 to-transparent p-6 transition-all hover:shadow-xl hover:border-green-700"
              >
                <div className="relative z-10">
                  <div className="flex items-center gap-3 mb-3">
                    <div className="p-2 bg-green-600/20 rounded-lg">
                      <svg
                        className="w-6 h-6 text-green-400"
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
                    </div>
                    <h4 className="text-lg font-semibold text-white">
                      Update Watchlist
                    </h4>
                  </div>
                  <p className="text-sm text-gray-400">
                    Track stocks you're interested in buying
                  </p>
                </div>
                <div className="absolute inset-0 pointer-events-none opacity-5 bg-gradient-to-br from-transparent via-transparent to-green-500 group-hover:opacity-10 transition-opacity" />
              </Link>

              <Link
                href="/profile"
                className="group relative overflow-hidden rounded-lg border border-gray-800 bg-gradient-to-br from-purple-950/30 to-transparent p-6 transition-all hover:shadow-xl hover:border-purple-700"
              >
                <div className="relative z-10">
                  <div className="flex items-center gap-3 mb-3">
                    <div className="p-2 bg-purple-600/20 rounded-lg">
                      <svg
                        className="w-6 h-6 text-purple-400"
                        fill="none"
                        viewBox="0 0 24 24"
                        stroke="currentColor"
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={2}
                          d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"
                        />
                      </svg>
                    </div>
                    <h4 className="text-lg font-semibold text-white">
                      Update Profile
                    </h4>
                  </div>
                  <p className="text-sm text-gray-400">
                    Customize your financial profile for better insights
                  </p>
                </div>
                <div className="absolute inset-0 pointer-events-none opacity-5 bg-gradient-to-br from-transparent via-transparent to-purple-500 group-hover:opacity-10 transition-opacity" />
              </Link>
            </div>
          </section>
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
