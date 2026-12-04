import type { Metadata } from "next";
import Link from "next/link";
import { Navbar } from "@/components/layout/navbar";
import { Footer } from "@/components/layout/footer";
import { siteConfig } from "@/config/site";
import { ShieldCheck } from "lucide-react";

export const metadata: Metadata = {
  title: `Privacy Policy — ${siteConfig.name}`,
  description: `Privacy Policy for ${siteConfig.fullName}. 100% local-first, zero cloud sync, and no telemetry.`,
};

export default function PrivacyPage() {
  return (
    <div className="min-h-screen flex flex-col bg-background text-foreground">
      <Navbar />

      <main className="flex-1 py-20 md:py-28">
        <div className="container mx-auto px-6 md:px-12 max-w-3xl space-y-10">
          <header className="space-y-4 border-b border-slate-200/80 dark:border-white/[0.08] pb-8">
            <div className="inline-flex items-center gap-2 text-xs font-mono uppercase tracking-widest text-dw-emerald">
              <ShieldCheck className="w-4 h-4" />
              <span>Privacy Declaration</span>
            </div>
            <h1 className="text-4xl font-bold tracking-tight text-slate-900 dark:text-white">
              Privacy Policy
            </h1>
            <p className="text-sm font-mono text-slate-500 dark:text-foreground/60">
              Last updated: December 2026
            </p>
          </header>

          <div className="space-y-8 text-base text-slate-700 dark:text-foreground/80 leading-relaxed">
            <section className="p-6 rounded-2xl border border-dw-emerald/30 bg-dw-emerald/5 space-y-2">
              <h2 className="text-lg font-semibold text-slate-900 dark:text-white">
                The Short Version
              </h2>
              <p className="text-sm">
                {siteConfig.fullName} does not collect, transmit, sell, or store your personal data or app usage history on any external server. Everything stays on your Windows PC.
              </p>
            </section>

            <section className="space-y-3">
              <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
                1. Desktop Application Data
              </h2>
              <p>
                All screen-time insights, Focus Mode schedules, App Timer limits, App Locker rules, and SleepGuard preferences are stored locally on your machine. The desktop application has no user accounts, no cloud sync, and no background telemetry.
              </p>
            </section>

            <section className="space-y-3">
              <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
                2. Website &amp; Downloads
              </h2>
              <p>
                This website is a static/serverless showcase for {siteConfig.name}. We do not use invasive advertising trackers or third-party behavioral profiling. Theme preferences (Light or Dark mode) are saved locally in your browser&apos;s <code className="text-sm font-mono px-1.5 py-0.5 rounded bg-slate-100 dark:bg-white/10">localStorage</code>.
              </p>
            </section>

            <section className="space-y-3">
              <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
                3. Open-Source Verification
              </h2>
              <p>
                You can verify our privacy commitments at any time by inspecting the source code on{" "}
                <Link
                  href={siteConfig.links.github}
                  target="_blank"
                  rel="noreferrer"
                  className="text-dw-emerald hover:underline"
                >
                  GitHub
                </Link>
                .
              </p>
            </section>
          </div>
        </div>
      </main>

      <Footer />
    </div>
  );
}
