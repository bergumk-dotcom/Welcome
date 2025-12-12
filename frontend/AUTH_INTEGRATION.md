# Authentication Integration Documentation

## Overview

This document describes the authentication integration between the React frontend and the FastAPI backend. The implementation provides a complete authentication flow including user registration, login, logout, and protected routes.

## Architecture

### Components Created

1. **API Configuration** ([`src/config/api.ts`](src/config/api.ts:1))
   - Centralized API endpoint configuration
   - Environment variable support for API URL
   - Token storage key constant

2. **TypeScript Types** ([`src/types/auth.ts`](src/types/auth.ts:1))
   - User interface matching backend schema
   - Authentication context types
   - API error types

3. **API Client** ([`src/services/api.ts`](src/services/api.ts:1))
   - Axios instance with JWT token injection
   - Request/response interceptors
   - Automatic token refresh on 401 errors
   - Centralized error handling

4. **Authentication Service** ([`src/services/auth.ts`](src/services/auth.ts:1))
   - `register()` - Register new user
   - `login()` - Login and store JWT token
   - `logout()` - Clear stored token
   - `getCurrentUser()` - Fetch current user data
   - `getToken()` / `setToken()` - Token management
   - `isAuthenticated()` - Check authentication status

5. **Authentication Context** ([`src/contexts/AuthContext.tsx`](src/contexts/AuthContext.tsx:1))
   - Global authentication state management
   - `useAuth()` hook for accessing auth state
   - Automatic user session restoration on app load

6. **Login Page** ([`src/pages/Login.tsx`](src/pages/Login.tsx:1))
   - Email and password form
   - Loading and error states
   - Link to registration page
   - Automatic redirect after successful login

7. **Register Page** ([`src/pages/Register.tsx`](src/pages/Register.tsx:1))
   - Registration form with email, password, and full name
   - Password confirmation validation
   - Loading and error states
   - Automatic login after registration

8. **Protected Route Component** ([`src/components/ProtectedRoute.tsx`](src/components/ProtectedRoute.tsx:1))
   - Wrapper for protected routes
   - Redirects to login if not authenticated
   - Loading state during authentication check

9. **Updated App.tsx** ([`src/App.tsx`](src/App.tsx:1))
   - Wrapped with AuthProvider
   - Public routes for login/register
   - Protected routes for dashboard pages

## Configuration

### Environment Variables

Create a `.env` file in the frontend directory (already created):

```env
VITE_API_URL=http://localhost:8000
NODE_ENV=development
```

The `.env.example` file is provided as a template.

## Authentication Flow

### Registration Flow

1. User fills out registration form
2. Frontend sends POST request to `/api/v1/auth/register`
3. Backend creates user and returns user data
4. Frontend automatically logs in the user
5. User is redirected to dashboard

### Login Flow

1. User enters email and password
2. Frontend sends POST request to `/api/v1/auth/login` (OAuth2 password flow)
3. Backend validates credentials and returns JWT token
4. Frontend stores token in localStorage
5. Frontend fetches current user data
6. User is redirected to dashboard

### Protected Route Access

1. User navigates to protected route
2. ProtectedRoute component checks authentication
3. If authenticated, renders the page
4. If not authenticated, redirects to login page

### Logout Flow

1. User clicks logout
2. Frontend clears token from localStorage
3. User state is cleared
4. User is redirected to login page

### Token Management

- JWT token is stored in localStorage with key `auth_token`
- Token is automatically injected into all API requests via axios interceptor
- On 401 Unauthorized response, token is cleared and user is redirected to login

## API Endpoints Used

- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login (OAuth2 password flow)
- `GET /api/v1/auth/me` - Get current authenticated user

## Testing the Integration

### Prerequisites

1. **Backend must be running:**
   ```bash
   cd backend
   docker-compose up -d  # Start PostgreSQL
   python -m uvicorn app.main:app --reload
   ```
   Backend should be accessible at `http://localhost:8000`

2. **Frontend must be running:**
   ```bash
   cd frontend
   npm run dev
   ```
   Frontend should be accessible at `http://localhost:5173`

### Test Steps

1. **Test Registration:**
   - Navigate to `http://localhost:5173/register`
   - Fill in email, password, and optional full name
   - Click "Create Account"
   - Should automatically log in and redirect to dashboard

2. **Test Login:**
   - Navigate to `http://localhost:5173/login`
   - Enter registered email and password
   - Click "Login"
   - Should redirect to dashboard

3. **Test Protected Routes:**
   - Try accessing `http://localhost:5173/` without logging in
   - Should redirect to login page
   - After logging in, should be able to access all dashboard pages

4. **Test Logout:**
   - Click logout button in the UI (needs to be added to layout)
   - Should redirect to login page
   - Token should be cleared from localStorage

5. **Test Token Persistence:**
   - Log in successfully
   - Refresh the page
   - Should remain logged in (token persists in localStorage)

6. **Test Invalid Credentials:**
   - Try logging in with wrong password
   - Should show error message
   - Should not redirect

## Security Features

1. **JWT Token Storage:** Tokens are stored in localStorage (consider httpOnly cookies for production)
2. **Automatic Token Injection:** All authenticated requests include the JWT token
3. **401 Handling:** Expired/invalid tokens trigger automatic logout
4. **Password Validation:** Minimum 8 characters enforced
5. **CORS:** Backend is configured to accept requests from frontend origin

## Next Steps

1. **Add Logout Button:** Add logout functionality to the dashboard layout
2. **User Profile:** Create user profile page to display/edit user information
3. **Password Reset:** Implement forgot password functionality
4. **Remember Me:** Add option to persist login longer
5. **Token Refresh:** Implement token refresh mechanism for long sessions
6. **Social Login:** Add OAuth providers (Google, GitHub, etc.)
7. **Email Verification:** Add email verification step after registration
8. **Two-Factor Authentication:** Add 2FA for enhanced security

## Troubleshooting

### CORS Errors
- Ensure backend CORS is configured to allow frontend origin
- Check that `VITE_API_URL` matches backend URL

### 401 Unauthorized
- Token may be expired or invalid
- Try logging out and logging back in
- Check backend logs for authentication errors

### Network Errors
- Ensure backend is running on `http://localhost:8000`
- Check that database is running (PostgreSQL)
- Verify environment variables are set correctly

### Registration Fails
- Check that email is unique (not already registered)
- Ensure password meets minimum requirements (8 characters)
- Check backend logs for validation errors

## File Structure

```
frontend/
├── src/
│   ├── config/
│   │   └── api.ts                    # API configuration
│   ├── types/
│   │   └── auth.ts                   # Auth TypeScript types
│   ├── services/
│   │   ├── api.ts                    # Axios client with interceptors
│   │   └── auth.ts                   # Authentication service
│   ├── contexts/
│   │   └── AuthContext.tsx           # Auth context and provider
│   ├── components/
│   │   └── ProtectedRoute.tsx        # Protected route wrapper
│   ├── pages/
│   │   ├── Login.tsx                 # Login page
│   │   └── Register.tsx              # Register page
│   └── App.tsx                       # Updated with auth routes
├── .env                              # Environment variables (gitignored)
├── .env.example                      # Environment template
└── AUTH_INTEGRATION.md               # This file
```

## Dependencies Added

- `axios` - HTTP client for API requests

All other dependencies were already present in the project.