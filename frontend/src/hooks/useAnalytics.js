import { useState, useEffect } from "react";
import { analyticsApi } from "../api/client";

export function useURLAnalytics(urlId) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!urlId) return;
    setLoading(true);
    analyticsApi
      .getURLAnalytics(urlId)
      .then(({ data }) => setData(data))
      .catch((err) => setError(err.response?.data?.detail || "Failed to load analytics"))
      .finally(() => setLoading(false));
  }, [urlId]);

  return { data, loading, error };
}

export function useTopUrls(limit = 10) {
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    analyticsApi
      .getTopURLs(limit)
      .then(({ data }) => setData(data.results))
      .catch(() => setData([]))
      .finally(() => setLoading(false));
  }, [limit]);

  return { data, loading };
}
