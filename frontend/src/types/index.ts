export interface MarketTrend {
  id: string;
  category: string;
  value: number;
  change: number;
  timestamp: Date;
}

export interface PartnerAlignment {
  id: string;
  partnerName: string;
  satisfactionScore: number;
  alignmentScore: number;
  engagementLevel: 'high' | 'medium' | 'low';
  trend: 'up' | 'down' | 'stable';
}

export interface SocialMention {
  id: string;
  platform: 'twitter' | 'linkedin' | 'facebook' | 'instagram' | 'reddit';
  content: string;
  author: string;
  sentiment: 'positive' | 'negative' | 'neutral';
  timestamp: Date;
  engagement: number;
  isInfluencer: boolean;
}

export interface CompetitorActivity {
  id: string;
  competitor: string;
  activity: string;
  platform: string;
  sentiment: 'positive' | 'negative' | 'neutral';
  mentions: number;
  timestamp: Date;
}

export interface Risk {
  id: string;
  title: string;
  description: string;
  severity: 'critical' | 'high' | 'medium' | 'low';
  category: 'compliance' | 'reputation' | 'operational' | 'ai-ethics' | 'regulatory';
  status: 'open' | 'in-progress' | 'resolved';
  assignedTo?: string;
  timestamp: Date;
}

export interface AIInvestment {
  id: string;
  technology: string;
  investmentAmount: number;
  roi: number;
  maturityLevel: 'emerging' | 'growing' | 'mature';
  competitor?: string;
  timestamp: Date;
}

export interface Notification {
  id: string;
  type: 'risk' | 'sentiment' | 'competitor' | 'threshold';
  priority: 'critical' | 'high' | 'medium' | 'low';
  title: string;
  message: string;
  timestamp: Date;
  read: boolean;
}

export interface SentimentData {
  date: string;
  positive: number;
  negative: number;
  neutral: number;
}

export interface TrendingTopic {
  topic: string;
  mentions: number;
  sentiment: 'positive' | 'negative' | 'neutral';
  change: number;
}