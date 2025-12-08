import { 
  MarketTrend, 
  PartnerAlignment, 
  SocialMention, 
  CompetitorActivity, 
  Risk, 
  AIInvestment,
  Notification,
  SentimentData,
  TrendingTopic
} from '@/types';

// Market Trends Mock Data
export const generateMarketTrends = (): MarketTrend[] => {
  const categories = ['Cloud Computing', 'AI/ML', 'Cybersecurity', 'IoT', 'Blockchain'];
  return categories.map((category, index) => ({
    id: `trend-${index}`,
    category,
    value: Math.floor(Math.random() * 100) + 50,
    change: Math.floor(Math.random() * 30) - 10,
    timestamp: new Date()
  }));
};

// Partner Alignment Mock Data
export const generatePartnerAlignments = (): PartnerAlignment[] => {
  const partners = ['TechCorp', 'InnovateLabs', 'DataSystems', 'CloudPartners', 'AIVentures'];
  const engagementLevels: ('high' | 'medium' | 'low')[] = ['high', 'medium', 'low'];
  const trends: ('up' | 'down' | 'stable')[] = ['up', 'down', 'stable'];
  
  return partners.map((partner, index) => ({
    id: `partner-${index}`,
    partnerName: partner,
    satisfactionScore: Math.floor(Math.random() * 30) + 70,
    alignmentScore: Math.floor(Math.random() * 30) + 65,
    engagementLevel: engagementLevels[Math.floor(Math.random() * engagementLevels.length)],
    trend: trends[Math.floor(Math.random() * trends.length)]
  }));
};

// Social Mentions Mock Data
export const generateSocialMentions = (): SocialMention[] => {
  const platforms: ('twitter' | 'linkedin' | 'facebook' | 'instagram' | 'reddit')[] = 
    ['twitter', 'linkedin', 'facebook', 'instagram', 'reddit'];
  const sentiments: ('positive' | 'negative' | 'neutral')[] = ['positive', 'negative', 'neutral'];
  const contents = [
    'Great product launch! Really impressed with the new features.',
    'Having some issues with the latest update. Support needed.',
    'Interesting approach to solving this problem.',
    'Best solution in the market right now!',
    'Could use some improvements in the UI department.',
    'Excellent customer service experience.',
    'Not sure about the pricing model.',
    'Revolutionary technology!',
    'Needs better documentation.',
    'Highly recommend this to everyone!'
  ];
  
  return Array.from({ length: 20 }, (_, index) => ({
    id: `mention-${index}`,
    platform: platforms[Math.floor(Math.random() * platforms.length)],
    content: contents[Math.floor(Math.random() * contents.length)],
    author: `@user${Math.floor(Math.random() * 1000)}`,
    sentiment: sentiments[Math.floor(Math.random() * sentiments.length)],
    timestamp: new Date(Date.now() - Math.random() * 7 * 24 * 60 * 60 * 1000),
    engagement: Math.floor(Math.random() * 500),
    isInfluencer: Math.random() > 0.8
  }));
};

// Competitor Activity Mock Data
export const generateCompetitorActivity = (): CompetitorActivity[] => {
  const competitors = ['CompetitorA', 'CompetitorB', 'CompetitorC'];
  const activities = [
    'Launched new product feature',
    'Announced partnership',
    'Released quarterly results',
    'Started marketing campaign',
    'Expanded to new market'
  ];
  const sentiments: ('positive' | 'negative' | 'neutral')[] = ['positive', 'negative', 'neutral'];
  
  return Array.from({ length: 10 }, (_, index) => ({
    id: `competitor-${index}`,
    competitor: competitors[Math.floor(Math.random() * competitors.length)],
    activity: activities[Math.floor(Math.random() * activities.length)],
    platform: 'LinkedIn',
    sentiment: sentiments[Math.floor(Math.random() * sentiments.length)],
    mentions: Math.floor(Math.random() * 1000) + 100,
    timestamp: new Date(Date.now() - Math.random() * 7 * 24 * 60 * 60 * 1000)
  }));
};

