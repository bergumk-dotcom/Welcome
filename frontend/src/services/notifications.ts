import api from './api';

export interface Notification {
  id: string;
  type: 'risk_alert' | 'partner_update' | 'investment_opportunity' | 'system_alert';
  title: string;
  body: string;
  severity: 'info' | 'warning' | 'critical';
  read_at: string | null;
  created_at: string;
}

export interface NotificationList {
  items: Notification[];
  total: number;
  page: number;
  page_size: number;
  has_more: boolean;
}

export interface UnreadCount {
  count: number;
}

export interface UserPreferences {
  id: string;
  user_id: string;
  email_notifications: boolean;
  in_app_notifications: boolean;
  notification_types: {
    risk_alert: boolean;
    partner_update: boolean;
    investment_opportunity: boolean;
    system_alert: boolean;
  };
  created_at: string;
  updated_at: string;
}

export interface NotificationTest {
  type: 'risk_alert' | 'partner_update' | 'investment_opportunity' | 'system_alert';
  title: string;
  body: string;
  severity: 'info' | 'warning' | 'critical';
  send_email: boolean;
  send_websocket: boolean;
}

/**
 * Get user's notifications with pagination
 */
export const getNotifications = async (
  page: number = 1,
  pageSize: number = 50,
  unreadOnly: boolean = false
): Promise<NotificationList> => {
  const response = await api.get('/notifications', {
    params: {
      page,
      page_size: pageSize,
      unread_only: unreadOnly
    }
  });
  return response.data;
};

/**
 * Get count of unread notifications
 */
export const getUnreadCount = async (): Promise<number> => {
  const response = await api.get<UnreadCount>('/notifications/unread-count');
  return response.data.count;
};

/**
 * Mark a notification as read
 */
export const markAsRead = async (notificationId: string): Promise<Notification> => {
  const response = await api.patch(`/notifications/${notificationId}/read`);
  return response.data;
};

/**
 * Mark all notifications as read
 */
export const markAllAsRead = async (): Promise<{ message: string }> => {
  const response = await api.post('/notifications/mark-all-read');
  return response.data;
};

/**
 * Delete a notification
 */
export const deleteNotification = async (notificationId: string): Promise<{ message: string }> => {
  const response = await api.delete(`/notifications/${notificationId}`);
  return response.data;
};

/**
 * Send a test notification
 */
export const sendTestNotification = async (testData: NotificationTest): Promise<Notification> => {
  const response = await api.post('/notifications/test', testData);
  return response.data;
};

/**
 * Get user's notification preferences
 */
export const getPreferences = async (): Promise<UserPreferences> => {
  const response = await api.get('/preferences');
  return response.data;
};

/**
 * Update user's notification preferences
 */
export const updatePreferences = async (
  preferences: Partial<Pick<UserPreferences, 'email_notifications' | 'in_app_notifications' | 'notification_types'>>
): Promise<UserPreferences> => {
  const response = await api.patch('/preferences', preferences);
  return response.data;
};

/**
 * Reset preferences to defaults
 */
export const resetPreferences = async (): Promise<UserPreferences> => {
  const response = await api.post('/preferences/reset');
  return response.data;
};