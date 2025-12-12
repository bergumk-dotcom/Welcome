/**
 * Risk Management Types
 * Types for risks and compliance issues
 */

export type RiskSeverity = 'low' | 'medium' | 'high' | 'critical';
export type RiskStatus = 'open' | 'investigating' | 'mitigating' | 'resolved' | 'false_positive';
export type RiskCategory = 'reputation' | 'compliance' | 'security' | 'operational';

export interface Risk {
  id: string;
  title: string;
  description: string;
  severity: RiskSeverity;
  status: RiskStatus;
  category: RiskCategory;
  detected_at: string;
  source_data?: Record<string, any>;
  mitigation_steps?: string;
  resolved_at?: string | null;
  created_at: string;
  updated_at: string;
}

export interface RiskUpdate {
  status?: RiskStatus;
  mitigation_steps?: string;
  resolved_at?: string | null;
}

export interface RisksResponse {
  items: Risk[];
  total: number;
  skip: number;
  limit: number;
}

export interface RisksListParams {
  skip?: number;
  limit?: number;
  severity?: RiskSeverity;
  status?: RiskStatus;
  days?: number;
}

export interface RiskStatistics {
  total: number;
  by_severity: {
    low: number;
    medium: number;
    high: number;
    critical: number;
  };
  by_status: {
    open: number;
    investigating: number;
    mitigating: number;
    resolved: number;
    false_positive: number;
  };
  by_category: {
    reputation: number;
    compliance: number;
    security: number;
    operational: number;
  };
  open_critical: number;
  open_high: number;
}