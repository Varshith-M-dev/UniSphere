"use client";

import { PageShell } from "@/components/landing/PageShell";

export default function CoachingPage() {
  return (
    <PageShell
      title="For Coaching Teams"
      subtitle="Empower educators and mentors with AI-driven insights to guide learners faster."
    >
      <div className="stats-card rounded-2xl p-6">
        <h2 className="text-xl font-semibold mb-2">Coaching Console</h2>
        <p className="text-slate-300 text-sm">
          Track learner progress, identify bottlenecks, and surface next-best actions.
        </p>
      </div>
    </PageShell>
  );
}
