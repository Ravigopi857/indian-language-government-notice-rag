import { useCallback, useEffect, useState } from "react";
import { ApiClientError, fetchHealth, fetchReadiness } from "../services/apiClient";
import type { HealthResponse, ReadinessResponse } from "../types/health";

type ConnectionState =
  | { kind: "checking" }
  | { kind: "online"; health: HealthResponse; readiness: ReadinessResponse | null }
  | { kind: "offline"; message: string; code: string };

export function SystemStatusBadge() {
  const [state, setState] = useState<ConnectionState>({ kind: "checking" });

  const checkStatus = useCallback(async (signal?: AbortSignal) => {
    setState({ kind: "checking" });
    try {
      const health = await fetchHealth(signal);
      let readiness: ReadinessResponse | null = null;
      try {
        readiness = await fetchReadiness(signal);
      } catch {
        readiness = null;
      }
      if (!signal?.aborted) {
        setState({ kind: "online", health, readiness });
      }
    } catch (error) {
      if (signal?.aborted) {
        return;
      }
      if (error instanceof ApiClientError) {
        setState({ kind: "offline", message: error.message, code: error.code });
      } else {
        setState({ kind: "offline", message: "Unable to reach backend API.", code: "UNKNOWN" });
      }
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    void checkStatus(controller.signal);
    return () => controller.abort();
  }, [checkStatus]);

  return (
    <section className="status-card" aria-label="Backend system status">
      <div className="status-card__header">
        <div className="status-card__title-group">
          <span
            className={`status-dot status-dot--${state.kind}`}
            aria-hidden="true"
          />
          <h2>Backend Connectivity</h2>
        </div>
        <button
          type="button"
          className="btn-secondary"
          onClick={() => void checkStatus()}
          disabled={state.kind === "checking"}
        >
          {state.kind === "checking" ? "Checking..." : "Refresh"}
        </button>
      </div>

      {state.kind === "checking" && (
        <p className="status-card__detail">Verifying API liveness and readiness...</p>
      )}

      {state.kind === "online" && (
        <dl className="status-grid">
          <div>
            <dt>Status</dt>
            <dd className="status-label--ok">API Online</dd>
          </div>
          <div>
            <dt>Version</dt>
            <dd>{state.health.version}</dd>
          </div>
          <div>
            <dt>Environment</dt>
            <dd>{state.health.environment}</dd>
          </div>
          <div>
            <dt>Readiness</dt>
            <dd>{state.readiness ? state.readiness.status : "unavailable"}</dd>
          </div>
        </dl>
      )}

      {state.kind === "offline" && (
        <div className="status-error" role="alert">
          <strong>API Offline</strong>
          <span>
            {state.message} ({state.code})
          </span>
        </div>
      )}
    </section>
  );
}

