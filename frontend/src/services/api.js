
import { requireSupabase } from "../lib/supabase";

const API_BASE_URL = (
  import.meta.env.VITE_API_URL || "http://localhost:8000"
).replace(/\/+$/, "");

const STATUS_MESSAGES = {
  401: "Your session has expired. Please log in again.",
  403: "You don't have permission to perform this action.",
  404: "The requested resource could not be found.",
  409: "This request conflicts with the current resource state.",
  413: "The uploaded file is too large.",
  415: "This file type is not supported.",
  422: "Some submitted information is invalid. Please check your inputs.",
  429: "Too many requests. Please wait a moment and try again.",
  502: "The backend service received an invalid response. Please try again later.",
  503: "The backend service is temporarily unavailable. Please try again later.",
};

function getEndpointPath(endpoint) {
  let path = endpoint.startsWith("/") ? endpoint : `/${endpoint}`;

  // Prevent accidentally adding /api/v1 twice.
  if (path.startsWith("/api/v1/")) {
    path = path.slice("/api/v1".length);
  }

  return path;
}

function parseResponse(text) {
  if (!text) return null;

  try {
    return JSON.parse(text);
  } catch {
    return text;
  }
}

function getErrorMessage(result) {
  if (typeof result === "object" && result !== null) {
    const detail = result.detail || result.message;

    if (Array.isArray(detail)) {
      return detail
        .map((item) => item.msg || JSON.stringify(item))
        .join("; ");
    }

    if (typeof detail === "object" && detail !== null) {
      return JSON.stringify(detail);
    }

    if (detail) return String(detail);
  }

  return typeof result === "string" && result
    ? result
    : "API request failed.";
}

function createApiError(status, result) {
  const serverMessage = getErrorMessage(result);
  const statusMessage =
    STATUS_MESSAGES[status] || `Request failed with HTTP ${status}.`;

  const message =
    serverMessage === "API request failed."
      ? statusMessage
      : `${statusMessage} ${serverMessage}`;

  const error = new Error(message);
  error.status = status;

  return error;
}

function createAuthenticationError() {
  const error = new Error(
    "Authentication required. Please log in again."
  );

  error.status = 401;
  return error;
}

async function getAccessToken() {
  const client = requireSupabase();

  const { data, error } = await client.auth.getSession();

  if (error) throw error;

  const accessToken = data.session?.access_token;

  if (!accessToken) {
    throw createAuthenticationError();
  }

  return accessToken;
}

// Standard authenticated API request.
export async function apiRequest(endpoint, options = {}) {
  const accessToken = await getAccessToken();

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
    `${API_BASE_URL}/api/v1${getEndpointPath(endpoint)}`,
    {
      ...options,
      headers,
    }
  );

  const result = parseResponse(await response.text());

  if (!response.ok) {
    throw createApiError(response.status, result);
  }

  return result;
}

// Authenticated multipart upload with real upload progress.
export async function apiUpload(endpoint, formData, onProgress) {
  const accessToken = await getAccessToken();

  const url = `${API_BASE_URL}/api/v1${getEndpointPath(endpoint)}`;

  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();

    xhr.open("POST", url);
    xhr.setRequestHeader("Authorization", `Bearer ${accessToken}`);

    // Do not set Content-Type here.
    // The browser automatically adds the multipart boundary.

    xhr.upload.addEventListener("progress", (event) => {
      if (event.lengthComputable && onProgress) {
        const percentage = Math.round(
          (event.loaded / event.total) * 100
        );

        onProgress(percentage);
      }
    });

    xhr.addEventListener("load", () => {
      const result = parseResponse(xhr.responseText);

      if (xhr.status >= 200 && xhr.status < 300) {
        if (onProgress) onProgress(100);
        resolve(result);
      } else {
        reject(createApiError(xhr.status, result));
      }
    });

    xhr.addEventListener("error", () => {
      reject(
        new Error("Network error while uploading the document.")
      );
    });

    xhr.addEventListener("abort", () => {
      reject(new Error("Document upload was cancelled."));
    });

    xhr.send(formData);
  });
}
