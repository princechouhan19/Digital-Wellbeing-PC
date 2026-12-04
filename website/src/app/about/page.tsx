import type { Metadata } from "next";
import Link from "next/link";
import { Navbar } from "@/components/layout/navbar";
import { Footer } from "@/components/layout/footer";
import { siteConfig } from "@/config/site";
import { ShieldCheck, Cpu, HeartHandshake, ArrowRight, Code2, Sparkles } from "lucide-react";

export const metadata: Metadata = {
  title: `About — ${siteConfig.name}`,
  description: `Learn about ${siteConfig.fullName}, our local-first philosophy, and why we're building intentional attention-control software for Windows.`,
};

export default function AboutPage() {
  return (
    <div className="min-h-screen flex flex-col bg-background text-foreground">
      <Navbar />

      <main className="flex-1">
        {/* Hero */}
        <section className="py-20 md:py-28 border-b border-slate-200/80 dark:border-white/[0.06]">
          <div className="container mx-auto px-6 md:px-12 max-w-4xl">
            <p className="text-xs font-mono uppercase tracking-widest text-dw-emerald mb-4">
              About {siteConfig.name}
            </p>
            <h1 className="text-4xl md:text-5xl font-bold tracking-tight text-slate-900 dark:text-white leading-tight mb-6">
              Software that respects your attention, not your engagement metrics.
            </h1>
            <p className="text-lg md:text-xl text-slate-600 dark:text-foreground/75 leading-relaxed">
              {siteConfig.fullName} was created with a simple belief: your computer should be a tool you control, not a slot machine competing for your focus.
            </p>
          </div>
        </section>

        {/* Mission & Principles */}
        <section className="py-16 md:py-24">
          <div className="container mx-auto px-6 md:px-12 max-w-4xl space-y-16">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
              <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-white/[0.08] bg-slate-50/50 dark:bg-white/[0.02] space-y-3">
                <ShieldCheck className="w-6 h-6 text-dw-emerald" />
                <h2 className="text-lg font-semibold text-slate-900 dark:text-white">100% Local-First</h2>
                <p className="text-sm text-slate-600 dark:text-foreground/70 leading-relaxed">
                  Every usage log, app timer, and focus session stays on your Windows machine. Zero cloud sync, zero accounts, zero telemetry.
                </p>
              </div>

              <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-white/[0.08] bg-slate-50/50 dark:bg-white/[0.02] space-y-3">
                <Cpu className="w-6 h-6 text-dw-emerald" />
                <h2 className="text-lg font-semibold text-slate-900 dark:text-white">Native & Lightweight</h2>
                <p className="text-sm text-slate-600 dark:text-foreground/70 leading-relaxed">
                  Engineered specifically for Windows 10 &amp; 11 to run quietly in the background without draining battery or hogging memory.
                </p>
              </div>

              <div className="p-6 rounded-2xl border border-slate-200/80 dark:border-white/[0.08] bg-slate-50/50 dark:bg-white/[0.02] space-y-3">
                <HeartHandshake className="w-6 h-6 text-dw-emerald" />
                <h2 className="text-lg font-semibold text-slate-900 dark:text-white">Calm by Design</h2>
                <p className="text-sm text-slate-600 dark:text-foreground/70 leading-relaxed">
                  No guilt-tripping badges or noisy notifications. Just clear insights, gentle boundaries, and intentional friction when you need it.
                </p>
              </div>
            </div>

            {/* Story */}
            <div className="space-y-6">
              <h2 className="text-2xl md:text-3xl font-bold text-slate-900 dark:text-white">
                Why we built it
              </h2>
              <div className="space-y-4 text-base text-slate-700 dark:text-foreground/75 leading-relaxed">
                <p>
                  Mobile operating systems have had built-in screen time and wellbeing tools for years, yet desktop computers—where we spend most of our deep work, study, and late-night hours—were left behind.
                </p>
                <p>
                  Built by <strong className="text-slate-900 dark:text-white">{siteConfig.developer}</strong>, Digital Wellbeing brings thoughtful attention-control primitives to Windows: Focus Mode to silence distractions, App Timers to set daily budgets, App Locker for intentional friction, SleepGuard to protect your rest, and Insights to help you understand where your time actually goes.
                </p>
              </div>
            </div>

            {/* Open Development */}
            <div className="p-8 rounded-2xl border border-slate-200 dark:border-white/[0.08] bg-slate-50 dark:bg-white/[0.02] flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
              <div className="space-y-2">
                <div className="inline-flex items-center gap-2 text-xs font-mono uppercase tracking-widest text-dw-emerald">
                  <Code2 className="w-4 h-4" />
                  <span>Open Development</span>
                </div>
                <h3 className="text-xl font-semibold text-slate-900 dark:text-white">
                  Built in the open with the community
                </h3>
                <p className="text-sm text-slate-600 dark:text-foreground/70 max-w-xl">
                  Explore the source code, inspect how your data is handled locally, or suggest new capabilities on GitHub.
                </p>
              </div>
              <div className="flex flex-wrap gap-3">
                <Link
                  href="/roadmap"
                  className="inline-flex items-center gap-2 px-4 py-2.5 rounded-full text-sm font-medium border border-slate-300 dark:border-white/15 hover:bg-slate-100 dark:hover:bg-white/[0.06] transition-colors"
                >
                  <Sparkles className="w-4 h-4 text-dw-emerald" />
                  View Roadmap
                </Link>
                <Link
                  href={siteConfig.links.github}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-2 px-4 py-2.5 rounded-full text-sm font-medium bg-slate-900 text-white dark:bg-white dark:text-slate-950 hover:opacity-90 transition-opacity"
                >
                  GitHub
                  <ArrowRight className="w-4 h-4" />
                </Link>
              </div>
            </div>
          </div>
        </section>
      </main>

      <Footer />
    </div>
  );
}
