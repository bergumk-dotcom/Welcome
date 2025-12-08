import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { useEffect, useState } from 'react';
import { generatePartnerAlignments } from '@/services/mockData';
import { Progress } from '@/components/ui/progress';
import { Badge } from '@/components/ui/badge';
import { TrendingUp, TrendingDown, Minus, Users } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar } from 'recharts';

export default function PartnerAlignment() {
  const [partners, setPartners] = useState<any[]>([]);

  useEffect(() => {
    setPartners(generatePartnerAlignments());
  }, []);

  const getTrendIcon = (trend: string) => {
    switch (trend) {
      case 'up': return <TrendingUp className="h-4 w-4 text-green-500" />;
      case 'down': return <TrendingDown className="h-4 w-4 text-red-500" />;
      default: return <Minus className="h-4 w-4 text-gray-500" />;
    }
  };

  const getEngagementColor = (level: string) => {
    switch (level) {
      case 'high': return 'default';
      case 'medium': return 'secondary';
      case 'low': return 'destructive';
      default: return 'secondary';
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Partner Customer Alignment</h1>
        <p className="text-muted-foreground mt-1">
          Monitor customer satisfaction and alignment across partner relationships
        </p>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Partners</CardTitle>
            <Users className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{partners.length}</div>
            <p className="text-xs text-muted-foreground mt-1">Active partnerships</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Avg Satisfaction</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {Math.round(partners.reduce((acc, p) => acc + p.satisfactionScore, 0) / partners.length)}%
            </div>
            <p className="text-xs text-muted-foreground mt-1">Across all partners</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Avg Alignment</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {Math.round(partners.reduce((acc, p) => acc + p.alignmentScore, 0) / partners.length)}%
            </div>
            <p className="text-xs text-muted-foreground mt-1">Strategy alignment</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">High Engagement</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {partners.filter(p => p.engagementLevel === 'high').length}
            </div>
            <p className="text-xs text-muted-foreground mt-1">Partners with high engagement</p>
          </CardContent>
        </Card>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Partner Satisfaction Scores</CardTitle>
            <CardDescription>Customer satisfaction by partner</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={partners}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="partnerName" tick={{ fontSize: 12 }} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="satisfactionScore" fill="#28A745" />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Alignment vs Satisfaction</CardTitle>
            <CardDescription>Comparative analysis</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <RadarChart data={partners}>
                <PolarGrid />
                <PolarAngleAxis dataKey="partnerName" />
                <PolarRadiusAxis angle={90} domain={[0, 100]} />
                <Radar name="Satisfaction" dataKey="satisfactionScore" stroke="#28A745" fill="#28A745" fillOpacity={0.6} />
                <Radar name="Alignment" dataKey="alignmentScore" stroke="#0066CC" fill="#0066CC" fillOpacity={0.6} />
                <Tooltip />
              </RadarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* Partner Details */}
      <Card>
        <CardHeader>
          <CardTitle>Partner Details</CardTitle>
          <CardDescription>Detailed metrics for each partner</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-6">
            {partners.map((partner) => (
              <div key={partner.id} className="p-4 border rounded-lg space-y-4">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="text-lg font-semibold">{partner.partnerName}</h3>
                    <div className="flex items-center gap-2 mt-1">
                      <Badge variant={getEngagementColor(partner.engagementLevel)}>
                        {partner.engagementLevel} engagement
                      </Badge>
                      <div className="flex items-center gap-1">
                        {getTrendIcon(partner.trend)}
                        <span className="text-sm text-muted-foreground">
                          {partner.trend === 'up' ? 'Improving' : partner.trend === 'down' ? 'Declining' : 'Stable'}
                        </span>
                      </div>
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-2xl font-bold">{partner.satisfactionScore}%</div>
                    <p className="text-xs text-muted-foreground">Satisfaction</p>
                  </div>
                </div>

                <div className="space-y-3">
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium">Customer Satisfaction</span>
                      <span className="text-sm text-muted-foreground">{partner.satisfactionScore}%</span>
                    </div>
                    <Progress value={partner.satisfactionScore} className="h-2" />
                  </div>

                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium">Strategy Alignment</span>
                      <span className="text-sm text-muted-foreground">{partner.alignmentScore}%</span>
                    </div>
                    <Progress value={partner.alignmentScore} className="h-2" />
                  </div>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}