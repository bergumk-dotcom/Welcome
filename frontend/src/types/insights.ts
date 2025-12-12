/**
 * Market Insights Types
 * Types for mentions, trends, and summary data from the insights API
 */

export interface SentimentScore {
  label: 'positive' | 'negative' | 'neutral';
  score: number;
  confidence: 'high' | 'medium' | 'low';
}

export interface MentionSource {
  platform: string;
  username: string;
  text: string;
  created_at: string;
  sentiment: SentimentScore;
}

export interface Mention {
  id: string;
  score: number;
  source: MentionSource;
}

export interface MentionsResponse {
  results: Mention[];
  total: number;
  took: number;
  max_score: number;
}

export interface MentionsSearchParams {
  query: string;
  platform?: string;
  sentiment?: 'positive' | 'negative' | 'neutral';
  date_range?: number;
  limit?: number;
  offset?: number;
}

export interface TrendData {
  date: string;
  positive: number;
  negative: number;
  neutral: number;
  total: number;
  avg_score: number;
}

export interface TrendsParams {
  days?: number;
  keyword?: string;
}

export interface KeywordCount {
  keyword: string;
  count: number;
}

export interface SentimentBreakdown {
  positive: number;
  negative: number;
  neutral: number;
}

export interface InsightsSummary {
  total_mentions: number;
  total_articles: number;
  sentiment_breakdown: SentimentBreakdown;
  top_keywords: KeywordCount[];
  recent_risks: number;
  active_partners: number;
  total_investments: number;
}