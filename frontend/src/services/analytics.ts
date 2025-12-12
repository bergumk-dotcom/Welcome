/**
 * Analytics Service
 * API calls for analytics and aggregated data
 */

import apiClient from './api';
import {
  HistoricalTrendsResponse,
  SentimentBreakdownResponse,
  RiskHeatmapResponse,
  PartnerRankingsResponse,
  InvestmentPipelineResponse,
  AnalyticsSummary,
  AnalyticsParams,
} from '@/types/analytics';

const BASE_PATH = '/api/v1/analytics';

/**
 * Get historical trends for a specific metric
 */
export const getHistoricalTrends = async (
  metric: string,
  params?: AnalyticsParams
): Promise<HistoricalTrendsResponse> => {
  const response = await apiClient.get<HistoricalTrendsResponse>(
    `${BASE_PATH}/trends/${metric}`,
    { params }
  );
  return response.data;
};

/**
 * Get sentiment breakdown
 */
export const getSentimentBreakdown = async (
  params?: AnalyticsParams
): Promise<SentimentBreakdownResponse> => {
  const response = await apiClient.get<SentimentBreakdownResponse>(
    `${BASE_PATH}/sentiment-breakdown`,
    { params }
  );
  return response.data;
};

/**
 * Get risk heatmap data
 */
export const getRiskHeatmap = async (
  params?: AnalyticsParams
): Promise<RiskHeatmapResponse> => {
  const response = await apiClient.get<RiskHeatmapResponse>(
    `${BASE_PATH}/risk-heatmap`,
    { params }
  );
  return response.data;
};

/**
 * Get partner rankings
 */
export const getPartnerRankings = async (
  params?: AnalyticsParams
): Promise<PartnerRankingsResponse> => {
  const response = await apiClient.get<PartnerRankingsResponse>(
    `${BASE_PATH}/partner-rankings`,
    { params }
  );
  return response.data;
};

/**
 * Get investment pipeline funnel
 */
export const getInvestmentPipeline = async (
  params?: AnalyticsParams
): Promise<InvestmentPipelineResponse> => {
  const response = await apiClient.get<InvestmentPipelineResponse>(
    `${BASE_PATH}/investment-pipeline`,
    { params }
  );
  return response.data;
};

/**
 * Get analytics dashboard summary
 */
export const getAnalyticsSummary = async (): Promise<AnalyticsSummary> => {
  const response = await apiClient.get<AnalyticsSummary>(`${BASE_PATH}/summary`);
  return response.data;
};