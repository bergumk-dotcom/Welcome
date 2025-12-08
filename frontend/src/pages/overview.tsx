import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { TrendingUp, TrendingDown, AlertTriangle, Users, MessageSquare, Heart } from 'lucide-react';
import { useEffect, useState } from 'react';
import { 
  generateMarketTrends, 
  generateSocialMentions, 
  generateRisks,
  generateSentimentTimeline 
} from '@/services/mockData';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from 'recharts';
import { Badge } from '@/components/ui/badge';

export default function Overview() {
  const [marketTrends, setMarketTrends] = useState<any[]>([]);
  const [mentions, setMentions] = useState<any[]>([]);
  const [risks, setRisks] = useState<any[]>([]);
  const [sentimentData, setSentimentData] = useState<any[]>([]);

  useEffect(() => {
    setMarketTrends(generateMarketTrends());
    setMentions(generateSocialMentions());
    setRisks(generateRisks());
    setSentimentData(generateSentimentTimeline());
  }, []);

  const criticalRisks = risks.filter(r => r.severity === 'critical').length;
  const totalMentions = mentions.length;
  const positiveSentiment = mentions.filter(m => m.sentiment === 'positive').length;
  const sentimentPercentage = totalMentions > 0 ? Math.round((positiveSentiment / totalMentions) * 100) : 0;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Dashboard Overview</h1>
        <p className="text-muted-foreground mt-1">
          Real-time market intelligence and social monitoring
        </p>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Social Mentions</CardTitle>
            <MessageSquare className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{totalMentions}</div>
            <p className="text-xs text-muted-foreground flex items-center mt-1">
              <TrendingUp className="h-3 w-3 mr-1 text-green-500" />
              +12% from last week
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Positive Sentiment</CardTitle>
            <Heart className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{sentimentPercentage}%</div>
            <p className="text-xs text-muted-foreground flex items-center mt-1">
              <TrendingUp className="h-3 w-3 mr-1 text-green-500" />
              +5% from yesterday
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Critical Risks</CardTitle>
            <AlertTriangle className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{criticalRisks}</div>
            <p className="text-xs text-muted-foreground flex items-center mt-1">
              <TrendingDown className="h-3 w-3 mr-1 text-red-500" />
              Requires immediate attention
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Active Partners</CardTitle>
            <Users className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">5</div>
            <p className="text-xs text-muted-foreground flex items-center mt-1">
              All partners aligned
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Sentiment Trends (30 Days)</CardTitle>
            <CardDescription>Daily sentiment distribution</CardDescription>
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
                <Line type="monotone" dataKey="neutral" stroke="#6C757D" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Market Trends</CardTitle>
            <CardDescription>Current market segment performance</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={marketTrends}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="category" tick={{ fontSize: 12 }} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill="#0066CC" />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* Recent Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Recent Social Mentions</CardTitle>
            <CardDescription>Latest mentions across platforms</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {mentions.slice(0, 5).map((mention) => (
                <div key={mention.id} className="flex items-start gap-3 pb-3 border-b last:border-0">
                  <Badge variant={
                    mention.sentiment === 'positive' ? 'default' : 
                    mention.sentiment === 'negative' ? 'destructive' : 
                    'secondary'
                  }>
                    {mention.sentiment}
                  </Badge>
                  <div className="flex-1">
                    <p className="text-sm">{mention.content}</p>
                    <p className="text-xs text-muted-foreground mt-1">
                      {mention.author} • {mention.platform} • {mention.engagement} engagements
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Active Risks</CardTitle>
            <CardDescription>Risks requiring attention</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {risks.slice(0, 5).map((risk) => (
                <div key={risk.id} className="flex items-start gap-3 pb-3 border-b last:border-0">
                  <Badge variant={
                    risk.severity === 'critical' ? 'destructive' : 
                    risk.severity === 'high' ? 'destructive' : 
                    risk.severity === 'medium' ? 'default' : 
                    'secondary'
                  }>
                    {risk.severity}
                  </Badge>
                  <div className="flex-1">
                    <p className="text-sm font-medium">{risk.title}</p>
                    <p className="text-xs text-muted-foreground mt-1">{risk.description}</p>
                    <p className="text-xs text-muted-foreground mt-1">
                      {risk.category} • {risk.status}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}