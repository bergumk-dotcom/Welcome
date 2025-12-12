/**
 * Notification Bell Component
 * Displays a bell icon with unread notification count
 */

import React, { useState, useEffect } from 'react';
import { Bell } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from '@/components/ui/popover';
import { NotificationPanel } from './NotificationPanel';
import { useWebSocketEvent } from '@/contexts/WebSocketContext';
import {
  getNotifications,
  getUnreadCount,
  markAsRead as apiMarkAsRead,
  markAllAsRead as apiMarkAllAsRead,
  type Notification
} from '@/services/notifications';

/**
 * Notification Item Interface (for compatibility)
 */
export interface NotificationItem {
  id: string;
  type: string;
  title: string;
  message: string;
  timestamp: string;
  read: boolean;
  severity?: 'info' | 'warning' | 'error';
  data?: any;
}

/**
 * Convert API notification to NotificationItem
 */
const convertNotification = (notif: Notification): NotificationItem => ({
  id: notif.id,
  type: notif.type,
  title: notif.title,
  message: notif.body,
  timestamp: notif.created_at,
  read: notif.read_at !== null,
  severity: notif.severity === 'critical' ? 'error' : notif.severity === 'warning' ? 'warning' : 'info',
  data: notif
});

/**
 * Notification Bell Component
 */
export const NotificationBell: React.FC = () => {
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [isOpen, setIsOpen] = useState(false);

  /**
   * Load notifications from API
   */
  const loadNotifications = async () => {
    try {
      const data = await getNotifications(1, 50);
      setNotifications(data.items.map(convertNotification));
      const count = await getUnreadCount();
      setUnreadCount(count);
    } catch (error) {
      console.error('Failed to load notifications:', error);
    }
  };

  /**
   * Load notifications on mount and when panel opens
   */
  useEffect(() => {
    loadNotifications();
  }, []);

  useEffect(() => {
    if (isOpen) {
      loadNotifications();
    }
  }, [isOpen]);

  /**
   * Add a new notification
   */
  const addNotification = (notification: NotificationItem) => {
    setNotifications(prev => [notification, ...prev].slice(0, 50));
    setUnreadCount(prev => prev + 1);
  };

  /**
   * Mark notification as read
   */
  const markAsRead = async (id: string) => {
    try {
      await apiMarkAsRead(id);
      setNotifications(prev =>
        prev.map(notif =>
          notif.id === id ? { ...notif, read: true } : notif
        )
      );
      setUnreadCount(prev => Math.max(0, prev - 1));
    } catch (error) {
      console.error('Failed to mark as read:', error);
    }
  };

  /**
   * Mark all as read
   */
  const markAllAsRead = async () => {
    try {
      await apiMarkAllAsRead();
      setNotifications(prev =>
        prev.map(notif => ({ ...notif, read: true }))
      );
      setUnreadCount(0);
    } catch (error) {
      console.error('Failed to mark all as read:', error);
    }
  };

  /**
   * Clear all notifications (just reload for now)
   */
  const clearAll = () => {
    loadNotifications();
  };

  /**
   * Listen for notification WebSocket events
   */
  useWebSocketEvent('notification', (data) => {
    if (data.data) {
      const notif = convertNotification(data.data);
      addNotification(notif);
    }
  });

  /**
   * Listen for legacy events and reload
   */
  useWebSocketEvent('new_risk', () => loadNotifications());
  useWebSocketEvent('risk_updated', () => loadNotifications());
  useWebSocketEvent('new_mention', () => loadNotifications());
  useWebSocketEvent('partner_updated', () => loadNotifications());

  return (
    <Popover open={isOpen} onOpenChange={setIsOpen}>
      <PopoverTrigger asChild>
        <Button
          variant="ghost"
          size="icon"
          className="relative"
          aria-label="Notifications"
        >
          <Bell className="h-5 w-5" />
          {unreadCount > 0 && (
            <Badge
              variant="destructive"
              className="absolute -top-1 -right-1 h-5 w-5 flex items-center justify-center p-0 text-xs"
            >
              {unreadCount > 9 ? '9+' : unreadCount}
            </Badge>
          )}
        </Button>
      </PopoverTrigger>
      <PopoverContent className="w-96 p-0" align="end">
        <NotificationPanel
          notifications={notifications}
          onMarkAsRead={markAsRead}
          onMarkAllAsRead={markAllAsRead}
          onClearAll={clearAll}
        />
      </PopoverContent>
    </Popover>
  );
};