/**
 * Data Sources Page
 * Monitor and manage data source connections and collection
 */

import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { useToast } from '@/hooks/use-toast';
import * as dataSourcesService from '@/services/data-sources';
import { DataSourceType, CollectionSource } from '@/types/data-sources';
import {
  Database,
  CheckCircle,
  XCircle,
  AlertCircle,
  Clock,
  Play,
  RefreshCw,
  Activity,
} from 'lucide-react';
import { format } from 'date-fns';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';

const DataSourcesPage = () => {
  const { toast } = useToast();
  const queryClient = useQueryClient();
  const [testingSource, setTestingSource] = useState<DataSourceType | null>(null);

  // Fetch data source status
  const { data: statusData, isLoading: statusLoading } = useQuery({
    queryKey: ['data-sources', 'status'],
    queryFn: dataSourcesService.getDataSourceStatus,
    refetchInterval: 10000, // Refetch every 10 seconds
  });

  // Fetch usage statistics
  const { data: usageData, isLoading: usageLoading } = useQuery({
    queryKey: ['data-sources', 'usage'],
    queryFn: dataSourcesService.getDataSourceUsage,
  });

  // Fetch rate limits
  const { data: rateLimits, isLoading: limitsLoading } = useQuery({
    queryKey: ['data-sources', 'rate-limits'],
    queryFn: dataSourcesService.getRateLimits,
  });

  // Fetch collection status
  const { data: collectionStatus, isLoading: collectionLoading } = useQuery({
    queryKey: ['collection', 'status'],
    queryFn: dataSourcesService.getCollectionStatus,
    refetchInterval: 5000, // Refetch every 5 seconds
  });

  // Fetch collection history
  const { data: collectionHistory } = useQuery({
    queryKey: ['collection', 'history'],
    queryFn: () => dataSourcesService.getCollectionHistory(1, 10),
  });

  // Test connection mutation
  const testConnectionMutation = useMutation({
    mutationFn: dataSourcesService.testDataSourceConnection,
    onSuccess: (data) => {
      toast({
        title: data.success ? 'Connection Successful' : 'Connection Failed',
        description: data.message,
        variant: data.success ? 'default' : 'destructive',
      });
      setTestingSource(null);
      queryClient.invalidateQueries({ queryKey: ['data-sources', 'status'] });
    },
    onError: (error: any) => {
      toast({
        title: 'Test Failed',
        description: error.detail || 'Failed to test connection',
        variant: 'destructive',
      });
      setTestingSource(null);
    },
  });

  // Trigger collection mutation
  const triggerCollectionMutation = useMutation({
    mutationFn: ({ source }: { source: CollectionSource }) =>
      dataSourcesService.triggerCollection(source, false),
    onSuccess: (data) => {
      toast({
        title: 'Collection Started',
        description: data.message,
      });
      queryClient.invalidateQueries({ queryKey: ['collection'] });
    },
    onError: (error: any) => {
      toast({
        title: 'Error',
        description: error.detail || 'Failed to trigger collection',
        variant: 'destructive',
      });
    },
  });

  const handleTestConnection = (source: DataSourceType) => {
    setTestingSource(source);
    testConnectionMutation.mutate(source);
  };

  const handleTriggerCollection = (source: CollectionSource) => {
    triggerCollectionMutation.mutate({ source });
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'active':
        return <CheckCircle className="h-5 w-5 text-green-500" />;
      case 'error':
        return <XCircle className="h-5 w-5 text-red-500" />;
      case 'rate_limited':
        return <AlertCircle className="h-5 w-5 text-yellow-500" />;
      default:
        return <Clock className="h-5 w-5 text-gray-500" />;
    }
  };

  const getStatusBadge = (status: string) => {
    const variants: Record<string, any> = {
      active: 'default',
      error: 'destructive',
      rate_limited: 'secondary',
      inactive: 'outline',
    };
    return (
      <Badge variant={variants[status] || 'outline'}>
        {status.replace('_', ' ').toUpperCase()}
      </Badge>
    );
  };

  const getHealthBadge = (health: string) => {
    const colors: Record<string, string> = {
      healthy: 'bg-green-500',
      degraded: 'bg-yellow-500',
      critical: 'bg-red-500',
    };
    return (
      <Badge className={colors[health] || 'bg-gray-500'}>
        {health.toUpperCase()}
      </Badge>
    );
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Data Sources</h1>
        <p className="text-muted-foreground">
          Monitor data source connections and manage collection
        </p>
      </div>

      {/* Overall Health */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>System Health</CardTitle>
              <CardDescription>Overall data collection system status</CardDescription>
            </div>
            {statusData && getHealthBadge(statusData.overall_health)}
          </div>
        </CardHeader>
        <CardContent>
          <div className="text-sm text-muted-foreground">
            Last updated: {statusData ? format(new Date(statusData.last_updated), 'PPpp') : '-'}
          </div>
        </CardContent>
      </Card>

      <Tabs defaultValue="sources" className="space-y-4">
        <TabsList>
          <TabsTrigger value="sources">Data Sources</TabsTrigger>
          <TabsTrigger value="collection">Collection</TabsTrigger>
          <TabsTrigger value="usage">Usage & Limits</TabsTrigger>
        </TabsList>

        {/* Data Sources Tab */}
        <TabsContent value="sources" className="space-y-4">
          <div className="grid gap-4 md:grid-cols-3">
            {statusLoading ? (
              <div className="col-span-3 text-center py-8">Loading data sources...</div>
            ) : (
              statusData?.sources.map((source) => (
                <Card key={source.name}>
                  <CardHeader>
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <Database className="h-5 w-5" />
                        <CardTitle className="text-lg capitalize">{source.name}</CardTitle>
                      </div>
                      {getStatusIcon(source.status)}
                    </div>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="space-y-2">
                      <div className="flex justify-between text-sm">
                        <span className="text-muted-foreground">Status</span>
                        {getStatusBadge(source.status)}
                      </div>
                      <div className="flex justify-between text-sm">
                        <span className="text-muted-foreground">Configured</span>
                        <span>{source.is_configured ? 'Yes' : 'No'}</span>
                      </div>
                      <div className="flex justify-between text-sm">
                        <span className="text-muted-foreground">Success Rate</span>
                        <span>{source.success_rate.toFixed(1)}%</span>
                      </div>
                      <div className="flex justify-between text-sm">
                        <span className="text-muted-foreground">Total Fetches</span>
                        <span>{source.total_fetches.toLocaleString()}</span>
                      </div>
                      {source.last_successful_fetch && (
                        <div className="flex justify-between text-sm">
                          <span className="text-muted-foreground">Last Success</span>
                          <span>{format(new Date(source.last_successful_fetch), 'MMM d, HH:mm')}</span>
                        </div>
                      )}
                      {source.last_error && (
                        <div className="text-sm text-red-500">
                          <span className="font-medium">Last Error:</span>
                          <p className="text-xs mt-1">{source.last_error}</p>
                        </div>
                      )}
                    </div>
                    <Button
                      variant="outline"
                      size="sm"
                      className="w-full"
                      onClick={() => handleTestConnection(source.name)}
                      disabled={testingSource === source.name}
                    >
                      {testingSource === source.name ? (
                        <>
                          <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                          Testing...
                        </>
                      ) : (
                        <>
                          <Activity className="h-4 w-4 mr-2" />
                          Test Connection
                        </>
                      )}
                    </Button>
                  </CardContent>
                </Card>
              ))
            )}
          </div>
        </TabsContent>

        {/* Collection Tab */}
        <TabsContent value="collection" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Manual Collection</CardTitle>
              <CardDescription>
                Trigger data collection manually
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="flex gap-2">
                <Button
                  onClick={() => handleTriggerCollection('news')}
                  disabled={triggerCollectionMutation.isPending || collectionStatus?.is_running}
                >
                  <Play className="h-4 w-4 mr-2" />
                  Collect News
                </Button>
                <Button
                  onClick={() => handleTriggerCollection('social')}
                  disabled={triggerCollectionMutation.isPending || collectionStatus?.is_running}
                >
                  <Play className="h-4 w-4 mr-2" />
                  Collect Social
                </Button>
                <Button
                  onClick={() => handleTriggerCollection('all')}
                  disabled={triggerCollectionMutation.isPending || collectionStatus?.is_running}
                >
                  <Play className="h-4 w-4 mr-2" />
                  Collect All
                </Button>
              </div>
            </CardContent>
          </Card>

          {collectionStatus?.is_running && (
            <Card>
              <CardHeader>
                <CardTitle>Collection in Progress</CardTitle>
                <CardDescription>
                  Currently collecting from {collectionStatus.current_source}
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {collectionStatus.progress && (
                  <>
                    <Progress value={collectionStatus.progress.percentage} />
                    <div className="flex justify-between text-sm text-muted-foreground">
                      <span>
                        {collectionStatus.progress.completed} / {collectionStatus.progress.total}
                      </span>
                      <span>{collectionStatus.progress.percentage.toFixed(1)}%</span>
                    </div>
                  </>
                )}
                <div className="text-sm text-muted-foreground">
                  Started: {collectionStatus.started_at ? format(new Date(collectionStatus.started_at), 'PPpp') : '-'}
                </div>
              </CardContent>
            </Card>
          )}

          <Card>
            <CardHeader>
              <CardTitle>Collection History</CardTitle>
              <CardDescription>Recent collection runs</CardDescription>
            </CardHeader>
            <CardContent>
              {collectionHistory?.history.length === 0 ? (
                <div className="text-center py-8 text-muted-foreground">
                  No collection history available
                </div>
              ) : (
                <div className="space-y-3">
                  {collectionHistory?.history.map((entry) => (
                    <div key={entry.id} className="flex items-center justify-between p-3 border rounded-lg">
                      <div>
                        <div className="font-medium capitalize">{entry.source}</div>
                        <div className="text-sm text-muted-foreground">
                          {format(new Date(entry.started_at), 'MMM d, yyyy HH:mm')}
                        </div>
                      </div>
                      <div className="text-right">
                        <Badge variant={entry.status === 'success' ? 'default' : 'destructive'}>
                          {entry.status}
                        </Badge>
                        <div className="text-sm text-muted-foreground mt-1">
                          {entry.items_collected} items • {entry.duration_seconds}s
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        {/* Usage & Limits Tab */}
        <TabsContent value="usage" className="space-y-4">
          <div className="grid gap-4 md:grid-cols-2">
            {usageLoading ? (
              <div className="col-span-2 text-center py-8">Loading usage data...</div>
            ) : (
              usageData?.usage.map((usage) => (
                <Card key={`${usage.source}-${usage.period}`}>
                  <CardHeader>
                    <CardTitle className="text-lg capitalize">{usage.source}</CardTitle>
                    <CardDescription>{usage.period}ly usage</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div>
                      <div className="flex justify-between text-sm mb-2">
                        <span>Requests</span>
                        <span>
                          {usage.requests_made.toLocaleString()} / {usage.requests_limit.toLocaleString()}
                        </span>
                      </div>
                      <Progress value={usage.usage_percentage} />
                      <div className="text-xs text-muted-foreground mt-1">
                        {usage.usage_percentage.toFixed(1)}% used
                      </div>
                    </div>
                    {usage.reset_time && (
                      <div className="text-sm text-muted-foreground">
                        Resets: {format(new Date(usage.reset_time), 'PPp')}
                      </div>
                    )}
                    {usage.cost !== undefined && (
                      <div className="text-sm">
                        <span className="text-muted-foreground">Cost:</span>{' '}
                        <span className="font-medium">${usage.cost.toFixed(2)}</span>
                      </div>
                    )}
                  </CardContent>
                </Card>
              ))
            )}
          </div>

          {rateLimits?.any_limited && (
            <Card className="border-yellow-500">
              <CardHeader>
                <CardTitle className="text-yellow-600">Rate Limits Active</CardTitle>
                <CardDescription>
                  Some data sources are currently rate limited
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-2">
                  {rateLimits.limits
                    .filter((limit) => limit.is_limited)
                    .map((limit) => (
                      <div key={limit.source} className="flex justify-between items-center p-2 bg-yellow-50 rounded">
                        <span className="font-medium capitalize">{limit.source}</span>
                        <span className="text-sm text-muted-foreground">
                          Resets: {format(new Date(limit.reset_time), 'PPp')}
                        </span>
                      </div>
                    ))}
                </div>
              </CardContent>
            </Card>
          )}
        </TabsContent>
      </Tabs>
    </div>
  );
};

export default DataSourcesPage;