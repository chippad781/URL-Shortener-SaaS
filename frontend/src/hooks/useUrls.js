import { useState, useEffect, useCallback } from "react";
import { urlsApi } from "../api/client";

export function useUrls() {
  const [urls, setUrls] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [pagination, setPagination] = useState({ count: 0, next: null, previous: null });

  const fetchUrls = useCallback(async (params = {}) => {
    setLoading(true);
    setError(null);
    try {
      const { data } = await urlsApi.list(params);
      setUrls(data.results);
      setPagination({ count: data.count, next: data.next, previous: data.previous });
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to load URLs");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchUrls();
  }, [fetchUrls]);

  const createUrl = useCallback(async (payload) => {
    const { data } = await urlsApi.create(payload);
    setUrls((prev) => [data, ...prev]);
    return data;
  }, []);

  const updateUrl = useCallback(async (id, payload) => {
    const { data } = await urlsApi.update(id, payload);
    setUrls((prev) => prev.map((u) => (u.id === id ? data : u)));
    return data;
  }, []);

  const deleteUrl = useCallback(async (id) => {
    await urlsApi.delete(id);
    setUrls((prev) => prev.filter((u) => u.id !== id));
  }, []);

  return { urls, loading, error, pagination, fetchUrls, createUrl, updateUrl, deleteUrl };
}
