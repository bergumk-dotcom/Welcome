# Phase Three - Sprint 3: RBAC and Security Enhancements

## Overview
Comprehensive Role-Based Access Control (RBAC) system with audit logging for the Fluffy Rabbit Hug application.

## Components Implemented

### 1. Backend - Permission System
**File:** `backend/app/core/permissions.py`
- **Scopes Enum**: Granular permissions (users:read, partners:write, etc.)
- **RoleType Enum**: Predefined roles (admin, analyst, viewer)
- **ROLE_SCOPES Mapping**: Maps roles to their scopes
- **Helper Functions**: `has_scope()`, `has_any_scope()`, `has_all_scopes()`

**Default Roles:**
- **Admin**: Full system access with all permissions
- **Analyst**: Can read everything and write to most resources
- **Viewer**: Read-only access to all resources

### 2. Backend - Database Models

#### Role Model
**File:** `backend/app/models/role.py`
- Stores role definitions with name, description, and scopes (JSON array)
- Relationships to users

#### Audit Log Model
**File:** `backend/app/models/audit_log.py`
- Tracks user actions with full context
- Fields: user_id, action, resource_type, resource_id, ip_address, user_agent
- Optional request/response data for debugging
- Timestamps for all actions

#### Updated User Model
**File:** `backend/app/models/user.py`
- Added `role_id` foreign key to Role
- Added relationships to Role and AuditLog
- Maintains backward compatibility with string `role` field

### 3. Backend - Schemas

**Files Created:**
- `backend/app/schemas/role.py` - Role CRUD schemas
- `backend/app/schemas/audit_log.py` - Audit log schemas with filtering
- `backend/app/schemas/user.py` - Updated with role_id and scopes fields

### 4. Backend - CRUD Operations

**Files Created:**
- `backend/app/crud/role.py` - Role management operations
- `backend/app/crud/audit_log.py` - Audit log queries with filtering
- `backend/app/crud/user.py` - Added `get_multi()` and `update_role()`

### 5. Backend - Security Dependencies
**File:** `backend/app/api/deps.py`

**New Dependencies:**
- `get_current_user_with_scopes()` - Populates user scopes from role
- `require_scope(scope)` - Dependency factory for single scope
- `require_any_scope(scopes)` - Requires any of the specified scopes
- `require_all_scopes(scopes)` - Requires all specified scopes
- `get_current_admin()` - Shortcut for admin-only endpoints

### 6. Backend - Audit Logging
**File:** `backend/app/core/audit.py`

**Features:**
- `log_action()` - Core logging function
- `audit_context()` - Context manager for automatic logging
- Helper functions: `audit_create()`, `audit_update()`, `audit_delete()`
- IP address and user agent extraction
- Login/logout tracking
- Permission denied logging

### 7. Backend - Protected Endpoints

**Updated Files:**
- `backend/app/api/v1/endpoints/partners.py` - RBAC + audit logging
- `backend/app/api/v1/endpoints/investments.py` - RBAC + audit logging
- `backend/app/api/v1/endpoints/risks.py` - RBAC + audit logging
- `backend/app/api/v1/endpoints/config.py` - RBAC + audit logging

**Permission Requirements:**
- **Read operations**: Require `*:read` scope
- **Create/Update operations**: Require `*:write` scope
- **Delete operations**: Require `*:delete` scope
- **All operations**: Audit logged with full context

### 8. Backend - Admin Endpoints
**File:** `backend/app/api/v1/endpoints/admin.py`

**Endpoints:**
- `GET /api/v1/admin/users` - List all users (admin only)
- `GET /api/v1/admin/users/{id}` - Get user details
- `PATCH /api/v1/admin/users/{id}/role` - Update user role
- `GET /api/v1/admin/audit-logs` - View audit logs with filtering
- `GET /api/v1/admin/stats` - System statistics

### 9. Database Migration
**File:** `backend/alembic/versions/003_rbac_and_audit_logs.py`

**Changes:**
- Creates `roles` table
- Creates `audit_logs` table
- Adds `role_id` column to `users` table
- Seeds default roles (admin, analyst, viewer)
- Updates existing users to viewer role

### 10. Frontend - Type Definitions
**File:** `frontend/src/types/auth.ts`

**Updates:**
- Added `Scope` enum matching backend
- Updated `User` interface with `role_id` and `scopes`
- Extended `AuthContextType` with permission checking methods

### 11. Frontend - Auth Context
**File:** `frontend/src/contexts/AuthContext.tsx`

**New Methods:**
- `hasScope(scope)` - Check single scope
- `hasAnyScope(scopes)` - Check if user has any scope
- `hasAllScopes(scopes)` - Check if user has all scopes
- `isAdmin()` - Check if user is admin

### 12. Frontend - Protected Action Component
**File:** `frontend/src/components/ProtectedAction.tsx`

**Features:**
- Conditionally renders children based on permissions
- Supports single scope, any scope, all scopes, or admin check
- Optional fallback content
- Invert logic option
- `usePermission()` hook for complex logic

