/**
 * Analytics Types
 * Type definitions for analytics and reporting data structures
 */

/**
 * Time period for analytics
 */
export type TimePeriod = 'day' | 'week' | 'month' | 'quarter' | 'year';

/**
 * Comparison type for trends
 */
export type ComparisonType = 'mom' | 'yoy' | 'wow';

/**
 * Historical trends data
 */
export interface HistoricalTrend {
  date: string;
  value: number;
  change_percent?: number;
  comparison_value?: number;
}

export interface HistoricalTrendsResponse {
  metric: string;
  period: TimePeriod;
  comparison?: ComparisonType;
  data: HistoricalTrend[];
  summary: {
    current: number;
    previous: number;
    change_percent: number;
    trend: 'up' | 'down' | 'stable';
  };
}

/**
 * Sentiment breakdown
 */
export interface SentimentBreakdown {
  sentiment: 'positive' | 'negative' | 'neutral';
  count: number;
  percentage: number;
  change_from_previous?: number;
}

export interface SentimentBreakdownResponse {
  period: TimePeriod;
  data: SentimentBreakdown[];
  total: number;
}

/**
 * Risk heatmap
 */
export interface RiskHeatmapCell {
  category: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  count: number;
  percentage: number;
}

export interface RiskHeatmapResponse {
  data: RiskHeatmapCell[];
  total_risks: number;
  period: TimePeriod;
}

/**
 * Partner rankings
 */
export interface PartnerRanking {
  partner_id: string;
  partner_name: string;
  score: number;
  rank: number;
  metrics: {
    alignment_score: number;
    sentiment_score: number;
    mention_count: number;
    risk_count: number;
  };
  change_from_previous?: number;
}

export interface PartnerRankingsResponse {
  period: TimePeriod;
  rankings: PartnerRanking[];
  total: number;
}

/**
 * Investment pipeline funnel
 */
export interface PipelineStage {
  stage: string;
  count: number;
  value: number;
  conversion_rate?: number;
}

export interface InvestmentPipelineResponse {
  stages: PipelineStage[];
  total_opportunities: number;
  total_value: number;
  period: TimePeriod;
}

/**
 * Analytics dashboard summary
 */
export interface AnalyticsSummary {
  overview: {
    total_mentions: number;
    total_risks: number;
    total_partners: number;
    total_investments: number;
    active_alerts: number;
  };
  trends: {
    mentions_trend: number;
    sentiment_trend: number;
    risk_trend: number;
    investment_trend: number;
  };
  top_keywords: Array<{
    keyword: string;
    count: number;
    sentiment: number;
  }>;
  recent_activity: Array<{
    type: string;
    description: string;
    timestamp: string;
  }>;
}

/**
 * Analytics query parameters
 */
export interface AnalyticsParams {
  period?: TimePeriod;
  start_date?: string;
  end_date?: string;
  comparison?: ComparisonType;
  metric?: string;
  limit?: number;
}