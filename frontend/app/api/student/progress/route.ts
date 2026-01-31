import { NextResponse } from "next/server";

export const dynamic = "force-dynamic";

export async function GET() {
  const url = "http://localhost:8000/student/progress";
  // #region agent log
  fetch("http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      sessionId: "debug-session",
      runId: "post-fix",
      hypothesisId: "H11",
      location: "api/student/progress/route.ts:GET:start",
      message: "Proxy fetch start",
      data: { url },
      timestamp: Date.now(),
    }),
  }).catch(() => {});
  // #endregion agent log

  try {
    const response = await fetch(url, { cache: "no-store" });
    const data = await response.json();

    // #region agent log
    fetch("http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        sessionId: "debug-session",
        runId: "post-fix",
        hypothesisId: "H11",
        location: "api/student/progress/route.ts:GET:response",
        message: "Proxy fetch response",
        data: { ok: response.ok, status: response.status },
        timestamp: Date.now(),
      }),
    }).catch(() => {});
    // #endregion agent log

    return NextResponse.json(data, { status: response.status });
  } catch (error) {
    // #region agent log
    fetch("http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        sessionId: "debug-session",
        runId: "post-fix",
        hypothesisId: "H11",
        location: "api/student/progress/route.ts:GET:error",
        message: "Proxy fetch error",
        data: { error: String(error) },
        timestamp: Date.now(),
      }),
    }).catch(() => {});
    // #endregion agent log
    return NextResponse.json({ error: "Backend unavailable" }, { status: 502 });
  }
}
