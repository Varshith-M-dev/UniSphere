"use client";

import { PageShell } from "@/components/landing/PageShell";

export default function ResearchersPage() {
  return (
    <PageShell
      title="For Researchers"
      subtitle="Run experiments faster with AI-assisted discovery, summarization, and knowledge retrieval."
    >
      <div className="stats-card rounded-2xl p-6">
        <h2 className="text-xl font-semibold mb-2">Research Workspace</h2>
        <p className="text-slate-300 text-sm">
          Ask complex questions, explore sources, and capture insights in one place.
        </p>
      </div>
    </PageShell>
  );
}
