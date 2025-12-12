import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { usePartners } from '@/hooks/use-partners';
import { Progress } from '@/components/ui/progress';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { TrendingUp, TrendingDown, Minus, Users, AlertTriangle, Download } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { Skeleton } from '@/components/ui/skeleton';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { useState } from 'react';
import { useToast } from '@/hooks/use-toast';
import * as exportsService from '@/services/exports';

export default function PartnerAlignment() {
  const { toast } = useToast();
  const [isExporting, setIsExporting] = useState(false);
  const { data: partnersData, loading, error } = usePartners({ limit: 100 });

  const partners = partnersData?.items || [];

  // Calculate averages
  const avgSatisfaction = partners.length > 0
    ? Math.round(partners.reduce((acc, p) => acc + p.alignment_score, 0) / partners.length)
    : 0;

  const handleExport = async () => {
    setIsExporting(true);
    try {
      await exportsService.exportPartners('csv');
      toast({
        title: 'Export Successful',
        description: 'Partners data has been exported',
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
            Failed to load partner alignment data. Please try again later.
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
          <h1 className="text-3xl font-bold">Partner Customer Alignment</h1>
          <p className="text-muted-foreground mt-1">
            Monitor customer satisfaction and alignment across partner relationships
          </p>
        </div>
        <Button onClick={handleExport} disabled={isExporting}>
          <Download className="mr-2 h-4 w-4" />
          {isExporting ? 'Exporting...' : 'Export Partners'}
        </Button>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Partners</CardTitle>
            <Users className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            {loading ? (
              <Skeleton className="h-8 w-20" />
            ) : (
              <>
                <div className="text-2xl font-bold">{partnersData?.total || 0}</div>
                <p className="text-xs text-muted-foreground mt-1">Active partnerships</p>
              </>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Avg Alignment</CardTitle>
          </CardHeader>
          <CardContent>
            {loading ? (
              <Skeleton className="h-8 w-20" />
            ) : (
              <>
                <div className="text-2xl font-bold">{avgSatisfaction}%</div>
                <p className="text-xs text-muted-foreground mt-1">Across all partners</p>
              </>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">High Alignment</CardTitle>
          </CardHeader>
          <CardContent>
            {loading ? (
              <Skeleton className="h-8 w-20" />
            ) : (
              <>
                <div className="text-2xl font-bold">
                  {partners.filter(p => p.alignment_score >= 80).length}
                </div>
                <p className="text-xs text-muted-foreground mt-1">Partners above 80%</p>
              </>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Needs Attention</CardTitle>
          </CardHeader>
          <CardContent>
            {loading ? (
              <Skeleton className="h-8 w-20" />
            ) : (
              <>
                <div className="text-2xl font-bold">
                  {partners.filter(p => p.alignment_score < 70).length}
                </div>
                <p className="text-xs text-muted-foreground mt-1">Partners below 70%</p>
              </>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Partner Alignment Scores</CardTitle>
            <CardDescription>Alignment score by partner</CardDescription>
          </CardHeader>
          <CardContent>
            {loading ? (
              <Skeleton className="h-[300px] w-full" />
            ) : partners.length > 0 ? (
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={partners}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                  <YAxis domain={[0, 100]} />
                  <Tooltip />
                  <Bar dataKey="alignment_score" fill="#28A745" />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-[300px] flex items-center justify-center text-muted-foreground">
                No partner data available
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Alignment Distribution</CardTitle>
            <CardDescription>Partners by alignment level</CardDescription>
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
                <div className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center gap-2">
                    <Badge variant="default">Excellent (90-100%)</Badge>
                  </div>
                  <span className="text-2xl font-bold">
                    {partners.filter(p => p.alignment_score >= 90).length}
                  </span>
                </div>
                <div className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center gap-2">
                    <Badge variant="default">Good (80-89%)</Badge>
                  </div>
                  <span className="text-2xl font-bold">
                    {partners.filter(p => p.alignment_score >= 80 && p.alignment_score < 90).length}
                  </span>
                </div>
                <div className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center gap-2">
                    <Badge variant="secondary">Fair (70-79%)</Badge>
                  </div>
                  <span className="text-2xl font-bold">
                    {partners.filter(p => p.alignment_score >= 70 && p.alignment_score < 80).length}
                  </span>
                </div>
                <div className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center gap-2">
                    <Badge variant="destructive">Needs Attention (&lt;70%)</Badge>
                  </div>
                  <span className="text-2xl font-bold">
                    {partners.filter(p => p.alignment_score < 70).length}
                  </span>
                </div>
              </div>
            )}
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
          {loading ? (
            <div className="space-y-6">
              {[1, 2, 3, 4, 5].map((i) => (
                <Skeleton key={i} className="h-32 w-full" />
              ))}
            </div>
          ) : partners.length > 0 ? (
            <div className="space-y-6">
              {partners.map((partner) => (
                <div key={partner.id} className="p-4 border rounded-lg space-y-4">
                  <div className="flex items-center justify-between">
                    <div className="flex-1">
                      <h3 className="text-lg font-semibold">{partner.name}</h3>
                      {partner.description && (
                        <p className="text-sm text-muted-foreground mt-1">{partner.description}</p>
                      )}
                      <div className="flex items-center gap-2 mt-2">
                        <Badge variant={
                          partner.alignment_score >= 90 ? 'default' :
                          partner.alignment_score >= 80 ? 'default' :
                          partner.alignment_score >= 70 ? 'secondary' :
                          'destructive'
                        }>
                          {partner.alignment_score >= 90 ? 'Excellent' :
                           partner.alignment_score >= 80 ? 'Good' :
                           partner.alignment_score >= 70 ? 'Fair' :
                           'Needs Attention'}
                        </Badge>
                        {partner.contact_email && (
                          <span className="text-xs text-muted-foreground">{partner.contact_email}</span>
                        )}
                      </div>
                    </div>
                    <div className="text-right">
                      <div className="text-2xl font-bold">{partner.alignment_score.toFixed(1)}%</div>
                      <p className="text-xs text-muted-foreground">Alignment</p>
                    </div>
                  </div>

                  <div className="space-y-3">
                    <div>
                      <div className="flex items-center justify-between mb-2">
                        <span className="text-sm font-medium">Alignment Score</span>
                        <span className="text-sm text-muted-foreground">{partner.alignment_score.toFixed(1)}%</span>
                      </div>
                      <Progress value={partner.alignment_score} className="h-2" />
                    </div>

                    <div className="grid grid-cols-2 gap-4 pt-2">
                      <div>
                        <p className="text-xs text-muted-foreground">Last Audit</p>
                        <p className="text-sm font-medium">
                          {new Date(partner.last_audit).toLocaleDateString()}
                        </p>
                      </div>
                      {partner.contact_name && (
                        <div>
                          <p className="text-xs text-muted-foreground">Contact</p>
                          <p className="text-sm font-medium">{partner.contact_name}</p>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center text-muted-foreground py-8">
              No partners found
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}