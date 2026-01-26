"use client";

import { useEffect, useState } from "react";
import Spline from "@splinetool/react-spline";

export function UniSphereModel() {
  const [isLoading, setIsLoading] = useState(true);
  const sceneUrl = "https://prod.spline.design/Nmx4Vyeze9wJ-9zm/scene.splinecode";

  useEffect(() => {
    // #region agent log
    fetch("http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        sessionId: "debug-session",
        runId: "initial2",
        hypothesisId: "H2",
        location: "UniSphereModel.tsx:useEffect:mount",
        message: "UniSphereModel mounted",
        data: { isLoading, sceneUrl },
        timestamp: Date.now(),
      }),
    }).catch(() => {});
    // #endregion agent log
  }, [isLoading, sceneUrl]);

  return (
    <div className="relative w-full min-h-[400px] lg:min-h-[520px]">
      {isLoading && (
        <div className="absolute inset-0 flex items-center justify-center">
          <div className="h-56 w-56 rounded-full bg-gradient-to-tr from-purple-900/70 to-black/70 blur-[1px] animate-pulse" />
        </div>
      )}
      <Spline
        scene={sceneUrl}
        onLoad={() => {
          // #region agent log
          fetch("http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              sessionId: "debug-session",
              runId: "initial2",
              hypothesisId: "H2",
              location: "UniSphereModel.tsx:onLoad",
              message: "Spline model loaded",
              data: { sceneUrl },
              timestamp: Date.now(),
            }),
          }).catch(() => {});
          // #endregion agent log
          setIsLoading(false);
        }}
        className="w-full h-full"
      />
    </div>
  );
}
