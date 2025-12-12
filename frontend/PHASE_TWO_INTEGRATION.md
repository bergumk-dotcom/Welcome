# Phase Two Backend Integration Guide

This document describes how the React frontend integrates with the Phase Two backend APIs.

## Overview

The frontend has been fully integrated with the Phase Two backend APIs, replacing all mock data with real API calls. The integration uses a clean architecture with:

- **TypeScript types** for type safety
- **API service layer** for backend communication
- **Custom React hooks** for data fetching
- **Error handling** and loading states
- **Authentication** via JWT tokens

## Architecture

```
frontend/src/
├── types/              # TypeScript type definitions
│   ├── insights.ts     # Market insights types
│   ├── partners.ts     # Partner management types
│   ├── investments.ts  # AI investments types
│   ├── risks.ts        # Risk management types
│   └── config.ts       # Configuration types
├── services/           # API service layer
│   ├── api.ts          # Base axios client with auth
│   ├── auth.ts         # Authentication services
│   ├── insights.ts     # Insights API calls
│   ├── partners.ts     # Partners API calls
│   ├── investments.ts  # Investments API calls
│   ├── risks.ts        # Risks API calls
│   └── config.ts       # Configuration API calls
├── hooks/              # Custom React hooks
│   ├── use-insights.ts    # Insights data hooks
│   ├── use-partners.ts    # Partners data hooks
│   ├── use-investments.ts # Investments data hooks
│   └── use-risks.ts       # Risks data hooks
└── pages/              # Page components (updated)
    ├── overview.tsx
    ├── market-insights.tsx
    ├── sentiment-analysis.tsx
    ├── social-monitoring.tsx
    ├── partner-alignment.tsx
    ├── ai-investments.tsx
    └── risk-compliance.tsx
```

## API Configuration

The API base URL is configured in [`frontend/src/config/api.ts`](frontend/src/config/api.ts:1):

```typescript
export const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
```

Set the `VITE_API_URL` environment variable to point to your backend:

```bash
# .env.local
VITE_API_URL=http://localhost:8000
```

## Authentication

Authentication is handled automatically by the axios interceptor in [`frontend/src/services/api.ts`](frontend/src/services/api.ts:1):

1. JWT token is stored in localStorage after login
2. Token is automatically injected into all API requests
3. 401 responses trigger automatic logout and redirect to login

## API Services

### Insights Service

Located at [`frontend/src/services/insights.ts`](frontend/src/services/insights.ts:1)

```typescript
import { searchMentions, getTrends, getSummary } from '@/services/insights';

// Search social mentions
const mentions = await searchMentions({
  query: 'AI',
  platform: 'twitter',
  sentiment: 'positive',
  limit: 20
});

// Get sentiment trends
const trends = await getTrends({ days: 30 });

// Get dashboard summary
const summary = await getSummary();
```

### Partners Service

Located at [`frontend/src/services/partners.ts`](frontend/src/services/partners.ts:1)

```typescript
import { getPartners, createPartner, updatePartner } from '@/services/partners';

// Get all partners
const partners = await getPartners({ limit: 100 });

// Create new partner
const newPartner = await createPartner({
  name: 'TechCorp',
  alignment_score: 85.5,
  contact_email: 'contact@techcorp.com'
});

// Update partner
const updated = await updatePartner(partnerId, {
  alignment_score: 90.0
});
```

### Investments Service

Located at [`frontend/src/services/investments.ts`](frontend/src/services/investments.ts:1)

```typescript
import { getInvestments, createInvestment } from '@/services/investments';

// Get investments with filters
const investments = await getInvestments({
  investment_type: 'startup',
  min_score: 80,
  limit: 50
});

// Create investment
const newInvestment = await createInvestment({
  opportunity_name: 'AI Startup XYZ',
  investment_type: 'startup',
  confidence_score: 85.0,
  identified_at: new Date().toISOString()
});
```

### Risks Service

Located at [`frontend/src/services/risks.ts`](frontend/src/services/risks.ts:1)

