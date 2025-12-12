/**
 * Configuration Types
 * Types for keywords and alert rules
 */

export interface MonitoredKeyword {
  id: string;
  keyword: string;
  category?: string;
  priority?: number;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface KeywordCreate {
  keyword: string;
  category?: string;
  priority?: number;
  is_active?: boolean;
}

export type AlertRuleType = 'sentiment' | 'volume' | 'keyword' | 'risk';
export type AlertSeverity = 'low' | 'medium' | 'high' | 'critical';

export interface AlertRule {
  id: string;
  rule_name: string;
  rule_type: AlertRuleType;
  conditions: Record<string, any>;
  severity: AlertSeverity;
  description?: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface AlertRuleCreate {
  rule_name: string;
  rule_type: AlertRuleType;
  conditions: Record<string, any>;
  severity: AlertSeverity;
  description?: string;
  is_active?: boolean;
}

export interface AlertRuleUpdate {
  rule_name?: string;
  conditions?: Record<string, any>;
  severity?: AlertSeverity;
  description?: string;
  is_active?: boolean;
}