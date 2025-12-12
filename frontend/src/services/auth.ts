/**
 * Authentication Service
 * Handles all authentication-related API calls
 */

import apiClient from './api';
import { API_ENDPOINTS, TOKEN_STORAGE_KEY } from '@/config/api';
import { LoginCredentials, RegisterData, TokenResponse, User } from '@/types/auth';

/**
 * Register a new user
 */
export const register = async (data: RegisterData): Promise<User> => {
  const response = await apiClient.post<User>(API_ENDPOINTS.auth.register, data);
  return response.data;
};

/**
 * Login user and store JWT token
 */
export const login = async (credentials: LoginCredentials): Promise<TokenResponse> => {
  // Backend expects form data for OAuth2 password flow
  const formData = new URLSearchParams();
  formData.append('username', credentials.email);
  formData.append('password', credentials.password);
  
  const response = await apiClient.post<TokenResponse>(
    API_ENDPOINTS.auth.login,
    formData,
    {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    }
  );
  
  // Store token in localStorage
  setToken(response.data.access_token);
  
  return response.data;
};

/**
 * Logout user and clear stored token
 */
export const logout = (): void => {
  localStorage.removeItem(TOKEN_STORAGE_KEY);
};

/**
 * Get current authenticated user
 */
export const getCurrentUser = async (): Promise<User> => {
  const response = await apiClient.get<User>(API_ENDPOINTS.auth.me);
  return response.data;
};

/**
 * Get stored JWT token
 */
export const getToken = (): string | null => {
  return localStorage.getItem(TOKEN_STORAGE_KEY);
};

/**
 * Store JWT token in localStorage
 */
export const setToken = (token: string): void => {
  localStorage.setItem(TOKEN_STORAGE_KEY, token);
};

/**
 * Check if user is authenticated (has valid token)
 */
export const isAuthenticated = (): boolean => {
  const token = getToken();
  return token !== null && token !== '';
};