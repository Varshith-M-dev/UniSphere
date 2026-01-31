(globalThis.TURBOPACK || (globalThis.TURBOPACK = [])).push([typeof document === "object" ? document.currentScript : undefined,
"[project]/components/DebugClientLogger.tsx [app-client] (ecmascript)", ((__turbopack_context__) => {
"use strict";

__turbopack_context__.s([
    "DebugClientLogger",
    ()=>DebugClientLogger
]);
var __TURBOPACK__imported__module__$5b$project$5d2f$node_modules$2f$next$2f$dist$2f$compiled$2f$react$2f$index$2e$js__$5b$app$2d$client$5d$__$28$ecmascript$29$__ = __turbopack_context__.i("[project]/node_modules/next/dist/compiled/react/index.js [app-client] (ecmascript)");
var __TURBOPACK__imported__module__$5b$project$5d2f$node_modules$2f$next$2f$navigation$2e$js__$5b$app$2d$client$5d$__$28$ecmascript$29$__ = __turbopack_context__.i("[project]/node_modules/next/navigation.js [app-client] (ecmascript)");
var _s = __turbopack_context__.k.signature();
"use client";
;
;
function DebugClientLogger() {
    _s();
    const pathname = (0, __TURBOPACK__imported__module__$5b$project$5d2f$node_modules$2f$next$2f$navigation$2e$js__$5b$app$2d$client$5d$__$28$ecmascript$29$__["usePathname"])();
    (0, __TURBOPACK__imported__module__$5b$project$5d2f$node_modules$2f$next$2f$dist$2f$compiled$2f$react$2f$index$2e$js__$5b$app$2d$client$5d$__$28$ecmascript$29$__["useEffect"])({
        "DebugClientLogger.useEffect": ()=>{
            // #region agent log
            fetch("http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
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
                        online: navigator.onLine
                    },
                    timestamp: Date.now()
                })
            }).catch({
                "DebugClientLogger.useEffect": ()=>{}
            }["DebugClientLogger.useEffect"]);
            // #endregion agent log
            const originalConsoleError = console.error;
            // #region agent log
            const instrumentedError = {
                "DebugClientLogger.useEffect.instrumentedError": (...args)=>{
                    fetch("http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92", {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify({
                            sessionId: "debug-session",
                            runId: "initial5",
                            hypothesisId: "H12",
                            location: "DebugClientLogger.tsx:console.error",
                            message: "console.error captured",
                            data: {
                                args: args.map({
                                    "DebugClientLogger.useEffect.instrumentedError": (item)=>String(item)
                                }["DebugClientLogger.useEffect.instrumentedError"])
                            },
                            timestamp: Date.now()
                        })
                    }).catch({
                        "DebugClientLogger.useEffect.instrumentedError": ()=>{}
                    }["DebugClientLogger.useEffect.instrumentedError"]);
                    originalConsoleError(...args);
                }
            }["DebugClientLogger.useEffect.instrumentedError"];
            // #endregion agent log
            // #region agent log
            const onHashChange = {
                "DebugClientLogger.useEffect.onHashChange": ()=>{
                    fetch("http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92", {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify({
                            sessionId: "debug-session",
                            runId: "initial5",
                            hypothesisId: "H13",
                            location: "DebugClientLogger.tsx:hashchange",
                            message: "Hash change detected",
                            data: {
                                href: window.location.href,
                                hash: window.location.hash
                            },
                            timestamp: Date.now()
                        })
                    }).catch({
                        "DebugClientLogger.useEffect.onHashChange": ()=>{}
                    }["DebugClientLogger.useEffect.onHashChange"]);
                }
            }["DebugClientLogger.useEffect.onHashChange"];
            // #endregion agent log
            console.error = instrumentedError;
            window.addEventListener("hashchange", onHashChange);
            // #region agent log
            fetch("/api/student/progress", {
                cache: "no-store"
            }).then({
                "DebugClientLogger.useEffect": (res)=>{
                    fetch("http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92", {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify({
                            sessionId: "debug-session",
                            runId: "post-fix",
                            hypothesisId: "H11",
                            location: "DebugClientLogger.tsx:probe:student",
                            message: "Backend probe response",
                            data: {
                                ok: res.ok,
                                status: res.status
                            },
                            timestamp: Date.now()
                        })
                    }).catch({
                        "DebugClientLogger.useEffect": ()=>{}
                    }["DebugClientLogger.useEffect"]);
                    return res.ok ? res.json() : null;
                }
            }["DebugClientLogger.useEffect"]).catch({
                "DebugClientLogger.useEffect": (error)=>{
                    fetch("http://127.0.0.1:7242/ingest/6346271f-8bea-4356-8649-b024fea1fb92", {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify({
                            sessionId: "debug-session",
                            runId: "post-fix",
                            hypothesisId: "H11",
                            location: "DebugClientLogger.tsx:probe:student:error",
                            message: "Backend probe error",
                            data: {
                                error: String(error)
                            },
                            timestamp: Date.now()
                        })
                    }).catch({
                        "DebugClientLogger.useEffect": ()=>{}
                    }["DebugClientLogger.useEffect"]);
                }
            }["DebugClientLogger.useEffect"]);
            // #endregion agent log
            return ({
                "DebugClientLogger.useEffect": ()=>{
                    console.error = originalConsoleError;
                    window.removeEventListener("hashchange", onHashChange);
                }
            })["DebugClientLogger.useEffect"];
        }
    }["DebugClientLogger.useEffect"], [
        pathname
    ]);
    return null;
}
_s(DebugClientLogger, "V/ldUoOTYUs0Cb2F6bbxKSn7KxI=", false, function() {
    return [
        __TURBOPACK__imported__module__$5b$project$5d2f$node_modules$2f$next$2f$navigation$2e$js__$5b$app$2d$client$5d$__$28$ecmascript$29$__["usePathname"]
    ];
});
_c = DebugClientLogger;
var _c;
__turbopack_context__.k.register(_c, "DebugClientLogger");
if (typeof globalThis.$RefreshHelpers$ === 'object' && globalThis.$RefreshHelpers !== null) {
    __turbopack_context__.k.registerExports(__turbopack_context__.m, globalThis.$RefreshHelpers$);
}
}),
"[project]/node_modules/next/navigation.js [app-client] (ecmascript)", ((__turbopack_context__, module, exports) => {

module.exports = __turbopack_context__.r("[project]/node_modules/next/dist/client/components/navigation.js [app-client] (ecmascript)");
}),
]);

//# sourceMappingURL=_6f3ed35a._.js.map