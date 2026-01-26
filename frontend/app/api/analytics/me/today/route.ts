import { NextRequest, NextResponse } from "next/server";

export const dynamic = "force-dynamic";

const BACKEND_URL = process.env.BACKEND_URL || "http://localhost:8000";

export async function GET(request: NextRequest) {
  try {
    const res = await fetch(`${BACKEND_URL}/analytics/me/today`, {
      headers: {
        "Content-Type": "application/json",
        ...(request.headers.get("authorization") && {
          Authorization: request.headers.get("authorization")!
        })
      }
    });
    
    const data = await res.json();
    return NextResponse.json(data, { status: res.status });
  } catch (error) {
    console.error("Today metrics proxy error:", error);
    return NextResponse.json(
      { error: "Failed to fetch today's metrics" },
      { status: 500 }
    );
  }
}
