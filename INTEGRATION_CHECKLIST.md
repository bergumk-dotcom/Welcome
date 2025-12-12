# Integration Verification Checklist

This checklist tracks the integration status of backend endpoints with the frontend application.

**Status Legend:**
- ✅ **Integrated**: Frontend service method exists and is mapped to the endpoint.
- ⚠️ **Partial**: Some functionality exists but may be incomplete or ad-hoc.
- ❌ **Missing**: No frontend integration found.
- ℹ️ **Optional**: Integration not strictly required for user features (e.g., health checks).

## 1. Authentication & Users
| Method | Endpoint | Frontend Service | Status | Notes |
|--------|----------|------------------|--------|-------|
| POST | `/api/v1/auth/register` | `auth.register` | ✅ | |
| POST | `/api/v1/auth/login` | `auth.login` | ✅ | |
| GET | `/api/v1/auth/me` | `auth.getCurrentUser` | ✅ | |
| GET | `/api/v1/preferences` | `notifications.getPreferences` | ✅ | |
| PATCH | `/api/v1/preferences` | `notifications.updatePreferences` | ✅ | |
| POST | `/api/v1/preferences/reset` | `notifications.resetPreferences` | ✅ | |

## 2. Market Insights
| Method | Endpoint | Frontend Service | Status | Notes |
|--------|----------|------------------|--------|-------|
| GET | `/api/v1/insights/mentions` | `insights.searchMentions` | ✅ | |
| GET | `/api/v1/insights/trends` | `insights.getTrends` | ✅ | |
| GET | `/api/v1/insights/summary` | `insights.getSummary` | ✅ | |

## 3. Risk Management
| Method | Endpoint | Frontend Service | Status | Notes |
|--------|----------|------------------|--------|-------|
| GET | `/api/v1/risks` | `risks.getRisks` | ✅ | |
| GET | `/api/v1/risks/stats` | `risks.getRiskStatistics` | ✅ | |
| GET | `/api/v1/risks/{id}` | `risks.getRisk` | ✅ | |
| PATCH | `/api/v1/risks/{id}` | `risks.updateRisk` | ✅ | |
| DELETE | `/api/v1/risks/{id}` | `risks.deleteRisk` | ✅ | |

## 4. Partner Management
| Method | Endpoint | Frontend Service | Status | Notes |
|--------|----------|------------------|--------|-------|
| GET | `/api/v1/partners` | `partners.getPartners` | ✅ | |
| POST | `/api/v1/partners` | `partners.createPartner` | ✅ | |
| GET | `/api/v1/partners/{id}` | `partners.getPartner` | ✅ | |
| PATCH | `/api/v1/partners/{id}` | `partners.updatePartner` | ✅ | |
| DELETE | `/api/v1/partners/{id}` | `partners.deletePartner` | ✅ | |
| GET | `/api/v1/partners/{id}/metrics` | `partners.getPartnerMetrics` | ✅ | |
| POST | `/api/v1/partners/{id}/metrics` | `partners.addPartnerMetric` | ✅ | |

## 5. Investment Opportunities
| Method | Endpoint | Frontend Service | Status | Notes |
|--------|----------|------------------|--------|-------|
| GET | `/api/v1/investments` | `investments.getInvestments` | ✅ | |
| POST | `/api/v1/investments` | `investments.createInvestment` | ✅ | |
| GET | `/api/v1/investments/{id}` | `investments.getInvestment` | ✅ | |
| PATCH | `/api/v1/investments/{id}` | `investments.updateInvestment` | ✅ | |
| DELETE | `/api/v1/investments/{id}` | `investments.deleteInvestment` | ✅ | |

## 6. Configuration & Alerts
| Method | Endpoint | Frontend Service | Status | Notes |
|--------|----------|------------------|--------|-------|
| GET | `/api/v1/config/keywords` | `config.getKeywords` | ✅ | |
| POST | `/api/v1/config/keywords` | `config.addKeyword` | ✅ | |
| DELETE | `/api/v1/config/keywords/{id}` | `config.removeKeyword` | ✅ | |
| GET | `/api/v1/config/alert-rules` | `config.getAlertRules` | ✅ | |
| POST | `/api/v1/config/alert-rules` | `config.createAlertRule` | ✅ | |
| PATCH | `/api/v1/config/alert-rules/{id}` | `config.updateAlertRule` | ✅ | |
| DELETE | `/api/v1/config/alert-rules/{id}` | `config.deleteAlertRule` | ✅ | |

## 7. Notifications & Real-time
| Method | Endpoint | Frontend Service | Status | Notes |
|--------|----------|------------------|--------|-------|
| GET | `/api/v1/notifications` | `notifications.getNotifications` | ✅ | |
| GET | `/api/v1/notifications/unread-count` | `notifications.getUnreadCount` | ✅ | |
| PATCH | `/api/v1/notifications/{id}/read` | `notifications.markAsRead` | ✅ | |
| POST | `/api/v1/notifications/mark-all-read` | `notifications.markAllAsRead` | ✅ | |
| DELETE | `/api/v1/notifications/{id}` | `notifications.deleteNotification` | ✅ | |
| POST | `/api/v1/notifications/test` | `notifications.sendTestNotification` | ✅ | |
| WS | `/ws/notifications` | - | ❌ | Missing WebSocket client/hook |

## 8. Admin & System Management
| Method | Endpoint | Frontend Service | Status | Notes |
|--------|----------|------------------|--------|-------|
| GET | `/api/v1/admin/users` | - | ❌ | Admin panel not integrated |
| GET | `/api/v1/admin/users/{id}` | - | ❌ | |
| PATCH | `/api/v1/admin/users/{id}/role` | - | ❌ | |
| GET | `/api/v1/admin/audit-logs` | - | ❌ | Audit log viewer not integrated |
| GET | `/api/v1/admin/stats` | - | ❌ | System stats dashboard not integrated |

## 9. Data Collection & Sources
| Method | Endpoint | Frontend Service | Status | Notes |
|--------|----------|------------------|--------|-------|
| POST | `/api/v1/collection/trigger` | - | ❌ | Manual collection trigger missing |
| GET | `/api/v1/collection/status` | - | ❌ | Collection status missing |
| GET | `/api/v1/collection/history` | - | ❌ | |
| GET | `/api/v1/data-sources/status` | - | ❌ | Data source monitoring missing |
| GET | `/api/v1/data-sources/usage` | - | ❌ | |
| POST | `/api/v1/data-sources/{source}/test` | - | ❌ | |
| GET | `/api/v1/data-sources/rate-limits` | - | ❌ | |

## 10. System Health
| Method | Endpoint | Frontend Service | Status | Notes |
|--------|----------|------------------|--------|-------|
| GET | `/api/v1/health` | - | ℹ️ | Used by monitoring systems |
| GET | `/api/v1/health/detailed` | - | ❌ | Could be added to Admin dashboard |

## Summary of Gaps
1. **WebSocket Integration**: Real-time notifications need a frontend hook/provider.
2. **Admin Dashboard**: No frontend interface for user management or audit logs.
3. **Data Collection Control**: No UI to trigger collection or view status.
4. **Data Source Management**: No UI to monitor rate limits or connection status.