import { PortfolioSummary } from "@/lib/types";
import { cn } from "@/lib/utils";
import { Skeleton } from "@/components/ui/skeleton";

interface PortfolioOverviewProps {
  summary: PortfolioSummary;
  className?: string;
}

/**
 * PortfolioOverview component - Server Component for displaying portfolio summary.
 *
 * Displays aggregate portfolio metrics including:
 * - Total market value
 * - Total cost basis
 * - Total gains/losses (absolute and percentage)
 * - Number of portfolio items
 *
 * Follows Next.js Server Component pattern - receives data as props,
 * no 'use client' directive needed as this is display-only.
 */
export function PortfolioOverview({
  summary,
  className,
}: PortfolioOverviewProps) {
  // Determine if portfolio is profitable
  const isPositive = summary.total_gain_loss > 0;
  const isNegative = summary.total_gain_loss < 0;
  const isNeutral = summary.total_gain_loss === 0;

  // Format currency
  const formatCurrency = (value: number): string => {
    return new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: "USD",
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(value);
  };

  // Format percentage
  const formatPercentage = (value: number): string => {
    const sign = value > 0 ? "+" : "";
    return `${sign}${value.toFixed(2)}%`;
  };

  // Get change color class
  const getChangeColorClass = (): string => {
    if (isPositive) return "text-green-500";
    if (isNegative) return "text-red-500";
    return "text-gray-400";
  };

  // Get background gradient based on performance
  const getCardBackgroundClass = (): string => {
    if (isPositive) return "from-green-950/30 to-transparent";
    if (isNegative) return "from-red-950/30 to-transparent";
    return "from-gray-900/50 to-transparent";
  };

  return (
    <div
      className={cn(
        "relative overflow-hidden rounded-lg border border-gray-800 bg-gradient-to-br p-4 sm:p-6 shadow-lg",
        getCardBackgroundClass(),
        className
      )}
    >
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-4 mb-6">
        <div>
          <h2 className="text-xl sm:text-2xl font-bold text-white tracking-tight">
            Portfolio Overview
          </h2>
          <p className="text-xs sm:text-sm text-gray-400 mt-1">
            {summary.item_count === 1
              ? "1 stock in portfolio"
              : `${summary.item_count} stocks in portfolio`}
          </p>
        </div>
        <div className="flex items-center gap-2 px-3 py-1 rounded-full bg-gray-800/50 border border-gray-700 self-start">
          <div
            className={cn(
              "w-2 h-2 rounded-full",
              isPositive ? "bg-green-500" : isNegative ? "bg-red-500" : "bg-gray-500"
            )}
          />
          <span className="text-xs text-gray-300">
            {isPositive ? "Profit" : isNegative ? "Loss" : "Break Even"}
          </span>
        </div>
      </div>

      {/* Main Metrics Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-6">
        {/* Total Value */}
        <div className="space-y-2">
          <p className="text-xs sm:text-sm text-gray-400 font-medium">Total Value</p>
          <p className="text-2xl sm:text-3xl font-bold text-white tracking-tight">
            {formatCurrency(summary.total_value)}
          </p>
        </div>

        {/* Total Cost */}
        <div className="space-y-2">
          <p className="text-xs sm:text-sm text-gray-400 font-medium">Total Cost</p>
          <p className="text-2xl sm:text-3xl font-bold text-gray-300 tracking-tight">
            {formatCurrency(summary.total_cost)}
          </p>
        </div>

        {/* Gains/Losses */}
        <div className="space-y-2 sm:col-span-2 lg:col-span-1">
          <p className="text-xs sm:text-sm text-gray-400 font-medium">
            Total {isPositive ? "Gain" : isNegative ? "Loss" : "Change"}
          </p>
          <div className="flex items-baseline gap-2 sm:gap-3">
            <p className={cn("text-2xl sm:text-3xl font-bold tracking-tight", getChangeColorClass())}>
              {isPositive ? "+" : ""}
              {formatCurrency(summary.total_gain_loss)}
            </p>
            <p
              className={cn(
                "text-base sm:text-lg font-semibold",
                getChangeColorClass()
              )}
            >
              ({formatPercentage(summary.total_gain_loss_percent)})
            </p>
          </div>
        </div>
      </div>

      {/* Decorative Elements */}
      <div
        className={cn(
          "absolute inset-0 pointer-events-none opacity-5 bg-gradient-to-br from-transparent via-transparent to-current",
          isPositive ? "text-green-500" : isNegative ? "text-red-500" : "text-gray-600"
        )}
      />

      {/* Bottom accent line */}
      <div
        className={cn(
          "absolute bottom-0 left-0 right-0 h-1",
          isPositive
            ? "bg-gradient-to-r from-transparent via-green-500 to-transparent"
            : isNegative
            ? "bg-gradient-to-r from-transparent via-red-500 to-transparent"
            : "bg-gradient-to-r from-transparent via-gray-600 to-transparent"
        )}
      />
    </div>
  );
}

/**
 * PortfolioOverviewSkeleton component - Loading skeleton for PortfolioOverview.
 *
 * Displays a placeholder while portfolio data is being fetched.
 * Matches the layout of PortfolioOverview for seamless transitions.
 */
export function PortfolioOverviewSkeleton({ className }: { className?: string }) {
  return (
    <div
      className={cn(
        "relative overflow-hidden rounded-lg border border-gray-800 bg-gradient-to-br from-gray-900/50 to-transparent p-4 sm:p-6 shadow-lg",
        className
      )}
    >
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-4 mb-6">
        <div className="flex-1">
          <Skeleton className="h-7 sm:h-8 w-40 mb-2" />
          <Skeleton className="h-4 w-32" />
        </div>
        <Skeleton className="h-6 w-20 rounded-full" />
      </div>

      {/* Main Metrics Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-6">
        {/* Total Value */}
        <div className="space-y-2">
          <Skeleton className="h-4 w-24" />
          <Skeleton className="h-8 sm:h-10 w-36" />
        </div>

        {/* Total Cost */}
        <div className="space-y-2">
          <Skeleton className="h-4 w-24" />
          <Skeleton className="h-8 sm:h-10 w-36" />
        </div>

        {/* Gains/Losses */}
        <div className="space-y-2 sm:col-span-2 lg:col-span-1">
          <Skeleton className="h-4 w-24" />
          <div className="flex items-baseline gap-2 sm:gap-3">
            <Skeleton className="h-8 sm:h-10 w-28" />
            <Skeleton className="h-6 w-20" />
          </div>
        </div>
      </div>

      {/* Bottom accent line skeleton */}
      <div className="absolute bottom-0 left-0 right-0 h-1">
        <Skeleton className="h-full w-full" />
      </div>
    </div>
  );
}
