const BASE = "http://127.0.0.1:8000/api";

export async function api(path, options = {}) {
  const token = sessionStorage.getItem("token");
  const headers = { ...options.headers };
  if (token) headers.Authorization = `Bearer ${token}`;

  const res = await fetch(BASE + path, { ...options, headers });
  const data = await res.json().catch(() => ({}));

  if (res.status === 401 && token) {
    sessionStorage.removeItem("token");
    window.location.reload();
  }

  if (!res.ok) {
    throw new Error(typeof data.detail === "string" ? data.detail : "Check your input");
  }

  return data;
}

export const json = (method, body) => ({
  method,
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(body),
});