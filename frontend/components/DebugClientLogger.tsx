"use client";

import { useEffect } from "react";
import { usePathname } from "next/navigation";

export function DebugClientLogger() {
  const pathname = usePathname();

  useEffect(() => {
    // #region agent log
    fetch("http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        sessionId: "debug-session",
        runId: "initial4",
        hypothesisId: "H7",
        location: "DebugClientLogger.tsx:useEffect",
        message: "Client logger mounted",
        data: {
          pathname,
          href: window.location.href,
          origin: window.location.origin,
          online: navigator.onLine,
        },
        timestamp: Date.now(),
      }),
    }).catch(() => {});
    // #endregion agent log

    const originalConsoleError = console.error;
    // #region agent log
    const instrumentedError = (...args: unknown[]) => {
      fetch("http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          sessionId: "debug-session",
          runId: "initial5",
          hypothesisId: "H12",
          location: "DebugClientLogger.tsx:console.error",
          message: "console.error captured",
          data: { args: args.map((item) => String(item)) },
          timestamp: Date.now(),
        }),
      }).catch(() => {});
      originalConsoleError(...args);
    };
    // #endregion agent log

    // #region agent log
    const onHashChange = () => {
      fetch("http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          sessionId: "debug-session",
          runId: "initial5",
          hypothesisId: "H13",
          location: "DebugClientLogger.tsx:hashchange",
          message: "Hash change detected",
          data: { href: window.location.href, hash: window.location.hash },
          timestamp: Date.now(),
        }),
      }).catch(() => {});
    };
    // #endregion agent log

    console.error = instrumentedError;
    window.addEventListener("hashchange", onHashChange);

    // #region agent log
    fetch("/api/student/progress", { cache: "no-store" })
      .then((res) => {
        fetch("http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            sessionId: "debug-session",
            runId: "post-fix",
            hypothesisId: "H11",
            location: "DebugClientLogger.tsx:probe:student",
            message: "Backend probe response",
            data: { ok: res.ok, status: res.status },
            timestamp: Date.now(),
          }),
        }).catch(() => {});
        return res.ok ? res.json() : null;
      })
      .catch((error) => {
        fetch("http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            sessionId: "debug-session",
            runId: "post-fix",
            hypothesisId: "H11",
            location: "DebugClientLogger.tsx:probe:student:error",
            message: "Backend probe error",
            data: { error: String(error) },
            timestamp: Date.now(),
          }),
        }).catch(() => {});
      });
    // #endregion agent log

    return () => {
      console.error = originalConsoleError;
      window.removeEventListener("hashchange", onHashChange);
    };
  }, [pathname]);

  return null;
}
