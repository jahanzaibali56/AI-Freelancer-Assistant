import axios from "axios";

const configuredUrl = import.meta.env.VITE_API_URL?.trim().replace(/\/+$/, "");
const baseURL = configuredUrl
  ? configuredUrl.endsWith("/api") ? configuredUrl : `${configuredUrl}/api`
  : import.meta.env.DEV ? "http://localhost:5000/api" : undefined;

const api = axios.create({ baseURL, timeout: 30000 });

api.interceptors.request.use((config) => {
  if (!config.baseURL) {
    throw new Error("The API is not configured for this deployment.");
  }

  const token = localStorage.getItem("token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use((response) => {
  if (response.config.responseType !== "blob" &&
      !response.headers["content-type"]?.includes("application/json")) {
    throw new Error("The API returned an unexpected response. Check the deployment's API URL.");
  }
  return response;
});

export function apiErrorMessage(error, fallback) {
  const message = error.response?.data?.message;
  if (typeof message === "string") return message;
  if (error.response?.status >= 500 || (axios.isAxiosError(error) && !error.response)) {
    return "The server is unavailable. Try again shortly.";
  }
  return axios.isAxiosError(error) ? fallback : error.message || fallback;
}

export default api;
