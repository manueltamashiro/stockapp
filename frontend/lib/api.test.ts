/**
 * API client tests.
 */

import { describe, it, expect, vi, beforeEach } from 'vitest'
import { fetchWithErrorHandling, api } from './api'
import type { PortfolioItemCreate, ProfileUpdate } from './types'

// Mock fetch
global.fetch = vi.fn()

describe('API Client', () => {
  const API_URL = 'http://localhost:8000'

  beforeEach(() => {
    vi.clearAllMocks()
    process.env.NEXT_PUBLIC_API_URL = API_URL
  })

  describe('fetchWithErrorHandling', () => {
    it('handles successful responses', async () => {
      const mockData = { symbol: 'AAPL', current_price: 150.0 }
      vi.mocked(fetch).mockResolvedValue({
        ok: true,
        json: async () => mockData,
      } as Response)

      const result = await fetchWithErrorHandling(`${API_URL}/api/stocks/AAPL`)
      expect(result).toEqual(mockData)
    })

    it('handles 404 errors', async () => {
      vi.mocked(fetch).mockResolvedValue({
        ok: false,
        status: 404,
        json: async () => ({ detail: 'Stock not found' }),
      } as Response)

      await expect(
        fetchWithErrorHandling(`${API_URL}/api/stocks/INVALID`)
      ).rejects.toThrow()
    })

    it('handles network errors', async () => {
      vi.mocked(fetch).mockRejectedValue(new Error('Network error'))

      await expect(
        fetchWithErrorHandling(`${API_URL}/api/stocks/AAPL`)
      ).rejects.toThrow()
    })
  })

  describe('api.stocks', () => {
    it('fetches stock info', async () => {
      const mockStock = {
        symbol: 'AAPL',
        company_name: 'Apple Inc.',
        current_price: 150.0,
      }
      vi.mocked(fetch).mockResolvedValue({
        ok: true,
        json: async () => mockStock,
      } as Response)

      const result = await api.stocks.getInfo('AAPL')
      expect(result.symbol).toBe('AAPL')
    })

    it('searches stocks', async () => {
      const mockResults = [
        { symbol: 'AAPL', name: 'Apple Inc.' },
        { symbol: 'GOOGL', name: 'Alphabet Inc.' },
      ]
      vi.mocked(fetch).mockResolvedValue({
        ok: true,
        json: async () => mockResults,
      } as Response)

      const result = await api.stocks.search('AAPL')
      expect(result).toHaveLength(2)
    })
  })

  describe('api.portfolio', () => {
    it('adds stock to portfolio', async () => {
      const mockItem = {
        id: 1,
        symbol: 'AAPL',
        shares: 10,
        purchase_price: 150.0,
      }
      vi.mocked(fetch).mockResolvedValue({
        ok: true,
        json: async () => mockItem,
      } as Response)

      const data: PortfolioItemCreate = {
        symbol: 'AAPL',
        shares: 10,
        purchase_price: 150.0,
      }

      const result = await api.portfolio.add(data)
      expect(result.symbol).toBe('AAPL')
    })

    it('gets portfolio summary', async () => {
      const mockSummary = {
        total_value: 10000.0,
        total_cost: 8000.0,
        total_gain_loss: 2000.0,
        total_gain_loss_percent: 25.0,
        item_count: 5,
      }
      vi.mocked(fetch).mockResolvedValue({
        ok: true,
        json: async () => mockSummary,
      } as Response)

      const result = await api.portfolio.getSummary()
      expect(result.total_value).toBe(10000.0)
    })
  })

  describe('api.profile', () => {
    it('updates profile', async () => {
      const mockProfile = {
        id: 1,
        annual_income: 100000.0,
        risk_tolerance: 'moderate',
        investment_goals: 'Growth',
        investment_horizon: 20,
        investment_amount: 50000.0,
      }
      vi.mocked(fetch).mockResolvedValue({
        ok: true,
        json: async () => mockProfile,
      } as Response)

      const data: ProfileUpdate = {
        annual_income: 100000.0,
        risk_tolerance: 'moderate',
        investment_goals: 'Growth',
        investment_horizon: 20,
        investment_amount: 50000.0,
      }

      const result = await api.profile.update(data)
      expect(result.annual_income).toBe(100000.0)
    })

    it('deletes profile', async () => {
      vi.mocked(fetch).mockResolvedValue({
        ok: true,
        status: 204,
      } as Response)

      await expect(api.profile.delete()).resolves.toBeUndefined()
    })
  })

  describe('api.watchlist', () => {
    it('adds stock to watchlist', async () => {
      const mockItem = {
        id: 1,
        symbol: 'AAPL',
        target_price: 140.0,
      }
      vi.mocked(fetch).mockResolvedValue({
        ok: true,
        json: async () => mockItem,
      } as Response)

      const result = await api.watchlist.add('AAPL', 140.0, 'Buy on dip')
      expect(result.symbol).toBe('AAPL')
    })

    it('removes stock from watchlist', async () => {
      vi.mocked(fetch).mockResolvedValue({
        ok: true,
        status: 204,
      } as Response)

      await expect(api.watchlist.remove(1)).resolves.toBeUndefined()
    })
  })

  describe('api.insights', () => {
    it('generates AI insight', async () => {
      const mockInsight = {
        recommendation: 'BUY',
        confidence: 'High',
        analysis: 'Strong fundamentals',
        key_points: ['Earnings growth'],
        risks: ['Market risk'],
        generated_at: new Date().toISOString(),
      }
      vi.mocked(fetch).mockResolvedValue({
        ok: true,
        json: async () => mockInsight,
      } as Response)

      const result = await api.insights.generate('AAPL', true)
      expect(result.recommendation).toBe('BUY')
    })
  })

  describe('api.health', () => {
    it('checks health status', async () => {
      const mockHealth = {
        status: 'healthy',
        service: 'stock-backend',
      }
      vi.mocked(fetch).mockResolvedValue({
        ok: true,
        json: async () => mockHealth,
      } as Response)

      const result = await api.health.check()
      expect(result.status).toBe('healthy')
    })
  })
})
