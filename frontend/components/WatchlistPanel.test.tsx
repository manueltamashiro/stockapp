/**
 * WatchlistPanel component tests.
 */

import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import WatchlistPanel from './WatchlistPanel'
import type { WatchlistItemResponse } from '@/lib/types'

// Mock the API module
vi.mock('@/lib/api', () => ({
  api: {
    watchlist: {
      getAll: vi.fn(),
      add: vi.fn(),
      remove: vi.fn(),
    },
  },
}))

describe('WatchlistPanel', () => {
  const mockWatchlistItems: WatchlistItemResponse[] = [
    {
      id: 1,
      symbol: 'AAPL',
      company_name: 'Apple Inc.',
      current_price: 150.25,
      target_price: 140.0,
      change: 2.50,
      change_percent: 1.69,
      added_date: new Date().toISOString(),
      notes: 'Buy on dip',
    },
    {
      id: 2,
      symbol: 'GOOGL',
      company_name: 'Alphabet Inc.',
      current_price: 100.50,
      target_price: null,
      change: -1.25,
      change_percent: -1.23,
      added_date: new Date().toISOString(),
      notes: null,
    },
  ]

  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders watchlist items', async () => {
    const { api } = await import('@/lib/api')
    vi.mocked(api.watchlist.getAll).mockResolvedValue(mockWatchlistItems)

    render(<WatchlistPanel />)

    await waitFor(() => {
      expect(screen.getByText('AAPL')).toBeInTheDocument()
      expect(screen.getByText('GOOGL')).toBeInTheDocument()
    })
  })

  it('shows empty state when no items', async () => {
    const { api } = await import('@/lib/api')
    vi.mocked(api.watchlist.getAll).mockResolvedValue([])

    render(<WatchlistPanel />)

    await waitFor(() => {
      expect(screen.getByText(/watchlist is empty/i)).toBeInTheDocument()
    })
  })

  it('adds stock to watchlist', async () => {
    const user = userEvent.setup()
    const { api } = await import('@/lib/api')
    vi.mocked(api.watchlist.getAll).mockResolvedValue([])
    vi.mocked(api.watchlist.add).mockResolvedValue(mockWatchlistItems[0])

    render(<WatchlistPanel />)

    const addButton = screen.getByRole('button', { name: /add stock/i })
    await user.click(addButton)

    // Fill in symbol
    const symbolInput = screen.getByPlaceholderText(/symbol/i)
    await user.type(symbolInput, 'AAPL')

    // Submit form
    const submitButton = screen.getByRole('button', { name: /^add$/i })
    await user.click(submitButton)

    await waitFor(() => {
      expect(api.watchlist.add).toHaveBeenCalled()
    })
  })

  it('removes stock from watchlist', async () => {
    const user = userEvent.setup()
    const { api } = await import('@/lib/api')
    vi.mocked(api.watchlist.getAll).mockResolvedValue(mockWatchlistItems)
    vi.mocked(api.watchlist.remove).mockResolvedValue(undefined)

    render(<WatchlistPanel />)

    await waitFor(() => {
      expect(screen.getByText('AAPL')).toBeInTheDocument()
    })

    const removeButtons = screen.getAllByRole('button', { name: /remove/i })
    await user.click(removeButtons[0])

    await waitFor(() => {
      expect(api.watchlist.remove).toHaveBeenCalledWith(1)
    })
  })
})
