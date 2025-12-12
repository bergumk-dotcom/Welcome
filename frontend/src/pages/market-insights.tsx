import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { useState } from 'react';
import { useMentions, useSummary } from '@/hooks/use-insights';
import { Search, Download, AlertTriangle } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import { Skeleton } from '@/components/ui/skeleton';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { useToast } from '@/hooks/use-toast';
import * as exportsService from '@/services/exports';

export default function MarketInsights() {
  const { toast } = useToast();
  const [searchQuery, setSearchQuery] = useState('AI');
  const [searchInput, setSearchInput] = useState('AI');
  const [isExporting, setIsExporting] = useState(false);
  
  const { data: mentions, loading: mentionsLoading, error: mentionsError } = useMentions({
    query: searchQuery,
    limit: 20,
  });
  
  const { data: summary, loading: summaryLoading, error: summaryError } = useSummary();

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchInput.trim()) {
      setSearchQuery(searchInput.trim());
    }
  };

  const handleExport = async () => {
    setIsExporting(true);
    try {
      await exportsService.exportMentions('csv', { query: searchQuery });
      toast({
        title: 'Export Successful',
        description: 'Mentions data has been exported',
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
  if (mentionsError || summaryError) {
    return (
      <div className="space-y-6">
        <Alert variant="destructive">
          <AlertTriangle className="h-4 w-4" />
          <AlertDescription>
            Failed to load market insights. Please try again later.
            {mentionsError && <div className="text-xs mt-1">Mentions: {mentionsError.detail}</div>}
            {summaryError && <div className="text-xs mt-1">Summary: {summaryError.detail}</div>}
          </AlertDescription>
        </Alert>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Market Insights</h1>
          <p className="text-muted-foreground mt-1">
            Comprehensive market intelligence and trend analysis
          </p>
        </div>
        <Button onClick={handleExport} disabled={isExporting}>
          <Download className="mr-2 h-4 w-4" />
          {isExporting ? 'Exporting...' : 'Export Report'}
        </Button>
      </div>

      {/* Search Bar */}
      <Card>
        <CardContent className="pt-6">
          <form onSubmit={handleSearch} className="flex gap-2">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
              <Input
                type="text"
                placeholder="Search mentions (e.g., AI, machine learning, technology...)"
                value={searchInput}
                onChange={(e) => setSearchInput(e.target.value)}
                className="pl-10"
              />
            </div>
            <Button type="submit">Search</Button>
          </form>
        </CardContent>
      </Card>

      {/* Market Overview Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium">Total Mentions</CardTitle>
          </CardHeader>
          <CardContent>
            {summaryLoading ? (
              <Skeleton className="h-8 w-20" />
            ) : (
              <>
                <div className="text-2xl font-bold">{summary?.total_mentions || 0}</div>
                <p className="text-xs text-muted-foreground mt-1">
                  Across all platforms
                </p>
              </>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium">Total Articles</CardTitle>
          </CardHeader>
          <CardContent>
            {summaryLoading ? (
              <Skeleton className="h-8 w-20" />
            ) : (
              <>
                <div className="text-2xl font-bold">{summary?.total_articles || 0}</div>
                <p className="text-xs text-muted-foreground mt-1">
                  News and publications
                </p>
              </>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium">Search Results</CardTitle>
          </CardHeader>
          <CardContent>
            {mentionsLoading ? (
              <Skeleton className="h-8 w-20" />
            ) : (
              <>
                <div className="text-2xl font-bold">{mentions?.total || 0}</div>
                <p className="text-xs text-muted-foreground mt-1">
                  For "{searchQuery}"
                </p>
              </>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Top Keywords */}
      <Card>
        <CardHeader>
          <CardTitle>Top Keywords</CardTitle>
          <CardDescription>Most mentioned keywords across all sources</CardDescription>
        </CardHeader>
        <CardContent>
          {summaryLoading ? (
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
              {[1, 2, 3, 4, 5, 6, 7, 8].map((i) => (
                <Skeleton key={i} className="h-12 w-full" />
              ))}
            </div>
          ) : summary?.top_keywords && summary.top_keywords.length > 0 ? (
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
              {summary.top_keywords.map((keyword, index) => (
                <div key={index} className="flex items-center justify-between p-3 border rounded-lg">
                  <span className="text-sm font-medium truncate">{keyword.keyword}</span>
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

      {/* Search Results */}
      <Card>
        <CardHeader>
          <CardTitle>Search Results for "{searchQuery}"</CardTitle>
          <CardDescription>
            {mentionsLoading ? (
              'Loading...'
            ) : (
              `Found ${mentions?.total || 0} mentions (showing ${mentions?.results.length || 0})`
            )}
          </CardDescription>
        </CardHeader>
        <CardContent>
          {mentionsLoading ? (
            <div className="space-y-4">
              {[1, 2, 3, 4, 5].map((i) => (
                <Skeleton key={i} className="h-24 w-full" />
              ))}
            </div>
          ) : mentions?.results && mentions.results.length > 0 ? (
            <div className="space-y-4">
              {mentions.results.map((mention) => (
                <div key={mention.id} className="flex items-start gap-3 p-4 border rounded-lg">
                  <Badge variant={
                    mention.source.sentiment.label === 'positive' ? 'default' : 
                    mention.source.sentiment.label === 'negative' ? 'destructive' : 
                    'secondary'
                  }>
                    {mention.source.sentiment.label}
                  </Badge>
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-2">
                      <span className="text-sm font-medium">{mention.source.username}</span>
                      <Badge variant="outline">{mention.source.platform}</Badge>
                      <span className="text-xs text-muted-foreground">
                        Score: {mention.score.toFixed(2)}
                      </span>
                    </div>
                    <p className="text-sm">{mention.source.text}</p>
                    <div className="flex items-center gap-4 mt-2">
                      <span className="text-xs text-muted-foreground">
                        {new Date(mention.source.created_at).toLocaleDateString()}
                      </span>
                      <Badge variant="outline" className="text-xs">
                        Confidence: {mention.source.sentiment.confidence}
                      </Badge>
                      <span className="text-xs text-muted-foreground">
                        Sentiment Score: {mention.source.sentiment.score.toFixed(2)}
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center text-muted-foreground py-8">
              No mentions found for "{searchQuery}". Try a different search term.
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}