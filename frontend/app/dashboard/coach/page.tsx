
"use client";

import { useEffect, useState } from "react";

type CoachFlags = {
  pending: number;
};

const defaultFlags: CoachFlags = {
  pending: 3,
};

export default function CoachDashboard() {
  const [data, setData] = useState<CoachFlags>(defaultFlags);

  useEffect(() => {
    let isMounted = true;
    // #region agent log
    fetch("http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        sessionId: "debug-session",
        runId: "initial",
        hypothesisId: "H2",
        location: "coach/page.tsx:useEffect:start",
        message: "Coach dashboard fetch start",
        data: { url: "http://localhost:8000/coach/flags" },
        timestamp: Date.now(),
      }),
    }).catch(() => {});
    // #endregion agent log
    fetch("/api/coach/flags", { cache: "no-store" })
      .then((res) => {
        // #region agent log
        fetch("http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            sessionId: "debug-session",
            runId: "initial",
            hypothesisId: "H2",
            location: "coach/page.tsx:useEffect:response",
            message: "Coach dashboard fetch response",
            data: { ok: res.ok, status: res.status },
            timestamp: Date.now(),
          }),
        }).catch(() => {});
        // #endregion agent log
        return res.ok ? res.json() : null;
      })
      .then((json) => {
        if (isMounted && json?.pending != null) {
          setData({ pending: json.pending });
        }
      })
      .catch((error) => {
        // #region agent log
        fetch("http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            sessionId: "debug-session",
            runId: "initial",
            hypothesisId: "H2",
            location: "coach/page.tsx:useEffect:error",
            message: "Coach dashboard fetch error",
            data: { error: String(error) },
            timestamp: Date.now(),
          }),
        }).catch(() => {});
        // #endregion agent log
        // Keep defaults when backend is unavailable in static hosting.
      });
    return () => {
      isMounted = false;
    };
  }, []);

  return (
    <div>
      <h1>Coach Dashboard</h1>
      <p>Pending AI Reviews: {data.pending}</p>
      <button>Review Flags</button>
    </div>
  );
}
