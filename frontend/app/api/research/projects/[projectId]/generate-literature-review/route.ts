import { NextRequest, NextResponse } from "next/server";

export const dynamic = "force-dynamic";

const BACKEND_URL = process.env.BACKEND_URL || "http://localhost:8000";

export async function POST(
  request: NextRequest,
  { params }: { params: Promise<{ projectId: string }> }
) {
  try {
    const { projectId } = await params;
    
    // Parse optional focus_area from body
    let focusArea = null;
    try {
      const body = await request.json();
      focusArea = body.focus_area;
    } catch {
      // No body provided
    }
    
    const url = new URL(
      `${BACKEND_URL}/research/projects/${projectId}/generate-literature-review`
    );
    if (focusArea) url.searchParams.set("focus_area", focusArea);
    
    const res = await fetch(url.toString(), {
      method: "POST",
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
    console.error("Generate literature review proxy error:", error);
    return NextResponse.json(
      { error: "Failed to generate literature review" },
      { status: 500 }
    );
  }
}
