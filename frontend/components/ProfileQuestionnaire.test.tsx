/**
 * ProfileQuestionnaire component tests.
 */

import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import ProfileQuestionnaire from './ProfileQuestionnaire'
import type { ProfileResponse } from '@/lib/types'

// Mock the API module
vi.mock('@/lib/api', () => ({
  api: {
    profile: {
      get: vi.fn(),
      update: vi.fn(),
      delete: vi.fn(),
    },
  },
}))

describe('ProfileQuestionnaire', () => {
  const mockProfile: ProfileResponse = {
    id: 1,
    annual_income: 100000.0,
    investment_amount: 50000.0,
    risk_tolerance: 'moderate',
    investment_goals: 'Retirement, growth',
    investment_horizon: 20,
  }

  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders profile form', () => {
    const { api } = await import('@/lib/api')
    vi.mocked(api.profile.get).mockRejectedValue({ status: 404 })

    render(<ProfileQuestionnaire />)

    expect(screen.getByLabelText(/annual income/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/investment amount/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/risk tolerance/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/investment horizon/i)).toBeInTheDocument()
  })

  it('displays existing profile', async () => {
    const { api } = await import('@/lib/api')
    vi.mocked(api.profile.get).mockResolvedValue(mockProfile)

    render(<ProfileQuestionnaire />)

    await waitFor(() => {
      expect(screen.getByDisplayValue('100000')).toBeInTheDocument()
      expect(screen.getByDisplayValue('50000')).toBeInTheDocument()
    })
  })

  it('validates form input', async () => {
    const user = userEvent.setup()
    const { api } = await import('@/lib/api')
    vi.mocked(api.profile.get).mockRejectedValue({ status: 404 })
    vi.mocked(api.profile.update).mockResolvedValue(mockProfile)

    render(<ProfileQuestionnaire />)

    // Try to submit with invalid negative income
    const incomeInput = screen.getByLabelText(/annual income/i)
    await user.clear(incomeInput)
    await user.type(incomeInput, '-1000')

    const saveButton = screen.getByRole('button', { name: /save profile/i })
    await user.click(saveButton)

    // Should show validation error
    await waitFor(() => {
      expect(screen.getByText(/must be positive/i)).toBeInTheDocument()
    })
  })

  it('saves profile correctly', async () => {
    const user = userEvent.setup()
    const { api } = await import('@/lib/api')
    vi.mocked(api.profile.get).mockRejectedValue({ status: 404 })
    vi.mocked(api.profile.update).mockResolvedValue(mockProfile)

    render(<ProfileQuestionnaire />)

    // Fill in form
    const incomeInput = screen.getByLabelText(/annual income/i)
    await user.clear(incomeInput)
    await user.type(incomeInput, '100000')

    const saveButton = screen.getByRole('button', { name: /save profile/i })
    await user.click(saveButton)

    await waitFor(() => {
      expect(api.profile.update).toHaveBeenCalledWith(
        expect.objectContaining({
          annual_income: 100000,
        })
      )
    })
  })

  it('deletes profile when requested', async () => {
    const user = userEvent.setup()
    const { api } = await import('@/lib/api')
    vi.mocked(api.profile.get).mockResolvedValue(mockProfile)
    vi.mocked(api.profile.delete).mockResolvedValue(undefined)

    render(<ProfileQuestionnaire />)

    const deleteButton = screen.getByRole('button', { name: /delete profile/i })
    await user.click(deleteButton)

    // Confirm deletion
    const confirmButton = await screen.findByRole('button', { name: /confirm/i })
    await user.click(confirmButton)

    await waitFor(() => {
      expect(api.profile.delete).toHaveBeenCalled()
    })
  })
})
