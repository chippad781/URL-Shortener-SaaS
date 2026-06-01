import axios from "axios";

const BASE_URL = import.meta.env.VITE_API_URL || "";

export const api = axios.create({
  baseURL: `${BASE_URL}/api/v1`,
  headers: { "Content-Type": "application/json" },
});

// Attach access token on every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auto-refresh on 401
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true;
      try {
        const refresh = localStorage.getItem("refresh_token");
        const { data } = await axios.post(`${BASE_URL}/api/v1/auth/refresh`, {
          refresh,
        });
        localStorage.setItem("access_token", data.access);
        original.headers.Authorization = `Bearer ${data.access}`;
        return api(original);
      } catch {
        localStorage.removeItem("access_token");
        localStorage.removeItem("refresh_token");
        window.location.href = "/login";
      }
    }
    return Promise.reject(error);
  }
);

// Auth endpoints
export const authApi = {
  register: (data) => api.post("/auth/register", data),
  login: (data) => api.post("/auth/login", data),
  refresh: (refresh) => api.post("/auth/refresh", { refresh }),
  profile: () => api.get("/auth/profile"),
};

// URL endpoints
export const urlsApi = {
  list: (params) => api.get("/urls/", { params }),
  create: (data) => api.post("/urls/", data),
  get: (id) => api.get(`/urls/${id}/`),
  update: (id, data) => api.put(`/urls/${id}/`, data),
  delete: (id) => api.delete(`/urls/${id}/`),
};

// Analytics endpoints
export const analyticsApi = {
  getURLAnalytics: (urlId) => api.get(`/analytics/${urlId}/`),
  getTopURLs: (limit = 10) => api.get("/analytics/top-urls/", { params: { limit } }),
};
