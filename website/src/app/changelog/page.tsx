import type { Metadata } from "next";
import Link from "next/link";
import { Navbar } from "@/components/layout/navbar";
import { Footer } from "@/components/layout/footer";
import { siteConfig } from "@/config/site";
import { GitBranch, ArrowUpRight, Sparkles, Wrench, Zap } from "lucide-react";

export const metadata: Metadata = {
  title: `Changelog — ${siteConfig.name}`,
  description: `Release history, new features, improvements, and bug fixes for ${siteConfig.fullName}.`,
};

const releases = [
  {
    version: "4.3.2",
    date: "Current Public Release",
    tag: "Latest",
    summary: "Stability refinements, polished theme transitions, and improved background tracking accuracy.",
    changes: [
      { type: "Improved", text: "Refined foreground window detection for multi-monitor Windows 11 setups." },
      { type: "Improved", text: "Smoother transitions between Light and Dark themes across all dashboard views." },
      { type: "Fixed", text: "Resolved an edge case where SleepGuard schedules could delay after system hibernation." },
    ],
  },
  {
    version: "4.3.0",
    date: "Feature Release",
    tag: "Major",
    summary: "Introduced SleepGuard wind-down schedules and enhanced Focus Mode presets.",
    changes: [
      { type: "Added", text: "SleepGuard: Automated bedtime wind-down reminders and optional screen dimming/locking." },
      { type: "Added", text: "Custom Focus Mode presets with configurable allow-lists for deep work sessions." },
      { type: "Improved", text: "Redesigned Insights timeline with clearer daily and weekly category breakdowns." },
    ],
  },
  {
    version: "4.2.0",
    date: "Feature Release",
    tag: "Release",
    summary: "App Locker and stricter daily App Timer enforcement.",
    changes: [
      { type: "Added", text: "App Locker: Add intentional friction or PIN protection to distracting applications." },
      { type: "Added", text: "App Timer grace-period warnings before daily limits are reached." },
      { type: "Fixed", text: "Reduced idle memory footprint when minimized to the Windows system tray." },
    ],
  },
  {
    version: "4.0.0",
    date: "Foundation Release",
    tag: "Milestone",
    summary: "Complete architectural rewrite focused on 100% local-first privacy and speed.",
    changes: [
      { type: "Added", text: "Local-only SQLite storage with zero cloud dependencies or telemetry." },
      { type: "Added", text: "Modern Windows 10 & 11 native-feeling interface with Light and Dark modes." },
    ],
  },
];

function BadgeIcon({ type }: { type: string }) {
  if (type === "Added") return <Sparkles className="w-3.5 h-3.5 text-dw-emerald flex-shrink-0" />;
  if (type === "Improved") return <Zap className="w-3.5 h-3.5 text-sky-500 flex-shrink-0" />;
  return <Wrench className="w-3.5 h-3.5 text-amber-500 flex-shrink-0" />;
}

export default function ChangelogPage() {
  return (
    <div className="min-h-screen flex flex-col bg-background text-foreground">
      <Navbar />

      <main className="flex-1">
        <section className="py-20 md:py-28 border-b border-slate-200/80 dark:border-white/[0.06]">
          <div className="container mx-auto px-6 md:px-12 max-w-4xl">
            <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-6">
              <div>
                <p className="text-xs font-mono uppercase tracking-widest text-dw-emerald mb-4">
                  Changelog
                </p>
                <h1 className="text-4xl md:text-5xl font-bold tracking-tight text-slate-900 dark:text-white mb-4">
                  Release History
                </h1>
                <p className="text-lg text-slate-600 dark:text-foreground/75 max-w-2xl">
                  Every update, capability, and refinement shipped to {siteConfig.fullName}.
                </p>
              </div>
              <Link
                href={siteConfig.links.releases}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-2 px-4 py-2 rounded-full text-sm font-medium border border-slate-300 dark:border-white/15 hover:bg-slate-100 dark:hover:bg-white/[0.06] transition-colors self-start sm:self-auto"
              >
                <GitBranch className="w-4 h-4" />
                GitHub Releases
                <ArrowUpRight className="w-3.5 h-3.5" />
              </Link>
            </div>
          </div>
        </section>

        <section className="py-16 md:py-24">
          <div className="container mx-auto px-6 md:px-12 max-w-4xl space-y-12">
            {releases.map((release) => (
              <article
                key={release.version}
                className="p-6 md:p-8 rounded-2xl border border-slate-200/80 dark:border-white/[0.08] bg-slate-50/40 dark:bg-white/[0.02] space-y-5"
              >
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div className="flex items-center gap-3">
                    <h2 className="text-2xl font-bold font-mono text-slate-900 dark:text-white">
                      v{release.version}
                    </h2>
                    <span className="text-xs font-mono uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-dw-emerald/15 text-dw-emerald border border-dw-emerald/30">
                      {release.tag}
                    </span>
                  </div>
                  <span className="text-sm font-mono text-slate-500 dark:text-foreground/55">
                    {release.date}
                  </span>
                </div>

                <p className="text-base text-slate-700 dark:text-foreground/80">
                  {release.summary}
                </p>

                <ul className="space-y-3 pt-2 border-t border-slate-200/70 dark:border-white/[0.06]">
                  {release.changes.map((change, idx) => (
                    <li key={idx} className="flex items-start gap-3 text-sm text-slate-700 dark:text-foreground/75">
                      <span className="mt-0.5">
                        <BadgeIcon type={change.type} />
                      </span>
                      <span>
                        <strong className="font-semibold text-slate-900 dark:text-white mr-1.5">
                          {change.type}:
                        </strong>
                        {change.text}
                      </span>
                    </li>
                  ))}
                </ul>
              </article>
            ))}
          </div>
        </section>
      </main>

      <Footer />
    </div>
  );
}