```typescript
import { getRisks, getRiskStatistics, updateRisk } from '@/services/risks';

// Get risks with filters
const risks = await getRisks({
  severity: 'high',
  status: 'open',
  limit: 50
});

// Get risk statistics
const stats = await getRiskStatistics();

// Update risk status
const updated = await updateRisk(riskId, {
  status: 'resolved',
  resolved_at: new Date().toISOString()
});
```

## Custom Hooks

### Using Insights Hooks

```typescript
import { useMentions, useTrends, useSummary } from '@/hooks/use-insights';

function MyComponent() {
  const { data: mentions, loading, error, refetch } = useMentions({
    query: 'AI',
    limit: 20
  });

  const { data: trends } = useTrends({ days: 30 });
  const { data: summary } = useSummary();

  if (loading) return <div>Loading...</div>;
  if (error) return <div>Error: {error.detail}</div>;

  return <div>{/* Use data */}</div>;
}
```

### Using Partners Hooks

```typescript
import { usePartners, usePartner } from '@/hooks/use-partners';

function PartnersPage() {
  const { data: partnersData, loading, error } = usePartners({ limit: 100 });
  
  const partners = partnersData?.items || [];
  
  return <div>{/* Render partners */}</div>;
}
```

### Using Investments Hooks

```typescript
import { useInvestments } from '@/hooks/use-investments';

function InvestmentsPage() {
  const { data: investmentsData, loading, error } = useInvestments({
    investment_type: 'startup',
    min_score: 80
  });
  
  return <div>{/* Render investments */}</div>;
}
```

### Using Risks Hooks

```typescript
import { useRisks, useRiskStatistics } from '@/hooks/use-risks';

function RisksPage() {
  const { data: risksData, loading } = useRisks({ severity: 'high' });
  const { data: stats } = useRiskStatistics();
  
  return <div>{/* Render risks */}</div>;
}
```

## Error Handling

All API calls include comprehensive error handling:

```typescript
// Errors are typed as ApiError
interface ApiError {
  detail: string;
  status: number;
}

// Display errors to users
if (error) {
  return (
    <Alert variant="destructive">
      <AlertTriangle className="h-4 w-4" />
      <AlertDescription>
        {error.detail}
      </AlertDescription>
    </Alert>
  );
}
```

## Loading States

All components implement loading states using Skeleton components:

```typescript
if (loading) {
  return <Skeleton className="h-8 w-20" />;
}
```

## Empty States

Components handle empty data gracefully:

```typescript
if (!data || data.length === 0) {
  return (
    <div className="text-center text-muted-foreground py-8">
      No data available
    </div>
  );
}
```

## Page-Specific Integration

### Overview Page

[`frontend/src/pages/overview.tsx`](frontend/src/pages/overview.tsx:1)

- Uses `useSummary()` for dashboard metrics
- Uses `useTrends()` for sentiment timeline
- Uses `useRisks()` for active risks
- Displays key metrics, charts, and recent activity

### Market Insights Page

[`frontend/src/pages/market-insights.tsx`](frontend/src/pages/market-insights.tsx:1)

- Uses `useMentions()` with search functionality
- Uses `useSummary()` for top keywords
- Implements search, filtering, and pagination
- Displays search results with sentiment analysis

### Sentiment Analysis Page

[`frontend/src/pages/sentiment-analysis.tsx`](frontend/src/pages/sentiment-analysis.tsx:1)

- Uses `useTrends()` for 30-day sentiment data
- Uses `useSummary()` for sentiment breakdown
- Displays charts and statistics
- Shows sentiment distribution and velocity

### Social Monitoring Page

[`frontend/src/pages/social-monitoring.tsx`](frontend/src/pages/social-monitoring.tsx:1)

- Uses `useMentions()` with platform/sentiment filters
- Implements search and filtering
- Displays mentions feed with tabs
- Shows platform distribution

### Partner Alignment Page

[`frontend/src/pages/partner-alignment.tsx`](frontend/src/pages/partner-alignment.tsx:1)

- Uses `usePartners()` for partner list
- Displays alignment scores and metrics
- Shows partner details with progress bars
- Implements partner management

### AI Investments Page

[`frontend/src/pages/ai-investments.tsx`](frontend/src/pages/ai-investments.tsx:1)

