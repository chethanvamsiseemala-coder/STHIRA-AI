import { requireSupabase } from "../lib/supabase";

const API_BASE_URL = (
  import.meta.env.VITE_API_URL || "http://localhost:8000"
).replace(/\/+$/, "");

export async function apiRequest(endpoint, options = {}) {
  const client = requireSupabase();

  const { data, error } = await client.auth.getSession();

  if (error) throw error;

  const accessToken = data.session?.access_token;

  if (!accessToken) {
    throw new Error("Authentication required. Please log in again.");
  }

  const endpointPath = endpoint.startsWith("/")
    ? endpoint
    : `/${endpoint}`;

  const headers = new Headers(options.headers || {});

  headers.set("Authorization", `Bearer ${accessToken}`);

  if (
    options.body &&
    !(options.body instanceof FormData) &&
    !headers.has("Content-Type")
  ) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(
    `${API_BASE_URL}/api/v1${endpointPath}`,
    {
      ...options,
      headers,
    }
  );

  const contentType = response.headers.get("content-type") || "";

  const result = contentType.includes("application/json")
    ? await response.json()
    : await response.text();

  if (!response.ok) {
    const message =
      typeof result === "object" && result !== null
        ? result.detail || result.message || "API request failed."
        : result || "API request failed.";

    throw new Error(message);
  }

  return result;
}
