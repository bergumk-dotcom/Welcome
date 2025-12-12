import { Link, useLocation } from 'react-router-dom';
import {
  LayoutDashboard,
  TrendingUp,
  Users,
  MessageSquare,
  Heart,
  AlertTriangle,
  Lightbulb,
  ChevronLeft,
  ChevronRight,
  BarChart3,
  FileText,
  Database,
  Shield
} from 'lucide-react';
import { cn } from '@/lib/utils';
import { Button } from '@/components/ui/button';
import { useState } from 'react';
import { useAuth } from '@/contexts/AuthContext';
import { Scope } from '@/types/auth';

const navigationItems = [
  { name: 'Overview', path: '/', icon: LayoutDashboard },
  { name: 'Market Insights', path: '/market-insights', icon: TrendingUp },
  { name: 'Partner Alignment', path: '/partner-alignment', icon: Users },
  { name: 'Social Monitoring', path: '/social-monitoring', icon: MessageSquare },
  { name: 'Sentiment Analysis', path: '/sentiment-analysis', icon: Heart },
  { name: 'Risk & Compliance', path: '/risk-compliance', icon: AlertTriangle },
  { name: 'AI Investments', path: '/ai-investments', icon: Lightbulb },
  { name: 'Analytics', path: '/analytics', icon: BarChart3 },
  { name: 'Reports', path: '/reports', icon: FileText },
];

const adminNavigationItems = [
  { name: 'Admin Dashboard', path: '/admin', icon: Shield, requiredScope: Scope.SYSTEM_ADMIN },
  { name: 'Data Sources', path: '/data-sources', icon: Database, requiredScope: Scope.SYSTEM_ADMIN },
];

export const Sidebar = () => {
  const location = useLocation();
  const { hasScope } = useAuth();
  const [collapsed, setCollapsed] = useState(false);

  return (
    <div 
      className={cn(
        "bg-sidebar border-r border-sidebar-border h-screen sticky top-0 transition-all duration-300",
        collapsed ? "w-16" : "w-64"
      )}
    >
      <div className="flex flex-col h-full">
        {/* Logo */}
        <div className="p-4 border-b border-sidebar-border flex items-center justify-between">
          {!collapsed && (
            <h1 className="text-xl font-bold text-sidebar-foreground">
              Market Intel
            </h1>
          )}
          <Button
            variant="ghost"
            size="icon"
            onClick={() => setCollapsed(!collapsed)}
            className="ml-auto"
          >
            {collapsed ? <ChevronRight size={20} /> : <ChevronLeft size={20} />}
          </Button>
        </div>

        {/* Navigation */}
        <nav className="flex-1 p-4 space-y-2 overflow-y-auto">
          {/* Main Navigation */}
          {navigationItems.map((item) => {
            const Icon = item.icon;
            const isActive = location.pathname === item.path;
            
            return (
              <Link
                key={item.path}
                to={item.path}
                className={cn(
                  "flex items-center gap-3 px-3 py-2 rounded-lg transition-colors",
                  isActive
                    ? "bg-sidebar-accent text-sidebar-accent-foreground"
                    : "text-sidebar-foreground hover:bg-sidebar-accent/50"
                )}
              >
                <Icon size={20} />
                {!collapsed && <span>{item.name}</span>}
              </Link>
            );
          })}

          {/* Admin Section */}
          {adminNavigationItems.some(item => hasScope(item.requiredScope)) && (
            <>
              {!collapsed && (
                <div className="pt-4 pb-2">
                  <p className="px-3 text-xs font-semibold text-sidebar-foreground/60 uppercase">
                    Administration
                  </p>
                </div>
              )}
              {adminNavigationItems.map((item) => {
                if (!hasScope(item.requiredScope)) return null;
                
                const Icon = item.icon;
                const isActive = location.pathname === item.path;
                
                return (
                  <Link
                    key={item.path}
                    to={item.path}
                    className={cn(
                      "flex items-center gap-3 px-3 py-2 rounded-lg transition-colors",
                      isActive
                        ? "bg-sidebar-accent text-sidebar-accent-foreground"
                        : "text-sidebar-foreground hover:bg-sidebar-accent/50"
                    )}
                  >
                    <Icon size={20} />
                    {!collapsed && <span>{item.name}</span>}
                  </Link>
                );
              })}
            </>
          )}
        </nav>

        {/* Footer */}
        {!collapsed && (
          <div className="p-4 border-t border-sidebar-border text-xs text-sidebar-foreground/60">
            <p>Market Intelligence Dashboard</p>
            <p className="mt-1">v1.0.0</p>
          </div>
        )}
      </div>
    </div>
  );
};