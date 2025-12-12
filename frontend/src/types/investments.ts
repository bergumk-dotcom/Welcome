/**
 * AI Investments Types
 * Types for AI-identified investment opportunities
 */

export type InvestmentType = 'startup' | 'technology' | 'market' | 'partnership';

export interface Investment {
  id: string;
  opportunity_name: string;
  investment_type: InvestmentType;
  confidence_score: number;
  sector?: string;
  description?: string;
  estimated_value?: number;
  risk_factors?: string[];
  data_sources?: string[];
  identified_at: string;
  created_at: string;
  updated_at: string;
}

export interface InvestmentCreate {
  opportunity_name: string;
  investment_type: InvestmentType;
  confidence_score: number;
  sector?: string;
  description?: string;
  estimated_value?: number;
  risk_factors?: string[];
  data_sources?: string[];
  identified_at: string;
}

export interface InvestmentUpdate {
  opportunity_name?: string;
  investment_type?: InvestmentType;
  confidence_score?: number;
  sector?: string;
  description?: string;
  estimated_value?: number;
  risk_factors?: string[];
  data_sources?: string[];
}

export interface InvestmentsResponse {
  items: Investment[];
  total: number;
  skip: number;
  limit: number;
}

export interface InvestmentsListParams {
  skip?: number;
  limit?: number;
  investment_type?: InvestmentType;
  sector?: string;
  min_score?: number;
  days?: number;
}