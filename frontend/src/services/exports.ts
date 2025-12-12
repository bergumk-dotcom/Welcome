/**
 * Exports Service
 * API calls for exporting data in various formats
 */

import apiClient from './api';

const BASE_PATH = '/api/v1/export';

/**
 * Export format types
 */
export type ExportFormat = 'csv' | 'excel' | 'json';

/**
 * Export mentions data
 */
export const exportMentions = async (
  format: ExportFormat = 'csv',
  filters?: Record<string, any>
): Promise<void> => {
  const response = await apiClient.post(
    `${BASE_PATH}/mentions`,
    filters,
    {
      params: { format },
      responseType: 'blob',
    }
  );

  downloadFile(response.data, `mentions_export.${format}`);
};

/**
 * Export risks data
 */
export const exportRisks = async (
  format: ExportFormat = 'csv',
  filters?: Record<string, any>
): Promise<void> => {
  const response = await apiClient.post(
    `${BASE_PATH}/risks`,
    filters,
    {
      params: { format },
      responseType: 'blob',
    }
  );

  downloadFile(response.data, `risks_export.${format}`);
};

/**
 * Export partners data
 */
export const exportPartners = async (
  format: ExportFormat = 'csv',
  filters?: Record<string, any>
): Promise<void> => {
  const response = await apiClient.post(
    `${BASE_PATH}/partners`,
    filters,
    {
      params: { format },
      responseType: 'blob',
    }
  );

  downloadFile(response.data, `partners_export.${format}`);
};

/**
 * Export investments data
 */
export const exportInvestments = async (
  format: ExportFormat = 'csv',
  filters?: Record<string, any>
): Promise<void> => {
  const response = await apiClient.post(
    `${BASE_PATH}/investments`,
    filters,
    {
      params: { format },
      responseType: 'blob',
    }
  );

  downloadFile(response.data, `investments_export.${format}`);
};

/**
 * Helper function to download a file
 */
const downloadFile = (data: Blob, filename: string): void => {
  const url = window.URL.createObjectURL(new Blob([data]));
  const link = document.createElement('a');
  link.href = url;
  link.setAttribute('download', filename);
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
};