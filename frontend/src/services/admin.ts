/**
 * Admin Service
 * API calls for admin functionality (user management, audit logs, system stats)
 */

import apiClient from './api';
import {
  AdminUser,
  UserListResponse,
  UpdateUserRoleRequest,
  AuditLog,
  AuditLogListResponse,
  AuditLogFilters,
  SystemStats,
  Role,
} from '@/types/admin';

const BASE_PATH = '/api/v1/admin';

/**
 * Get list of all users (admin only)
 */
export const getUsers = async (
  page: number = 1,
  page_size: number = 20
): Promise<UserListResponse> => {
  const response = await apiClient.get<UserListResponse>(`${BASE_PATH}/users`, {
    params: { page, page_size },
  });
  return response.data;
};

/**
 * Get specific user by ID (admin only)
 */
export const getUser = async (userId: string): Promise<AdminUser> => {
  const response = await apiClient.get<AdminUser>(`${BASE_PATH}/users/${userId}`);
  return response.data;
};

/**
 * Update user's role (admin only)
 */
export const updateUserRole = async (
  userId: string,
  data: UpdateUserRoleRequest
): Promise<AdminUser> => {
  const response = await apiClient.patch<AdminUser>(
    `${BASE_PATH}/users/${userId}/role`,
    data
  );
  return response.data;
};

/**
 * Get audit logs with optional filters (admin only)
 */
export const getAuditLogs = async (
  filters?: AuditLogFilters
): Promise<AuditLogListResponse> => {
  const response = await apiClient.get<AuditLogListResponse>(`${BASE_PATH}/audit-logs`, {
    params: filters,
  });
  return response.data;
};

/**
 * Get system statistics (admin only)
 */
export const getSystemStats = async (): Promise<SystemStats> => {
  const response = await apiClient.get<SystemStats>(`${BASE_PATH}/stats`);
  return response.data;
};

/**
 * Get all available roles
 */
export const getRoles = async (): Promise<Role[]> => {
  const response = await apiClient.get<Role[]>(`${BASE_PATH}/roles`);
  return response.data;
};