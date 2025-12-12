/**
 * AI Investments Service
 * API calls for managing AI-identified investment opportunities
 */

import apiClient from './api';
import {
  Investment,
  InvestmentCreate,
  InvestmentUpdate,
  InvestmentsResponse,
  InvestmentsListParams,
} from '@/types/investments';

const BASE_PATH = '/api/v1/investments';

/**
 * Get investment opportunities with filters
 */
export const getInvestments = async (
  params?: InvestmentsListParams
): Promise<InvestmentsResponse> => {
  const response = await apiClient.get<InvestmentsResponse>(BASE_PATH, { params });
  return response.data;
};

/**
 * Create a new investment opportunity
 */
export const createInvestment = async (
  data: InvestmentCreate
): Promise<Investment> => {
  const response = await apiClient.post<Investment>(BASE_PATH, data);
  return response.data;
};

/**
 * Get specific investment by ID
 */
export const getInvestment = async (investmentId: string): Promise<Investment> => {
  const response = await apiClient.get<Investment>(`${BASE_PATH}/${investmentId}`);
  return response.data;
};

/**
 * Update investment details
 */
export const updateInvestment = async (
  investmentId: string,
  data: InvestmentUpdate
): Promise<Investment> => {
  const response = await apiClient.patch<Investment>(
    `${BASE_PATH}/${investmentId}`,
    data
  );
  return response.data;
};

/**
 * Delete an investment opportunity
 */
export const deleteInvestment = async (investmentId: string): Promise<void> => {
  await apiClient.delete(`${BASE_PATH}/${investmentId}`);
};