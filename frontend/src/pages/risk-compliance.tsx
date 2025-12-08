import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { useEffect, useState } from 'react';
import { generateRisks } from '@/services/mockData';
import { Badge } from '@/components/ui/badge';
import { AlertTriangle, Shield, TrendingUp, CheckCircle } from 'lucide-react';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Button } from '@/components/ui/button';
import { PieChart, Pie, Cell, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip } from 'recharts';

export default function RiskCompliance() {
  const [risks, setRisks] = useState<any[]>([]);

  useEffect(() => {
    setRisks(generateRisks());
  }, []);

  const criticalRisks = risks.filter(r => r.severity === 'critical').length;
  const highRisks = risks.filter(r => r.severity === 'high').length;
  const openRisks = risks.filter(r => r.status === 'open').length;
  const resolvedRisks = risks.filter(r => r.status === 'resolved').length;

  const severityData = [
    { name: 'Critical', value: criticalRisks, color: '#DC3545' },
    { name: 'High', value: highRisks, color: '#FFA500' },
    { name: 'Medium', value: risks.filter(r => r.severity === 'medium').length, color: '#FFC107' },
    { name: 'Low', value: risks.filter(r => r.severity === 'low').length, color: '#28A745' }
  ];

  const categoryData = risks.reduce((acc, risk) => {
    const existing = acc.find(item => item.category === risk.category);
    if (existing) {
      existing.count++;
    } else {
      acc.push({ category: risk.category, count: 1 });
    }
    return acc;
  }, [] as any[]);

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
      case 'in-progress': return 'default';
      case 'resolved': return 'secondary';
      default: return 'secondary';
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Risk & Compliance Monitoring</h1>
        <p className="text-muted-foreground mt-1">
          AI-powered risk detection and compliance tracking
        </p>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Critical Risks</CardTitle>
            <AlertTriangle className="h-4 w-4 text-red-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-red-600">{criticalRisks}</div>
            <p className="text-xs text-muted-foreground mt-1">Immediate attention required</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">High Priority</CardTitle>
            <AlertTriangle className="h-4 w-4 text-orange-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-orange-600">{highRisks}</div>
            <p className="text-xs text-muted-foreground mt-1">Action needed soon</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Open Risks</CardTitle>
            <Shield className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{openRisks}</div>
            <p className="text-xs text-muted-foreground mt-1">Awaiting assignment</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Resolved</CardTitle>
            <CheckCircle className="h-4 w-4 text-green-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-green-600">{resolvedRisks}</div>
            <p className="text-xs text-muted-foreground mt-1">
              <TrendingUp className="inline h-3 w-3 mr-1" />
              This month
            </p>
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
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Risks by Category</CardTitle>
            <CardDescription>Distribution across risk categories</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={categoryData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="category" tick={{ fontSize: 10 }} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="#0066CC" />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* Risk List */}
      <Card>
        <CardHeader>
          <CardTitle>Risk Dashboard</CardTitle>
          <CardDescription>All identified risks and their status</CardDescription>
        </CardHeader>
        <CardContent>
          <Tabs defaultValue="all">
            <TabsList>
              <TabsTrigger value="all">All Risks</TabsTrigger>
              <TabsTrigger value="critical">Critical</TabsTrigger>
              <TabsTrigger value="open">Open</TabsTrigger>
              <TabsTrigger value="ai-ethics">AI Ethics</TabsTrigger>
            </TabsList>
            <TabsContent value="all" className="space-y-4 mt-4">
              {risks.map((risk) => (
                <div key={risk.id} className="p-4 border rounded-lg">
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-2">
                        <h3 className="font-semibold">{risk.title}</h3>
                        <Badge variant={getSeverityColor(risk.severity)}>
                          {risk.severity}
                        </Badge>
                        <Badge variant={getStatusColor(risk.status)}>
                          {risk.status}
                        </Badge>
                        <Badge variant="outline">{risk.category}</Badge>
                      </div>
                      <p className="text-sm text-muted-foreground">{risk.description}</p>
                    </div>
                    <Button size="sm" variant="outline">
                      View Details
                    </Button>
                  </div>
                  <div className="flex items-center gap-4 text-xs text-muted-foreground">
                    <span>ID: {risk.id}</span>
                    <span>•</span>
                    <span>Detected: {new Date(risk.timestamp).toLocaleDateString()}</span>
                    {risk.assignedTo && (
                      <>
                        <span>•</span>
                        <span>Assigned to: {risk.assignedTo}</span>
                      </>
                    )}
                  </div>
                </div>
              ))}
            </TabsContent>
            <TabsContent value="critical" className="space-y-4 mt-4">
              {risks.filter(r => r.severity === 'critical').map((risk) => (
                <div key={risk.id} className="p-4 border rounded-lg border-red-200 bg-red-50">
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-2">
                        <h3 className="font-semibold">{risk.title}</h3>
                        <Badge variant="destructive">{risk.severity}</Badge>
                        <Badge variant={getStatusColor(risk.status)}>{risk.status}</Badge>
                      </div>
                      <p className="text-sm text-muted-foreground">{risk.description}</p>
                    </div>
                    <Button size="sm" variant="destructive">
                      Take Action
                    </Button>
                  </div>
                </div>
              ))}
            </TabsContent>
            <TabsContent value="open" className="space-y-4 mt-4">
              {risks.filter(r => r.status === 'open').map((risk) => (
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
              ))}
            </TabsContent>
            <TabsContent value="ai-ethics" className="space-y-4 mt-4">
              {risks.filter(r => r.category === 'ai-ethics').map((risk) => (
                <div key={risk.id} className="p-4 border rounded-lg">
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-2">
                        <h3 className="font-semibold">{risk.title}</h3>
                        <Badge variant={getSeverityColor(risk.severity)}>{risk.severity}</Badge>
                        <Badge variant="outline">AI Ethics</Badge>
                      </div>
                      <p className="text-sm text-muted-foreground">{risk.description}</p>
                    </div>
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