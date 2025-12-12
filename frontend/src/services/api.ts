/**
 * API Client
 * Axios instance with JWT token injection and error handling
 */

import axios, { AxiosError, AxiosInstance, InternalAxiosRequestConfig } from 'axios';
import { API_URL, TOKEN_STORAGE_KEY } from '@/config/api';
import { ApiError } from '@/types/auth';

/**
 * Create axios instance with base configuration
 */
const apiClient: AxiosInstance = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000, // 10 seconds
});

/**
 * Request interceptor to inject JWT token
 */
apiClient.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const token = localStorage.getItem(TOKEN_STORAGE_KEY);
    
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

/**
 * Response interceptor for error handling
 */
apiClient.interceptors.response.use(
  (response) => {
    return response;
  },
  (error: AxiosError<ApiError>) => {
    // Handle different error scenarios
    if (error.response) {
      // Server responded with error status
      const apiError: ApiError = {
        detail: error.response.data?.detail || 'An error occurred',
        status: error.response.status,
      };
      
      // Handle 401 Unauthorized - token expired or invalid
      if (error.response.status === 401) {
        // Clear token and redirect to login
        localStorage.removeItem(TOKEN_STORAGE_KEY);
        
        // Only redirect if not already on login/register page
        if (!window.location.pathname.includes('/login') &&
            !window.location.pathname.includes('/register')) {
          window.location.href = '/login';
        }
      }
      
      // Handle 429 Too Many Requests - rate limit exceeded
      if (error.response.status === 429) {
        const retryAfter = error.response.headers['retry-after'];
        const retryMessage = retryAfter
          ? `Please try again in ${retryAfter} seconds.`
          : 'Please try again in a few moments.';
        
        apiError.detail = `Rate limit exceeded. ${retryMessage}`;
        
        // You can dispatch a toast notification here if needed
        // This will be handled by the component using the API
      }
      
      return Promise.reject(apiError);
    } else if (error.request) {
      // Request made but no response received
      return Promise.reject({
        detail: 'No response from server. Please check your connection.',
        status: 0,
      } as ApiError);
    } else {
      // Error in request setup
      return Promise.reject({
        detail: error.message || 'An unexpected error occurred',
        status: 0,
      } as ApiError);
    }
  }
);

export default apiClient;