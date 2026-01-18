/**
 * AIInsights component tests.
 */

import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import AIInsights from './AIInsights'
import type { StockInsight } from '@/lib/types'

// Mock the API module
vi.mock('@/lib/api', () => ({
  api: {
    insights: {
      generate: vi.fn(),
    },
  },
}))

describe('AIInsights', () => {
  const mockInsight: StockInsight = {
    recommendation: 'BUY',
    confidence: 'High',
    analysis: 'Strong fundamentals with consistent growth.',
    key_points: ['Strong earnings', 'Good outlook'],
    risks: ['Market volatility', 'Competition'],
    generated_at: new Date().toISOString(),
  }

  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders AI insight when available', async () => {
    const { api } = await import('@/lib/api')
    vi.mocked(api.insights.generate).mockResolvedValue(mockInsight)

    render(<AIInsights symbol="AAPL" currentPrice={150.0} />)

    const generateButton = screen.getByRole('button', { name: /get ai analysis/i })
    await userEvent.setup().click(generateButton)

    await waitFor(() => {
      expect(screen.getByText('BUY')).toBeInTheDocument()
      expect(screen.getByText('High')).toBeInTheDocument()
      expect(screen.getByText(/strong fundamentals/i)).toBeInTheDocument()
    })
  })

  it('shows loading state while generating', async () => {
    const user = userEvent.setup()
    const { api } = await import('@/lib/api')
    vi.mocked(api.insights.generate).mockImplementation(
      () => new Promise((resolve) => setTimeout(() => resolve(mockInsight), 1000))
    )

    render(<AIInsights symbol="AAPL" currentPrice={150.0} />)

    const generateButton = screen.getByRole('button', { name: /get ai analysis/i })
    await user.click(generateButton)

    // Should show loading state
    await waitFor(() => {
      expect(screen.getByText(/generating/i)).toBeInTheDocument()
    })
  })

  it('handles API errors gracefully', async () => {
    const user = userEvent.setup()
    const { api } = await import('@/lib/api')
    vi.mocked(api.insights.generate).mockRejectedValue(new Error('API Error'))

    render(<AIInsights symbol="AAPL" currentPrice={150.0} />)

    const generateButton = screen.getByRole('button', { name: /get ai analysis/i })
    await user.click(generateButton)

    await waitFor(() => {
      expect(screen.getByText(/error/i)).toBeInTheDocument()
    })
  })

  it('color-codes recommendations correctly', async () => {
    const { api } = await import('@/lib/api')
    vi.mocked(api.insights.generate).mockResolvedValue(mockInsight)

    render(<AIInsights symbol="AAPL" currentPrice={150.0} />)

    await userEvent.setup().click(screen.getByRole('button', { name: /get ai analysis/i }))

    await waitFor(() => {
      const buyElement = screen.getByText('BUY')
      expect(buyElement.className).toMatch(/green/i)
    })
  })

  it('displays key points and risks', async () => {
    const { api } = await import('@/lib/api')
    vi.mocked(api.insights.generate).mockResolvedValue(mockInsight)

    render(<AIInsights symbol="AAPL" currentPrice={150.0} />)

    await userEvent.setup().click(screen.getByRole('button', { name: /get ai analysis/i }))

    await waitFor(() => {
      expect(screen.getByText('Strong earnings')).toBeInTheDocument()
      expect(screen.getByText('Market volatility')).toBeInTheDocument()
    })
  })
})
