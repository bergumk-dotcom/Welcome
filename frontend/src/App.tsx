import { Toaster } from "@/components/ui/toaster";
import { Toaster as Sonner } from "@/components/ui/sonner";
import { TooltipProvider } from "@/components/ui/tooltip";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { DashboardLayout } from "./components/layout/dashboard-layout";
import Overview from "./pages/overview";
import MarketInsights from "./pages/market-insights";
import PartnerAlignment from "./pages/partner-alignment";
import SocialMonitoring from "./pages/social-monitoring";
import SentimentAnalysis from "./pages/sentiment-analysis";
import RiskCompliance from "./pages/risk-compliance";
import AIInvestments from "./pages/ai-investments";
import NotFound from "./pages/NotFound";

const queryClient = new QueryClient();

const App = () => (
  <QueryClientProvider client={queryClient}>
    <TooltipProvider>
      <Toaster />
      <Sonner />
      <BrowserRouter>
        <DashboardLayout>
          <Routes>
            <Route path="/" element={<Overview />} />
            <Route path="/market-insights" element={<MarketInsights />} />
            <Route path="/partner-alignment" element={<PartnerAlignment />} />
            <Route path="/social-monitoring" element={<SocialMonitoring />} />
            <Route path="/sentiment-analysis" element={<SentimentAnalysis />} />
            <Route path="/risk-compliance" element={<RiskCompliance />} />
            <Route path="/ai-investments" element={<AIInvestments />} />
            <Route path="*" element={<NotFound />} />
          </Routes>
        </DashboardLayout>
      </BrowserRouter>
    </TooltipProvider>
  </QueryClientProvider>
);

export default App;