- Uses `useInvestments()` for opportunities
- Displays investment analysis
- Shows confidence scores and values
- Implements type distribution

### Risk Compliance Page

[`frontend/src/pages/risk-compliance.tsx`](frontend/src/pages/risk-compliance.tsx:1)

- Uses `useRisks()` for risk list
- Uses `useRiskStatistics()` for metrics
- Displays severity and category charts
- Implements risk filtering and tabs

## Testing the Integration

### 1. Start the Backend

```bash
cd backend
uvicorn app.main:app --reload
```

Backend should be running at `http://localhost:8000`

### 2. Start the Frontend

```bash
cd frontend
npm run dev
```

Frontend should be running at `http://localhost:5173`

### 3. Test Authentication

1. Navigate to `/register` and create an account
2. Login at `/login`
3. Verify JWT token is stored in localStorage
4. Verify you're redirected to dashboard

### 4. Test Each Page

Visit each page and verify:

- ✅ Data loads from backend API
- ✅ Loading states display correctly
- ✅ Error states handle failures gracefully
- ✅ Empty states show when no data
- ✅ Charts render with real data
- ✅ Search and filters work
- ✅ Pagination works (where applicable)

### 5. Test Error Scenarios

1. Stop the backend server
2. Verify error messages display
3. Restart backend and verify recovery

### 6. Test Authentication Flow

1. Logout
2. Try accessing protected pages
3. Verify redirect to login
4. Login again and verify access restored

## Troubleshooting

### CORS Errors

If you see CORS errors, ensure the backend CORS settings allow your frontend origin:

```python
# backend/app/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 401 Unauthorized

- Check that JWT token is in localStorage
- Verify token hasn't expired
- Try logging out and back in

### Network Errors

- Verify backend is running at correct URL
- Check `VITE_API_URL` environment variable
- Verify no firewall blocking requests

### Type Errors

- Ensure TypeScript types match backend response schemas
- Check [`backend/app/schemas/`](backend/app/schemas/) for schema definitions
- Update frontend types if backend schemas changed

## API Endpoints Reference

All endpoints are documented in [`backend/PHASE_TWO_API.md`](backend/PHASE_TWO_API.md:1)

### Insights Endpoints

- `GET /api/v1/insights/mentions` - Search social mentions
- `GET /api/v1/insights/trends` - Get sentiment trends
- `GET /api/v1/insights/summary` - Get dashboard summary

### Partners Endpoints

- `GET /api/v1/partners` - List partners
- `POST /api/v1/partners` - Create partner
- `GET /api/v1/partners/{id}` - Get partner
- `PATCH /api/v1/partners/{id}` - Update partner
- `DELETE /api/v1/partners/{id}` - Delete partner
- `GET /api/v1/partners/{id}/metrics` - Get partner metrics

### Investments Endpoints

- `GET /api/v1/investments` - List investments
- `POST /api/v1/investments` - Create investment
- `GET /api/v1/investments/{id}` - Get investment
- `PATCH /api/v1/investments/{id}` - Update investment
- `DELETE /api/v1/investments/{id}` - Delete investment

### Risks Endpoints

- `GET /api/v1/risks` - List risks
- `GET /api/v1/risks/stats` - Get risk statistics
- `GET /api/v1/risks/{id}` - Get risk
- `PATCH /api/v1/risks/{id}` - Update risk
- `DELETE /api/v1/risks/{id}` - Delete risk

## Next Steps

1. **Add Real-time Updates**: Implement WebSocket connections for live data
2. **Implement Caching**: Add React Query or SWR for better caching
3. **Add Optimistic Updates**: Update UI before API response
4. **Implement Infinite Scroll**: For large data sets
5. **Add Data Export**: Export functionality for reports
6. **Implement Notifications**: Real-time alerts for critical events

## Support

For issues or questions:
- Check backend API docs: [`backend/PHASE_TWO_API.md`](backend/PHASE_TWO_API.md:1)
- Review backend setup: [`backend/PHASE_TWO_SETUP.md`](backend/PHASE_TWO_SETUP.md:1)
- Check authentication guide: [`frontend/AUTH_INTEGRATION.md`](frontend/AUTH_INTEGRATION.md:1)