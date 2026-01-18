'use client';

import { useState } from 'react';
import { StockInsight, StockInfo } from '@/lib/types';
import { api, APIError } from '@/lib/api';
import { cn } from '@/lib/utils';

interface AIInsightsProps {
  symbol: string;
  stockInfo?: StockInfo;
  initialInsight?: StockInsight;
  className?: string;
}

/**
 * AIInsights component - Client Component for displaying GLM 4.7 AI recommendations.
 *
 * Provides functionality to:
 * - Display AI-generated stock insights and recommendations
 * - Request new AI analysis on demand
 * - Show recommendation (Buy/Sell/Hold) with confidence level
 * - Display analysis, key points, and risks
 * - Handle loading and error states gracefully
 *
 * Uses 'use client' directive because it requires React hooks (useState)
 * for state management and interactive button to request analysis.
 */
export function AIInsights({ symbol, stockInfo, initialInsight, className }: AIInsightsProps) {
  const [insight, setInsight] = useState<StockInsight | null>(initialInsight || null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  /**
   * Request new AI analysis for the stock.
   */
  const handleRequestAnalysis = async () => {
    try {
      setIsLoading(true);
      setError(null);

      // Generate new insights using the API
      const newInsight = await api.insights.generate(symbol, true);
      setInsight(newInsight);
    } catch (err) {
      const message = err instanceof APIError ? err.detail : 'Failed to generate AI insights';
      setError(message);
    } finally {
      setIsLoading(false);
    }
  };

  /**
   * Get recommendation color class based on recommendation type.
   */
  const getRecommendationColorClass = (): string => {
    if (!insight) return 'text-gray-400';
    if (insight.recommendation === 'Buy') return 'text-green-500';
    if (insight.recommendation === 'Sell') return 'text-red-500';
    return 'text-yellow-500';
  };

  /**
   * Get recommendation background class.
   */
  const getRecommendationBgClass = (): string => {
    if (!insight) return 'bg-gray-900/50';
    if (insight.recommendation === 'Buy') return 'bg-green-950/20';
    if (insight.recommendation === 'Sell') return 'bg-red-950/20';
    return 'bg-yellow-950/20';
  };

  /**
   * Get confidence badge color.
   */
  const getConfidenceBadgeClass = (): string => {
    if (!insight) return 'bg-gray-800 border-gray-700';
    if (insight.confidence === 'High') return 'bg-green-900/30 border-green-700';
    if (insight.confidence === 'Medium') return 'bg-yellow-900/30 border-yellow-700';
    return 'bg-gray-800 border-gray-700';
  };

  return (
    <div className={cn('space-y-6', className)}>
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <h2 className="text-2xl font-bold text-white tracking-tight">
            AI Insights
          </h2>
          <p className="text-sm text-gray-400 mt-1">
            Powered by GLM 4.7 • Get personalized stock recommendations
          </p>
        </div>
        <button
          onClick={handleRequestAnalysis}
          disabled={isLoading}
          className={cn(
            'px-4 py-2 rounded-lg font-medium transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 focus:ring-offset-gray-900',
            'bg-blue-600 hover:bg-blue-700 disabled:bg-gray-700 disabled:cursor-not-allowed text-white'
          )}
        >
          {isLoading ? (
            <span className="flex items-center gap-2">
              <div className="w-4 h-4 animate-spin rounded-full border-2 border-solid border-white border-r-transparent"></div>
              Analyzing...
            </span>
          ) : insight ? (
            'Refresh Analysis'
          ) : (
            'Get AI Analysis'
          )}
        </button>
      </div>

      {/* Loading State */}
      {isLoading && !insight && (
        <div className="text-center py-12 rounded-lg border border-gray-800 bg-gray-900/50">
          <div className="inline-block h-12 w-12 animate-spin rounded-full border-4 border-solid border-blue-600 border-r-transparent"></div>
          <p className="mt-4 text-gray-400">Generating AI insights...</p>
          <p className="text-xs text-gray-500 mt-2">This may take a few seconds</p>
        </div>
      )}

      {/* Error State */}
      {error && (
        <div className="p-4 bg-red-950/30 border border-red-800 rounded-lg">
          <p className="text-sm text-red-400">{error}</p>
        </div>
      )}

      {/* Empty State */}
      {!insight && !isLoading && !error && (
        <div className="text-center py-12 rounded-lg border border-gray-800 bg-gray-900/50">
          <svg
            className="mx-auto h-16 w-16 text-gray-700 mb-4"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={1.5}
              d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"
            />
          </svg>
          <h3 className="text-lg font-semibold text-white mb-2">No AI Analysis Yet</h3>
          <p className="text-gray-400 text-sm max-w-md mx-auto mb-6">
            Click the button above to get personalized AI-powered insights and recommendations for this stock.
          </p>
        </div>
      )}

      {/* Insights Display */}
      {insight && !isLoading && (
        <div
          className={cn(
            'relative overflow-hidden rounded-lg border p-6 shadow-lg',
            getRecommendationBgClass(),
            'border-gray-800'
          )}
        >
          {/* Recommendation Header */}
          <div className="flex items-start justify-between mb-6">
            <div>
              <p className="text-sm text-gray-400 mb-1">Recommendation</p>
              <div className="flex items-center gap-3">
                <h3 className={cn('text-4xl font-bold tracking-tight', getRecommendationColorClass())}>
                  {insight.recommendation}
                </h3>
                <div
                  className={cn(
                    'px-3 py-1 rounded-full border text-sm font-medium',
                    getConfidenceBadgeClass()
                  )}
                >
                  {insight.confidence} Confidence
                </div>
              </div>
            </div>
            {insight.generated_at && (
              <div className="text-right">
                <p className="text-xs text-gray-500">Generated</p>
                <p className="text-xs text-gray-400">
                  {new Date(insight.generated_at).toLocaleString()}
                </p>
              </div>
            )}
          </div>

          {/* Analysis */}
          <div className="mb-6">
            <h4 className="text-lg font-semibold text-white mb-3">Analysis</h4>
            <p className="text-gray-300 leading-relaxed whitespace-pre-wrap">
              {insight.analysis}
            </p>
          </div>

          {/* Key Points */}
          {insight.key_points && insight.key_points.length > 0 && (
            <div className="mb-6">
              <h4 className="text-lg font-semibold text-white mb-3">Key Points</h4>
              <ul className="space-y-2">
                {insight.key_points.map((point, index) => (
                  <li key={index} className="flex items-start gap-3">
                    <div className="flex-shrink-0 w-6 h-6 rounded-full bg-blue-600/20 border border-blue-600 flex items-center justify-center mt-0.5">
                      <svg className="w-4 h-4 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                      </svg>
                    </div>
                    <span className="text-gray-300 text-sm">{point}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Risks */}
          {insight.risks && insight.risks.length > 0 && (
            <div className="mb-6">
              <h4 className="text-lg font-semibold text-white mb-3">Risks to Consider</h4>
              <ul className="space-y-2">
                {insight.risks.map((risk, index) => (
                  <li key={index} className="flex items-start gap-3">
                    <div className="flex-shrink-0 w-6 h-6 rounded-full bg-orange-600/20 border border-orange-600 flex items-center justify-center mt-0.5">
                      <svg className="w-4 h-4 text-orange-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                      </svg>
                    </div>
                    <span className="text-gray-300 text-sm">{risk}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Decorative gradient overlay */}
          <div
            className={cn(
              'absolute inset-0 pointer-events-none opacity-10 bg-gradient-to-br from-transparent via-transparent to-current',
              insight.recommendation === 'Buy' ? 'text-green-500' : insight.recommendation === 'Sell' ? 'text-red-500' : 'text-yellow-600'
            )}
          />

          {/* Bottom accent line */}
          <div
            className={cn(
              'absolute bottom-0 left-0 right-0 h-1',
              insight.recommendation === 'Buy'
                ? 'bg-gradient-to-r from-transparent via-green-500 to-transparent'
                : insight.recommendation === 'Sell'
                ? 'bg-gradient-to-r from-transparent via-red-500 to-transparent'
                : 'bg-gradient-to-r from-transparent via-yellow-500 to-transparent'
            )}
          />
        </div>
      )}

      {/* Disclaimer */}
      <div className="text-xs text-gray-500 px-4 py-3 rounded-lg bg-gray-900/30 border border-gray-800">
        <p>
          <strong>Disclaimer:</strong> AI insights are generated by GLM 4.7 and are for informational purposes only.
          They do not constitute financial advice. Always do your own research before making investment decisions.
        </p>
      </div>
    </div>
  );
}
