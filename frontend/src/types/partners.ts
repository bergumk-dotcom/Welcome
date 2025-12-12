/**
 * Partner Management Types
 * Types for partners and their metrics
 */

export interface Partner {
  id: string;
  name: string;
  alignment_score: number;
  last_audit: string;
  description?: string;
  contact_email?: string;
  contact_name?: string;
  created_at: string;
  updated_at: string;
}

export interface PartnerCreate {
  name: string;
  alignment_score: number;
  description?: string;
  contact_email?: string;
  contact_name?: string;
  last_audit?: string;
}

export interface PartnerUpdate {
  alignment_score?: number;
  description?: string;
  contact_email?: string;
  contact_name?: string;
  last_audit?: string;
}

export interface PartnersResponse {
  items: Partner[];
  total: number;
  skip: number;
  limit: number;
}

export interface PartnersListParams {
  skip?: number;
  limit?: number;
}

export interface PartnerMetric {
  id: string;
  partner_id: string;
  metric_name: string;
  metric_value: number;
  recorded_at: string;
  notes?: string;
  created_at: string;
}

export interface PartnerMetricCreate {
  metric_name: string;
  metric_value: number;
  recorded_at: string;
  notes?: string;
}

export interface PartnerMetricsParams {
  limit?: number;
}