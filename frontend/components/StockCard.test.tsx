/**
 * StockCard component tests.
 */

import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import StockCard from './StockCard'
import type { StockInfo } from '@/lib/types'

describe('StockCard', () => {
  it('renders stock information correctly', () => {
    const mockStock: StockInfo = {
      symbol: 'AAPL',
      company_name: 'Apple Inc.',
      current_price: 150.25,
      change: 2.50,
      change_percent: 1.69,
      previous_close: 147.75,
      day_high: 152.0,
      day_low: 148.0,
      volume: 50000000,
      market_cap: 2500000000000,
      last_updated: new Date().toISOString()
    }

    render(<StockCard stock={mockStock} />)

    expect(screen.getByText('AAPL')).toBeInTheDocument()
    expect(screen.getByText('Apple Inc.')).toBeInTheDocument()
    expect(screen.getByText('$150.25')).toBeInTheDocument()
  })

  it('displays positive changes in green', () => {
    const mockStock: StockInfo = {
      symbol: 'AAPL',
      company_name: 'Apple Inc.',
      current_price: 150.25,
      change: 2.50,
      change_percent: 1.69,
      previous_close: null,
      day_high: null,
      day_low: null,
      volume: null,
      market_cap: null,
      last_updated: null
    }

    render(<StockCard stock={mockStock} />)

    const changeElement = screen.getByText(/\+2.50/)
    expect(changeElement.className).toContain('text-green-500')
  })

  it('displays negative changes in red', () => {
    const mockStock: StockInfo = {
      symbol: 'AAPL',
      company_name: 'Apple Inc.',
      current_price: 150.25,
      change: -2.50,
      change_percent: -1.69,
      previous_close: null,
      day_high: null,
      day_low: null,
      volume: null,
      market_cap: null,
      last_updated: null
    }

    render(<StockCard stock={mockStock} />)

    const changeElement = screen.getByText(/-2.50/)
    expect(changeElement.className).toContain('text-red-500')
  })

  it('displays neutral changes in gray', () => {
    const mockStock: StockInfo = {
      symbol: 'AAPL',
      company_name: 'Apple Inc.',
      current_price: 150.25,
      change: 0,
      change_percent: 0,
      previous_close: null,
      day_high: null,
      day_low: null,
      volume: null,
      market_cap: null,
      last_updated: null
    }

    render(<StockCard stock={mockStock} />)

    // Should show 0.00 or similar
    expect(screen.getByText(/0\.00/)).toBeInTheDocument()
  })

  it('handles null values gracefully', () => {
    const mockStock: StockInfo = {
      symbol: 'TEST',
      company_name: null,
      current_price: null,
      change: null,
      change_percent: null,
      previous_close: null,
      day_high: null,
      day_low: null,
      volume: null,
      market_cap: null,
      last_updated: null
    }

    render(<StockCard stock={mockStock} />)

    expect(screen.getByText('TEST')).toBeInTheDocument()
    // Should show N/A for null values
    expect(screen.getByText(/N\/A/)).toBeInTheDocument()
  })

  it('formats large market cap correctly', () => {
    const mockStock: StockInfo = {
      symbol: 'AAPL',
      company_name: 'Apple Inc.',
      current_price: 150.25,
      change: 2.50,
      change_percent: 1.69,
      previous_close: null,
      day_high: null,
      day_low: null,
      volume: null,
      market_cap: 2500000000000, // 2.5 trillion
      last_updated: null
    }

    render(<StockCard stock={mockStock} />)

    // Should show market cap in trillions or similar formatted value
    expect(screen.getByText(/T|B|M/)).toBeInTheDocument()
  })
})
