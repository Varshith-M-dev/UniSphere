"use client";

import { useEffect } from "react";
import { Navbar } from "@/components/landing/Navbar";
import { HeroSection } from "@/components/landing/HeroSection";
// Landing page intentionally mirrors the approved hero-only design.

export default function LandingPage() {
  useEffect(() => {
    const onError = (event: ErrorEvent) => {
      // #region agent log
      fetch("http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          sessionId: "debug-session",
          runId: "initial2",
          hypothesisId: "H1",
          location: "app/page.tsx:onError",
          message: "Window error captured",
          data: {
            message: event.message,
            filename: event.filename,
            lineno: event.lineno,
            colno: event.colno,
            stack: event.error?.stack,
          },
          timestamp: Date.now(),
        }),
      }).catch(() => {});
      // #endregion agent log
    };

    const onRejection = (event: PromiseRejectionEvent) => {
      // #region agent log
      fetch("http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          sessionId: "debug-session",
          runId: "initial2",
          hypothesisId: "H1",
          location: "app/page.tsx:onRejection",
          message: "Unhandled rejection captured",
          data: {
            reason: String(event.reason),
          },
          timestamp: Date.now(),
        }),
      }).catch(() => {});
      // #endregion agent log
    };

    window.addEventListener("error", onError);
    window.addEventListener("unhandledrejection", onRejection);
    return () => {
      window.removeEventListener("error", onError);
      window.removeEventListener("unhandledrejection", onRejection);
    };
  }, []);

  return (
    <div className="min-h-screen text-white font-sans selection:bg-cyan-500/30">
      <Navbar />
      <HeroSection />
    </div>
  );
}
