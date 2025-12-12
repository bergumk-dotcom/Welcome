import { Toaster } from "@/components/ui/toaster";
import { Toaster as Sonner } from "@/components/ui/sonner";
import { TooltipProvider } from "@/components/ui/tooltip";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider } from "./contexts/AuthContext";
import { DashboardLayout } from "./components/layout/dashboard-layout";
import ProtectedRoute from "./components/ProtectedRoute";
import { PermissionGuard } from "./components/auth/PermissionGuard";
import { Scope } from "./types/auth";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Overview from "./pages/overview";
import MarketInsights from "./pages/market-insights";
import PartnerAlignment from "./pages/partner-alignment";
import SocialMonitoring from "./pages/social-monitoring";
import SentimentAnalysis from "./pages/sentiment-analysis";
import RiskCompliance from "./pages/risk-compliance";
import AIInvestments from "./pages/ai-investments";
import AdminDashboard from "./pages/admin";
import AnalyticsDashboard from "./pages/analytics";
import ReportsPage from "./pages/reports";
import DataSourcesPage from "./pages/data-sources";
import NotFound from "./pages/NotFound";

const queryClient = new QueryClient();

const App = () => (
  <QueryClientProvider client={queryClient}>
    <TooltipProvider>
      <Toaster />
      <Sonner />
      <BrowserRouter>
        <AuthProvider>
          <Routes>
            {/* Public routes */}
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
            
            {/* Protected routes */}
            <Route
              path="/"
              element={
                <ProtectedRoute>
                  <DashboardLayout>
                    <Overview />
                  </DashboardLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/market-insights"
              element={
                <ProtectedRoute>
                  <DashboardLayout>
                    <MarketInsights />
                  </DashboardLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/partner-alignment"
              element={
                <ProtectedRoute>
                  <DashboardLayout>
                    <PartnerAlignment />
                  </DashboardLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/social-monitoring"
              element={
                <ProtectedRoute>
                  <DashboardLayout>
                    <SocialMonitoring />
                  </DashboardLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/sentiment-analysis"
              element={
                <ProtectedRoute>
                  <DashboardLayout>
                    <SentimentAnalysis />
                  </DashboardLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/risk-compliance"
              element={
                <ProtectedRoute>
                  <DashboardLayout>
                    <RiskCompliance />
                  </DashboardLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/ai-investments"
              element={
                <ProtectedRoute>
                  <DashboardLayout>
                    <AIInvestments />
                  </DashboardLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/admin"
              element={
                <ProtectedRoute>
                  <PermissionGuard requiredScope={Scope.SYSTEM_ADMIN}>
                    <DashboardLayout>
                      <AdminDashboard />
                    </DashboardLayout>
                  </PermissionGuard>
                </ProtectedRoute>
              }
            />
            <Route
              path="/analytics"
              element={
                <ProtectedRoute>
                  <DashboardLayout>
                    <AnalyticsDashboard />
                  </DashboardLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/reports"
              element={
                <ProtectedRoute>
                  <DashboardLayout>
                    <ReportsPage />
                  </DashboardLayout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/data-sources"
              element={
                <ProtectedRoute>
                  <PermissionGuard requiredScope={Scope.SYSTEM_ADMIN}>
                    <DashboardLayout>
                      <DataSourcesPage />
                    </DashboardLayout>
                  </PermissionGuard>
                </ProtectedRoute>
              }
            />
            
            {/* 404 route */}
            <Route path="*" element={<NotFound />} />
          </Routes>
        </AuthProvider>
      </BrowserRouter>
    </TooltipProvider>
  </QueryClientProvider>
);

export default App;