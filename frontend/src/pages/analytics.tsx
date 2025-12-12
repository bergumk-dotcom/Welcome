/**
 * Analytics Dashboard Page
 * Historical trends, sentiment breakdown, risk heatmap, partner rankings, and investment pipeline
 */

import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import * as analyticsService from '@/services/analytics';
import { TimePeriod, ComparisonType } from '@/types/analytics';
import {
  TrendingUp,
  TrendingDown,
  Minus,
  BarChart3,
  PieChart,
  Activity,
  Target,
} from 'lucide-react';
import { Badge } from '@/components/ui/badge';

const AnalyticsDashboard = () => {
  const [period, setPeriod] = useState<TimePeriod>('month');
  const [comparison, setComparison] = useState<ComparisonType>('mom');

  // Fetch analytics summary
  const { data: summary, isLoading: summaryLoading } = useQuery({
    queryKey: ['analytics', 'summary'],
    queryFn: analyticsService.getAnalyticsSummary,
  });

  // Fetch sentiment breakdown
  const { data: sentimentData, isLoading: sentimentLoading } = useQuery({
    queryKey: ['analytics', 'sentiment', period],
    queryFn: () => analyticsService.getSentimentBreakdown({ period }),
  });

  // Fetch risk heatmap
  const { data: riskHeatmap, isLoading: riskLoading } = useQuery({
    queryKey: ['analytics', 'risk-heatmap', period],
    queryFn: () => analyticsService.getRiskHeatmap({ period }),
  });

  // Fetch partner rankings
  const { data: partnerRankings, isLoading: partnersLoading } = useQuery({
    queryKey: ['analytics', 'partner-rankings', period],
    queryFn: () => analyticsService.getPartnerRankings({ period, limit: 10 }),
  });

  // Fetch investment pipeline
  const { data: pipeline, isLoading: pipelineLoading } = useQuery({
    queryKey: ['analytics', 'investment-pipeline', period],
    queryFn: () => analyticsService.getInvestmentPipeline({ period }),
  });

  const getTrendIcon = (trend: number) => {
    if (trend > 0) return <TrendingUp className="h-4 w-4 text-green-500" />;
    if (trend < 0) return <TrendingDown className="h-4 w-4 text-red-500" />;
    return <Minus className="h-4 w-4 text-gray-500" />;
  };

  const getSentimentColor = (sentiment: string) => {
    switch (sentiment) {
      case 'positive':
        return 'bg-green-500';
      case 'negative':
        return 'bg-red-500';
      default:
        return 'bg-gray-500';
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical':
        return 'bg-red-600';
      case 'high':
        return 'bg-orange-500';
      case 'medium':
        return 'bg-yellow-500';
      case 'low':
        return 'bg-blue-500';
      default:
        return 'bg-gray-500';
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Analytics Dashboard</h1>
          <p className="text-muted-foreground">
            Comprehensive insights and trends analysis
          </p>
        </div>
        <div className="flex gap-2">
          <Select value={period} onValueChange={(value) => setPeriod(value as TimePeriod)}>
            <SelectTrigger className="w-[140px]">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="day">Daily</SelectItem>
              <SelectItem value="week">Weekly</SelectItem>
              <SelectItem value="month">Monthly</SelectItem>
              <SelectItem value="quarter">Quarterly</SelectItem>
              <SelectItem value="year">Yearly</SelectItem>
            </SelectContent>
          </Select>
        </div>
      </div>

      {/* Overview Cards */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Mentions</CardTitle>
            <Activity className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {summaryLoading ? '...' : summary?.overview.total_mentions.toLocaleString() || 0}
            </div>
            <div className="flex items-center gap-1 text-xs text-muted-foreground">
              {getTrendIcon(summary?.trends.mentions_trend || 0)}
              <span>
                {Math.abs(summary?.trends.mentions_trend || 0).toFixed(1)}% from last period
              </span>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Avg Sentiment</CardTitle>
            <PieChart className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {summaryLoading ? '...' : (summary?.trends.sentiment_trend || 0).toFixed(1)}
            </div>
            <div className="flex items-center gap-1 text-xs text-muted-foreground">
              {getTrendIcon(summary?.trends.sentiment_trend || 0)}
              <span>Sentiment score</span>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Active Risks</CardTitle>
            <BarChart3 className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {summaryLoading ? '...' : summary?.overview.total_risks || 0}
            </div>
            <div className="flex items-center gap-1 text-xs text-muted-foreground">
              {getTrendIcon(summary?.trends.risk_trend || 0)}
              <span>
                {Math.abs(summary?.trends.risk_trend || 0).toFixed(1)}% from last period
              </span>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Investments</CardTitle>
            <Target className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {summaryLoading ? '...' : summary?.overview.total_investments || 0}
            </div>
            <div className="flex items-center gap-1 text-xs text-muted-foreground">
              {getTrendIcon(summary?.trends.investment_trend || 0)}
              <span>
                {Math.abs(summary?.trends.investment_trend || 0).toFixed(1)}% from last period
              </span>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Detailed Analytics */}
      <Tabs defaultValue="sentiment" className="space-y-4">
        <TabsList>
          <TabsTrigger value="sentiment">Sentiment</TabsTrigger>
          <TabsTrigger value="risks">Risk Heatmap</TabsTrigger>
          <TabsTrigger value="partners">Partner Rankings</TabsTrigger>
          <TabsTrigger value="pipeline">Investment Pipeline</TabsTrigger>
        </TabsList>

        {/* Sentiment Breakdown */}
        <TabsContent value="sentiment" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Sentiment Breakdown</CardTitle>
              <CardDescription>
                Distribution of sentiment across all mentions
              </CardDescription>
            </CardHeader>
            <CardContent>
              {sentimentLoading ? (
                <div className="text-center py-8">Loading sentiment data...</div>
              ) : (
                <div className="space-y-4">
                  {sentimentData?.data.map((item) => (
                    <div key={item.sentiment} className="space-y-2">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-2">
                          <div className={`w-3 h-3 rounded-full ${getSentimentColor(item.sentiment)}`} />
                          <span className="font-medium capitalize">{item.sentiment}</span>
                        </div>
                        <div className="flex items-center gap-2">
                          <span className="text-sm text-muted-foreground">
                            {item.count.toLocaleString()} ({item.percentage.toFixed(1)}%)
                          </span>
                          {item.change_from_previous !== undefined && (
                            <Badge variant={item.change_from_previous > 0 ? 'default' : 'secondary'}>
                              {item.change_from_previous > 0 ? '+' : ''}
                              {item.change_from_previous.toFixed(1)}%
                            </Badge>
                          )}
                        </div>
                      </div>
                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <div
                          className={`h-2 rounded-full ${getSentimentColor(item.sentiment)}`}
                          style={{ width: `${item.percentage}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        {/* Risk Heatmap */}
        <TabsContent value="risks" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Risk Heatmap</CardTitle>
              <CardDescription>
                Risk distribution by category and severity
              </CardDescription>
            </CardHeader>
            <CardContent>
              {riskLoading ? (
                <div className="text-center py-8">Loading risk data...</div>
              ) : (
                <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
                  {riskHeatmap?.data.map((item) => (
                    <Card key={`${item.category}-${item.severity}`}>
                      <CardContent className="pt-6">
                        <div className="space-y-2">
                          <div className="flex items-center justify-between">
                            <span className="font-medium">{item.category}</span>
                            <Badge className={getSeverityColor(item.severity)}>
                              {item.severity}
                            </Badge>
                          </div>
                          <div className="text-2xl font-bold">{item.count}</div>
                          <div className="text-sm text-muted-foreground">
                            {item.percentage.toFixed(1)}% of total risks
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        {/* Partner Rankings */}
        <TabsContent value="partners" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Partner Rankings</CardTitle>
              <CardDescription>
                Top performing partners by alignment score
              </CardDescription>
            </CardHeader>
            <CardContent>
              {partnersLoading ? (
                <div className="text-center py-8">Loading partner data...</div>
              ) : (
                <div className="space-y-4">
                  {partnerRankings?.rankings.map((partner) => (
                    <div key={partner.partner_id} className="flex items-center justify-between p-4 border rounded-lg">
                      <div className="flex items-center gap-4">
                        <div className="text-2xl font-bold text-muted-foreground">
                          #{partner.rank}
                        </div>
                        <div>
                          <div className="font-medium">{partner.partner_name}</div>
                          <div className="text-sm text-muted-foreground">
                            Score: {partner.score.toFixed(2)}
                          </div>
                        </div>
                      </div>
                      <div className="flex gap-4 text-sm">
                        <div className="text-center">
                          <div className="text-muted-foreground">Alignment</div>
                          <div className="font-medium">{partner.metrics.alignment_score.toFixed(1)}</div>
                        </div>
                        <div className="text-center">
                          <div className="text-muted-foreground">Sentiment</div>
                          <div className="font-medium">{partner.metrics.sentiment_score.toFixed(1)}</div>
                        </div>
                        <div className="text-center">
                          <div className="text-muted-foreground">Mentions</div>
                          <div className="font-medium">{partner.metrics.mention_count}</div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        {/* Investment Pipeline */}
        <TabsContent value="pipeline" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Investment Pipeline</CardTitle>
              <CardDescription>
                Funnel view of investment opportunities
              </CardDescription>
            </CardHeader>
            <CardContent>
              {pipelineLoading ? (
                <div className="text-center py-8">Loading pipeline data...</div>
              ) : (
                <div className="space-y-4">
                  {pipeline?.stages.map((stage, index) => (
                    <div key={stage.stage} className="space-y-2">
                      <div className="flex items-center justify-between">
                        <span className="font-medium">{stage.stage}</span>
                        <div className="flex items-center gap-4">
                          <span className="text-sm text-muted-foreground">
                            {stage.count} opportunities
                          </span>
                          <span className="font-medium">
                            ${(stage.value / 1000000).toFixed(1)}M
                          </span>
                          {stage.conversion_rate !== undefined && (
                            <Badge variant="outline">
                              {stage.conversion_rate.toFixed(1)}% conversion
                            </Badge>
                          )}
                        </div>
                      </div>
                      <div className="w-full bg-gray-200 rounded-full h-3">
                        <div
                          className="bg-blue-500 h-3 rounded-full"
                          style={{
                            width: `${(stage.count / (pipeline?.total_opportunities || 1)) * 100}%`,
                          }}
                        />
                      </div>
                    </div>
                  ))}
                  <div className="pt-4 border-t">
                    <div className="flex items-center justify-between text-lg font-bold">
                      <span>Total Pipeline</span>
                      <span>${(pipeline?.total_value || 0 / 1000000).toFixed(1)}M</span>
                    </div>
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
};

export default AnalyticsDashboard;