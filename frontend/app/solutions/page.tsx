"use client";

import { PageShell } from "@/components/landing/PageShell";

export default function SolutionsPage() {
  return (
    <PageShell
      title="Solutions for Every Learning Journey"
      subtitle="Explore AI-powered pathways for students, coaches, and researchers with adaptive insights and intelligent tooling."
    >
      <div className="grid gap-6 md:grid-cols-2">
        <div className="stats-card rounded-2xl p-6">
          <h2 className="text-xl font-semibold mb-2">Adaptive Learning</h2>
          <p className="text-slate-300 text-sm">
            Personalized course recommendations, progress insights, and dynamic pathways.
          </p>
        </div>
        <div className="stats-card rounded-2xl p-6">
          <h2 className="text-xl font-semibold mb-2">Intelligent Coaching</h2>
          <p className="text-slate-300 text-sm">
            AI-assisted feedback loops, performance flags, and intervention planning.
          </p>
        </div>
        <div className="stats-card rounded-2xl p-6">
          <h2 className="text-xl font-semibold mb-2">Research Acceleration</h2>
          <p className="text-slate-300 text-sm">
            RAG-ready workflows and structured research pipelines for labs and teams.
          </p>
        </div>
        <div className="stats-card rounded-2xl p-6">
          <h2 className="text-xl font-semibold mb-2">Ethics & Governance</h2>
          <p className="text-slate-300 text-sm">
            Policy checks and guardrails designed for safe, compliant AI usage.
          </p>
        </div>
      </div>
    </PageShell>
  );
}
