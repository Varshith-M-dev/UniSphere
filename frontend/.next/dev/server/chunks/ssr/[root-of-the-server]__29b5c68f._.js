module.exports = [
"[externals]/next/dist/compiled/next-server/app-page-turbo.runtime.dev.js [external] (next/dist/compiled/next-server/app-page-turbo.runtime.dev.js, cjs)", ((__turbopack_context__, module, exports) => {

const mod = __turbopack_context__.x("next/dist/compiled/next-server/app-page-turbo.runtime.dev.js", () => require("next/dist/compiled/next-server/app-page-turbo.runtime.dev.js"));

module.exports = mod;
}),
"[externals]/next/dist/server/app-render/action-async-storage.external.js [external] (next/dist/server/app-render/action-async-storage.external.js, cjs)", ((__turbopack_context__, module, exports) => {

const mod = __turbopack_context__.x("next/dist/server/app-render/action-async-storage.external.js", () => require("next/dist/server/app-render/action-async-storage.external.js"));

module.exports = mod;
}),
"[externals]/next/dist/server/app-render/work-unit-async-storage.external.js [external] (next/dist/server/app-render/work-unit-async-storage.external.js, cjs)", ((__turbopack_context__, module, exports) => {

const mod = __turbopack_context__.x("next/dist/server/app-render/work-unit-async-storage.external.js", () => require("next/dist/server/app-render/work-unit-async-storage.external.js"));

module.exports = mod;
}),
"[externals]/next/dist/server/app-render/work-async-storage.external.js [external] (next/dist/server/app-render/work-async-storage.external.js, cjs)", ((__turbopack_context__, module, exports) => {

const mod = __turbopack_context__.x("next/dist/server/app-render/work-async-storage.external.js", () => require("next/dist/server/app-render/work-async-storage.external.js"));

module.exports = mod;
}),
"[project]/components/DebugClientLogger.tsx [app-ssr] (ecmascript)", ((__turbopack_context__) => {
"use strict";

__turbopack_context__.s([
    "DebugClientLogger",
    ()=>DebugClientLogger
]);
var __TURBOPACK__imported__module__$5b$project$5d2f$node_modules$2f$next$2f$dist$2f$server$2f$route$2d$modules$2f$app$2d$page$2f$vendored$2f$ssr$2f$react$2e$js__$5b$app$2d$ssr$5d$__$28$ecmascript$29$__ = __turbopack_context__.i("[project]/node_modules/next/dist/server/route-modules/app-page/vendored/ssr/react.js [app-ssr] (ecmascript)");
var __TURBOPACK__imported__module__$5b$project$5d2f$node_modules$2f$next$2f$navigation$2e$js__$5b$app$2d$ssr$5d$__$28$ecmascript$29$__ = __turbopack_context__.i("[project]/node_modules/next/navigation.js [app-ssr] (ecmascript)");
"use client";
;
;
function DebugClientLogger() {
    const pathname = (0, __TURBOPACK__imported__module__$5b$project$5d2f$node_modules$2f$next$2f$navigation$2e$js__$5b$app$2d$ssr$5d$__$28$ecmascript$29$__["usePathname"])();
    (0, __TURBOPACK__imported__module__$5b$project$5d2f$node_modules$2f$next$2f$dist$2f$server$2f$route$2d$modules$2f$app$2d$page$2f$vendored$2f$ssr$2f$react$2e$js__$5b$app$2d$ssr$5d$__$28$ecmascript$29$__["useEffect"])(()=>{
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
        }).catch(()=>{});
        // #endregion agent log
        const originalConsoleError = console.error;
        // #region agent log
        const instrumentedError = (...args)=>{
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
                        args: args.map((item)=>String(item))
                    },
                    timestamp: Date.now()
                })
            }).catch(()=>{});
            originalConsoleError(...args);
        };
        // #endregion agent log
        // #region agent log
        const onHashChange = ()=>{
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
            }).catch(()=>{});
        };
        // #endregion agent log
        console.error = instrumentedError;
        window.addEventListener("hashchange", onHashChange);
        // #region agent log
        fetch("/api/student/progress", {
            cache: "no-store"
        }).then((res)=>{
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
            }).catch(()=>{});
            return res.ok ? res.json() : null;
        }).catch((error)=>{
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
            }).catch(()=>{});
        });
        // #endregion agent log
        return ()=>{
            console.error = originalConsoleError;
            window.removeEventListener("hashchange", onHashChange);
        };
    }, [
        pathname
    ]);
    return null;
}
}),
"[externals]/next/dist/server/app-render/after-task-async-storage.external.js [external] (next/dist/server/app-render/after-task-async-storage.external.js, cjs)", ((__turbopack_context__, module, exports) => {

const mod = __turbopack_context__.x("next/dist/server/app-render/after-task-async-storage.external.js", () => require("next/dist/server/app-render/after-task-async-storage.external.js"));

module.exports = mod;
}),
"[externals]/next/dist/server/app-render/dynamic-access-async-storage.external.js [external] (next/dist/server/app-render/dynamic-access-async-storage.external.js, cjs)", ((__turbopack_context__, module, exports) => {

const mod = __turbopack_context__.x("next/dist/server/app-render/dynamic-access-async-storage.external.js", () => require("next/dist/server/app-render/dynamic-access-async-storage.external.js"));

module.exports = mod;
}),
];

//# sourceMappingURL=%5Broot-of-the-server%5D__29b5c68f._.js.map