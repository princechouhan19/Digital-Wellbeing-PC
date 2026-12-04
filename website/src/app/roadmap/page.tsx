import type { Metadata } from "next";
import Link from "next/link";
import { Navbar } from "@/components/layout/navbar";
import { Footer } from "@/components/layout/footer";
import { siteConfig } from "@/config/site";
import { CheckCircle2, Clock, Compass, Sparkles, ArrowUpRight } from "lucide-react";

export const metadata: Metadata = {
  title: `Roadmap — ${siteConfig.name}`,
  description: `See what's shipped, in progress, and planned for ${siteConfig.fullName}.`,
};

const roadmapSections = [
  {
    status: "Shipped",
    description: "Available today in the latest public release.",
    icon: CheckCircle2,
    accent: "text-dw-emerald",
    items: [
      { title: "Focus Mode", detail: "Distraction-free work sessions with customizable app allow-lists." },
      { title: "App Timer", detail: "Daily usage budgets with gentle warnings and automatic limits." },
      { title: "App Locker", detail: "Intentional friction and PIN protection for high-distraction apps." },
      { title: "SleepGuard", detail: "Automated evening wind-down schedules to protect your sleep." },
      { title: "Local Insights", detail: "Daily and weekly screen-time analytics stored 100% on your PC." },
    ],
  },
  {
    status: "In Progress",
    description: "Actively being engineered and tested.",
    icon: Clock,
    accent: "text-sky-500",
    items: [
      { title: "Website & Domain Rules", detail: "Granular time limits for specific browser domains alongside desktop apps." },
      { title: "Exportable Weekly Reports", detail: "Save clean local CSV or Markdown summaries of your weekly focus trends." },
    ],
  },
  {
    status: "Planned",
    description: "Committed for upcoming releases.",
    icon: Compass,
    accent: "text-amber-500",
    items: [
      { title: "Pomodoro & Break Reminders", detail: "Optional eye-rest (20-20-20) and stretch reminders during long sessions." },
      { title: "Keyboard-First Quick Launcher", detail: "Global shortcut to toggle Focus Mode or check remaining app budgets." },
    ],
  },
];

export default function RoadmapPage() {
  return (
    <div className="min-h-screen flex flex-col bg-background text-foreground">
      <Navbar />

      <main className="flex-1">
        <section className="py-20 md:py-28 border-b border-slate-200/80 dark:border-white/[0.06]">
          <div className="container mx-auto px-6 md:px-12 max-w-5xl">
            <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-6">
              <div>
                <p className="text-xs font-mono uppercase tracking-widest text-dw-emerald mb-4">
                  Roadmap
                </p>
                <h1 className="text-4xl md:text-5xl font-bold tracking-tight text-slate-900 dark:text-white mb-4">
                  Where we&apos;re headed
                </h1>
                <p className="text-lg text-slate-600 dark:text-foreground/75 max-w-2xl">
                  Our public product roadmap for {siteConfig.fullName}. Priorities are shaped by real-world feedback from people who use it every day.
                </p>
              </div>
              <a
                href={siteConfig.links.requestFeature}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-2 px-4 py-2.5 rounded-full text-sm font-medium bg-slate-900 text-white dark:bg-white dark:text-slate-950 hover:opacity-90 transition-opacity self-start sm:self-auto"
              >
                <Sparkles className="w-4 h-4" />
                Request a Feature
                <ArrowUpRight className="w-3.5 h-3.5" />
              </a>
            </div>
          </div>
        </section>

        <section className="py-16 md:py-24">
          <div className="container mx-auto px-6 md:px-12 max-w-5xl grid grid-cols-1 md:grid-cols-3 gap-8">
            {roadmapSections.map((section) => {
              const Icon = section.icon;
              return (
                <div key={section.status} className="space-y-5">
                  <div className="space-y-1.5 pb-3 border-b border-slate-200 dark:border-white/[0.08]">
                    <div className="flex items-center gap-2">
                      <Icon className={`w-5 h-5 ${section.accent}`} />
                      <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                        {section.status}
                      </h2>
                    </div>
                    <p className="text-xs text-slate-500 dark:text-foreground/60">
                      {section.description}
                    </p>
                  </div>

                  <div className="space-y-4">
                    {section.items.map((item) => (
                      <div
                        key={item.title}
                        className="p-4 rounded-xl border border-slate-200/80 dark:border-white/[0.08] bg-slate-50/50 dark:bg-white/[0.02] space-y-1.5"
                      >
                        <h3 className="text-sm font-semibold text-slate-900 dark:text-white">
                          {item.title}
                        </h3>
                        <p className="text-xs text-slate-600 dark:text-foreground/70 leading-relaxed">
                          {item.detail}
                        </p>
                      </div>
                    ))}
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      </main>

      <Footer />
    </div>
  );
}
