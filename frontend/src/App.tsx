import { SystemStatusBadge } from "./components/SystemStatusBadge";
import { env } from "./config/env";

export function App() {
  return (
    <div className="app-shell">
      <header className="app-header">
        <div className="brand">
          <span className="brand__badge">Phase 1 Foundation</span>
          <h1>{env.appName}</h1>
          <p className="brand__subtitle">
            Multilingual Indian Government Document Intelligence Platform
          </p>
        </div>
      </header>

      <main className="app-main">
        <SystemStatusBadge />

        <section className="foundation-card" aria-label="Platform readiness scope">
          <h2>Platform Foundation Active</h2>
          <p>
            Core engineering foundations are initialized: typed API configuration,
            request-correlated backend diagnostics, and live service health verification.
          </p>
          <p className="foundation-card__meta">
            Target API endpoint: <code>{env.apiBaseUrl}{env.apiV1Prefix}</code>
          </p>
        </section>
      </main>
    </div>
  );
}

export default App;

