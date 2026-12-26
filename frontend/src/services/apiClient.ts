import { buildApiV1Url } from "../config/env";
import type { ApiErrorEnvelope, HealthResponse, ReadinessResponse } from "../types/health";

const DEFAULT_TIMEOUT_MS = 5000;

export class ApiClientError extends Error {
  readonly status: number;
  readonly code: string;
  readonly requestId?: string;

  constructor(message: string, status: number, code: string, requestId?: string) {
    super(message);
    this.name = "ApiClientError";
    this.status = status;
    this.code = code;
    this.requestId = requestId;
  }
}

function isApiErrorEnvelope(value: unknown): value is ApiErrorEnvelope {
  if (typeof value !== "object" || value === null) {
    return false;
  }
  const candidate = value as Partial<ApiErrorEnvelope>;
  return (
    typeof candidate.error === "object" &&
    candidate.error !== null &&
    typeof candidate.error.code === "string" &&
    typeof candidate.error.message === "string"
  );
}

export async function requestJson<T>(
  path: string,
  options: { signal?: AbortSignal; timeoutMs?: number } = {},
): Promise<T> {
  const controller = new AbortController();
  const timeoutMs = options.timeoutMs ?? DEFAULT_TIMEOUT_MS;
  const timeoutId = window.setTimeout(() => controller.abort(), timeoutMs);

  const forwardAbort = () => controller.abort();
  options.signal?.addEventListener("abort", forwardAbort, { once: true });

  try {
    const response = await fetch(buildApiV1Url(path), {
      method: "GET",
      headers: {
        Accept: "application/json",
      },
      signal: controller.signal,
    });

    const rawText = await response.text();
    let parsed: unknown = null;
    if (rawText) {
      try {
        parsed = JSON.parse(rawText);
      } catch {
        parsed = null;
      }
    }

    if (!response.ok) {
      if (isApiErrorEnvelope(parsed)) {
        throw new ApiClientError(
          parsed.error.message,
          response.status,
          parsed.error.code,
          parsed.request_id,
        );
      }
      throw new ApiClientError(
        `Request failed with status ${response.status}`,
        response.status,
        `HTTP_${response.status}`,
      );
    }

    if (parsed === null) {
      throw new ApiClientError("Invalid JSON response from server.", response.status, "INVALID_JSON");
    }

    return parsed as T;
  } catch (error) {
    if (error instanceof ApiClientError) {
      throw error;
    }
    if (error instanceof DOMException && error.name === "AbortError") {
      throw new ApiClientError("Request timed out or was cancelled.", 0, "REQUEST_ABORTED");
    }
    const message = error instanceof Error ? error.message : "Network error";
    throw new ApiClientError(message, 0, "NETWORK_ERROR");
  } finally {
    window.clearTimeout(timeoutId);
    options.signal?.removeEventListener("abort", forwardAbort);
  }
}

export function fetchHealth(signal?: AbortSignal): Promise<HealthResponse> {
  return requestJson<HealthResponse>("/health", { signal });
}

export function fetchReadiness(signal?: AbortSignal): Promise<ReadinessResponse> {
  return requestJson<ReadinessResponse>("/health/ready", { signal });
}

