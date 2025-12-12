/**
 * API Configuration
 * Centralized configuration for API endpoints and base URL
 */

// Get API URL from environment variable or use default
export const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// API version prefix
const API_VERSION = '/api/v1';

// Construct full API base URL
export const API_URL = `${API_BASE_URL}${API_VERSION}`;

/**
 * API Endpoints
 */
export const API_ENDPOINTS = {
  // Authentication endpoints
  auth: {
    register: `${API_URL}/auth/register`,
    login: `${API_URL}/auth/login`,
    me: `${API_URL}/auth/me`,
  },
} as const;

/**
 * Token storage key
 */
export const TOKEN_STORAGE_KEY = 'auth_token';