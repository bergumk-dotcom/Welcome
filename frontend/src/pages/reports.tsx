/**
 * Reports Page
 * Generate, view, and download reports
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
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { useToast } from '@/hooks/use-toast';
import * as reportsService from '@/services/reports';
import { ReportType, ReportFormat, GenerateReportRequest } from '@/types/reports';
import { FileText, Download, Trash2, Clock, CheckCircle, XCircle, Plus } from 'lucide-react';
import { format } from 'date-fns';
import { Checkbox } from '@/components/ui/checkbox';
import { Label } from '@/components/ui/label';

const ReportsPage = () => {
  const { toast } = useToast();
  const queryClient = useQueryClient();
  const [page, setPage] = useState(1);
  const [isGenerateDialogOpen, setIsGenerateDialogOpen] = useState(false);
  const [newReport, setNewReport] = useState<Partial<GenerateReportRequest>>({
    type: 'executive_summary',
    format: 'pdf',
    filters: {
      include_charts: true,
      include_raw_data: false,
    },
  });

  // Fetch reports
  const { data: reportsData, isLoading } = useQuery({
    queryKey: ['reports', page],
    queryFn: () => reportsService.getReports({ page, page_size: 20 }),
    refetchInterval: 5000, // Refetch every 5 seconds to update status
  });

  // Generate report mutation
  const generateMutation = useMutation({
    mutationFn: reportsService.generateReport,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['reports'] });
      setIsGenerateDialogOpen(false);
      toast({
        title: 'Report Generation Started',
        description: 'Your report is being generated. You will be notified when it is ready.',
      });
      // Reset form
      setNewReport({
        type: 'executive_summary',
        format: 'pdf',
        filters: {
          include_charts: true,
          include_raw_data: false,
        },
      });
    },
    onError: (error: any) => {
      toast({
        title: 'Error',
        description: error.detail || 'Failed to generate report',
        variant: 'destructive',
      });
    },
  });

  // Download report mutation
  const downloadMutation = useMutation({
    mutationFn: reportsService.downloadReport,
    onSuccess: () => {
      toast({
        title: 'Success',
        description: 'Report downloaded successfully',
      });
    },
    onError: (error: any) => {
      toast({
        title: 'Error',
        description: error.detail || 'Failed to download report',
        variant: 'destructive',
      });
    },
  });

  // Delete report mutation
  const deleteMutation = useMutation({
    mutationFn: reportsService.deleteReport,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['reports'] });
      toast({
        title: 'Success',
        description: 'Report deleted successfully',
      });
    },
    onError: (error: any) => {
      toast({
        title: 'Error',
        description: error.detail || 'Failed to delete report',
        variant: 'destructive',
      });
    },
  });

  const handleGenerate = () => {
    if (!newReport.type || !newReport.format) {
      toast({
        title: 'Error',
        description: 'Please select report type and format',
        variant: 'destructive',
      });
      return;
    }
    generateMutation.mutate(newReport as GenerateReportRequest);
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'completed':
        return (
          <Badge className="bg-green-500">
            <CheckCircle className="h-3 w-3 mr-1" />
            Completed
          </Badge>
        );
      case 'processing':
        return (
          <Badge className="bg-blue-500">
            <Clock className="h-3 w-3 mr-1" />
            Processing
          </Badge>
        );
      case 'failed':
        return (
          <Badge className="bg-red-500">
            <XCircle className="h-3 w-3 mr-1" />
            Failed
          </Badge>
        );
      default:
        return (
          <Badge variant="outline">
            <Clock className="h-3 w-3 mr-1" />
            Pending
          </Badge>
        );
    }
  };

  const getReportTypeName = (type: string) => {
    const names: Record<string, string> = {
      risk_analysis: 'Risk Analysis',
      partner_performance: 'Partner Performance',
      investment_opportunities: 'Investment Opportunities',
      executive_summary: 'Executive Summary',
    };
    return names[type] || type;
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Reports</h1>
          <p className="text-muted-foreground">
            Generate and download custom reports
          </p>
        </div>
        <Dialog open={isGenerateDialogOpen} onOpenChange={setIsGenerateDialogOpen}>
          <DialogTrigger asChild>
            <Button>
              <Plus className="h-4 w-4 mr-2" />
              Generate Report
            </Button>
          </DialogTrigger>
          <DialogContent className="sm:max-w-[500px]">
            <DialogHeader>
              <DialogTitle>Generate New Report</DialogTitle>
              <DialogDescription>
                Configure and generate a custom report
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-4 py-4">
              <div className="space-y-2">
                <Label>Report Type</Label>
                <Select
                  value={newReport.type}
                  onValueChange={(value) =>
                    setNewReport({ ...newReport, type: value as ReportType })
                  }
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="executive_summary">Executive Summary</SelectItem>
                    <SelectItem value="risk_analysis">Risk Analysis</SelectItem>
                    <SelectItem value="partner_performance">Partner Performance</SelectItem>
                    <SelectItem value="investment_opportunities">Investment Opportunities</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <Label>Format</Label>
                <Select
                  value={newReport.format}
                  onValueChange={(value) =>
                    setNewReport({ ...newReport, format: value as ReportFormat })
                  }
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="pdf">PDF</SelectItem>
                    <SelectItem value="excel">Excel</SelectItem>
                    <SelectItem value="csv">CSV</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-3">
                <Label>Options</Label>
                <div className="flex items-center space-x-2">
                  <Checkbox
                    id="charts"
                    checked={newReport.filters?.include_charts}
                    onCheckedChange={(checked) =>
                      setNewReport({
                        ...newReport,
                        filters: { ...newReport.filters, include_charts: checked as boolean },
                      })
                    }
                  />
                  <label htmlFor="charts" className="text-sm cursor-pointer">
                    Include charts and visualizations
                  </label>
                </div>
                <div className="flex items-center space-x-2">
                  <Checkbox
                    id="raw-data"
                    checked={newReport.filters?.include_raw_data}
                    onCheckedChange={(checked) =>
                      setNewReport({
                        ...newReport,
                        filters: { ...newReport.filters, include_raw_data: checked as boolean },
                      })
                    }
                  />
                  <label htmlFor="raw-data" className="text-sm cursor-pointer">
                    Include raw data tables
                  </label>
                </div>
                <div className="flex items-center space-x-2">
                  <Checkbox
                    id="email"
                    checked={newReport.email_when_ready}
                    onCheckedChange={(checked) =>
                      setNewReport({ ...newReport, email_when_ready: checked as boolean })
                    }
                  />
                  <label htmlFor="email" className="text-sm cursor-pointer">
                    Email me when report is ready
                  </label>
                </div>
              </div>
            </div>
            <DialogFooter>
              <Button variant="outline" onClick={() => setIsGenerateDialogOpen(false)}>
                Cancel
              </Button>
              <Button onClick={handleGenerate} disabled={generateMutation.isPending}>
                {generateMutation.isPending ? 'Generating...' : 'Generate'}
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Generated Reports</CardTitle>
          <CardDescription>
            View and download your generated reports
          </CardDescription>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="text-center py-8">Loading reports...</div>
          ) : reportsData?.reports.length === 0 ? (
            <div className="text-center py-8 text-muted-foreground">
              <FileText className="h-12 w-12 mx-auto mb-4 opacity-50" />
              <p>No reports generated yet</p>
              <p className="text-sm">Click "Generate Report" to create your first report</p>
            </div>
          ) : (
            <>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Title</TableHead>
                    <TableHead>Type</TableHead>
                    <TableHead>Format</TableHead>
                    <TableHead>Status</TableHead>
                    <TableHead>Created</TableHead>
                    <TableHead>Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {reportsData?.reports.map((report) => (
                    <TableRow key={report.id}>
                      <TableCell className="font-medium">{report.title}</TableCell>
                      <TableCell>{getReportTypeName(report.type)}</TableCell>
                      <TableCell>
                        <Badge variant="outline">{report.format.toUpperCase()}</Badge>
                      </TableCell>
                      <TableCell>{getStatusBadge(report.status)}</TableCell>
                      <TableCell>
                        {format(new Date(report.created_at), 'MMM d, yyyy HH:mm')}
                      </TableCell>
                      <TableCell>
                        <div className="flex gap-2">
                          {report.status === 'completed' && (
                            <Button
                              variant="outline"
                              size="sm"
                              onClick={() => downloadMutation.mutate(report.id)}
                              disabled={downloadMutation.isPending}
                            >
                              <Download className="h-4 w-4" />
                            </Button>
                          )}
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => deleteMutation.mutate(report.id)}
                            disabled={deleteMutation.isPending}
                          >
                            <Trash2 className="h-4 w-4" />
                          </Button>
                        </div>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>

              {/* Pagination */}
              <div className="flex items-center justify-between mt-4">
                <div className="text-sm text-muted-foreground">
                  Showing {((page - 1) * 20) + 1} to{' '}
                  {Math.min(page * 20, reportsData?.total || 0)} of{' '}
                  {reportsData?.total || 0} reports
                </div>
                <div className="flex gap-2">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setPage((p) => Math.max(1, p - 1))}
                    disabled={page === 1}
                  >
                    Previous
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setPage((p) => p + 1)}
                    disabled={!reportsData || page * 20 >= reportsData.total}
                  >
                    Next
                  </Button>
                </div>
              </div>
            </>
          )}
        </CardContent>
      </Card>
    </div>
  );
};

export default ReportsPage;