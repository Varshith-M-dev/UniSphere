import "./globals.css";
import type { Metadata } from "next";
import { Inter } from "next/font/google";
import { cn } from "@/lib/utils";
import { DebugClientLogger } from "@/components/DebugClientLogger";
import { AuthProvider } from "@/context/AuthContext";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "UniSphere AI",
  description: "Remote Learning, Coaching & Research Platform",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className={cn(inter.className, "min-h-screen bg-background font-sans antialiased overflow-x-hidden")}>
        <AuthProvider>
          <DebugClientLogger />
          {children}
        </AuthProvider>
      </body>
    </html>
  );
}