**Usage Examples:**
```tsx
// Show button only if user can write to partners
<ProtectedAction scope={Scope.PARTNERS_WRITE}>
  <Button>Create Partner</Button>
</ProtectedAction>

// Show admin panel only for admins
<ProtectedAction requireAdmin>
  <AdminPanel />
</ProtectedAction>

// Hook version
const canEdit = usePermission(Scope.PARTNERS_WRITE);
```

## Testing RBAC

### 1. Run Migration
```bash
cd backend
alembic upgrade head
```

### 2. Create Test Users
```python
# Create admin user
POST /api/v1/auth/register
{
  "email": "admin@example.com",
  "password": "admin123",
  "full_name": "Admin User"
}

# Update to admin role (requires existing admin or direct DB update)
PATCH /api/v1/admin/users/{user_id}/role
{
  "role_id": "{admin_role_id}"
}
```

### 3. Test Permissions
```bash
# Try accessing protected endpoint without permission (should fail with 403)
GET /api/v1/partners
Authorization: Bearer {viewer_token}

# Try creating partner without write permission (should fail with 403)
POST /api/v1/partners
Authorization: Bearer {viewer_token}

# Try with proper permissions (should succeed)
POST /api/v1/partners
Authorization: Bearer {analyst_token}
```

### 4. View Audit Logs
```bash
# Admin only
GET /api/v1/admin/audit-logs?user_id={user_id}&action=create
Authorization: Bearer {admin_token}
```

## Default Role Permissions

### Admin Role
- All scopes including `system:admin`
- Full access to all resources
- Can manage users and view audit logs

### Analyst Role
- Read: users, partners, investments, risks, config
- Write: partners, investments, risks
- Cannot: delete resources, write config, manage users

### Viewer Role
- Read: users, partners, investments, risks, config
- Cannot: write or delete anything

## Security Notes

1. **Scope-Based**: Uses granular scopes instead of just role names
2. **Flexible**: Roles are configurable, not hardcoded
3. **Audit Trail**: All sensitive operations are logged
4. **IP Tracking**: Captures client IP and user agent
5. **Error Messages**: Clear 403 Forbidden with required scope
6. **Admin Override**: System admin has all permissions
7. **Backward Compatible**: Maintains string `role` field for compatibility

## Migration Instructions

1. **Backup Database**: Always backup before migration
2. **Run Migration**: `alembic upgrade head`
3. **Verify Roles**: Check that default roles were created
4. **Update Users**: Assign appropriate roles to existing users
5. **Test Permissions**: Verify RBAC works as expected
6. **Monitor Logs**: Check audit logs for any issues

## Frontend Integration

1. **Import Types**: Use `Scope` enum from `@/types/auth`
2. **Use Auth Context**: Access permission methods via `useAuth()`
3. **Protect UI**: Wrap actions in `<ProtectedAction>`
4. **Check Permissions**: Use `hasScope()` for conditional logic

## API Error Responses

### 403 Forbidden
```json
{
  "detail": "Insufficient permissions. Required scope: partners:write"
}
```

### 401 Unauthorized
```json
{
  "detail": "Could not validate credentials"
}
```

## Next Steps

1. **Admin Dashboard**: Build UI for user management
2. **Role Management**: Add UI for creating/editing roles
3. **Audit Log Viewer**: Create admin interface for viewing logs
4. **Permission Testing**: Add comprehensive permission tests
5. **Documentation**: Update API docs with permission requirements

## Files Modified/Created

### Backend
- ✅ `backend/app/core/permissions.py` (new)
- ✅ `backend/app/core/audit.py` (new)
- ✅ `backend/app/models/role.py` (new)
- ✅ `backend/app/models/audit_log.py` (new)
- ✅ `backend/app/models/user.py` (updated)
- ✅ `backend/app/schemas/role.py` (new)
- ✅ `backend/app/schemas/audit_log.py` (new)
- ✅ `backend/app/schemas/user.py` (updated)
- ✅ `backend/app/crud/role.py` (new)
- ✅ `backend/app/crud/audit_log.py` (new)
- ✅ `backend/app/crud/user.py` (updated)
- ✅ `backend/app/api/deps.py` (updated)
- ✅ `backend/app/api/v1/endpoints/partners.py` (updated)
- ✅ `backend/app/api/v1/endpoints/investments.py` (updated)
- ✅ `backend/app/api/v1/endpoints/risks.py` (updated)
- ✅ `backend/app/api/v1/endpoints/config.py` (updated)
- ✅ `backend/app/api/v1/endpoints/admin.py` (new)
- ✅ `backend/app/api/v1/api.py` (updated)
- ✅ `backend/app/db/base.py` (updated)
- ✅ `backend/alembic/versions/003_rbac_and_audit_logs.py` (new)

### Frontend
- ✅ `frontend/src/types/auth.ts` (updated)
- ✅ `frontend/src/contexts/AuthContext.tsx` (updated)
- ✅ `frontend/src/components/ProtectedAction.tsx` (new)

## Completion Status
✅ All Sprint 3 tasks completed successfully!