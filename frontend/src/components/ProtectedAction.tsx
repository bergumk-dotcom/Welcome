/**
 * ProtectedAction Component
 * Conditionally renders children based on user permissions
 */

import React, { ReactNode } from 'react';
import { useAuth } from '@/contexts/AuthContext';
import { Scope } from '@/types/auth';

interface ProtectedActionProps {
  children: ReactNode;
  /** Single scope required to view the action */
  scope?: Scope | string;
  /** Multiple scopes - user needs ANY of these */
  anyScope?: (Scope | string)[];
  /** Multiple scopes - user needs ALL of these */
  allScopes?: (Scope | string)[];
  /** Require admin access */
  requireAdmin?: boolean;
  /** Content to show when user doesn't have permission (optional) */
  fallback?: ReactNode;
  /** Invert the logic - show when user DOESN'T have permission */
  invert?: boolean;
}

/**
 * ProtectedAction Component
 * 
 * Hides UI elements based on user permissions. Use this to conditionally
 * render buttons, links, or other actions that require specific permissions.
 * 
 * @example
 * // Show button only if user can write to partners
 * <ProtectedAction scope={Scope.PARTNERS_WRITE}>
 *   <Button>Create Partner</Button>
 * </ProtectedAction>
 * 
 * @example
 * // Show button only if user can write OR delete partners
 * <ProtectedAction anyScope={[Scope.PARTNERS_WRITE, Scope.PARTNERS_DELETE]}>
 *   <Button>Manage Partners</Button>
 * </ProtectedAction>
 * 
 * @example
 * // Show admin panel only for admins
 * <ProtectedAction requireAdmin>
 *   <AdminPanel />
 * </ProtectedAction>
 * 
 * @example
 * // Show different content for users without permission
 * <ProtectedAction scope={Scope.PARTNERS_WRITE} fallback={<p>No permission</p>}>
 *   <Button>Create Partner</Button>
 * </ProtectedAction>
 */
export const ProtectedAction: React.FC<ProtectedActionProps> = ({
  children,
  scope,
  anyScope,
  allScopes,
  requireAdmin = false,
  fallback = null,
  invert = false,
}) => {
  const { hasScope, hasAnyScope, hasAllScopes, isAdmin } = useAuth();

  // Determine if user has permission
  let hasPermission = true;

  if (requireAdmin) {
    hasPermission = isAdmin();
  } else if (scope) {
    hasPermission = hasScope(scope);
  } else if (anyScope && anyScope.length > 0) {
    hasPermission = hasAnyScope(anyScope);
  } else if (allScopes && allScopes.length > 0) {
    hasPermission = hasAllScopes(allScopes);
  }

  // Apply invert logic if specified
  if (invert) {
    hasPermission = !hasPermission;
  }

  // Render based on permission
  if (hasPermission) {
    return <>{children}</>;
  }

  return <>{fallback}</>;
};

/**
 * Hook version for more complex permission logic
 * 
 * @example
 * const canEdit = usePermission(Scope.PARTNERS_WRITE);
 * 
 * return (
 *   <div>
 *     {canEdit && <Button>Edit</Button>}
 *   </div>
 * );
 */
export const usePermission = (
  scope?: Scope | string,
  anyScope?: (Scope | string)[],
  allScopes?: (Scope | string)[],
  requireAdmin?: boolean
): boolean => {
  const { hasScope, hasAnyScope, hasAllScopes, isAdmin } = useAuth();

  if (requireAdmin) {
    return isAdmin();
  }

  if (scope) {
    return hasScope(scope);
  }

  if (anyScope && anyScope.length > 0) {
    return hasAnyScope(anyScope);
  }

  if (allScopes && allScopes.length > 0) {
    return hasAllScopes(allScopes);
  }

  return true;
};

export default ProtectedAction;