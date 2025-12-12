/**
 * WebSocket Hook
 * Manages WebSocket connection for real-time notifications
 */

import { useEffect, useRef, useState, useCallback } from 'react';
import { useAuth } from '@/contexts/AuthContext';
import { useToast } from '@/hooks/use-toast';
import { API_BASE_URL } from '@/config/api';

interface WebSocketMessage {
  type: string;
  data: any;
  timestamp: string;
}

interface UseWebSocketReturn {
  isConnected: boolean;
  lastMessage: WebSocketMessage | null;
  sendMessage: (message: any) => void;
}

/**
 * Custom hook for WebSocket connection
 */
export const useWebSocket = (): UseWebSocketReturn => {
  const { user, isAuthenticated } = useAuth();
  const { toast } = useToast();
  const ws = useRef<WebSocket | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const [lastMessage, setLastMessage] = useState<WebSocketMessage | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout>();
  const reconnectAttemptsRef = useRef(0);
  const maxReconnectAttempts = 5;

  const connect = useCallback(() => {
    if (!isAuthenticated || !user) {
      return;
    }

    // Convert http/https to ws/wss
    const wsUrl = API_BASE_URL.replace(/^http/, 'ws') + '/api/v1/ws/notifications';
    
    try {
      ws.current = new WebSocket(wsUrl);

      ws.current.onopen = () => {
        setIsConnected(true);
        reconnectAttemptsRef.current = 0;
        console.log('WebSocket Connected');
      };

      ws.current.onmessage = (event) => {
        try {
          const message: WebSocketMessage = JSON.parse(event.data);
          setLastMessage(message);
          handleMessage(message);
        } catch (error) {
          console.error('Failed to parse WebSocket message:', error);
        }
      };

      ws.current.onerror = (error) => {
        console.error('WebSocket error:', error);
      };

      ws.current.onclose = () => {
        setIsConnected(false);
        console.log('WebSocket Disconnected');
        
        // Attempt to reconnect
        if (reconnectAttemptsRef.current < maxReconnectAttempts) {
          reconnectAttemptsRef.current += 1;
          const delay = Math.min(1000 * Math.pow(2, reconnectAttemptsRef.current), 30000);
          
          reconnectTimeoutRef.current = setTimeout(() => {
            console.log(`Reconnecting... (attempt ${reconnectAttemptsRef.current})`);
            connect();
          }, delay);
        }
      };
    } catch (error) {
      console.error('Failed to create WebSocket connection:', error);
    }
  }, [isAuthenticated, user]);

  const handleMessage = useCallback((message: WebSocketMessage) => {
    switch (message.type) {
      case 'risk_alert':
        toast({
          title: 'New Risk Alert',
          description: message.data.title || 'A new risk has been detected',
          variant: message.data.severity === 'critical' ? 'destructive' : 'default',
        });
        break;
      
      case 'partner_update':
        toast({
          title: 'Partner Update',
          description: message.data.message || 'Partner information has been updated',
        });
        break;
      
      case 'investment_opportunity':
        toast({
          title: 'New Investment Opportunity',
          description: message.data.title || 'A new investment opportunity is available',
        });
        break;
      
      case 'system_alert':
        toast({
          title: 'System Alert',
          description: message.data.message || 'System notification',
          variant: message.data.severity === 'error' ? 'destructive' : 'default',
        });
        break;
      
      case 'notification':
        // Generic notification
        toast({
          title: message.data.title || 'Notification',
          description: message.data.message,
        });
        break;
      
      default:
        console.log('Unhandled WebSocket message type:', message.type);
    }
  }, [toast]);

  const sendMessage = useCallback((message: any) => {
    if (ws.current && ws.current.readyState === WebSocket.OPEN) {
      ws.current.send(JSON.stringify(message));
    } else {
      console.warn('WebSocket is not connected');
    }
  }, []);

  useEffect(() => {
    connect();

    return () => {
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      if (ws.current) {
        ws.current.close();
      }
    };
  }, [connect]);

  return {
    isConnected,
    lastMessage,
    sendMessage,
  };
};