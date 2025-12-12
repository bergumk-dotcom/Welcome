/**
 * Partner Management Service
 * API calls for managing partners and their metrics
 */

import apiClient from './api';
import {
  Partner,
  PartnerCreate,
  PartnerUpdate,
  PartnersResponse,
  PartnersListParams,
  PartnerMetric,
  PartnerMetricCreate,
  PartnerMetricsParams,
} from '@/types/partners';

const BASE_PATH = '/api/v1/partners';

/**
 * Get all partners with pagination
 */
export const getPartners = async (
  params?: PartnersListParams
): Promise<PartnersResponse> => {
  const response = await apiClient.get<PartnersResponse>(BASE_PATH, { params });
  return response.data;
};

/**
 * Create a new partner
 */
export const createPartner = async (data: PartnerCreate): Promise<Partner> => {
  const response = await apiClient.post<Partner>(BASE_PATH, data);
  return response.data;
};

/**
 * Get specific partner by ID
 */
export const getPartner = async (partnerId: string): Promise<Partner> => {
  const response = await apiClient.get<Partner>(`${BASE_PATH}/${partnerId}`);
  return response.data;
};

/**
 * Update partner details
 */
export const updatePartner = async (
  partnerId: string,
  data: PartnerUpdate
): Promise<Partner> => {
  const response = await apiClient.patch<Partner>(`${BASE_PATH}/${partnerId}`, data);
  return response.data;
};

/**
 * Delete a partner
 */
export const deletePartner = async (partnerId: string): Promise<void> => {
  await apiClient.delete(`${BASE_PATH}/${partnerId}`);
};

/**
 * Get metrics history for a partner
 */
export const getPartnerMetrics = async (
  partnerId: string,
  params?: PartnerMetricsParams
): Promise<PartnerMetric[]> => {
  const response = await apiClient.get<PartnerMetric[]>(
    `${BASE_PATH}/${partnerId}/metrics`,
    { params }
  );
  return response.data;
};

/**
 * Add a new metric for a partner
 */
export const addPartnerMetric = async (
  partnerId: string,
  data: PartnerMetricCreate
): Promise<PartnerMetric> => {
  const response = await apiClient.post<PartnerMetric>(
    `${BASE_PATH}/${partnerId}/metrics`,
    data
  );
  return response.data;
};