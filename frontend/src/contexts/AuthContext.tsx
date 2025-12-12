/**
 * Authentication Context
 * Provides authentication state and functions throughout the app
 */

import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { useNavigate } from 'react-router-dom';
import * as authService from '@/services/auth';
import { User, LoginCredentials, RegisterData, AuthContextType, Scope } from '@/types/auth';
import { toast } from '@/hooks/use-toast';

/**
 * Create the authentication context
 */
const AuthContext = createContext<AuthContextType | undefined>(undefined);

/**
 * AuthProvider Props
 */
interface AuthProviderProps {
  children: ReactNode;
}

/**
 * Authentication Provider Component
 */
export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const navigate = useNavigate();

  /**
   * Check if user is authenticated on mount
   */
  useEffect(() => {
    const initAuth = async () => {
      if (authService.isAuthenticated()) {
        try {
          const currentUser = await authService.getCurrentUser();
          setUser(currentUser);
        } catch (error) {
          // Token is invalid or expired
          authService.logout();
          setUser(null);
        }
      }
      setIsLoading(false);
    };

    initAuth();
  }, []);

  /**
   * Login function
   */
  const login = async (credentials: LoginCredentials): Promise<void> => {
    try {
      await authService.login(credentials);
      const currentUser = await authService.getCurrentUser();
      setUser(currentUser);
      
      toast({
        title: 'Login Successful',
        description: `Welcome back, ${currentUser.full_name || currentUser.email}!`,
      });
      
      navigate('/');
    } catch (error: any) {
      const errorMessage = error?.detail || 'Login failed. Please check your credentials.';
      toast({
        title: 'Login Failed',
        description: errorMessage,
        variant: 'destructive',
      });
      throw error;
    }
  };

  /**
   * Register function
   */
  const register = async (data: RegisterData): Promise<void> => {
    try {
      const newUser = await authService.register(data);
      
      // After registration, automatically log in
      await login({
        email: data.email,
        password: data.password,
      });
      
      toast({
        title: 'Registration Successful',
        description: `Welcome, ${newUser.full_name || newUser.email}!`,
      });
    } catch (error: any) {
      const errorMessage = error?.detail || 'Registration failed. Please try again.';
      toast({
        title: 'Registration Failed',
        description: errorMessage,
        variant: 'destructive',
      });
      throw error;
    }
  };

  /**
   * Logout function
   */
  const logout = (): void => {
    authService.logout();
    setUser(null);
    
    toast({
      title: 'Logged Out',
      description: 'You have been successfully logged out.',
    });
    
    navigate('/login');
  };

  /**
   * Refresh user data
   */
  const refreshUser = async (): Promise<void> => {
    try {
      const currentUser = await authService.getCurrentUser();
      setUser(currentUser);
    } catch (error) {
      // If refresh fails, logout
      logout();
    }
  };

  /**
   * Check if user has a specific scope
   */
  const hasScope = (scope: Scope | string): boolean => {
    if (!user || !user.scopes) return false;
    
    const scopeValue = typeof scope === 'string' ? scope : (scope as string);
    
    // System admin has all permissions
    if (user.scopes.includes(Scope.SYSTEM_ADMIN)) return true;
    
    return user.scopes.includes(scopeValue);
  };

  /**
   * Check if user has any of the specified scopes
   */
  const hasAnyScope = (scopes: (Scope | string)[]): boolean => {
    if (!user || !user.scopes) return false;
    
    // System admin has all permissions
    if (user.scopes.includes(Scope.SYSTEM_ADMIN)) return true;
    
    return scopes.some(scope => {
      const scopeValue = typeof scope === 'string' ? scope : (scope as string);
      return user.scopes.includes(scopeValue);
    });
  };

  /**
   * Check if user has all of the specified scopes
   */
  const hasAllScopes = (scopes: (Scope | string)[]): boolean => {
    if (!user || !user.scopes) return false;
    
    // System admin has all permissions
    if (user.scopes.includes(Scope.SYSTEM_ADMIN)) return true;
    
    return scopes.every(scope => {
      const scopeValue = typeof scope === 'string' ? scope : (scope as string);
      return user.scopes.includes(scopeValue);
    });
  };

  /**
   * Check if user is an admin
   */
  const isAdmin = (): boolean => {
    return hasScope(Scope.SYSTEM_ADMIN);
  };

  const value: AuthContextType = {
    user,
    isAuthenticated: !!user,
    isLoading,
    login,
    register,
    logout,
    refreshUser,
    hasScope,
    hasAnyScope,
    hasAllScopes,
    isAdmin,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

/**
 * Custom hook to use authentication context
 */
export const useAuth = (): AuthContextType => {
  const context = useContext(AuthContext);
  
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  
  return context;
};