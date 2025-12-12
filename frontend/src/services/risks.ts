/**
 * Risk Management Service
 * API calls for managing risks and compliance issues
 */

import apiClient from './api';
import {
  Risk,
  RiskUpdate,
  RisksResponse,
  RisksListParams,
  RiskStatistics,
} from '@/types/risks';

const BASE_PATH = '/api/v1/risks';

/**
 * Get risks with filters
 */
export const getRisks = async (params?: RisksListParams): Promise<RisksResponse> => {
  const response = await apiClient.get<RisksResponse>(BASE_PATH, { params });
  return response.data;
};

/**
 * Get aggregated risk statistics
 */
export const getRiskStatistics = async (): Promise<RiskStatistics> => {
  const response = await apiClient.get<RiskStatistics>(`${BASE_PATH}/stats`);
  return response.data;
};

/**
 * Get specific risk by ID
 */
export const getRisk = async (riskId: string): Promise<Risk> => {
  const response = await apiClient.get<Risk>(`${BASE_PATH}/${riskId}`);
  return response.data;
};

/**
 * Update risk status or mitigation details
 */
export const updateRisk = async (
  riskId: string,
  data: RiskUpdate
): Promise<Risk> => {
  const response = await apiClient.patch<Risk>(`${BASE_PATH}/${riskId}`, data);
  return response.data;
};

/**
 * Delete a risk
 */
export const deleteRisk = async (riskId: string): Promise<void> => {
  await apiClient.delete(`${BASE_PATH}/${riskId}`);
};