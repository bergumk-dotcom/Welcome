/**
 * Authentication Types
 * Type definitions for authentication-related data structures
 */

/**
 * Permission scopes for RBAC
 */
export enum Scope {
  // User permissions
  USERS_READ = "users:read",
  USERS_WRITE = "users:write",
  USERS_DELETE = "users:delete",
  
  // Partner permissions
  PARTNERS_READ = "partners:read",
  PARTNERS_WRITE = "partners:write",
  PARTNERS_DELETE = "partners:delete",
  
  // Investment permissions
  INVESTMENTS_READ = "investments:read",
  INVESTMENTS_WRITE = "investments:write",
  INVESTMENTS_DELETE = "investments:delete",
  
  // Risk permissions
  RISKS_READ = "risks:read",
  RISKS_WRITE = "risks:write",
  RISKS_DELETE = "risks:delete",
  
  // Configuration permissions
  CONFIG_READ = "config:read",
  CONFIG_WRITE = "config:write",
  
  // System administration
  SYSTEM_ADMIN = "system:admin",
}

/**
 * User data structure matching backend UserResponse schema
 */
export interface User {
  id: string;
  email: string;
  full_name: string | null;
  role: string;
  role_id: string | null;
  scopes: string[];
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

/**
 * Login credentials
 */
export interface LoginCredentials {
  email: string;
  password: string;
}

/**
 * Registration data
 */
export interface RegisterData {
  email: string;
  password: string;
  full_name?: string;
}

/**
 * Token response from backend
 */
export interface TokenResponse {
  access_token: string;
  token_type: string;
}

/**
 * Authentication context state
 */
export interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (credentials: LoginCredentials) => Promise<void>;
  register: (data: RegisterData) => Promise<void>;
  logout: () => void;
  refreshUser: () => Promise<void>;
  hasScope: (scope: Scope | string) => boolean;
  hasAnyScope: (scopes: (Scope | string)[]) => boolean;
  hasAllScopes: (scopes: (Scope | string)[]) => boolean;
  isAdmin: () => boolean;
}

/**
 * API Error response
 */
export interface ApiError {
  detail: string;
  status?: number;
}