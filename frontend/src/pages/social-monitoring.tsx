import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { useEffect, useState } from 'react';
import { generateSocialMentions, generateCompetitorActivity } from '@/services/mockData';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { MessageSquare, TrendingUp, Users, Star } from 'lucide-react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from 'recharts';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';

export default function SocialMonitoring() {
  const [mentions, setMentions] = useState<any[]>([]);
  const [competitors, setCompetitors] = useState<any[]>([]);
  const [selectedPlatform, setSelectedPlatform] = useState('all');

  useEffect(() => {
    setMentions(generateSocialMentions());
    setCompetitors(generateCompetitorActivity());
  }, []);

  const filteredMentions = selectedPlatform === 'all' 
    ? mentions 
    : mentions.filter(m => m.platform === selectedPlatform);

  const platformCounts = mentions.reduce((acc, m) => {
    acc[m.platform] = (acc[m.platform] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);

  const platformData = Object.entries(platformCounts).map(([platform, count]) => ({
    platform,
    count
  }));

  const getSentimentColor = (sentiment: string) => {
    switch (sentiment) {
      case 'positive': return 'default';
      case 'negative': return 'destructive';
      default: return 'secondary';
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Social Media Monitoring</h1>
          <p className="text-muted-foreground mt-1">
            Track brand mentions and competitor activity across social platforms
          </p>
        </div>
        <Select value={selectedPlatform} onValueChange={setSelectedPlatform}>
          <SelectTrigger className="w-[180px]">
            <SelectValue placeholder="All Platforms" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All Platforms</SelectItem>
            <SelectItem value="twitter">Twitter/X</SelectItem>
            <SelectItem value="linkedin">LinkedIn</SelectItem>
            <SelectItem value="facebook">Facebook</SelectItem>
            <SelectItem value="instagram">Instagram</SelectItem>
            <SelectItem value="reddit">Reddit</SelectItem>
          </SelectContent>
        </Select>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Mentions</CardTitle>
            <MessageSquare className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{filteredMentions.length}</div>
            <p className="text-xs text-muted-foreground mt-1">
              <TrendingUp className="inline h-3 w-3 mr-1 text-green-500" />
              +15% from last week
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Influencer Mentions</CardTitle>
            <Star className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {filteredMentions.filter(m => m.isInfluencer).length}
            </div>
            <p className="text-xs text-muted-foreground mt-1">High-impact accounts</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Engagement</CardTitle>
            <Users className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {filteredMentions.reduce((acc, m) => acc + m.engagement, 0).toLocaleString()}
            </div>
            <p className="text-xs text-muted-foreground mt-1">Likes, shares, comments</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Positive Rate</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {Math.round((filteredMentions.filter(m => m.sentiment === 'positive').length / filteredMentions.length) * 100)}%
            </div>
            <p className="text-xs text-muted-foreground mt-1">Positive sentiment</p>
          </CardContent>
        </Card>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Mentions by Platform</CardTitle>
            <CardDescription>Distribution across social channels</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={platformData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="platform" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="#0066CC" />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Competitor Activity</CardTitle>
            <CardDescription>Recent competitor mentions</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {competitors.slice(0, 5).map((comp) => (
                <div key={comp.id} className="flex items-start gap-3 pb-3 border-b last:border-0">
                  <Badge variant={getSentimentColor(comp.sentiment)}>
                    {comp.sentiment}
                  </Badge>
                  <div className="flex-1">
                    <p className="text-sm font-medium">{comp.competitor}</p>
                    <p className="text-sm text-muted-foreground">{comp.activity}</p>
                    <p className="text-xs text-muted-foreground mt-1">
                      {comp.mentions} mentions • {comp.platform}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Mentions Feed */}
      <Card>
        <CardHeader>
          <CardTitle>Social Mentions Feed</CardTitle>
          <CardDescription>Real-time mentions across platforms</CardDescription>
        </CardHeader>
        <CardContent>
          <Tabs defaultValue="all">
            <TabsList>
              <TabsTrigger value="all">All</TabsTrigger>
              <TabsTrigger value="positive">Positive</TabsTrigger>
              <TabsTrigger value="negative">Negative</TabsTrigger>
              <TabsTrigger value="neutral">Neutral</TabsTrigger>
            </TabsList>
            <TabsContent value="all" className="space-y-4 mt-4">
              {filteredMentions.map((mention) => (
                <div key={mention.id} className="p-4 border rounded-lg">
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <Badge variant={getSentimentColor(mention.sentiment)}>
                        {mention.sentiment}
                      </Badge>
                      <Badge variant="outline">{mention.platform}</Badge>
                      {mention.isInfluencer && (
                        <Badge variant="secondary">
                          <Star className="h-3 w-3 mr-1" />
                          Influencer
                        </Badge>
                      )}
                    </div>
                    <span className="text-xs text-muted-foreground">
                      {new Date(mention.timestamp).toLocaleString()}
                    </span>
                  </div>
                  <p className="text-sm mb-2">{mention.content}</p>
                  <div className="flex items-center gap-4 text-xs text-muted-foreground">
                    <span>{mention.author}</span>
                    <span>•</span>
                    <span>{mention.engagement} engagements</span>
                  </div>
                </div>
              ))}
            </TabsContent>
            <TabsContent value="positive" className="space-y-4 mt-4">
              {filteredMentions.filter(m => m.sentiment === 'positive').map((mention) => (
                <div key={mention.id} className="p-4 border rounded-lg">
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <Badge variant="default">positive</Badge>
                      <Badge variant="outline">{mention.platform}</Badge>
                    </div>
                    <span className="text-xs text-muted-foreground">
                      {new Date(mention.timestamp).toLocaleString()}
                    </span>
                  </div>
                  <p className="text-sm mb-2">{mention.content}</p>
                  <div className="flex items-center gap-4 text-xs text-muted-foreground">
                    <span>{mention.author}</span>
                    <span>•</span>
                    <span>{mention.engagement} engagements</span>
                  </div>
                </div>
              ))}
            </TabsContent>
            <Tabs Content value="negative" className="space-y-4 mt-4">
              {filteredMentions.filter(m => m.sentiment === 'negative').map((mention) => (
                <div key={mention.id} className="p-4 border rounded-lg">
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <Badge variant="destructive">negative</Badge>
                      <Badge variant="outline">{mention.platform}</Badge>
                    </div>
                    <span className="text-xs text-muted-foreground">
                      {new Date(mention.timestamp).toLocaleString()}
                    </span>
                  </div>
                  <p className="text-sm mb-2">{mention.content}</p>
                  <div className="flex items-center gap-4 text-xs text-muted-foreground">
                    <span>{mention.author}</span>
                    <span>•</span>
                    <span>{mention.engagement} engagements</span>
                  </div>
                </div>
              ))}
            </TabsContent>
            <TabsContent value="neutral" className="space-y-4 mt-4">
              {filteredMentions.filter(m => m.sentiment === 'neutral').map((mention) => (
                <div key={mention.id} className="p-4 border rounded-lg">
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <Badge variant="secondary">neutral</Badge>
                      <Badge variant="outline">{mention.platform}</Badge>
                    </div>
                    <span className="text-xs text-muted-foreground">
                      {new Date(mention.timestamp).toLocaleString()}
                    </span>
                  </div>
                  <p className="text-sm mb-2">{mention.content}</p>
                  <div className="flex items-center gap-4 text-xs text-muted-foreground">
                    <span>{mention.author}</span>
                    <span>•</span>
                    <span>{mention.engagement} engagements</span>
                  </div>
                </div>
              ))}
            </TabsContent>
          </Tabs>
        </CardContent>
      </Card>
    </div>
  );
}