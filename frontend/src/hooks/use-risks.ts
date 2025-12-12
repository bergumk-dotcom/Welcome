/**
 * Risks Data Hooks
 * Custom hooks for fetching risk management data
 */

import { useState, useEffect } from 'react';
import { getRisks, getRisk, getRiskStatistics } from '@/services/risks';
import {
  RisksResponse,
  RisksListParams,
  Risk,
  RiskStatistics,
} from '@/types/risks';
import { ApiError } from '@/types/auth';

interface UseDataResult<T> {
  data: T | null;
  loading: boolean;
  error: ApiError | null;
  refetch: () => void;
}

/**
 * Hook to fetch all risks
 */
export const useRisks = (params?: RisksListParams): UseDataResult<RisksResponse> => {
  const [data, setData] = useState<RisksResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<ApiError | null>(null);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await getRisks(params);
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
 * Hook to fetch a single risk
 */
export const useRisk = (riskId: string): UseDataResult<Risk> => {
  const [data, setData] = useState<Risk | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<ApiError | null>(null);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await getRisk(riskId);
      setData(result);
    } catch (err) {
      setError(err as ApiError);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (riskId) {
      fetchData();
    }
  }, [riskId]);

  return { data, loading, error, refetch: fetchData };
};

/**
 * Hook to fetch risk statistics
 */
export const useRiskStatistics = (): UseDataResult<RiskStatistics> => {
  const [data, setData] = useState<RiskStatistics | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<ApiError | null>(null);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await getRiskStatistics();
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