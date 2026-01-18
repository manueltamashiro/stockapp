import { APIInsights } from '@/components/AIInsights';
import { api } from '@/lib/api';

interface StockPageProps {
  params: Promise<{
    symbol: string;
  }>;
}

/**
 * Stock detail page - Server Component.
 *
 * Displays AI insights for a specific stock.
 * This is a test page to verify the AIInsights component works correctly.
 */
export default async function StockPage({ params }: StockPageProps) {
  const { symbol } = await params;

  let stockInfo = null;
  let error = null;

  // Try to fetch stock info
  try {
    stockInfo = await api.stocks.getInfo(symbol);
  } catch (err) {
    console.error('Failed to fetch stock info:', err);
    error = 'Stock not found';
  }

  return (
    <div className="min-h-screen bg-black">
      <div className="container mx-auto px-4 py-8 max-w-5xl">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-white mb-2">
            {symbol.toUpperCase()}
          </h1>
          {stockInfo && stockInfo.company_name && (
            <p className="text-gray-400">{stockInfo.company_name}</p>
          )}
          {error && (
            <p className="text-red-400">Stock information unavailable</p>
          )}
        </div>

        {/* AI Insights Component */}
        <APIInsights symbol={symbol.toUpperCase()} stockInfo={stockInfo || undefined} />
      </div>
    </div>
  );
}
