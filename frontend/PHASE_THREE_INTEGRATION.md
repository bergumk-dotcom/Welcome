# Phase Three Frontend Integration Guide

This guide details how to integrate the remaining Phase Three backend features into the frontend application.

## 1. WebSocket Integration (Real-time Notifications)

To enable real-time updates for risks, partner metrics, and system alerts, implement a WebSocket hook.

### Recommended Implementation (`src/hooks/use-websocket.ts`)

```typescript
import { useEffect, useRef, useState, useCallback } from 'react';
import { useAuth } from '@/hooks/use-auth';
import { useToast } from '@/hooks/use-toast';
import { API_URL } from '@/config/api';

interface WebSocketMessage {
  type: string;
  data: any;
  timestamp: string;
}

export const useWebSocket = () => {
  const { token } = useAuth();
  const { toast } = useToast();
  const ws = useRef<WebSocket | null>(null);
  const [isConnected, setIsConnected] = useState(false);

  useEffect(() => {
    if (!token) return;

    // Convert http/https to ws/wss
    const wsUrl = API_URL.replace(/^http/, 'ws') + `/api/v1/ws/notifications?token=${token}`;
    
    ws.current = new WebSocket(wsUrl);

    ws.current.onopen = () => {
      setIsConnected(true);
      console.log('WebSocket Connected');
    };

    ws.current.onmessage = (event) => {
      const message: WebSocketMessage = JSON.parse(event.data);
      handleMessage(message);
    };

    ws.current.onclose = () => {
      setIsConnected(false);
      // Implement reconnection logic here if needed
    };

    return () => {
      ws.current?.close();
    };
  }, [token]);

  const handleMessage = useCallback((message: WebSocketMessage) => {
    switch (message.type) {
      case 'risk_alert':
        toast({
          title: 'New Risk Alert',
          description: message.data.title,
          variant: message.data.severity === 'critical' ? 'destructive' : 'default',
        });
        break;
      case 'partner_update':
        toast({
          title: 'Partner Update',
          description: message.data.message,
        });
        break;
      // Handle other types...
    }
  }, [toast]);

  return { isConnected };
};
```

## 2. RBAC & Permissions (Admin Features)

Phase Three introduces granular permissions. The frontend needs to conditionally render elements based on user roles/scopes.

### Recommended Implementation (`src/components/auth/PermissionGuard.tsx`)

```typescript
import { ReactNode } from 'react';
import { useAuth } from '@/hooks/use-auth';

interface PermissionGuardProps {
  children: ReactNode;
  requiredScope: string;
  fallback?: ReactNode;
}

export const PermissionGuard = ({ 
  children, 
  requiredScope, 
  fallback = null 
}: PermissionGuardProps) => {
  const { user } = useAuth();

  if (!user || !user.scopes.includes(requiredScope)) {
    return <>{fallback}</>;
  }

  return <>{children}</>;
};
```

### Usage Example

```typescript
<PermissionGuard requiredScope="admin:write">
  <Button onClick={handleDelete}>Delete User</Button>
</PermissionGuard>
```

## 3. Data Source Management (Admin Only)

Create a new page for managing data collectors and viewing their status.

### Endpoint Integration

Use the `api/v1/data-sources/*` and `api/v1/collection/*` endpoints.

```typescript
// src/services/admin.ts

export const getCollectionStatus = async () => {
  const response = await apiClient.get('/collection/status');
  return response.data;
};

export const triggerCollection = async (source: 'social' | 'news' | 'all') => {
  const response = await apiClient.post(`/collection/trigger?source=${source}`);
  return response.data;
};

export const getDataSourceStatus = async () => {
  const response = await apiClient.get('/data-sources/status');
  return response.data;
};
```

### Dashboard Components

1. **Status Cards**: Show connection status for NewsAPI, Reddit, and Twitter.
2. **Control Panel**: Buttons to manually trigger data collection.
3. **Usage Metrics**: Charts showing API usage vs. rate limits.

## 4. Analytics & Reporting

Enhance the Insights dashboard with the new aggregation endpoints.

### Report Generation

Add functionality to export data.

```typescript
// src/services/reports.ts

export const downloadReport = async (type: 'risk' | 'partner' | 'executive', filters: any) => {
  const response = await apiClient.post(`/reports/generate`, { type, filters }, {
    responseType: 'blob'
  });
  
  // Create download link
  const url = window.URL.createObjectURL(new Blob([response.data]));
  const link = document.createElement('a');
  link.href = url;
  link.setAttribute('download', `${type}_report_${new Date().toISOString()}.pdf`);
  document.body.appendChild(link);
  link.click();
  link.remove();
};
```

## 5. Rate Limit Handling

The frontend must gracefully handle `429 Too Many Requests` errors from the backend.

### Axios Interceptor Update (`src/services/api.ts`)

```typescript
apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    if (error.response?.status === 429) {
      const retryAfter = error.response.headers['retry-after'];
      toast({
        title: 'Rate Limit Exceeded',
        description: `Please try again in ${retryAfter || 'a few'} seconds.`,
        variant: 'destructive',
      });
    }
    return Promise.reject(error);
  }
);
```

## 6. Implementation Checklist

- [ ] Add `useWebSocket` hook and wrap the main layout.
- [ ] Create `PermissionGuard` component.
- [ ] Implement `src/services/admin.ts` for data source management.
- [ ] Create Admin Dashboard page (`/admin`).
- [ ] Add export buttons to Risk and Partner pages.
- [ ] Update error handling for 429 status codes.
- [ ] Add loading states for long-running collection tasks.