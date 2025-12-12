/**
 * Data Sources Service
 * API calls for data source management and monitoring
 */

import apiClient from './api';
import {
  DataSourceStatusResponse,
  DataSourceUsageResponse,
  RateLimitsResponse,
  ConnectionTestResult,
  CollectionStatus,
  CollectionHistoryResponse,
  TriggerCollectionRequest,
  TriggerCollectionResponse,
  DataSourceType,
  CollectionSource,
} from '@/types/data-sources';

const BASE_PATH = '/api/v1/data-sources';
const COLLECTION_PATH = '/api/v1/collection';

/**
 * Get status of all data sources
 */
export const getDataSourceStatus = async (): Promise<DataSourceStatusResponse> => {
  const response = await apiClient.get<DataSourceStatusResponse>(`${BASE_PATH}/status`);
  return response.data;
};

/**
 * Get API usage statistics
 */
export const getDataSourceUsage = async (): Promise<DataSourceUsageResponse> => {
  const response = await apiClient.get<DataSourceUsageResponse>(`${BASE_PATH}/usage`);
  return response.data;
};

/**
 * Get rate limit information
 */
export const getRateLimits = async (): Promise<RateLimitsResponse> => {
  const response = await apiClient.get<RateLimitsResponse>(`${BASE_PATH}/rate-limits`);
  return response.data;
};

/**
 * Test connection to a specific data source
 */
export const testDataSourceConnection = async (
  source: DataSourceType
): Promise<ConnectionTestResult> => {
  const response = await apiClient.post<ConnectionTestResult>(
    `${BASE_PATH}/${source}/test`
  );
  return response.data;
};

/**
 * Get current collection status
 */
export const getCollectionStatus = async (): Promise<CollectionStatus> => {
  const response = await apiClient.get<CollectionStatus>(`${COLLECTION_PATH}/status`);
  return response.data;
};

/**
 * Get collection history
 */
export const getCollectionHistory = async (
  page: number = 1,
  page_size: number = 20
): Promise<CollectionHistoryResponse> => {
  const response = await apiClient.get<CollectionHistoryResponse>(
    `${COLLECTION_PATH}/history`,
    {
      params: { page, page_size },
    }
  );
  return response.data;
};

/**
 * Trigger manual data collection
 */
export const triggerCollection = async (
  source: CollectionSource = 'all',
  force: boolean = false
): Promise<TriggerCollectionResponse> => {
  const response = await apiClient.post<TriggerCollectionResponse>(
    `${COLLECTION_PATH}/trigger`,
    null,
    {
      params: { source, force },
    }
  );
  return response.data;
};