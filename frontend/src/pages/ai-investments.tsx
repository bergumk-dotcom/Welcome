import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { useEffect, useState } from 'react';
import { generateAIInvestments } from '@/services/mockData';
import { Badge } from '@/components/ui/badge';
import { Lightbulb, TrendingUp, DollarSign, Target } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ScatterChart, Scatter, ZAxis } from 'recharts';
import { Button } from '@/components/ui/button';

export default function AIInvestments() {
  const [investments, setInvestments] = useState<any[]>([]);

  useEffect(() => {
    setInvestments(generateAIInvestments());
  }, []);

  const totalInvestment = investments.reduce((acc, inv) => acc + inv.investmentAmount, 0);
  const avgROI = Math.round(investments.reduce((acc, inv) => acc + inv.roi, 0) / investments.length);
  const emergingTech = investments.filter(inv => inv.maturityLevel === 'emerging').length;

  const getMaturityColor = (level: string) => {
    switch (level) {
      case 'emerging': return 'default';
      case 'growing': return 'secondary';
      case 'mature': return 'outline';
      default: return 'secondary';
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">AI Investment Intelligence</h1>
        <p className="text-muted-foreground mt-1">
          Track AI investment opportunities and strategic insights
        </p>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Investment</CardTitle>
            <DollarSign className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              ${(totalInvestment / 1000000).toFixed(1)}M
            </div>
            <p className="text-xs text-muted-foreground mt-1">
              <TrendingUp className="inline h-3 w-3 mr-1 text-green-500" />
              +22% from last year
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Average ROI</CardTitle>
            <Target className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{avgROI}%</div>
            <p className="text-xs text-muted-foreground mt-1">Expected return</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Active Technologies</CardTitle>
            <Lightbulb className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{investments.length}</div>
            <p className="text-xs text-muted-foreground mt-1">AI technologies tracked</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Emerging Tech</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{emergingTech}</div>
            <p className="text-xs text-muted-foreground mt-1">High-potential opportunities</p>
          </CardContent>
        </Card>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Investment by Technology</CardTitle>
            <CardDescription>Capital allocation across AI technologies</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={350}>
              <BarChart data={investments}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="technology" tick={{ fontSize: 10 }} angle={-45} textAnchor="end" height={100} />
                <YAxis />
                <Tooltip formatter={(value: number) => `$${(value / 1000000).toFixed(2)}M`} />
                <Bar dataKey="investmentAmount" fill="#0066CC" />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>ROI vs Investment</CardTitle>
            <CardDescription>Return potential analysis</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={350}>
              <ScatterChart>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis type="number" dataKey="investmentAmount" name="Investment" unit="$" tick={{ fontSize: 10 }} />
                <YAxis type="number" dataKey="roi" name="ROI" unit="%" />
                <ZAxis range={[100, 400]} />
                <Tooltip cursor={{ strokeDasharray: '3 3' }} />
                <Scatter name="Technologies" data={investments} fill="#0066CC" />
              </ScatterChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* Investment Opportunities */}
      <Card>
        <CardHeader>
          <CardTitle>AI Investment Opportunities</CardTitle>
          <CardDescription>Strategic technology investments and analysis</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {investments.map((investment) => (
              <div key={investment.id} className="p-4 border rounded-lg">
                <div className="flex items-start justify-between mb-3">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-2">
                      <h3 className="font-semibold">{investment.technology}</h3>
                      <Badge variant={getMaturityColor(investment.maturityLevel)}>
                        {investment.maturityLevel}
                      </Badge>
                      {investment.competitor && (
                        <Badge variant="outline">
                          Competitor: {investment.competitor}
                        </Badge>
                      )}
                    </div>
                    <div className="grid grid-cols-3 gap-4 mt-3">
                      <div>
                        <p className="text-xs text-muted-foreground">Investment</p>
                        <p className="text-sm font-medium">
                          ${(investment.investmentAmount / 1000000).toFixed(2)}M
                        </p>
                      </div>
                      <div>
                        <p className="text-xs text-muted-foreground">Expected ROI</p>
                        <p className="text-sm font-medium text-green-600">
                          {investment.roi}%
                        </p>
                      </div>
                      <div>
                        <p className="text-xs text-muted-foreground">Maturity</p>
                        <p className="text-sm font-medium capitalize">
                          {investment.maturityLevel}
                        </p>
                      </div>
                    </div>
                  </div>
                  <Button size="sm">
                    View Analysis
                  </Button>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Strategic Insights */}
      <Card>
        <CardHeader>
          <CardTitle>Strategic Insights</CardTitle>
          <CardDescription>AI investment recommendations and analysis</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
              <div className="flex items-start gap-3">
                <Lightbulb className="h-5 w-5 text-blue-600 mt-0.5" />
                <div>
                  <h4 className="font-medium text-blue-900">High-Potential Opportunity</h4>
                  <p className="text-sm text-blue-700 mt-1">
                    Natural Language Processing shows strong ROI potential with emerging market demand. 
                    Consider increasing investment allocation by 15-20%.
                  </p>
                </div>
              </div>
            </div>

            <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
              <div className="flex items-start gap-3">
                <TrendingUp className="h-5 w-5 text-green-600 mt-0.5" />
                <div>
                  <h4 className="font-medium text-green-900">Market Leader Position</h4>
                  <p className="text-sm text-green-700 mt-1">
                    Computer Vision technology is reaching maturity with strong competitive positioning. 
                    Maintain current investment levels to sustain market leadership.
                  </p>
                </div>
              </div>
            </div>

            <div className="p-4 bg-orange-50 border border-orange-200 rounded-lg">
              <div className="flex items-start gap-3">
                <Target className="h-5 w-5 text-orange-600 mt-0.5" />
                <div>
                  <h4 className="font-medium text-orange-900">Competitive Threat</h4>
                  <p className="text-sm text-orange-700 mt-1">
                    CompetitorA is heavily investing in Robotic Process Automation. 
                    Consider strategic response to maintain competitive advantage.
                  </p>
                </div>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}