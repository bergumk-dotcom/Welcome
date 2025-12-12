/**
 * Insights Data Hooks
 * Custom hooks for fetching market insights data
 */

import { useState, useEffect } from 'react';
import { searchMentions, getTrends, getSummary } from '@/services/insights';
import {
  MentionsResponse,
  MentionsSearchParams,
  TrendData,
  TrendsParams,
  InsightsSummary,
} from '@/types/insights';
import { ApiError } from '@/types/auth';

interface UseDataResult<T> {
  data: T | null;
  loading: boolean;
  error: ApiError | null;
  refetch: () => void;
}

/**
 * Hook to fetch social mentions
 */
export const useMentions = (
  params: MentionsSearchParams
): UseDataResult<MentionsResponse> => {
  const [data, setData] = useState<MentionsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<ApiError | null>(null);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await searchMentions(params);
      setData(result);
    } catch (err) {
      setError(err as ApiError);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [JSON.stringify(params)]);

  return { data, loading, error, refetch: fetchData };
};

/**
 * Hook to fetch sentiment trends
 */
export const useTrends = (params?: TrendsParams): UseDataResult<TrendData[]> => {
  const [data, setData] = useState<TrendData[] | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<ApiError | null>(null);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await getTrends(params);
      setData(result);
    } catch (err) {
      setError(err as ApiError);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [JSON.stringify(params)]);

  return { data, loading, error, refetch: fetchData };
};

/**
 * Hook to fetch dashboard summary
 */
export const useSummary = (): UseDataResult<InsightsSummary> => {
  const [data, setData] = useState<InsightsSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<ApiError | null>(null);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await getSummary();
      setData(result);
    } catch (err) {
      setError(err as ApiError);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  return { data, loading, error, refetch: fetchData };
};