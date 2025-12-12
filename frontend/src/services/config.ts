/**
 * Configuration Service
 * API calls for managing monitored keywords and alert rules
 */

import apiClient from './api';
import {
  MonitoredKeyword,
  KeywordCreate,
  AlertRule,
  AlertRuleCreate,
  AlertRuleUpdate,
} from '@/types/config';

const BASE_PATH = '/api/v1/config';

/**
 * Get all monitored keywords
 */
export const getKeywords = async (): Promise<MonitoredKeyword[]> => {
  const response = await apiClient.get<MonitoredKeyword[]>(`${BASE_PATH}/keywords`);
  return response.data;
};

/**
 * Add a new keyword to monitor
 */
export const addKeyword = async (data: KeywordCreate): Promise<MonitoredKeyword> => {
  const response = await apiClient.post<MonitoredKeyword>(
    `${BASE_PATH}/keywords`,
    data
  );
  return response.data;
};

/**
 * Remove a monitored keyword
 */
export const removeKeyword = async (keywordId: string): Promise<void> => {
  await apiClient.delete(`${BASE_PATH}/keywords/${keywordId}`);
};

/**
 * Get all alert rules
 */
export const getAlertRules = async (): Promise<AlertRule[]> => {
  const response = await apiClient.get<AlertRule[]>(`${BASE_PATH}/alert-rules`);
  return response.data;
};

/**
 * Create a new alert rule
 */
export const createAlertRule = async (data: AlertRuleCreate): Promise<AlertRule> => {
  const response = await apiClient.post<AlertRule>(`${BASE_PATH}/alert-rules`, data);
  return response.data;
};

/**
 * Update an alert rule
 */
export const updateAlertRule = async (
  ruleId: string,
  data: AlertRuleUpdate
): Promise<AlertRule> => {
  const response = await apiClient.patch<AlertRule>(
    `${BASE_PATH}/alert-rules/${ruleId}`,
    data
  );
  return response.data;
};

/**
 * Delete an alert rule
 */
export const deleteAlertRule = async (ruleId: string): Promise<void> => {
  await apiClient.delete(`${BASE_PATH}/alert-rules/${ruleId}`);
};