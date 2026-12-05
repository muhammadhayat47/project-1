import axios from "axios";

// Dev: leave VITE_API_BASE_URL empty and the Vite dev server proxies /api to the
// backend (see vite.config.js), or set it in frontend/.env, e.g.
// VITE_API_BASE_URL=http://127.0.0.1:8000
// Production: set it to your deployed backend URL (render.yaml does this).
const baseURL = import.meta.env.VITE_API_BASE_URL || "";

export const api = axios.create({ baseURL });

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("careernova_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export function apiErrorMessage(error, fallback = "Something went wrong. Please try again.") {
  const detail = error?.response?.data?.detail;
  if (detail) return detail;
  // No response at all means the request never reached the backend.
  if (!error?.response && (error?.code === "ERR_NETWORK" || error?.message === "Network Error")) {
    return "Can't reach the server. Make sure the backend is running and try again.";
  }
  return error?.message || fallback;
}
