/**
 * Partners Data Hooks
 * Custom hooks for fetching partner data
 */

import { useState, useEffect } from 'react';
import { getPartners, getPartner, getPartnerMetrics } from '@/services/partners';
import {
  PartnersResponse,
  PartnersListParams,
  Partner,
  PartnerMetric,
  PartnerMetricsParams,
} from '@/types/partners';
import { ApiError } from '@/types/auth';

interface UseDataResult<T> {
  data: T | null;
  loading: boolean;
  error: ApiError | null;
  refetch: () => void;
}

/**
 * Hook to fetch all partners
 */
export const usePartners = (
  params?: PartnersListParams
): UseDataResult<PartnersResponse> => {
  const [data, setData] = useState<PartnersResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<ApiError | null>(null);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await getPartners(params);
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
 * Hook to fetch a single partner
 */
export const usePartner = (partnerId: string): UseDataResult<Partner> => {
  const [data, setData] = useState<Partner | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<ApiError | null>(null);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await getPartner(partnerId);
      setData(result);
    } catch (err) {
      setError(err as ApiError);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (partnerId) {
      fetchData();
    }
  }, [partnerId]);

  return { data, loading, error, refetch: fetchData };
};

/**
 * Hook to fetch partner metrics
 */
export const usePartnerMetrics = (
  partnerId: string,
  params?: PartnerMetricsParams
): UseDataResult<PartnerMetric[]> => {
  const [data, setData] = useState<PartnerMetric[] | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<ApiError | null>(null);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await getPartnerMetrics(partnerId, params);
      setData(result);
    } catch (err) {
      setError(err as ApiError);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (partnerId) {
      fetchData();
    }
  }, [partnerId, JSON.stringify(params)]);

  return { data, loading, error, refetch: fetchData };
};