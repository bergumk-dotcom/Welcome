import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { useEffect, useState } from 'react';
import { generateSentimentTimeline, generateTrendingTopics } from '@/services/mockData';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, AreaChart, Area, PieChart, Pie, Cell } from 'recharts';
import { Badge } from '@/components/ui/badge';
import { TrendingUp, TrendingDown, Heart, Frown, Meh } from 'lucide-react';

export default function SentimentAnalysis() {
  const [sentimentData, setSentimentData] = useState<any[]>([]);
  const [trendingTopics, setTrendingTopics] = useState<any[]>([]);

  useEffect(() => {
    setSentimentData(generateSentimentTimeline());
    setTrendingTopics(generateTrendingTopics());
  }, []);

  const latestData = sentimentData[sentimentData.length - 1] || { positive: 0, negative: 0, neutral: 0 };
  const total = latestData.positive + latestData.negative + latestData.neutral;
  const positivePercent = total > 0 ? Math.round((latestData.positive / total) * 100) : 0;
  const negativePercent = total > 0 ? Math.round((latestData.negative / total) * 100) : 0;
  const neutralPercent = total > 0 ? Math.round((latestData.neutral / total) * 100) : 0;

  const pieData = [
    { name: 'Positive', value: latestData.positive, color: '#28A745' },
    { name: 'Negative', value: latestData.negative, color: '#DC3545' },
    { name: 'Neutral', value: latestData.neutral, color: '#6C757D' }
  ];

  const getSentimentIcon = (sentiment: string) => {
    switch (sentiment) {
      case 'positive': return <Heart className="h-4 w-4 text-green-500" />;
      case 'negative': return <Frown className="h-4 w-4 text-red-500" />;
      default: return <Meh className="h-4 w-4 text-gray-500" />;
    }
  };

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
            <div className="text-2xl font-bold text-green-600">{positivePercent}%</div>
            <p className="text-xs text-muted-foreground mt-1">
              <TrendingUp className="inline h-3 w-3 mr-1" />
              +3% from yesterday
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Negative Sentiment</CardTitle>
            <Frown className="h-4 w-4 text-red-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-red-600">{negativePercent}%</div>
            <p className="text-xs text-muted-foreground mt-1">
              <TrendingDown className="inline h-3 w-3 mr-1" />
              -2% from yesterday
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Neutral Sentiment</CardTitle>
            <Meh className="h-4 w-4 text-gray-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-gray-600">{neutralPercent}%</div>
            <p className="text-xs text-muted-foreground mt-1">Stable</p>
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
            <ResponsiveContainer width="100%" height={350}>
              <AreaChart data={sentimentData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                <YAxis />
                <Tooltip />
                <Area type="monotone" dataKey="positive" stackId="1" stroke="#28A745" fill="#28A745" fillOpacity={0.6} />
                <Area type="monotone" dataKey="neutral" stackId="1" stroke="#6C757D" fill="#6C757D" fillOpacity={0.6} />
                <Area type="monotone" dataKey="negative" stackId="1" stroke="#DC3545" fill="#DC3545" fillOpacity={0.6} />
              </AreaChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Current Sentiment Distribution</CardTitle>
            <CardDescription>Today's sentiment breakdown</CardDescription>
          </CardHeader>
          <CardContent>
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
          </CardContent>
        </Card>
      </div>

      {/* Trending Topics */}
      <Card>
        <CardHeader>
          <CardTitle>Trending Topics</CardTitle>
          <CardDescription>Topics with sentiment breakdown</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {trendingTopics.map((topic, index) => (
              <div key={index} className="flex items-center justify-between p-4 border rounded-lg">
                <div className="flex items-center gap-4 flex-1">
                  {getSentimentIcon(topic.sentiment)}
                  <div className="flex-1">
                    <h3 className="font-medium">{topic.topic}</h3>
                    <p className="text-sm text-muted-foreground">
                      {topic.mentions.toLocaleString()} mentions
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-4">
                  <Badge variant={topic.sentiment === 'positive' ? 'default' : topic.sentiment === 'negative' ? 'destructive' : 'secondary'}>
                    {topic.sentiment}
                  </Badge>
                  <Badge variant={topic.change > 0 ? 'default' : 'destructive'}>
                    {topic.change > 0 ? <TrendingUp className="h-3 w-3 mr-1" /> : <TrendingDown className="h-3 w-3 mr-1" />}
                    {Math.abs(topic.change)}%
                  </Badge>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Sentiment Velocity */}
      <Card>
        <CardHeader>
          <CardTitle>Sentiment Velocity</CardTitle>
          <CardDescription>Rate of sentiment change over time</CardDescription>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={sentimentData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" tick={{ fontSize: 12 }} />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="positive" stroke="#28A745" strokeWidth={2} />
              <Line type="monotone" dataKey="negative" stroke="#DC3545" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>
    </div>
  );
}