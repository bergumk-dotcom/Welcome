import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { useTrends, useSummary } from '@/hooks/use-insights';
import { Badge } from '@/components/ui/badge';
import { Heart, Frown, Meh, AlertTriangle, TrendingUp, TrendingDown } from 'lucide-react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, AreaChart, Area, PieChart, Pie, Cell } from 'recharts';
import { Skeleton } from '@/components/ui/skeleton';
import { Alert, AlertDescription } from '@/components/ui/alert';

export default function SentimentAnalysis() {
  const { data: trends, loading: trendsLoading, error: trendsError } = useTrends({ days: 30 });
  const { data: summary, loading: summaryLoading, error: summaryError } = useSummary();

  // Calculate percentages
  const total = summary?.sentiment_breakdown 
    ? summary.sentiment_breakdown.positive + summary.sentiment_breakdown.negative + summary.sentiment_breakdown.neutral
    : 0;
  const positivePercent = total > 0 ? Math.round((summary!.sentiment_breakdown.positive / total) * 100) : 0;
  const negativePercent = total > 0 ? Math.round((summary!.sentiment_breakdown.negative / total) * 100) : 0;
  const neutralPercent = total > 0 ? Math.round((summary!.sentiment_breakdown.neutral / total) * 100) : 0;

  const pieData = summary?.sentiment_breakdown ? [
    { name: 'Positive', value: summary.sentiment_breakdown.positive, color: '#28A745' },
    { name: 'Negative', value: summary.sentiment_breakdown.negative, color: '#DC3545' },
    { name: 'Neutral', value: summary.sentiment_breakdown.neutral, color: '#6C757D' }
  ] : [];

  // Show error state
  if (trendsError || summaryError) {
    return (
      <div className="space-y-6">
        <Alert variant="destructive">
          <AlertTriangle className="h-4 w-4" />
          <AlertDescription>
            Failed to load sentiment analysis data. Please try again later.
            {trendsError && <div className="text-xs mt-1">Trends: {trendsError.detail}</div>}
            {summaryError && <div className="text-xs mt-1">Summary: {summaryError.detail}</div>}
          </AlertDescription>
        </Alert>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Sentiment Analysis</h1>
        <p className="text-muted-foreground mt-1">
          AI-powered sentiment tracking and trend analysis
        </p>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Positive Sentiment</CardTitle>
            <Heart className="h-4 w-4 text-green-500" />
          </CardHeader>
          <CardContent>
            {summaryLoading ? (
              <Skeleton className="h-8 w-20" />
            ) : (
              <>
                <div className="text-2xl font-bold text-green-600">{positivePercent}%</div>
                <p className="text-xs text-muted-foreground mt-1">
                  {summary?.sentiment_breakdown.positive || 0} mentions
                </p>
              </>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Negative Sentiment</CardTitle>
            <Frown className="h-4 w-4 text-red-500" />
          </CardHeader>
          <CardContent>
            {summaryLoading ? (
              <Skeleton className="h-8 w-20" />
            ) : (
              <>
                <div className="text-2xl font-bold text-red-600">{negativePercent}%</div>
                <p className="text-xs text-muted-foreground mt-1">
                  {summary?.sentiment_breakdown.negative || 0} mentions
                </p>
              </>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Neutral Sentiment</CardTitle>
            <Meh className="h-4 w-4 text-gray-500" />
          </CardHeader>
          <CardContent>
            {summaryLoading ? (
              <Skeleton className="h-8 w-20" />
            ) : (
              <>
                <div className="text-2xl font-bold text-gray-600">{neutralPercent}%</div>
                <p className="text-xs text-muted-foreground mt-1">
                  {summary?.sentiment_breakdown.neutral || 0} mentions
                </p>
              </>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Sentiment Timeline (30 Days)</CardTitle>
            <CardDescription>Daily sentiment distribution</CardDescription>
          </CardHeader>
          <CardContent>
            {trendsLoading ? (
              <Skeleton className="h-[350px] w-full" />
            ) : trends && trends.length > 0 ? (
              <ResponsiveContainer width="100%" height={350}>
                <AreaChart data={trends}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                  <YAxis />
                  <Tooltip />
                  <Area type="monotone" dataKey="positive" stackId="1" stroke="#28A745" fill="#28A745" fillOpacity={0.6} name="Positive" />
                  <Area type="monotone" dataKey="neutral" stackId="1" stroke="#6C757D" fill="#6C757D" fillOpacity={0.6} name="Neutral" />
                  <Area type="monotone" dataKey="negative" stackId="1" stroke="#DC3545" fill="#DC3545" fillOpacity={0.6} name="Negative" />
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-[350px] flex items-center justify-center text-muted-foreground">
                No trend data available
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Current Sentiment Distribution</CardTitle>
            <CardDescription>Overall sentiment breakdown</CardDescription>
          </CardHeader>
          <CardContent>
            {summaryLoading ? (
              <Skeleton className="h-[350px] w-full" />
            ) : pieData.length > 0 ? (
              <ResponsiveContainer width="100%" height={350}>
                <PieChart>
                  <Pie
                    data={pieData}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, value }) => `${name}: ${value}`}
                    outerRadius={120}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {pieData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-[350px] flex items-center justify-center text-muted-foreground">
                No sentiment data available
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Top Keywords with Sentiment */}
      <Card>
        <CardHeader>
          <CardTitle>Top Keywords</CardTitle>
          <CardDescription>Most mentioned keywords</CardDescription>
        </CardHeader>
        <CardContent>
          {summaryLoading ? (
            <div className="space-y-4">
              {[1, 2, 3, 4, 5].map((i) => (
                <Skeleton key={i} className="h-16 w-full" />
              ))}
            </div>
          ) : summary?.top_keywords && summary.top_keywords.length > 0 ? (
            <div className="space-y-4">
              {summary.top_keywords.map((keyword, index) => (
                <div key={index} className="flex items-center justify-between p-4 border rounded-lg">
                  <div className="flex-1">
                    <h3 className="font-medium">{keyword.keyword}</h3>
                    <p className="text-sm text-muted-foreground">
                      {keyword.count.toLocaleString()} mentions
                    </p>
                  </div>
                  <Badge variant="secondary">{keyword.count}</Badge>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center text-muted-foreground py-8">
              No keyword data available
            </div>
          )}
        </CardContent>
      </Card>

      {/* Sentiment Velocity */}
      <Card>
        <CardHeader>
          <CardTitle>Sentiment Velocity</CardTitle>
          <CardDescription>Rate of sentiment change over time</CardDescription>
        </CardHeader>
        <CardContent>
          {trendsLoading ? (
            <Skeleton className="h-[300px] w-full" />
          ) : trends && trends.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={trends}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                <YAxis />
                <Tooltip />
                <Line type="monotone" dataKey="positive" stroke="#28A745" strokeWidth={2} name="Positive" />
                <Line type="monotone" dataKey="negative" stroke="#DC3545" strokeWidth={2} name="Negative" />
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-[300px] flex items-center justify-center text-muted-foreground">
              No velocity data available
            </div>
          )}
        </CardContent>
      </Card>

      {/* Sentiment Statistics */}
      <Card>
        <CardHeader>
          <CardTitle>Sentiment Statistics</CardTitle>
          <CardDescription>Detailed sentiment metrics</CardDescription>
        </CardHeader>
        <CardContent>
          {summaryLoading ? (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {[1, 2, 3].map((i) => (
                <Skeleton key={i} className="h-24 w-full" />
              ))}
            </div>
          ) : summary ? (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="p-4 border rounded-lg">
                <div className="flex items-center gap-2 mb-2">
                  <Heart className="h-5 w-5 text-green-500" />
                  <span className="font-medium">Positive Mentions</span>
                </div>
                <div className="text-3xl font-bold text-green-600">
                  {summary.sentiment_breakdown.positive}
                </div>
                <p className="text-sm text-muted-foreground mt-1">
                  {positivePercent}% of total mentions
                </p>
              </div>
              <div className="p-4 border rounded-lg">
                <div className="flex items-center gap-2 mb-2">
                  <Frown className="h-5 w-5 text-red-500" />
                  <span className="font-medium">Negative Mentions</span>
                </div>
                <div className="text-3xl font-bold text-red-600">
                  {summary.sentiment_breakdown.negative}
                </div>
                <p className="text-sm text-muted-foreground mt-1">
                  {negativePercent}% of total mentions
                </p>
              </div>
              <div className="p-4 border rounded-lg">
                <div className="flex items-center gap-2 mb-2">
                  <Meh className="h-5 w-5 text-gray-500" />
                  <span className="font-medium">Neutral Mentions</span>
                </div>
                <div className="text-3xl font-bold text-gray-600">
                  {summary.sentiment_breakdown.neutral}
                </div>
                <p className="text-sm text-muted-foreground mt-1">
                  {neutralPercent}% of total mentions
                </p>
              </div>
            </div>
          ) : (
            <div className="text-center text-muted-foreground py-8">
              No statistics available
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}