/**
 * Reports Service
 * API calls for report generation and management
 */

import apiClient from './api';
import {
  Report,
  ReportListResponse,
  GenerateReportRequest,
  GenerateReportResponse,
  ReportListFilters,
  ReportTemplate,
} from '@/types/reports';

const BASE_PATH = '/api/v1/reports';

/**
 * Get list of reports
 */
export const getReports = async (
  filters?: ReportListFilters
): Promise<ReportListResponse> => {
  const response = await apiClient.get<ReportListResponse>(BASE_PATH, {
    params: filters,
  });
  return response.data;
};

/**
 * Get specific report by ID
 */
export const getReport = async (reportId: string): Promise<Report> => {
  const response = await apiClient.get<Report>(`${BASE_PATH}/${reportId}`);
  return response.data;
};

/**
 * Generate a new report
 */
export const generateReport = async (
  data: GenerateReportRequest
): Promise<GenerateReportResponse> => {
  const response = await apiClient.post<GenerateReportResponse>(
    `${BASE_PATH}/generate`,
    data
  );
  return response.data;
};

/**
 * Download a completed report
 */
export const downloadReport = async (reportId: string): Promise<void> => {
  const response = await apiClient.get(`${BASE_PATH}/${reportId}/download`, {
    responseType: 'blob',
  });

  // Create download link
  const url = window.URL.createObjectURL(new Blob([response.data]));
  const link = document.createElement('a');
  link.href = url;
  
  // Extract filename from Content-Disposition header if available
  const contentDisposition = response.headers['content-disposition'];
  let filename = `report_${reportId}.pdf`;
  
  if (contentDisposition) {
    const filenameMatch = contentDisposition.match(/filename="?(.+)"?/);
    if (filenameMatch) {
      filename = filenameMatch[1];
    }
  }
  
  link.setAttribute('download', filename);
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
};

/**
 * Delete a report
 */
export const deleteReport = async (reportId: string): Promise<void> => {
  await apiClient.delete(`${BASE_PATH}/${reportId}`);
};

/**
 * Get available report templates
 */
export const getReportTemplates = async (): Promise<ReportTemplate[]> => {
  const response = await apiClient.get<ReportTemplate[]>(`${BASE_PATH}/templates`);
  return response.data;
};

/**
 * Check report status
 */
export const checkReportStatus = async (reportId: string): Promise<Report> => {
  const response = await apiClient.get<Report>(`${BASE_PATH}/${reportId}/status`);
  return response.data;
};