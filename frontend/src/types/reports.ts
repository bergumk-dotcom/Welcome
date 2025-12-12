/**
 * Reports Types
 * Type definitions for report generation and management
 */

/**
 * Report types
 */
export type ReportType = 'risk_analysis' | 'partner_performance' | 'investment_opportunities' | 'executive_summary';

/**
 * Report status
 */
export type ReportStatus = 'pending' | 'processing' | 'completed' | 'failed';

/**
 * Report format
 */
export type ReportFormat = 'pdf' | 'excel' | 'csv';

/**
 * Report generation request
 */
export interface GenerateReportRequest {
  type: ReportType;
  format: ReportFormat;
  filters?: {
    start_date?: string;
    end_date?: string;
    partner_ids?: string[];
    risk_categories?: string[];
    investment_stages?: string[];
    include_charts?: boolean;
    include_raw_data?: boolean;
  };
  email_when_ready?: boolean;
}

/**
 * Report metadata
 */
export interface Report {
  id: string;
  type: ReportType;
  format: ReportFormat;
  status: ReportStatus;
  title: string;
  description?: string;
  filters: Record<string, any>;
  file_url?: string;
  file_size?: number;
  created_by: string;
  created_at: string;
  completed_at?: string;
  error_message?: string;
}

/**
 * Report list response
 */
export interface ReportListResponse {
  reports: Report[];
  total: number;
  page: number;
  page_size: number;
}

/**
 * Report generation response
 */
export interface GenerateReportResponse {
  report_id: string;
  status: ReportStatus;
  message: string;
  estimated_completion?: string;
}

/**
 * Report filters for listing
 */
export interface ReportListFilters {
  type?: ReportType;
  status?: ReportStatus;
  created_by?: string;
  start_date?: string;
  end_date?: string;
  page?: number;
  page_size?: number;
}

/**
 * Report template info
 */
export interface ReportTemplate {
  type: ReportType;
  name: string;
  description: string;
  available_formats: ReportFormat[];
  available_filters: string[];
  estimated_time: string;
}