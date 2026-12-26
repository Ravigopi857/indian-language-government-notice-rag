import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import App from "../App";

function mockJsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

describe("App health foundation", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("renders brand heading and displays live backend health and readiness", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch").mockImplementation(async (input) => {
      const url = String(input);
      if (url.endsWith("/api/v1/health/ready")) {
        return mockJsonResponse({
          status: "ready",
          service: "BharatDocs AI",
          version: "0.1.0",
          environment: "development",
          timestamp: "2026-12-26T00:00:00Z",
          checks: [{ name: "data_dir", status: "ok" }],
        });
      }
      return mockJsonResponse({
        status: "ok",
        service: "BharatDocs AI",
        version: "0.1.0",
        environment: "development",
        timestamp: "2026-12-26T00:00:00Z",
      });
    });

    render(<App />);

    expect(screen.getByRole("heading", { name: "BharatDocs AI" })).toBeInTheDocument();
    expect(await screen.findByText("API Online")).toBeInTheDocument();
    expect(screen.getByText("0.1.0")).toBeInTheDocument();
    expect(screen.getByText("ready")).toBeInTheDocument();
    expect(fetchSpy).toHaveBeenCalledTimes(2);
  });

  it("shows offline diagnostic state and recovers when refreshed", async () => {
    const fetchSpy = vi
      .spyOn(globalThis, "fetch")
      .mockRejectedValueOnce(new TypeError("Failed to fetch"))
      .mockResolvedValueOnce(
        mockJsonResponse({
          status: "ok",
          service: "BharatDocs AI",
          version: "0.1.0",
          environment: "development",
          timestamp: "2026-12-26T00:00:00Z",
        }),
      )
      .mockResolvedValueOnce(
        mockJsonResponse({
          status: "ready",
          service: "BharatDocs AI",
          version: "0.1.0",
          environment: "development",
          timestamp: "2026-12-26T00:00:00Z",
          checks: [],
        }),
      );

    render(<App />);

    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent("API Offline");
    expect(alert).toHaveTextContent("NETWORK_ERROR");

    fireEvent.click(screen.getByRole("button", { name: "Refresh" }));

    await waitFor(() => {
      expect(screen.getByText("API Online")).toBeInTheDocument();
    });
    expect(fetchSpy).toHaveBeenCalledTimes(3);
  });
});

