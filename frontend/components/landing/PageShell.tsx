"use client";

import { ReactNode } from "react";
import { Navbar } from "@/components/landing/Navbar";

type PageShellProps = {
  title: string;
  subtitle: string;
  children?: ReactNode;
};

export function PageShell({ title, subtitle, children }: PageShellProps) {
  return (
    <div className="min-h-screen text-white font-sans selection:bg-cyan-500/30">
      <Navbar />
      <main className="relative pt-40 pb-20 px-6 max-w-6xl mx-auto">
        <h1 className="text-4xl md:text-5xl font-bold tracking-tight mb-4">{title}</h1>
        <p className="text-slate-300 max-w-2xl mb-10">{subtitle}</p>
        {children}
      </main>
    </div>
  );
}
