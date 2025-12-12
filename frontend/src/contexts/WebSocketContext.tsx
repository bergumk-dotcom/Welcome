/**
 * WebSocket Context
 * Manages WebSocket connection for real-time notifications
 */

import React, { createContext, useContext, useEffect, useState, useCallback, useRef, ReactNode } from 'react';
import { useAuth } from './AuthContext';
import { API_BASE_URL } from '@/config/api';
import { toast } from '@/hooks/use-toast';

/**
 * WebSocket Event Types
 */
export type WebSocketEventType =
  | 'connection_established'
  | 'ping'
  | 'new_mention'
  | 'new_risk'
  | 'risk_updated'
  | 'partner_updated'
  | 'data_collection_complete'
  | 'ai_processing_complete'
  | 'risk_alert';

/**
 * WebSocket Message Structure
 */
export interface WebSocketMessage {
  type: WebSocketEventType;
  data: any;
  timestamp: number | string;
}

/**
 * WebSocket Context Type
 */
interface WebSocketContextType {
  isConnected: boolean;
  lastMessage: WebSocketMessage | null;
  addEventListener: (type: WebSocketEventType, handler: (data: any) => void) => void;
  removeEventListener: (type: WebSocketEventType, handler: (data: any) => void) => void;
  sendMessage: (message: any) => void;
}

/**
 * Create WebSocket Context
 */
const WebSocketContext = createContext<WebSocketContextType | undefined>(undefined);

/**
 * WebSocket Provider Props
 */
interface WebSocketProviderProps {
  children: ReactNode;
}

/**
 * WebSocket Provider Component
 */
export const WebSocketProvider: React.FC<WebSocketProviderProps> = ({ children }) => {
  const { isAuthenticated, user } = useAuth();
  const [isConnected, setIsConnected] = useState(false);
  const [lastMessage, setLastMessage] = useState<WebSocketMessage | null>(null);
  
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const reconnectAttemptsRef = useRef(0);
  const eventHandlersRef = useRef<Map<WebSocketEventType, Set<(data: any) => void>>>(new Map());
  
  const MAX_RECONNECT_ATTEMPTS = 5;
  const RECONNECT_DELAY = 3000; // 3 seconds

  /**
   * Get WebSocket URL
   */
  const getWebSocketUrl = useCallback((): string => {
    const token = localStorage.getItem('auth_token');
    const wsProtocol = API_BASE_URL.startsWith('https') ? 'wss' : 'ws';
    const wsHost = API_BASE_URL.replace(/^https?:\/\//, '');
    return `${wsProtocol}://${wsHost}/api/v1/ws/notifications?token=${token}`;
  }, []);

  /**
   * Connect to WebSocket
   */
  const connect = useCallback(() => {
    if (!isAuthenticated || wsRef.current?.readyState === WebSocket.OPEN) {
      return;
    }

    try {
      const wsUrl = getWebSocketUrl();
      const ws = new WebSocket(wsUrl);

      ws.onopen = () => {
        console.log('WebSocket connected');
        setIsConnected(true);
        reconnectAttemptsRef.current = 0;
      };

      ws.onmessage = (event) => {
        try {
          const message: WebSocketMessage = JSON.parse(event.data);
          setLastMessage(message);

          // Call registered event handlers
          const handlers = eventHandlersRef.current.get(message.type);
          if (handlers) {
            handlers.forEach(handler => {
              try {
                handler(message.data);
              } catch (error) {
                console.error('Error in WebSocket event handler:', error);
              }
            });
          }

          // Show toast for important events
          if (message.type === 'new_risk' && message.data.severity === 'high') {
            toast({
              title: 'New High-Severity Risk',
              description: message.data.title || 'A new high-severity risk has been detected.',
              variant: 'destructive',
            });
          }
        } catch (error) {
          console.error('Error parsing WebSocket message:', error);
        }
      };

      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
      };

      ws.onclose = () => {
        console.log('WebSocket disconnected');
        setIsConnected(false);
        wsRef.current = null;

        // Attempt to reconnect
        if (isAuthenticated && reconnectAttemptsRef.current < MAX_RECONNECT_ATTEMPTS) {
          reconnectAttemptsRef.current += 1;
          console.log(`Reconnecting... Attempt ${reconnectAttemptsRef.current}/${MAX_RECONNECT_ATTEMPTS}`);
          
          reconnectTimeoutRef.current = setTimeout(() => {
            connect();
          }, RECONNECT_DELAY);
        } else if (reconnectAttemptsRef.current >= MAX_RECONNECT_ATTEMPTS) {
          toast({
            title: 'Connection Lost',
            description: 'Unable to connect to real-time updates. Please refresh the page.',
            variant: 'destructive',
          });
        }
      };

      wsRef.current = ws;
    } catch (error) {
      console.error('Error creating WebSocket connection:', error);
    }
  }, [isAuthenticated, getWebSocketUrl]);

  /**
   * Disconnect WebSocket
   */
  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }

    if (wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }

    setIsConnected(false);
    reconnectAttemptsRef.current = 0;
  }, []);

  /**
   * Add event listener
   */
  const addEventListener = useCallback((type: WebSocketEventType, handler: (data: any) => void) => {
    if (!eventHandlersRef.current.has(type)) {
      eventHandlersRef.current.set(type, new Set());
    }
    eventHandlersRef.current.get(type)!.add(handler);
  }, []);

  /**
   * Remove event listener
   */
  const removeEventListener = useCallback((type: WebSocketEventType, handler: (data: any) => void) => {
    const handlers = eventHandlersRef.current.get(type);
    if (handlers) {
      handlers.delete(handler);
    }
  }, []);

  /**
   * Send message to server
   */
  const sendMessage = useCallback((message: any) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(message));
    } else {
      console.warn('WebSocket is not connected');
    }
  }, []);

  /**
   * Connect on mount if authenticated
   */
  useEffect(() => {
    if (isAuthenticated) {
      connect();
    } else {
      disconnect();
    }

    return () => {
      disconnect();
    };
  }, [isAuthenticated, connect, disconnect]);

  const value: WebSocketContextType = {
    isConnected,
    lastMessage,
    addEventListener,
    removeEventListener,
    sendMessage,
  };

  return <WebSocketContext.Provider value={value}>{children}</WebSocketContext.Provider>;
};

/**
 * Custom hook to use WebSocket context
 */
export const useWebSocket = (): WebSocketContextType => {
  const context = useContext(WebSocketContext);
  
  if (context === undefined) {
    throw new Error('useWebSocket must be used within a WebSocketProvider');
  }
  
  return context;
};

/**
 * Custom hook to listen for specific WebSocket events
 */
export const useWebSocketEvent = (
  eventType: WebSocketEventType,
  handler: (data: any) => void,
  dependencies: any[] = []
) => {
  const { addEventListener, removeEventListener } = useWebSocket();

  useEffect(() => {
    addEventListener(eventType, handler);
    
    return () => {
      removeEventListener(eventType, handler);
    };
  }, [eventType, addEventListener, removeEventListener, ...dependencies]);
};