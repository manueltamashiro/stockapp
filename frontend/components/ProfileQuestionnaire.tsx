'use client';

import { useState, useEffect } from 'react';
import { ProfileResponse, ProfileUpdate, RiskTolerance } from '@/lib/types';
import { api, APIError } from '@/lib/api';
import { cn } from '@/lib/utils';

interface ProfileQuestionnaireProps {
  className?: string;
}

/**
 * ProfileQuestionnaire component - Client Component for financial profile onboarding.
 *
 * Provides functionality to:
 * - Display current financial profile
 * - Create or update financial profile with income, investments, risk tolerance, goals, and horizon
 * - Validate form inputs before submission
 *
 * Uses 'use client' directive because it requires React hooks (useState, useEffect)
 * for state management and interactivity.
 */
export function ProfileQuestionnaire({ className }: ProfileQuestionnaireProps) {
  const [profile, setProfile] = useState<ProfileResponse | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  // Form state
  const [annualIncome, setAnnualIncome] = useState('');
  const [investmentAmount, setInvestmentAmount] = useState('');
  const [riskTolerance, setRiskTolerance] = useState<RiskTolerance | ''>('');
  const [investmentGoals, setInvestmentGoals] = useState('');
  const [investmentHorizon, setInvestmentHorizon] = useState('');

  // Fetch profile on component mount
  useEffect(() => {
    fetchProfile();
  }, []);

  /**
   * Fetch the user's financial profile from the backend API.
   */
  const fetchProfile = async () => {
    try {
      setIsLoading(true);
      setError(null);
      const data = await api.profile.get();
      setProfile(data);

      // Populate form with existing data
      if (data.annual_income !== null) {
        setAnnualIncome(data.annual_income.toString());
      }
      if (data.investment_amount !== null) {
        setInvestmentAmount(data.investment_amount.toString());
      }
      if (data.risk_tolerance !== null) {
        setRiskTolerance(data.risk_tolerance);
      }
      if (data.investment_goals !== null) {
        setInvestmentGoals(data.investment_goals);
      }
      if (data.investment_horizon !== null) {
        setInvestmentHorizon(data.investment_horizon.toString());
      }
    } catch (err) {
      const message = err instanceof APIError ? err.detail : 'Failed to fetch profile';
      // Don't show error for 404 - just means no profile exists yet
      if (!(err instanceof APIError && err.status === 404)) {
        setError(message);
      }
    } finally {
      setIsLoading(false);
    }
  };

  /**
   * Handle form submission to create or update profile.
   */
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    try {
      setIsSubmitting(true);
      setError(null);
      setSuccessMessage(null);

      // Build profile data object
      const profileData: ProfileUpdate = {};

      // Add annual income if provided
      if (annualIncome.trim()) {
        const income = parseFloat(annualIncome);
        if (isNaN(income) || income < 0) {
          setError('Please enter a valid annual income (minimum 0)');
          setIsSubmitting(false);
          return;
        }
        profileData.annual_income = income;
      }

      // Add investment amount if provided
      if (investmentAmount.trim()) {
        const amount = parseFloat(investmentAmount);
        if (isNaN(amount) || amount < 0) {
          setError('Please enter a valid investment amount (minimum 0)');
          setIsSubmitting(false);
          return;
        }
        profileData.investment_amount = amount;
      }

      // Add risk tolerance if selected
      if (riskTolerance) {
        profileData.risk_tolerance = riskTolerance;
      }

      // Add investment goals if provided
      if (investmentGoals.trim()) {
        profileData.investment_goals = investmentGoals.trim();
      }

      // Add investment horizon if provided
      if (investmentHorizon.trim()) {
        const horizon = parseInt(investmentHorizon, 10);
        if (isNaN(horizon) || horizon < 0 || horizon > 100) {
          setError('Please enter a valid investment horizon (0-100 years)');
          setIsSubmitting(false);
          return;
        }
        profileData.investment_horizon = horizon;
      }

      // Submit to API (update will create if doesn't exist)
      const updatedProfile = await api.profile.update(profileData);
      setProfile(updatedProfile);
      setSuccessMessage('Profile saved successfully!');
    } catch (err) {
      const message = err instanceof APIError ? err.detail : 'Failed to save profile';
      setError(message);
    } finally {
      setIsSubmitting(false);
    }
  };

  /**
   * Format currency value for display.
   */
  const formatCurrency = (value: number | null): string => {
    if (value === null) return 'Not specified';
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(value);
  };

  /**
   * Get risk tolerance label.
   */
  const getRiskToleranceLabel = (tolerance: RiskTolerance | null): string => {
    if (!tolerance) return 'Not specified';
    const labels: Record<RiskTolerance, string> = {
      conservative: 'Conservative - Lower risk, stable returns',
      moderate: 'Moderate - Balanced risk and returns',
      aggressive: 'Aggressive - Higher risk, growth focused',
    };
    return labels[tolerance];
  };

  return (
    <div className={cn('space-y-6', className)}>
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold text-white tracking-tight">Financial Profile</h2>
        <p className="text-sm text-gray-400 mt-1">
          {profile
            ? 'Update your financial profile for personalized investment insights'
            : 'Complete your financial profile for personalized investment insights'}
        </p>
      </div>

      {/* Loading State */}
      {isLoading ? (
        <div className="text-center py-12">
          <div className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-solid border-blue-600 border-r-transparent"></div>
          <p className="mt-4 text-gray-400">Loading profile...</p>
        </div>
      ) : (
        <>
          {/* Current Profile Summary (if exists) */}
          {profile && (
            <div className="rounded-lg border border-gray-800 bg-gray-900/50 p-6">
              <h3 className="text-lg font-semibold text-white mb-4">Current Profile</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <p className="text-xs text-gray-500 mb-1">Annual Income</p>
                  <p className="text-lg font-semibold text-white">{formatCurrency(profile.annual_income)}</p>
                </div>
                <div>
                  <p className="text-xs text-gray-500 mb-1">Investment Amount</p>
                  <p className="text-lg font-semibold text-white">{formatCurrency(profile.investment_amount)}</p>
                </div>
                <div>
                  <p className="text-xs text-gray-500 mb-1">Risk Tolerance</p>
                  <p className="text-lg font-semibold text-white">{getRiskToleranceLabel(profile.risk_tolerance)}</p>
                </div>
                <div>
                  <p className="text-xs text-gray-500 mb-1">Investment Horizon</p>
                  <p className="text-lg font-semibold text-white">
                    {profile.investment_horizon !== null
                      ? `${profile.investment_horizon} years`
                      : 'Not specified'}
                  </p>
                </div>
                {profile.investment_goals && (
                  <div className="md:col-span-2">
                    <p className="text-xs text-gray-500 mb-1">Investment Goals</p>
                    <p className="text-sm text-gray-300">{profile.investment_goals}</p>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Profile Form */}
          <div className="rounded-lg border border-gray-800 bg-gray-900/50 p-6">
            <h3 className="text-lg font-semibold text-white mb-4">
              {profile ? 'Update Your Profile' : 'Create Your Profile'}
            </h3>
            <form onSubmit={handleSubmit} className="space-y-6">
              {/* Annual Income */}
              <div>
                <label htmlFor="annualIncome" className="block text-sm font-medium text-gray-400 mb-2">
                  Annual Income (Optional)
                </label>
                <div className="relative">
                  <span className="absolute inset-y-0 left-0 pl-4 flex items-center text-gray-500">$</span>
                  <input
                    id="annualIncome"
                    type="number"
                    min="0"
                    step="1000"
                    value={annualIncome}
                    onChange={(e) => setAnnualIncome(e.target.value)}
                    placeholder="e.g., 75000"
                    className="w-full pl-8 pr-4 py-3 bg-gray-800 border border-gray-700 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    disabled={isSubmitting}
                  />
                </div>
                <p className="mt-2 text-xs text-gray-500">
                  Helps us recommend investments suitable for your income level
                </p>
              </div>

              {/* Investment Amount */}
              <div>
                <label htmlFor="investmentAmount" className="block text-sm font-medium text-gray-400 mb-2">
                  Investment Amount (Optional)
                </label>
                <div className="relative">
                  <span className="absolute inset-y-0 left-0 pl-4 flex items-center text-gray-500">$</span>
                  <input
                    id="investmentAmount"
                    type="number"
                    min="0"
                    step="1000"
                    value={investmentAmount}
                    onChange={(e) => setInvestmentAmount(e.target.value)}
                    placeholder="e.g., 50000"
                    className="w-full pl-8 pr-4 py-3 bg-gray-800 border border-gray-700 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    disabled={isSubmitting}
                  />
                </div>
                <p className="mt-2 text-xs text-gray-500">
                  Total amount you plan to invest in stocks
                </p>
              </div>

              {/* Risk Tolerance */}
              <div>
                <label htmlFor="riskTolerance" className="block text-sm font-medium text-gray-400 mb-2">
                  Risk Tolerance (Optional)
                </label>
                <select
                  id="riskTolerance"
                  value={riskTolerance}
                  onChange={(e) => setRiskTolerance(e.target.value as RiskTolerance | '')}
                  className="w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  disabled={isSubmitting}
                >
                  <option value="">Select your risk tolerance</option>
                  <option value="conservative">Conservative - Lower risk, stable returns</option>
                  <option value="moderate">Moderate - Balanced risk and returns</option>
                  <option value="aggressive">Aggressive - Higher risk, growth focused</option>
                </select>
                <p className="mt-2 text-xs text-gray-500">
                  Helps personalize stock recommendations to your comfort level
                </p>
              </div>

              {/* Investment Horizon */}
              <div>
                <label htmlFor="investmentHorizon" className="block text-sm font-medium text-gray-400 mb-2">
                  Investment Horizon (Optional)
                </label>
                <div className="relative">
                  <input
                    id="investmentHorizon"
                    type="number"
                    min="0"
                    max="100"
                    value={investmentHorizon}
                    onChange={(e) => setInvestmentHorizon(e.target.value)}
                    placeholder="e.g., 10"
                    className="w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    disabled={isSubmitting}
                  />
                  <span className="absolute inset-y-0 right-0 pr-4 flex items-center text-gray-500">
                    years
                  </span>
                </div>
                <p className="mt-2 text-xs text-gray-500">
                  How long you plan to hold your investments (0-100 years)
                </p>
              </div>

              {/* Investment Goals */}
              <div>
                <label htmlFor="investmentGoals" className="block text-sm font-medium text-gray-400 mb-2">
                  Investment Goals (Optional)
                </label>
                <textarea
                  id="investmentGoals"
                  value={investmentGoals}
                  onChange={(e) => setInvestmentGoals(e.target.value)}
                  placeholder="e.g., Long-term growth, retirement planning, dividend income"
                  rows={4}
                  className="w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
                  disabled={isSubmitting}
                />
                <p className="mt-2 text-xs text-gray-500">
                  Describe your financial goals for more personalized insights
                </p>
              </div>

              {/* Submit Button */}
              <div className="flex items-center justify-end gap-4">
                {profile && (
                  <button
                    type="button"
                    onClick={() => {
                      if (confirm('Are you sure you want to delete your profile?')) {
                        api.profile
                          .delete()
                          .then(() => {
                            setProfile(null);
                            setAnnualIncome('');
                            setInvestmentAmount('');
                            setRiskTolerance('');
                            setInvestmentGoals('');
                            setInvestmentHorizon('');
                            setSuccessMessage('Profile deleted successfully');
                          })
                          .catch((err) => {
                            const message = err instanceof APIError ? err.detail : 'Failed to delete profile';
                            setError(message);
                          });
                      }
                    }}
                    className="px-6 py-3 bg-red-600 hover:bg-red-700 text-white font-medium rounded-lg transition-colors focus:outline-none focus:ring-2 focus:ring-red-500 focus:ring-offset-2 focus:ring-offset-gray-900"
                    disabled={isSubmitting}
                  >
                    Delete Profile
                  </button>
                )}
                <button
                  type="submit"
                  disabled={isSubmitting}
                  className="px-6 py-3 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-700 disabled:cursor-not-allowed text-white font-medium rounded-lg transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 focus:ring-offset-gray-900"
                >
                  {isSubmitting ? 'Saving...' : profile ? 'Update Profile' : 'Create Profile'}
                </button>
              </div>

              {/* Success Message */}
              {successMessage && (
                <div className="p-4 bg-green-950/30 border border-green-800 rounded-lg">
                  <p className="text-sm text-green-400">{successMessage}</p>
                </div>
              )}

              {/* Error Message */}
              {error && (
                <div className="p-4 bg-red-950/30 border border-red-800 rounded-lg">
                  <p className="text-sm text-red-400">{error}</p>
                </div>
              )}
            </form>
          </div>
        </>
      )}
    </div>
  );
}
