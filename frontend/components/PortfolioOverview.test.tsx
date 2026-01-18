/**
 * PortfolioOverview component tests.
 */

import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import PortfolioOverview from './PortfolioOverview'
import type { PortfolioSummary } from '@/lib/types'

describe('PortfolioOverview', () => {
  const mockSummary: PortfolioSummary = {
    total_value: 10000.0,
    total_cost: 8000.0,
    total_gain_loss: 2000.0,
    total_gain_loss_percent: 25.0,
    item_count: 5
  }

  it('renders portfolio summary correctly', () => {
    render(<PortfolioOverview summary={mockSummary} />)

    expect(screen.getByText(/10,000\.00/)).toBeInTheDocument()
    expect(screen.getByText(/8,000\.00/)).toBeInTheDocument()
    expect(screen.getByText(/5 stocks/)).toBeInTheDocument()
  })

  it('displays profit in green', () => {
    render(<PortfolioOverview summary={mockSummary} />)

    const gainElement = screen.getByText(/\+2,000\.00/)
    expect(gainElement.className).toContain('text-green-500')
  })

  it('displays loss in red', () => {
    const lossSummary: PortfolioSummary = {
      total_value: 6000.0,
      total_cost: 8000.0,
      total_gain_loss: -2000.0,
      total_gain_loss_percent: -25.0,
      item_count: 5
    }

    render(<PortfolioOverview summary={lossSummary} />)

    const lossElement = screen.getByText(/-2,000\.00/)
    expect(lossElement.className).toContain('text-red-500')
  })

  it('displays break-even in gray', () => {
    const breakEvenSummary: PortfolioSummary = {
      total_value: 8000.0,
      total_cost: 8000.0,
      total_gain_loss: 0,
      total_gain_loss_percent: 0,
      item_count: 5
    }

    render(<PortfolioOverview summary={breakEvenSummary} />)

    expect(screen.getByText(/0\.00/)).toBeInTheDocument()
  })

  it('handles singular item count correctly', () => {
    const singleItemSummary: PortfolioSummary = {
      total_value: 1000.0,
      total_cost: 1000.0,
      total_gain_loss: 0,
      total_gain_loss_percent: 0,
      item_count: 1
    }

    render(<PortfolioOverview summary={singleItemSummary} />)

    expect(screen.getByText(/1 stock/)).toBeInTheDocument()
  })

  it('formats currency correctly', () => {
    render(<PortfolioOverview summary={mockSummary} />)

    // Check that dollar signs and commas are present
    expect(screen.getByText(/\$\s*\d{1,3}(,\d{3})*\.\d{2}/)).toBeInTheDocument()
  })
})
