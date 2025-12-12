/**
 * Permission Guard Component
 * Conditionally renders children based on user permissions
 */

import React, { ReactNode } from 'react';
import { useAuth } from '@/contexts/AuthContext';
import { Scope } from '@/types/auth';

interface PermissionGuardProps {
  children: ReactNode;
  requiredScope?: Scope | string;
  requiredScopes?: (Scope | string)[];
  requireAll?: boolean;
  fallback?: ReactNode;
  adminOnly?: boolean;
}

/**
 * PermissionGuard component
 * Renders children only if user has required permissions
 */
export const PermissionGuard = ({
  children,
  requiredScope,
  requiredScopes,
  requireAll = false,
  fallback = null,
  adminOnly = false,
}: PermissionGuardProps) => {
  const { user, hasScope, hasAnyScope, hasAllScopes, isAdmin } = useAuth();

  // If not authenticated, don't render
  if (!user) {
    return <>{fallback}</>;
  }

  // Check admin-only access
  if (adminOnly && !isAdmin()) {
    return <>{fallback}</>;
  }

  // Check single scope
  if (requiredScope && !hasScope(requiredScope)) {
    return <>{fallback}</>;
  }

  // Check multiple scopes
  if (requiredScopes && requiredScopes.length > 0) {
    const hasPermission = requireAll
      ? hasAllScopes(requiredScopes)
      : hasAnyScope(requiredScopes);

    if (!hasPermission) {
      return <>{fallback}</>;
    }
  }

  return <>{children}</>;
};

/**
 * ProtectedAction component
 * Wrapper for UI elements that require specific permissions
 * Disables the element instead of hiding it
 */
interface ProtectedActionProps {
  children: ReactNode;
  requiredScope?: Scope | string;
  requiredScopes?: (Scope | string)[];
  requireAll?: boolean;
  adminOnly?: boolean;
  disabledMessage?: string;
}

export const ProtectedAction = ({
  children,
  requiredScope,
  requiredScopes,
  requireAll = false,
  adminOnly = false,
  disabledMessage = 'You do not have permission to perform this action',
}: ProtectedActionProps) => {
  const { user, hasScope, hasAnyScope, hasAllScopes, isAdmin } = useAuth();

  let hasPermission = true;

  if (!user) {
    hasPermission = false;
  } else if (adminOnly && !isAdmin()) {
    hasPermission = false;
  } else if (requiredScope && !hasScope(requiredScope)) {
    hasPermission = false;
  } else if (requiredScopes && requiredScopes.length > 0) {
    hasPermission = requireAll
      ? hasAllScopes(requiredScopes)
      : hasAnyScope(requiredScopes);
  }

  // Clone the child element and add disabled prop if it's a button or input
  if (!hasPermission && typeof children === 'object' && children !== null) {
    const childElement = children as React.ReactElement;
    
    return (
      <div title={disabledMessage}>
        {React.cloneElement(childElement, {
          disabled: true,
          className: `${childElement.props.className || ''} opacity-50 cursor-not-allowed`,
        })}
      </div>
    );
  }

  return <>{children}</>;
};