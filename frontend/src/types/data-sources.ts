/**
 * Data Sources Types
 * Type definitions for data source management and monitoring
 */

/**
 * Data source types
 */
export type DataSourceType = 'newsapi' | 'reddit' | 'twitter';

/**
 * Data source status
 */
export type DataSourceStatus = 'active' | 'inactive' | 'error' | 'rate_limited';

/**
 * Collection source types
 */
export type CollectionSource = 'social' | 'news' | 'all';

/**
 * Data source information
 */
export interface DataSource {
  name: DataSourceType;
  status: DataSourceStatus;
  is_configured: boolean;
  last_successful_fetch?: string;
  last_error?: string;
  error_count: number;
  total_fetches: number;
  success_rate: number;
}

/**
 * Data source status response
 */
export interface DataSourceStatusResponse {
  sources: DataSource[];
  overall_health: 'healthy' | 'degraded' | 'critical';
  last_updated: string;
}

/**
 * API usage statistics
 */
export interface ApiUsageStats {
  source: DataSourceType;
  period: 'hour' | 'day' | 'month';
  requests_made: number;
  requests_limit: number;
  usage_percentage: number;
  reset_time?: string;
  cost?: number;
}

/**
 * Data source usage response
 */
export interface DataSourceUsageResponse {
  usage: ApiUsageStats[];
  total_requests: number;
  total_cost: number;
}

/**
 * Rate limit information
 */
export interface RateLimitInfo {
  source: DataSourceType;
  endpoint?: string;
  limit: number;
  remaining: number;
  reset_time: string;
  is_limited: boolean;
}

/**
 * Rate limits response
 */
export interface RateLimitsResponse {
  limits: RateLimitInfo[];
  any_limited: boolean;
}

/**
 * Connection test result
 */
export interface ConnectionTestResult {
  source: DataSourceType;
  success: boolean;
  response_time_ms: number;
  message: string;
  error?: string;
  tested_at: string;
}

/**
 * Collection status
 */
export interface CollectionStatus {
  is_running: boolean;
  current_source?: CollectionSource;
  started_at?: string;
  progress?: {
    total: number;
    completed: number;
    percentage: number;
  };
  last_run?: {
    source: CollectionSource;
    started_at: string;
    completed_at: string;
    items_collected: number;
    errors: number;
  };
}

/**
 * Collection history entry
 */
export interface CollectionHistoryEntry {
  id: string;
  source: CollectionSource;
  started_at: string;
  completed_at: string;
  duration_seconds: number;
  items_collected: number;
  errors: number;
  status: 'success' | 'partial' | 'failed';
}

/**
 * Collection history response
 */
export interface CollectionHistoryResponse {
  history: CollectionHistoryEntry[];
  total: number;
  page: number;
  page_size: number;
}

/**
 * Trigger collection request
 */
export interface TriggerCollectionRequest {
  source: CollectionSource;
  force?: boolean;
}

/**
 * Trigger collection response
 */
export interface TriggerCollectionResponse {
  message: string;
  task_id: string;
  estimated_duration?: string;
}