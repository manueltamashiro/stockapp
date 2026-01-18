import { ProfileQuestionnaire } from '@/components/ProfileQuestionnaire';
import Link from 'next/link';

/**
 * Profile page - Dedicated page for financial profile management.
 *
 * Server Component that displays the ProfileQuestionnaire with navigation.
 * The ProfileQuestionnaire component (Client Component) handles all interactivity,
 * including:
 * - Displaying current financial profile
 * - Creating or updating financial profile
 * - Validating form inputs
 * - Deleting profile
 *
 * Follows Next.js 15 Server Component pattern - no 'use client' directive,
 * delegates interactivity to child components.
 */
export default function ProfilePage() {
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
                className="px-4 py-2 text-sm font-medium text-white bg-gray-800 rounded-lg transition-colors"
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
          <div className="flex items-start justify-between">
            <div>
              <h2 className="text-3xl font-bold text-white tracking-tight">
                Financial Profile
              </h2>
              <p className="text-gray-400 mt-1">
                Manage your financial profile for personalized investment insights
              </p>
            </div>
            <Link
              href="/"
              className="px-4 py-2 text-sm font-medium text-blue-400 hover:text-blue-300 hover:bg-blue-950/30 rounded-lg transition-colors"
            >
              ← Back to Dashboard
            </Link>
          </div>

          {/* Profile Questionnaire - Client Component handles its own data fetching and state management */}
          <div className="rounded-lg border border-gray-800 bg-gray-900/50 p-6">
            <ProfileQuestionnaire />
          </div>

          {/* Quick Info Section */}
          <section>
            <h3 className="text-2xl font-bold text-white tracking-tight mb-6">
              About Your Financial Profile
            </h3>
            <div className="rounded-lg border border-gray-800 bg-gray-900/30 p-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <h4 className="text-lg font-medium text-white mb-3">
                    Personalized Insights
                  </h4>
                  <p className="text-sm text-gray-400">
                    Your financial profile helps our AI provide personalized stock
                    recommendations tailored to your income, investment amount, risk tolerance,
                    and financial goals.
                  </p>
                </div>
                <div>
                  <h4 className="text-lg font-medium text-white mb-3">
                    Risk Assessment
                  </h4>
                  <p className="text-sm text-gray-400">
                    By understanding your risk tolerance (conservative, moderate, or aggressive),
                    we can recommend stocks that match your comfort level with market volatility.
                  </p>
                </div>
                <div>
                  <h4 className="text-lg font-medium text-white mb-3">
                    Investment Horizon
                  </h4>
                  <p className="text-sm text-gray-400">
                    Your investment timeline helps us suggest strategies aligned with your
                    goals, whether you're investing for the short term or planning for retirement.
                  </p>
                </div>
                <div>
                  <h4 className="text-lg font-medium text-white mb-3">
                    Goal Alignment
                  </h4>
                  <p className="text-sm text-gray-400">
                    Specifying your investment goals (growth, income, preservation) allows our
                    AI to prioritize stocks that fit your objectives.
                  </p>
                </div>
              </div>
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
