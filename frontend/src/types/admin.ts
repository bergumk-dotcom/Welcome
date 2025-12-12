/**
 * Admin Types
 * Type definitions for admin-related data structures
 */

/**
 * User management types
 */
export interface AdminUser {
  id: string;
  email: string;
  full_name: string | null;
  role: string;
  role_id: string | null;
  scopes: string[];
  is_active: boolean;
  created_at: string;
  updated_at: string;
  last_login?: string;
}

export interface UserListResponse {
  users: AdminUser[];
  total: number;
  page: number;
  page_size: number;
}

export interface UpdateUserRoleRequest {
  role_id: string;
}

/**
 * Audit log types
 */
export interface AuditLog {
  id: string;
  user_id: string;
  user_email: string;
  action: string;
  resource_type: string;
  resource_id: string | null;
  details: Record<string, any>;
  ip_address: string | null;
  user_agent: string | null;
  created_at: string;
}

export interface AuditLogListResponse {
  logs: AuditLog[];
  total: number;
  page: number;
  page_size: number;
}

export interface AuditLogFilters {
  user_id?: string;
  action?: string;
  resource_type?: string;
  start_date?: string;
  end_date?: string;
  page?: number;
  page_size?: number;
}

/**
 * System statistics types
 */
export interface SystemStats {
  users: {
    total: number;
    active: number;
    inactive: number;
    by_role: Record<string, number>;
  };
  data: {
    total_mentions: number;
    total_risks: number;
    total_partners: number;
    total_investments: number;
  };
  activity: {
    daily_active_users: number;
    weekly_active_users: number;
    monthly_active_users: number;
  };
  system: {
    uptime: number;
    version: string;
    environment: string;
  };
}

/**
 * Role management types
 */
export interface Role {
  id: string;
  name: string;
  description: string | null;
  scopes: string[];
  is_default: boolean;
  created_at: string;
  updated_at: string;
}