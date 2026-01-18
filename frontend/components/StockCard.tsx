import { StockInfo } from "@/lib/types";
import { cn } from "@/lib/utils";
import { Skeleton } from "@/components/ui/skeleton";

interface StockCardProps {
  stock: StockInfo;
  className?: string;
}

/**
 * StockCard component - Server Component for displaying stock information.
 *
 * Displays real-time stock data including:
 * - Symbol and company name
 * - Current price
 * - Price change and percentage (with color coding)
 * - Additional metrics (day high/low, volume)
 *
 * Follows Next.js Server Component pattern - receives data as props,
 * no 'use client' directive needed as this is display-only.
 */
export function StockCard({ stock, className }: StockCardProps) {
  // Determine if stock is up or down for color coding
  const isPositive = stock.change !== null && stock.change > 0;
  const isNegative = stock.change !== null && stock.change < 0;
  const isNeutral = stock.change === null || stock.change === 0;

  // Format currency
  const formatCurrency = (value: number | null): string => {
    if (value === null) return "N/A";
    return new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: "USD",
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(value);
  };

  // Format percentage
  const formatPercentage = (value: number | null): string => {
    if (value === null) return "N/A";
    const sign = value > 0 ? "+" : "";
    return `${sign}${value.toFixed(2)}%`;
  };

  // Format large numbers (volume, market cap)
  const formatLargeNumber = (value: number | null): string => {
    if (value === null) return "N/A";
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
  const getChangeColorClass = (): string => {
    if (isPositive) return "text-green-500";
    if (isNegative) return "text-red-500";
    return "text-gray-400";
  };

  // Get background gradient based on performance
  const getCardBackgroundClass = (): string => {
    if (isPositive) return "from-green-950/20 to-transparent";
    if (isNegative) return "from-red-950/20 to-transparent";
    return "from-gray-900/50 to-transparent";
  };

  return (
    <div
      className={cn(
        "relative overflow-hidden rounded-lg border border-gray-800 bg-gradient-to-br p-6 shadow-lg transition-all hover:shadow-xl hover:border-gray-700",
        getCardBackgroundClass(),
        className
      )}
    >
      {/* Header: Symbol and Company Name */}
      <div className="flex items-start justify-between mb-4">
        <div>
          <h3 className="text-2xl font-bold text-white tracking-tight">
            {stock.symbol}
          </h3>
          {stock.company_name && (
            <p className="text-sm text-gray-400 mt-1 line-clamp-1">
              {stock.company_name}
            </p>
          )}
        </div>
        {stock.last_updated && (
          <span className="text-xs text-gray-500">
            {new Date(stock.last_updated).toLocaleTimeString()}
          </span>
        )}
      </div>

      {/* Current Price */}
      <div className="mb-4">
        <p className="text-sm text-gray-400 mb-1">Current Price</p>
        <p className="text-4xl font-bold text-white tracking-tight">
          {formatCurrency(stock.current_price)}
        </p>
      </div>

      {/* Price Change */}
      <div className="mb-6">
        <div className={cn("flex items-center gap-2", getChangeColorClass())}>
          <svg
            className={cn(
              "w-5 h-5 transition-transform",
              isPositive ? "rotate-0" : isNegative ? "rotate-180" : ""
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
          <span className="text-lg font-semibold">
            {stock.change !== null ? formatCurrency(stock.change) : "N/A"}
          </span>
          <span className="text-sm font-medium">
            ({formatPercentage(stock.change_percent)})
          </span>
        </div>
      </div>

      {/* Additional Metrics */}
      <div className="grid grid-cols-2 gap-4 pt-4 border-t border-gray-800">
        {stock.day_high !== null && (
          <div>
            <p className="text-xs text-gray-500 mb-1">Day High</p>
            <p className="text-sm font-semibold text-gray-300">
              {formatCurrency(stock.day_high)}
            </p>
          </div>
        )}
        {stock.day_low !== null && (
          <div>
            <p className="text-xs text-gray-500 mb-1">Day Low</p>
            <p className="text-sm font-semibold text-gray-300">
              {formatCurrency(stock.day_low)}
            </p>
          </div>
        )}
        {stock.previous_close !== null && (
          <div>
            <p className="text-xs text-gray-500 mb-1">Previous Close</p>
            <p className="text-sm font-semibold text-gray-300">
              {formatCurrency(stock.previous_close)}
            </p>
          </div>
        )}
        {stock.volume !== null && (
          <div>
            <p className="text-xs text-gray-500 mb-1">Volume</p>
            <p className="text-sm font-semibold text-gray-300">
              {formatLargeNumber(stock.volume)}
            </p>
          </div>
        )}
        {stock.market_cap !== null && (
          <div className="col-span-2">
            <p className="text-xs text-gray-500 mb-1">Market Cap</p>
            <p className="text-sm font-semibold text-gray-300">
              {formatLargeNumber(stock.market_cap)}
            </p>
          </div>
        )}
      </div>

      {/* Decorative gradient overlay */}
      <div
        className={cn(
          "absolute inset-0 pointer-events-none opacity-10 bg-gradient-to-br from-transparent via-transparent to-current",
          isPositive ? "text-green-500" : isNegative ? "text-red-500" : "text-gray-600"
        )}
      />
    </div>
  );
}

/**
 * StockCardSkeleton component - Loading skeleton for StockCard.
 *
 * Displays a placeholder while stock data is being fetched.
 * Matches the layout of StockCard for seamless transitions.
 */
export function StockCardSkeleton({ className }: { className?: string }) {
  return (
    <div
      className={cn(
        "relative overflow-hidden rounded-lg border border-gray-800 bg-gradient-to-br from-gray-900/50 to-transparent p-6 shadow-lg",
        className
      )}
    >
      {/* Header: Symbol and Company Name */}
      <div className="flex items-start justify-between mb-4">
        <div className="flex-1">
          <Skeleton className="h-8 w-24 mb-2" />
          <Skeleton className="h-4 w-40" />
        </div>
        <Skeleton className="h-4 w-16" />
      </div>

      {/* Current Price */}
      <div className="mb-4">
        <Skeleton className="h-4 w-28 mb-2" />
        <Skeleton className="h-10 w-40" />
      </div>

      {/* Price Change */}
      <div className="mb-6">
        <div className="flex items-center gap-2">
          <Skeleton className="h-5 w-5" />
          <Skeleton className="h-6 w-20" />
          <Skeleton className="h-5 w-16" />
        </div>
      </div>

      {/* Additional Metrics */}
      <div className="grid grid-cols-2 gap-4 pt-4 border-t border-gray-800">
        <div>
          <Skeleton className="h-3 w-16 mb-1" />
          <Skeleton className="h-4 w-20" />
        </div>
        <div>
          <Skeleton className="h-3 w-16 mb-1" />
          <Skeleton className="h-4 w-20" />
        </div>
        <div>
          <Skeleton className="h-3 w-20 mb-1" />
          <Skeleton className="h-4 w-20" />
        </div>
        <div>
          <Skeleton className="h-3 w-16 mb-1" />
          <Skeleton className="h-4 w-20" />
        </div>
        <div className="col-span-2">
          <Skeleton className="h-3 w-20 mb-1" />
          <Skeleton className="h-4 w-24" />
        </div>
      </div>
    </div>
  );
}

/**
 * StockCardError component - Error state for StockCard.
 *
 * Displays a user-friendly error message when stock data cannot be fetched.
 * Provides a retry action for attempting to fetch data again.
 */
interface StockCardErrorProps {
  symbol: string;
  errorMessage?: string;
  onRetry?: () => void;
  className?: string;
}

export function StockCardError({
  symbol,
  errorMessage,
  onRetry,
  className,
}: StockCardErrorProps) {
  const defaultErrorMessage = 'Unable to load stock data. Please try again.';

  return (
    <div
      className={cn(
        "relative overflow-hidden rounded-lg border border-red-800/50 bg-gradient-to-br from-red-950/20 to-transparent p-6 shadow-lg",
        className
      )}
    >
      {/* Error Icon and Message */}
      <div className="flex items-start gap-4">
        <div className="flex-shrink-0">
          <div className="w-12 h-12 rounded-full bg-red-600/20 flex items-center justify-center">
            <svg
              className="w-6 h-6 text-red-400"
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
          </div>
        </div>

        <div className="flex-1 min-w-0">
          {/* Symbol Label */}
          <h3 className="text-lg font-semibold text-white mb-1">
            {symbol}
          </h3>

          {/* Error Message */}
          <p className="text-sm text-red-300">
            {errorMessage || defaultErrorMessage}
          </p>

          {/* Retry Button */}
          {onRetry && (
            <button
              onClick={onRetry}
              className="mt-3 px-4 py-2 bg-red-600 hover:bg-red-700 text-white text-sm font-medium rounded-lg transition-colors"
            >
              Try Again
            </button>
          )}
        </div>
      </div>

      {/* Decorative gradient overlay */}
      <div className="absolute inset-0 pointer-events-none opacity-5 bg-gradient-to-br from-transparent via-transparent to-red-500" />
    </div>
  );
}
