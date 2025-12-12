/**
 * Market Insights Service
 * API calls for market insights, mentions, trends, and summary data
 */

import apiClient from './api';
import {
  MentionsResponse,
  MentionsSearchParams,
  TrendData,
  TrendsParams,
  InsightsSummary,
} from '@/types/insights';

const BASE_PATH = '/api/v1/insights';

/**
 * Search social mentions from Elasticsearch
 */
export const searchMentions = async (
  params: MentionsSearchParams
): Promise<MentionsResponse> => {
  const response = await apiClient.get<MentionsResponse>(`${BASE_PATH}/mentions`, {
    params,
  });
  return response.data;
};

/**
 * Get sentiment trends over time
 */
export const getTrends = async (params?: TrendsParams): Promise<TrendData[]> => {
  const response = await apiClient.get<TrendData[]>(`${BASE_PATH}/trends`, {
    params,
  });
  return response.data;
};

/**
 * Get dashboard summary with aggregated statistics
 */
export const getSummary = async (): Promise<InsightsSummary> => {
  const response = await apiClient.get<InsightsSummary>(`${BASE_PATH}/summary`);
  return response.data;
};