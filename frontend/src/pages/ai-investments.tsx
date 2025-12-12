import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { useInvestments } from '@/hooks/use-investments';
import { Badge } from '@/components/ui/badge';
import { Lightbulb, TrendingUp, DollarSign, Target, AlertTriangle, Download } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ScatterChart, Scatter, ZAxis } from 'recharts';
import { Button } from '@/components/ui/button';
import { Skeleton } from '@/components/ui/skeleton';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { useState } from 'react';
import { useToast } from '@/hooks/use-toast';
import * as exportsService from '@/services/exports';

export default function AIInvestments() {
  const { toast } = useToast();
  const [isExporting, setIsExporting] = useState(false);
  const { data: investmentsData, loading, error } = useInvestments({ limit: 100 });

  const investments = investmentsData?.items || [];

  // Calculate totals
  const totalInvestment = investments.reduce((acc, inv) => acc + (inv.estimated_value || 0), 0);
  const avgConfidence = investments.length > 0
    ? Math.round(investments.reduce((acc, inv) => acc + inv.confidence_score, 0) / investments.length)
    : 0;
  const highConfidence = investments.filter(inv => inv.confidence_score >= 80).length;

  const handleExport = async () => {
    setIsExporting(true);
    try {
      await exportsService.exportInvestments('csv');
      toast({
        title: 'Export Successful',
        description: 'Investments data has been exported',
      });
    } catch (error: any) {
      toast({
        title: 'Export Failed',
        description: error.detail || 'Failed to export data',
        variant: 'destructive',
      });
    } finally {
      setIsExporting(false);
    }
  };

  // Show error state
  if (error) {
    return (
      <div className="space-y-6">
        <Alert variant="destructive">
          <AlertTriangle className="h-4 w-4" />
          <AlertDescription>
            Failed to load AI investments data. Please try again later.
            <div className="text-xs mt-1">{error.detail}</div>
          </AlertDescription>
        </Alert>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">AI Investment Intelligence</h1>
          <p className="text-muted-foreground mt-1">
            Track AI-identified investment opportunities and strategic insights
          </p>
        </div>
        <Button onClick={handleExport} disabled={isExporting}>
          <Download className="mr-2 h-4 w-4" />
          {isExporting ? 'Exporting...' : 'Export Investments'}
        </Button>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Value</CardTitle>
            <DollarSign className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            {loading ? (
              <Skeleton className="h-8 w-20" />
            ) : (
              <>
                <div className="text-2xl font-bold">
                  ${(totalInvestment / 1000000).toFixed(1)}M
                </div>
                <p className="text-xs text-muted-foreground mt-1">
                  Estimated opportunity value
                </p>
              </>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Avg Confidence</CardTitle>
            <Target className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            {loading ? (
              <Skeleton className="h-8 w-20" />
            ) : (
              <>
                <div className="text-2xl font-bold">{avgConfidence}%</div>
                <p className="text-xs text-muted-foreground mt-1">AI confidence score</p>
              </>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Opportunities</CardTitle>
            <Lightbulb className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            {loading ? (
              <Skeleton className="h-8 w-20" />
            ) : (
              <>
                <div className="text-2xl font-bold">{investmentsData?.total || 0}</div>
                <p className="text-xs text-muted-foreground mt-1">AI-identified opportunities</p>
              </>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">High Confidence</CardTitle>
          </CardHeader>
          <CardContent>
            {loading ? (
              <Skeleton className="h-8 w-20" />
            ) : (
              <>
                <div className="text-2xl font-bold">{highConfidence}</div>
                <p className="text-xs text-muted-foreground mt-1">Score ≥ 80%</p>
              </>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Investment by Type</CardTitle>
            <CardDescription>Opportunities by investment type</CardDescription>
          </CardHeader>
          <CardContent>
            {loading ? (
              <Skeleton className="h-[350px] w-full" />
            ) : investments.length > 0 ? (
              <ResponsiveContainer width="100%" height={350}>
                <BarChart data={investments.slice(0, 10)}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="opportunity_name" tick={{ fontSize: 10 }} angle={-45} textAnchor="end" height={100} />
                  <YAxis />
                  <Tooltip formatter={(value: number) => `$${(value / 1000000).toFixed(2)}M`} />
                  <Bar dataKey="estimated_value" fill="#0066CC" />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-[350px] flex items-center justify-center text-muted-foreground">
                No investment data available
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Confidence vs Value</CardTitle>
            <CardDescription>Investment opportunity analysis</CardDescription>
          </CardHeader>
          <CardContent>
            {loading ? (
              <Skeleton className="h-[350px] w-full" />
            ) : investments.length > 0 ? (
              <ResponsiveContainer width="100%" height={350}>
                <ScatterChart>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis type="number" dataKey="estimated_value" name="Value" unit="$" tick={{ fontSize: 10 }} />
                  <YAxis type="number" dataKey="confidence_score" name="Confidence" unit="%" domain={[0, 100]} />
                  <ZAxis range={[100, 400]} />
                  <Tooltip cursor={{ strokeDasharray: '3 3' }} />
                  <Scatter name="Opportunities" data={investments} fill="#0066CC" />
                </ScatterChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-[350px] flex items-center justify-center text-muted-foreground">
                No scatter data available
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Investment Opportunities */}
      <Card>
        <CardHeader>
          <CardTitle>AI Investment Opportunities</CardTitle>
          <CardDescription>AI-identified strategic investment opportunities</CardDescription>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="space-y-4">
              {[1, 2, 3, 4, 5].map((i) => (
                <Skeleton key={i} className="h-32 w-full" />
              ))}
            </div>
          ) : investments.length > 0 ? (
            <div className="space-y-4">
              {investments.map((investment) => (
                <div key={investment.id} className="p-4 border rounded-lg">
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-2">
                        <h3 className="font-semibold">{investment.opportunity_name}</h3>
                        <Badge variant={
                          investment.confidence_score >= 80 ? 'default' :
                          investment.confidence_score >= 60 ? 'secondary' :
                          'outline'
                        }>
                          {investment.confidence_score}% confidence
                        </Badge>
                        <Badge variant="outline">{investment.investment_type}</Badge>
                        {investment.sector && (
                          <Badge variant="secondary">{investment.sector}</Badge>
                        )}
                      </div>
                      {investment.description && (
                        <p className="text-sm text-muted-foreground mb-3">{investment.description}</p>
                      )}
                      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-3">
                        <div>
                          <p className="text-xs text-muted-foreground">Estimated Value</p>
                          <p className="text-sm font-medium">
                            {investment.estimated_value
                              ? `$${(investment.estimated_value / 1000000).toFixed(2)}M`
                              : 'N/A'}
                          </p>
                        </div>
                        <div>
                          <p className="text-xs text-muted-foreground">Confidence</p>
                          <p className="text-sm font-medium text-green-600">
                            {investment.confidence_score}%
                          </p>
                        </div>
                        <div>
                          <p className="text-xs text-muted-foreground">Type</p>
                          <p className="text-sm font-medium capitalize">
                            {investment.investment_type}
                          </p>
                        </div>
                        <div>
                          <p className="text-xs text-muted-foreground">Identified</p>
                          <p className="text-sm font-medium">
                            {new Date(investment.identified_at).toLocaleDateString()}
                          </p>
                        </div>
                      </div>
                      {investment.risk_factors && investment.risk_factors.length > 0 && (
                        <div className="mt-3">
                          <p className="text-xs text-muted-foreground mb-1">Risk Factors:</p>
                          <div className="flex flex-wrap gap-1">
                            {investment.risk_factors.map((risk, idx) => (
                              <Badge key={idx} variant="outline" className="text-xs">
                                {risk}
                              </Badge>
                            ))}
                          </div>
                        </div>
                      )}
                      {investment.data_sources && investment.data_sources.length > 0 && (
                        <div className="mt-2">
                          <p className="text-xs text-muted-foreground mb-1">Data Sources:</p>
                          <div className="flex flex-wrap gap-1">
                            {investment.data_sources.map((source, idx) => (
                              <Badge key={idx} variant="secondary" className="text-xs">
                                {source}
                              </Badge>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                    <Button size="sm">
                      View Analysis
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center text-muted-foreground py-8">
              No investment opportunities found
            </div>
          )}
        </CardContent>
      </Card>

      {/* Investment Type Distribution */}
      <Card>
        <CardHeader>
          <CardTitle>Investment Type Distribution</CardTitle>
          <CardDescription>Breakdown by opportunity type</CardDescription>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="space-y-4">
              {[1, 2, 3, 4].map((i) => (
                <Skeleton key={i} className="h-16 w-full" />
              ))}
            </div>
          ) : (
            <div className="space-y-4">
              {['startup', 'technology', 'market', 'partnership'].map((type) => {
                const count = investments.filter(inv => inv.investment_type === type).length;
                const totalValue = investments
                  .filter(inv => inv.investment_type === type)
                  .reduce((acc, inv) => acc + (inv.estimated_value || 0), 0);
                
                return (
                  <div key={type} className="flex items-center justify-between p-3 border rounded-lg">
                    <div className="flex items-center gap-2">
                      <Badge variant="outline" className="capitalize">{type}</Badge>
                      <span className="text-sm text-muted-foreground">
                        {count} opportunities
                      </span>
                    </div>
                    <div className="text-right">
                      <span className="text-lg font-bold">
                        ${(totalValue / 1000000).toFixed(1)}M
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}