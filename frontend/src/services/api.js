import axios from "axios";

const makeId = () => crypto.randomUUID().replaceAll("-", "");
let session = makeId();
const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ||
    (import.meta.env.DEV ? "http://127.0.0.1:8000" : "/api"),
  timeout: 90000,
});
api.interceptors.request.use(config => {
  config.headers["X-Session-ID"] ??= session;
  return config;
});
api.interceptors.response.use(response => {
  if (response.config.headers["X-Session-ID"] !== session)
    throw new axios.CanceledError("Session reset");
  return response;
});
export function resetSession() {
  const previous = session;
  session = makeId();
  return api.delete("/session", {headers: {"X-Session-ID": previous}}).catch(() => {});
}
export default api;
