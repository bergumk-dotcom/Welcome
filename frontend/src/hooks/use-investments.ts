/**
 * Investments Data Hooks
 * Custom hooks for fetching AI investment data
 */

import { useState, useEffect } from 'react';
import { getInvestments, getInvestment } from '@/services/investments';
import {
  InvestmentsResponse,
  InvestmentsListParams,
  Investment,
} from '@/types/investments';
import { ApiError } from '@/types/auth';

interface UseDataResult<T> {
  data: T | null;
  loading: boolean;
  error: ApiError | null;
  refetch: () => void;
}

/**
 * Hook to fetch all investments
 */
export const useInvestments = (
  params?: InvestmentsListParams
): UseDataResult<InvestmentsResponse> => {
  const [data, setData] = useState<InvestmentsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<ApiError | null>(null);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await getInvestments(params);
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
 * Hook to fetch a single investment
 */
export const useInvestment = (investmentId: string): UseDataResult<Investment> => {
  const [data, setData] = useState<Investment | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<ApiError | null>(null);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await getInvestment(investmentId);
      setData(result);
    } catch (err) {
      setError(err as ApiError);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (investmentId) {
      fetchData();
    }
  }, [investmentId]);

  return { data, loading, error, refetch: fetchData };
};