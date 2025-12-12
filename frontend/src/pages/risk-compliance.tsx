import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { useRisks, useRiskStatistics } from '@/hooks/use-risks';
import { Badge } from '@/components/ui/badge';
import { AlertTriangle, Shield, TrendingUp, CheckCircle, Download } from 'lucide-react';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Button } from '@/components/ui/button';
import { PieChart, Pie, Cell, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip } from 'recharts';
import { Skeleton } from '@/components/ui/skeleton';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { useWebSocketEvent } from '@/contexts/WebSocketContext';
import { useCallback, useState } from 'react';
import { toast } from '@/hooks/use-toast';
import * as exportsService from '@/services/exports';

export default function RiskCompliance() {
  const [isExporting, setIsExporting] = useState(false);
  const { data: risksData, loading: risksLoading, error: risksError, refetch: refetchRisks } = useRisks({ limit: 100 });
  const { data: stats, loading: statsLoading, error: statsError, refetch: refetchStats } = useRiskStatistics();

  // Handle real-time risk updates
  const handleNewRisk = useCallback((data: any) => {
    // Refresh risks and statistics
    refetchRisks?.();
    refetchStats?.();
    
    // Show toast for high-severity risks
    if (data.severity === 'high' || data.severity === 'critical') {
      toast({
        title: `New ${data.severity} Risk Detected`,
        description: data.title || 'A new risk has been identified and requires attention.',
        variant: 'destructive',
      });
    }
  }, [refetchRisks, refetchStats]);

  const handleRiskUpdated = useCallback(() => {
    // Refresh risks and statistics when a risk is updated
    refetchRisks?.();
    refetchStats?.();
  }, [refetchRisks, refetchStats]);

  // Subscribe to WebSocket events
  useWebSocketEvent('new_risk', handleNewRisk);
  useWebSocketEvent('risk_updated', handleRiskUpdated);

  const handleExport = async () => {
    setIsExporting(true);
    try {
      await exportsService.exportRisks('csv');
      toast({
        title: 'Export Successful',
        description: 'Risks data has been exported',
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

  const risks = risksData?.items || [];

  // Prepare chart data
  const severityData = stats ? [
    { name: 'Critical', value: stats.by_severity.critical, color: '#DC3545' },
    { name: 'High', value: stats.by_severity.high, color: '#FFA500' },
    { name: 'Medium', value: stats.by_severity.medium, color: '#FFC107' },
    { name: 'Low', value: stats.by_severity.low, color: '#28A745' }
  ] : [];

  const categoryData = stats ? Object.entries(stats.by_category).map(([category, count]) => ({
    category,
    count
  })) : [];

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return 'destructive';
      case 'high': return 'destructive';
      case 'medium': return 'default';
      case 'low': return 'secondary';
      default: return 'secondary';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'open': return 'destructive';
      case 'investigating': return 'default';
      case 'mitigating': return 'default';
      case 'resolved': return 'secondary';
      case 'false_positive': return 'outline';
      default: return 'secondary';
    }
  };

  // Show error state
  if (risksError || statsError) {
    return (
      <div className="space-y-6">
        <Alert variant="destructive">
          <AlertTriangle className="h-4 w-4" />
          <AlertDescription>
            Failed to load risk & compliance data. Please try again later.
            {risksError && <div className="text-xs mt-1">Risks: {risksError.detail}</div>}
            {statsError && <div className="text-xs mt-1">Stats: {statsError.detail}</div>}
          </AlertDescription>
        </Alert>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Risk & Compliance Monitoring</h1>
          <p className="text-muted-foreground mt-1">
            AI-powered risk detection and compliance tracking
          </p>
        </div>
        <Button onClick={handleExport} disabled={isExporting}>
          <Download className="mr-2 h-4 w-4" />
          {isExporting ? 'Exporting...' : 'Export Risks'}
        </Button>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Critical Risks</CardTitle>
            <AlertTriangle className="h-4 w-4 text-red-500" />
          </CardHeader>
          <CardContent>
            {statsLoading ? (
              <Skeleton className="h-8 w-20" />
            ) : (
              <>
                <div className="text-2xl font-bold text-red-600">{stats?.open_critical || 0}</div>
                <p className="text-xs text-muted-foreground mt-1">Immediate attention required</p>
              </>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">High Priority</CardTitle>
            <AlertTriangle className="h-4 w-4 text-orange-500" />
          </CardHeader>
          <CardContent>
            {statsLoading ? (
              <Skeleton className="h-8 w-20" />
            ) : (
              <>
                <div className="text-2xl font-bold text-orange-600">{stats?.open_high || 0}</div>
                <p className="text-xs text-muted-foreground mt-1">Action needed soon</p>
              </>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Open Risks</CardTitle>
            <Shield className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            {statsLoading ? (
              <Skeleton className="h-8 w-20" />
            ) : (
              <>
                <div className="text-2xl font-bold">{stats?.by_status.open || 0}</div>
                <p className="text-xs text-muted-foreground mt-1">Awaiting assignment</p>
              </>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Resolved</CardTitle>
            <CheckCircle className="h-4 w-4 text-green-500" />
          </CardHeader>
          <CardContent>
            {statsLoading ? (
              <Skeleton className="h-8 w-20" />
            ) : (
              <>
                <div className="text-2xl font-bold text-green-600">{stats?.by_status.resolved || 0}</div>
                <p className="text-xs text-muted-foreground mt-1">
                  <TrendingUp className="inline h-3 w-3 mr-1" />
                  Successfully mitigated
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
            <CardTitle>Risk Severity Distribution</CardTitle>
            <CardDescription>Breakdown by severity level</CardDescription>
          </CardHeader>
          <CardContent>
            {statsLoading ? (
              <Skeleton className="h-[300px] w-full" />
            ) : severityData.length > 0 ? (
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={severityData}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, value }) => `${name}: ${value}`}
                    outerRadius={100}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {severityData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-[300px] flex items-center justify-center text-muted-foreground">
                No severity data available
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Risks by Category</CardTitle>
            <CardDescription>Distribution across risk categories</CardDescription>
          </CardHeader>
          <CardContent>
            {statsLoading ? (
              <Skeleton className="h-[300px] w-full" />
            ) : categoryData.length > 0 ? (
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={categoryData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="category" tick={{ fontSize: 10 }} />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="count" fill="#0066CC" />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-[300px] flex items-center justify-center text-muted-foreground">
                No category data available
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Status Overview */}
      <Card>
        <CardHeader>
          <CardTitle>Risk Status Overview</CardTitle>
          <CardDescription>Current status of all risks</CardDescription>
        </CardHeader>
        <CardContent>
          {statsLoading ? (
            <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
              {[1, 2, 3, 4, 5].map((i) => (
                <Skeleton key={i} className="h-20 w-full" />
              ))}
            </div>
          ) : stats ? (
            <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
              <div className="p-4 border rounded-lg text-center">
                <div className="text-2xl font-bold">{stats.by_status.open}</div>
                <p className="text-xs text-muted-foreground mt-1">Open</p>
              </div>
              <div className="p-4 border rounded-lg text-center">
                <div className="text-2xl font-bold">{stats.by_status.investigating}</div>
                <p className="text-xs text-muted-foreground mt-1">Investigating</p>
              </div>
              <div className="p-4 border rounded-lg text-center">
                <div className="text-2xl font-bold">{stats.by_status.mitigating}</div>
                <p className="text-xs text-muted-foreground mt-1">Mitigating</p>
              </div>
              <div className="p-4 border rounded-lg text-center">
                <div className="text-2xl font-bold text-green-600">{stats.by_status.resolved}</div>
                <p className="text-xs text-muted-foreground mt-1">Resolved</p>
              </div>
              <div className="p-4 border rounded-lg text-center">
                <div className="text-2xl font-bold">{stats.by_status.false_positive}</div>
                <p className="text-xs text-muted-foreground mt-1">False Positive</p>
              </div>
            </div>
          ) : (
            <div className="text-center text-muted-foreground py-8">
              No status data available
            </div>
          )}
        </CardContent>
      </Card>

      {/* Risk List */}
      <Card>
        <CardHeader>
          <CardTitle>Risk Dashboard</CardTitle>
          <CardDescription>All identified risks and their status</CardDescription>
        </CardHeader>
        <CardContent>
          <Tabs defaultValue="all">
            <TabsList>
              <TabsTrigger value="all">All Risks ({risks.length})</TabsTrigger>
              <TabsTrigger value="critical">Critical ({risks.filter(r => r.severity === 'critical').length})</TabsTrigger>
              <TabsTrigger value="open">Open ({risks.filter(r => r.status === 'open').length})</TabsTrigger>
              <TabsTrigger value="reputation">Reputation ({risks.filter(r => r.category === 'reputation').length})</TabsTrigger>
            </TabsList>
            
            <TabsContent value="all" className="space-y-4 mt-4">
              {risksLoading ? (
                <div className="space-y-4">
                  {[1, 2, 3, 4, 5].map((i) => (
                    <Skeleton key={i} className="h-24 w-full" />
                  ))}
                </div>
              ) : risks.length > 0 ? (
                risks.map((risk) => (
                  <div key={risk.id} className="p-4 border rounded-lg">
                    <div className="flex items-start justify-between mb-3">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-2">
                          <h3 className="font-semibold">{risk.title}</h3>
                          <Badge variant={getSeverityColor(risk.severity)}>
                            {risk.severity}
                          </Badge>
                          <Badge variant={getStatusColor(risk.status)}>
                            {risk.status.replace('_', ' ')}
                          </Badge>
                          <Badge variant="outline">{risk.category}</Badge>
                        </div>
                        <p className="text-sm text-muted-foreground">{risk.description}</p>
                        {risk.mitigation_steps && (
                          <p className="text-sm text-muted-foreground mt-2">
                            <strong>Mitigation:</strong> {risk.mitigation_steps}
                          </p>
                        )}
                      </div>
                      <Button size="sm" variant="outline">
                        View Details
                      </Button>
                    </div>
                    <div className="flex items-center gap-4 text-xs text-muted-foreground">
                      <span>Detected: {new Date(risk.detected_at).toLocaleDateString()}</span>
                      {risk.resolved_at && (
                        <>
                          <span>•</span>
                          <span>Resolved: {new Date(risk.resolved_at).toLocaleDateString()}</span>
                        </>
                      )}
                    </div>
                  </div>
                ))
              ) : (
                <div className="text-center text-muted-foreground py-8">
                  No risks found
                </div>
              )}
            </TabsContent>

            <TabsContent value="critical" className="space-y-4 mt-4">
              {risksLoading ? (
                <div className="space-y-4">
                  {[1, 2, 3].map((i) => (
                    <Skeleton key={i} className="h-24 w-full" />
                  ))}
                </div>
              ) : risks.filter(r => r.severity === 'critical').length > 0 ? (
                risks.filter(r => r.severity === 'critical').map((risk) => (
                  <div key={risk.id} className="p-4 border rounded-lg border-red-200 bg-red-50">
                    <div className="flex items-start justify-between mb-3">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-2">
                          <h3 className="font-semibold">{risk.title}</h3>
                          <Badge variant="destructive">{risk.severity}</Badge>
                          <Badge variant={getStatusColor(risk.status)}>{risk.status.replace('_', ' ')}</Badge>
                        </div>
                        <p className="text-sm text-muted-foreground">{risk.description}</p>
                      </div>
                      <Button size="sm" variant="destructive">
                        Take Action
                      </Button>
                    </div>
                  </div>
                ))
              ) : (
                <div className="text-center text-muted-foreground py-8">
                  No critical risks
                </div>
              )}
            </TabsContent>

            <TabsContent value="open" className="space-y-4 mt-4">
              {risksLoading ? (
                <div className="space-y-4">
                  {[1, 2, 3].map((i) => (
                    <Skeleton key={i} className="h-24 w-full" />
                  ))}
                </div>
              ) : risks.filter(r => r.status === 'open').length > 0 ? (
                risks.filter(r => r.status === 'open').map((risk) => (
                  <div key={risk.id} className="p-4 border rounded-lg">
                    <div className="flex items-start justify-between mb-3">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-2">
                          <h3 className="font-semibold">{risk.title}</h3>
                          <Badge variant={getSeverityColor(risk.severity)}>{risk.severity}</Badge>
                          <Badge variant="destructive">open</Badge>
                        </div>
                        <p className="text-sm text-muted-foreground">{risk.description}</p>
                      </div>
                      <Button size="sm">
                        Assign
                      </Button>
                    </div>
                  </div>
                ))
              ) : (
                <div className="text-center text-muted-foreground py-8">
                  No open risks
                </div>
              )}
            </TabsContent>

            <TabsContent value="reputation" className="space-y-4 mt-4">
              {risksLoading ? (
                <div className="space-y-4">
                  {[1, 2, 3].map((i) => (
                    <Skeleton key={i} className="h-24 w-full" />
                  ))}
                </div>
              ) : risks.filter(r => r.category === 'reputation').length > 0 ? (
                risks.filter(r => r.category === 'reputation').map((risk) => (
                  <div key={risk.id} className="p-4 border rounded-lg">
                    <div className="flex items-start justify-between mb-3">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-2">
                          <h3 className="font-semibold">{risk.title}</h3>
                          <Badge variant={getSeverityColor(risk.severity)}>{risk.severity}</Badge>
                          <Badge variant="outline">Reputation</Badge>
                        </div>
                        <p className="text-sm text-muted-foreground">{risk.description}</p>
                      </div>
                    </div>
                  </div>
                ))
              ) : (
                <div className="text-center text-muted-foreground py-8">
                  No reputation risks
                </div>
              )}
            </TabsContent>
          </Tabs>
        </CardContent>
      </Card>
    </div>
  );
}