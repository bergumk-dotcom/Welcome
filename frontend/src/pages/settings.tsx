import { useState, useEffect } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { useToast } from '@/hooks/use-toast';
import { 
  getPreferences, 
  updatePreferences, 
  resetPreferences,
  sendTestNotification,
  type UserPreferences 
} from '@/services/notifications';
import { Bell, Mail, RefreshCw, Send } from 'lucide-react';

export default function Settings() {
  const [preferences, setPreferences] = useState<UserPreferences | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const { toast } = useToast();

  useEffect(() => {
    loadPreferences();
  }, []);

  const loadPreferences = async () => {
    try {
      const data = await getPreferences();
      setPreferences(data);
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to load preferences',
        variant: 'destructive'
      });
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    if (!preferences) return;

    setSaving(true);
    try {
      const updated = await updatePreferences({
        email_notifications: preferences.email_notifications,
        in_app_notifications: preferences.in_app_notifications,
        notification_types: preferences.notification_types
      });
      setPreferences(updated);
      toast({
        title: 'Success',
        description: 'Preferences saved successfully'
      });
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to save preferences',
        variant: 'destructive'
      });
    } finally {
      setSaving(false);
    }
  };

  const handleReset = async () => {
    try {
      const reset = await resetPreferences();
      setPreferences(reset);
      toast({
        title: 'Success',
        description: 'Preferences reset to defaults'
      });
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to reset preferences',
        variant: 'destructive'
      });
    }
  };

  const handleTestNotification = async () => {
    try {
      await sendTestNotification({
        type: 'system_alert',
        title: 'Test Notification',
        body: 'This is a test notification to verify your settings are working correctly.',
        severity: 'info',
        send_email: preferences?.email_notifications || false,
        send_websocket: preferences?.in_app_notifications || false
      });
      toast({
        title: 'Success',
        description: 'Test notification sent'
      });
    } catch (error) {
      toast({
        title: 'Error',
        description: 'Failed to send test notification',
        variant: 'destructive'
      });
    }
  };

  const toggleNotificationType = (type: keyof UserPreferences['notification_types']) => {
    if (!preferences) return;
    setPreferences({
      ...preferences,
      notification_types: {
        ...preferences.notification_types,
        [type]: !preferences.notification_types[type]
      }
    });
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
      </div>
    );
  }

  if (!preferences) {
    return (
      <div className="text-center py-12">
        <p className="text-muted-foreground">Failed to load preferences</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Notification Settings</h1>
        <p className="text-muted-foreground mt-2">
          Manage how you receive notifications from SnapDev
        </p>
      </div>

      {/* Notification Channels */}
      <Card className="p-6">
        <h2 className="text-xl font-semibold mb-4">Notification Channels</h2>
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Bell className="h-5 w-5 text-muted-foreground" />
              <div>
                <p className="font-medium">In-App Notifications</p>
                <p className="text-sm text-muted-foreground">
                  Receive notifications in the application
                </p>
              </div>
            </div>
            <Button
              variant={preferences.in_app_notifications ? 'default' : 'outline'}
              size="sm"
              onClick={() => setPreferences({
                ...preferences,
                in_app_notifications: !preferences.in_app_notifications
              })}
            >
              {preferences.in_app_notifications ? 'Enabled' : 'Disabled'}
            </Button>
          </div>

          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Mail className="h-5 w-5 text-muted-foreground" />
              <div>
                <p className="font-medium">Email Notifications</p>
                <p className="text-sm text-muted-foreground">
                  Receive notifications via email
                </p>
              </div>
            </div>
            <Button
              variant={preferences.email_notifications ? 'default' : 'outline'}
              size="sm"
              onClick={() => setPreferences({
                ...preferences,
                email_notifications: !preferences.email_notifications
              })}
            >
              {preferences.email_notifications ? 'Enabled' : 'Disabled'}
            </Button>
          </div>
        </div>
      </Card>

      {/* Notification Types */}
      <Card className="p-6">
        <h2 className="text-xl font-semibold mb-4">Notification Types</h2>
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium">Risk Alerts</p>
              <p className="text-sm text-muted-foreground">
                Get notified about new risks and compliance issues
              </p>
            </div>
            <Button
              variant={preferences.notification_types.risk_alert ? 'default' : 'outline'}
              size="sm"
              onClick={() => toggleNotificationType('risk_alert')}
            >
              {preferences.notification_types.risk_alert ? 'On' : 'Off'}
            </Button>
          </div>

          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium">Partner Updates</p>
              <p className="text-sm text-muted-foreground">
                Receive updates about partner alignment and metrics
              </p>
            </div>
            <Button
              variant={preferences.notification_types.partner_update ? 'default' : 'outline'}
              size="sm"
              onClick={() => toggleNotificationType('partner_update')}
            >
              {preferences.notification_types.partner_update ? 'On' : 'Off'}
            </Button>
          </div>

          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium">Investment Opportunities</p>
              <p className="text-sm text-muted-foreground">
                Get notified about AI-identified investment opportunities
              </p>
            </div>
            <Button
              variant={preferences.notification_types.investment_opportunity ? 'default' : 'outline'}
              size="sm"
              onClick={() => toggleNotificationType('investment_opportunity')}
            >
              {preferences.notification_types.investment_opportunity ? 'On' : 'Off'}
            </Button>
          </div>

          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium">System Alerts</p>
              <p className="text-sm text-muted-foreground">
                Important system notifications and updates
              </p>
            </div>
            <Button
              variant={preferences.notification_types.system_alert ? 'default' : 'outline'}
              size="sm"
              onClick={() => toggleNotificationType('system_alert')}
            >
              {preferences.notification_types.system_alert ? 'On' : 'Off'}
            </Button>
          </div>
        </div>
      </Card>

      {/* Actions */}
      <div className="flex gap-3">
        <Button onClick={handleSave} disabled={saving}>
          {saving ? 'Saving...' : 'Save Changes'}
        </Button>
        <Button variant="outline" onClick={handleReset}>
          <RefreshCw className="h-4 w-4 mr-2" />
          Reset to Defaults
        </Button>
        <Button variant="outline" onClick={handleTestNotification}>
          <Send className="h-4 w-4 mr-2" />
          Send Test Notification
        </Button>
      </div>
    </div>
  );
}