// Risk Mock Data
export const generateRisks = (): Risk[] => {
  const severities: ('critical' | 'high' | 'medium' | 'low')[] = ['critical', 'high', 'medium', 'low'];
  const categories: ('compliance' | 'reputation' | 'operational' | 'ai-ethics' | 'regulatory')[] = 
    ['compliance', 'reputation', 'operational', 'ai-ethics', 'regulatory'];
  const statuses: ('open' | 'in-progress' | 'resolved')[] = ['open', 'in-progress', 'resolved'];
  const risks = [
    { title: 'GDPR Compliance Issue', description: 'Data retention policy needs review' },
    { title: 'Negative Sentiment Spike', description: 'Unusual increase in negative mentions' },
    { title: 'AI Bias Detected', description: 'Model showing bias in predictions' },
    { title: 'Security Vulnerability', description: 'Potential data exposure risk' },
    { title: 'Regulatory Change', description: 'New regulations affecting operations' }
  ];
  
  return risks.map((risk, index) => ({
    id: `risk-${index}`,
    title: risk.title,
    description: risk.description,
    severity: severities[Math.floor(Math.random() * severities.length)],
    category: categories[Math.floor(Math.random() * categories.length)],
    status: statuses[Math.floor(Math.random() * statuses.length)],
    assignedTo: Math.random() > 0.5 ? 'Product Owner' : undefined,
    timestamp: new Date(Date.now() - Math.random() * 7 * 24 * 60 * 60 * 1000)
  }));
};

// AI Investment Mock Data
export const generateAIInvestments = (): AIInvestment[] => {
  const technologies = [
    'Natural Language Processing',
    'Computer Vision',
    'Predictive Analytics',
    'Robotic Process Automation',
    'Machine Learning Platform'
  ];
  const maturityLevels: ('emerging' | 'growing' | 'mature')[] = ['emerging', 'growing', 'mature'];
  
  return technologies.map((tech, index) => ({
    id: `ai-${index}`,
    technology: tech,
    investmentAmount: Math.floor(Math.random() * 5000000) + 500000,
    roi: Math.floor(Math.random() * 200) + 50,
    maturityLevel: maturityLevels[Math.floor(Math.random() * maturityLevels.length)],
    competitor: Math.random() > 0.5 ? 'CompetitorA' : undefined,
    timestamp: new Date()
  }));
};

// Notifications Mock Data
export const generateNotifications = (): Notification[] => {
  const types: ('risk' | 'sentiment' | 'competitor' | 'threshold')[] = 
    ['risk', 'sentiment', 'competitor', 'threshold'];
  const priorities: ('critical' | 'high' | 'medium' | 'low')[] = ['critical', 'high', 'medium', 'low'];
  const notifications = [
    { title: 'Critical Risk Alert', message: 'New compliance risk detected' },
    { title: 'Sentiment Spike', message: 'Negative sentiment increased by 45%' },
    { title: 'Competitor Activity', message: 'CompetitorA launched new feature' },
    { title: 'Threshold Exceeded', message: 'Mention volume exceeded threshold' },
    { title: 'New Risk Identified', message: 'AI ethics concern flagged' }
  ];
  
  return notifications.map((notif, index) => ({
    id: `notif-${index}`,
    type: types[Math.floor(Math.random() * types.length)],
    priority: priorities[Math.floor(Math.random() * priorities.length)],
    title: notif.title,
    message: notif.message,
    timestamp: new Date(Date.now() - Math.random() * 24 * 60 * 60 * 1000),
    read: Math.random() > 0.5
  }));
};

// Sentiment Timeline Data
export const generateSentimentTimeline = (): SentimentData[] => {
  const days = 30;
  return Array.from({ length: days }, (_, index) => {
    const date = new Date();
    date.setDate(date.getDate() - (days - index));
    return {
      date: date.toISOString().split('T')[0],
      positive: Math.floor(Math.random() * 100) + 50,
      negative: Math.floor(Math.random() * 50) + 10,
      neutral: Math.floor(Math.random() * 80) + 30
    };
  });
};

// Trending Topics
export const generateTrendingTopics = (): TrendingTopic[] => {
  const topics = [
    'Product Launch',
    'Customer Support',
    'New Features',
    'Pricing',
    'User Experience',
    'Integration',
    'Performance',
    'Security'
  ];
  const sentiments: ('positive' | 'negative' | 'neutral')[] = ['positive', 'negative', 'neutral'];
  
  return topics.map(topic => ({
    topic,
    mentions: Math.floor(Math.random() * 1000) + 100,
    sentiment: sentiments[Math.floor(Math.random() * sentiments.length)],
    change: Math.floor(Math.random() * 100) - 30
  }));
};