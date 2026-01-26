"use client";

import { PageShell } from "@/components/landing/PageShell";

export default function ResourcesPage() {
  return (
    <PageShell
      title="Resources"
      subtitle="Discover guides, documentation, and platform updates built for UniSphere users."
    >
      <div className="stats-card rounded-2xl p-6">
        <h2 className="text-xl font-semibold mb-2">Docs & Guides</h2>
        <p className="text-slate-300 text-sm">
          Best practices, onboarding materials, and role-based playbooks.
        </p>
      </div>
    </PageShell>
  );
}
