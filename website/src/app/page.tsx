"use client"

import { useState } from "react"
import Image from "next/image"
import { motion, AnimatePresence, MotionConfig } from "framer-motion"
import { ArrowDownToLine, ArrowUpRight, Check, Minus, Moon, Sun } from "lucide-react"
import { NotchBento } from "@/components/interactive/notch-bento"
import { TestimonialsSection } from "@/components/interactive/testimonials"
import { FaqSection } from "@/components/interactive/faq-section"
import { siteConfig } from "@/config/site"

const SCREENS = [
  { id: "home", idx: "01", label: "Home", title: "Dashboard & Realtime Activity", desc: "Daily screen time, top applications, category split, and one-click focus.", dark: "/images/app/home-dark.png", light: "/images/app/home-light.png" },
  { id: "usage", idx: "02", label: "Usage", title: "Usage & Hourly Intensity", desc: "Hourly active distribution, daily totals, and category breakdowns.", dark: "/images/app/usage-dark.png", light: "/images/app/usage-light.png" },
  { id: "websites", idx: "03", label: "Websites", title: "Website Tracking", desc: "Domain-level browser tracking with historical day navigation.", dark: "/images/app/websites-dark.png", light: "/images/app/websites-light.png" },
  { id: "insights", idx: "04", label: "Insights", title: "Foreground Intelligence", desc: "Weekly, monthly, and yearly screen-time trends.", dark: "/images/app/insights-dark.png", light: "/images/app/insights-light.png" },
  { id: "focus", idx: "05", label: "Focus", title: "Focus Mode & Enforcement", desc: "Process-level allowlists and hosts-based distraction blocking.", dark: "/images/app/focus-dark.png", light: "/images/app/focus-light.png" },
  { id: "tasks", idx: "06", label: "Tasks", title: "Smart Tasks & Routines", desc: "Time-window routines linked directly to Focus and the Dynamic Notch.", dark: "/images/app/tasks-dark.png", light: "/images/app/tasks-light.png" },
  { id: "timer", idx: "07", label: "App Timer", title: "Per-App Daily Quotas", desc: "Daily usage budgets enforced automatically at the process level.", dark: "/images/app/app-timer-dark.png", light: "/images/app/app-timer-light.png" },
  { id: "locker", idx: "08", label: "App Locker", title: "App Locker & Windows Hello", desc: "Protect sensitive apps behind PIN or native biometric unlock.", dark: "/images/app/app-locker-dark.png", light: "/images/app/app-locker-light.png" },
  { id: "sleepguard", idx: "09", label: "SleepGuard", title: "SleepGuard Bedtime Shield", desc: "Inactivity-verified bedtime protection with live media awareness.", dark: "/images/app/sleepguard-dark.png", light: "/images/app/sleepguard-light.png" },
  { id: "history", idx: "10", label: "History", title: "Session History", desc: "Chronological foreground activity logs across apps and dates.", dark: "/images/app/history-dark.png", light: "/images/app/history-light.png" },
  { id: "settings", idx: "11", label: "Settings", title: "Preferences & Privacy", desc: "Theme polarity, notch options, SleepGuard timing, and local storage.", dark: "/images/app/settings-dark.png", light: "/images/app/settings-light.png" },
] as const

const METRICS = [
  { value: "<25 MB", label: "Light on Memory", note: "Runs quietly in the background" },
  { value: "0%", label: "Idle CPU", note: "Pauses automatically when still" },
  { value: "100%", label: "On Your Device", note: "No cloud sync, no tracking" },
  { value: "11 + 9", label: "Views & Notch Modes", note: "Full light and dark themes" },
]

const COMPARISON = [
  { feature: "Focus blocking", conventional: "Browser add-on you can turn off in seconds", dw: "Locks distracting apps right on Windows" },
  { feature: "PC safety", conventional: "Risky rules with little protection", dw: "Core Windows processes stay safe" },
  { feature: "Your data", conventional: "Uploaded to cloud accounts", dw: "Saved privately on your own PC" },
  { feature: "Sign-up & cost", conventional: "Email gate and monthly fee", dw: "Free to use, no account needed" },
  { feature: "Quick access", conventional: "Cluttered background windows", dw: "Clean notch at the top of your screen" },
]

const PILLARS = [
  { idx: "A", title: "Less negotiating with yourself", desc: "When focus is on, distracting apps stay closed until your session ends—so you can stay on task." },
  { idx: "B", title: "Safe for Windows", desc: "Essential system processes are always protected, so your PC stays smooth and stable." },
  { idx: "C", title: "Built for better nights", desc: "SleepGuard checks if you're actually watching something before turning in your PC for the night." },
]

export default function Home() {
  const [screenId, setScreenId] = useState<(typeof SCREENS)[number]["id"]>("home")
  const [screenMode, setScreenMode] = useState<"dark" | "light">("dark")
  const activeScreen = SCREENS.find((s) => s.id === screenId) ?? SCREENS[0]

  return (
    <MotionConfig reducedMotion="user">
      <div className="min-h-screen bg-background text-foreground">
        <main>
          {/* ── 01 / HERO — Asymmetric Technical Swiss Grid ── */}
          <section id="product" className="scroll-mt-14 border-b border-border">
            <div className="mx-auto max-w-[1360px] px-5 sm:px-8 pt-12 sm:pt-16 pb-0">
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 lg:gap-0 items-end pb-10 sm:pb-14">
                <motion.div
                  initial={{ opacity: 0, y: 8 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.35, ease: [0.22, 1, 0.36, 1] }}
                  className="lg:col-span-8 lg:pr-12 space-y-6"
                >
                  <div className="flex items-center gap-3">
                    <span className="w-2 h-2 rounded-full bg-[var(--signal)] flex-shrink-0" aria-hidden="true" />
                    <span className="swiss-index tabular-nums">
                      01 / Release v{siteConfig.version} · Windows 10 &amp; 11 (x64)
                    </span>
                  </div>

                  <h1 className="text-[clamp(2.85rem,6.6vw,5.75rem)] font-semibold tracking-[-0.045em] leading-[0.96] text-foreground text-balance max-w-[14ch]">
                    Quiet software for focused Windows.
                  </h1>

                  <p className="text-base sm:text-lg text-muted leading-relaxed max-w-[50ch] text-pretty">
                    See where your time goes, block distractions when you need to focus, and control music, timers, and reminders from one quiet notch. Everything stays private on your PC.
                  </p>

                  <div className="pt-2 flex flex-wrap items-center gap-3">
                    <a
                      href="/api/download"
                      className="inline-flex items-center gap-2.5 h-12 px-6 bg-foreground text-background hover:opacity-85 active:scale-[0.97] transition-[transform,opacity] duration-150 text-sm font-medium cursor-pointer"
                    >
                      <ArrowDownToLine className="w-4 h-4" aria-hidden="true" />
                      <span>Download v{siteConfig.version} for Windows</span>
                    </a>
                    <a
                      href={siteConfig.links.github}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-2 h-12 px-5 border border-border text-foreground hover:bg-surface-hover active:scale-[0.97] transition-[transform,background-color] duration-150 text-sm font-medium"
                    >
                      <span>View Source</span>
                      <ArrowUpRight className="w-4 h-4" aria-hidden="true" />
                    </a>
                  </div>
                </motion.div>

                {/* Right Technical Spec Rail */}
                <motion.dl
                  initial={{ opacity: 0, y: 8 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.35, ease: [0.22, 1, 0.36, 1], delay: 0.08 }}
                  className="lg:col-span-4 border-t border-l border-border grid grid-cols-2 text-xs"
                >
                  {[
                    ["Version", `v${siteConfig.version}`],
                    ["Works on", "Windows 10 / 11"],
                    ["Privacy", "100% Offline"],
                    ["Storage", "On your PC"],
                    ["Account", "Not required"],
                    ["Price", "Free"],
                  ].map(([k, v]) => (
                    <div key={k} className="border-r border-b border-border p-3.5 bg-surface">
                      <dt className="font-mono text-[10px] uppercase tracking-[0.1em] text-muted">{k}</dt>
                      <dd className="font-medium text-foreground mt-1 tabular-nums">{v}</dd>
                    </div>
                  ))}
                </motion.dl>
              </div>

              {/* Hero Product Frame — Flush bottom architectural crop */}
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.4, ease: [0.22, 1, 0.36, 1], delay: 0.14 }}
                className="border-t border-x border-border bg-surface p-2 sm:p-3 pb-0"
              >
                <div className="flex items-center justify-between px-2 py-2 border-b border-border mb-2 text-[10px] font-mono uppercase tracking-[0.1em] text-muted">
                  <span>Fig 01 — Digital Wellbeing Dashboard (v{siteConfig.version})</span>
                  <span>1280 × 800 · Live Capture</span>
                </div>
                <Image
                  src="/images/app/home-dark.png"
                  alt="Digital Wellbeing v4.5.0 dashboard interface in dark mode"
                  width={1280}
                  height={800}
                  priority
                  className="w-full h-auto block"
                />
              </motion.div>
            </div>
          </section>

          {/* ── 02 / PROOF STRIP — Ruled 4-Cell Metric Bar ── */}
          <section className="border-b border-border bg-surface">
            <div className="mx-auto max-w-[1360px] grid grid-cols-2 lg:grid-cols-4 border-l border-border">
              {METRICS.map((m) => (
                <div
                  key={m.label}
                  className="border-r border-border px-5 sm:px-8 py-8 sm:py-10 space-y-2"
                >
                  <p className="text-3xl sm:text-4xl lg:text-5xl font-semibold tracking-[-0.04em] text-foreground tabular-nums leading-none">
                    {m.value}
                  </p>
                  <p className="text-sm font-medium text-foreground">{m.label}</p>
                  <p className="text-xs text-muted">{m.note}</p>
                </div>
              ))}
            </div>
          </section>

          {/* ── 03 / DYNAMIC NOTCH WORKBENCH (v4.5.0) ── */}
          <section id="notch" className="scroll-mt-14 border-b border-border">
            <div className="mx-auto max-w-[1360px] px-5 sm:px-8 py-20 md:py-28">
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 mb-12 items-end">
                <div className="lg:col-span-7 space-y-3">
                  <p className="swiss-index">03 / Dynamic Notch</p>
                  <h2 className="text-3xl sm:text-4xl md:text-5xl font-semibold tracking-[-0.035em] text-foreground text-balance leading-[1.05]">
                    Everything you need, right at the top.
                  </h2>
                </div>
                <p className="lg:col-span-5 text-sm text-muted max-w-md lg:justify-self-end text-pretty">
                  Hover to check your music, lyrics, focus timer, reminders, calendar, or battery—without switching windows.
                </p>
              </div>
              <NotchBento />
            </div>
          </section>

          {/* ── 04 / FULL INTERFACE MATRIX (11 Pages × Dark/Light) ── */}
          <section id="matrix" className="scroll-mt-14 border-b border-border bg-surface/50">
            <div className="mx-auto max-w-[1360px] px-5 sm:px-8 py-20 md:py-28">
              <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 mb-10">
                <div className="space-y-3 max-w-2xl">
                  <p className="swiss-index">04 / App Overview</p>
                  <h2 className="text-3xl sm:text-4xl md:text-5xl font-semibold tracking-[-0.035em] text-foreground text-balance leading-[1.05]">
                    Simple in light or dark mode.
                  </h2>
                </div>

                {/* Polarity switch */}
                <div className="inline-flex border border-border self-start md:self-auto bg-background">
                  {(["dark", "light"] as const).map((mode) => (
                    <button
                      key={mode}
                      type="button"
                      aria-pressed={screenMode === mode}
                      onClick={() => setScreenMode(mode)}
                      className={`inline-flex items-center gap-2 px-4 py-2 text-xs font-mono uppercase tracking-[0.08em] cursor-pointer transition-colors ${
                        screenMode === mode
                          ? "bg-foreground text-background font-semibold"
                          : "text-muted hover:text-foreground"
                      }`}
                    >
                      {mode === "dark" ? <Moon className="w-3.5 h-3.5" aria-hidden="true" /> : <Sun className="w-3.5 h-3.5" aria-hidden="true" />}
                      <span>{mode}</span>
                    </button>
                  ))}
                </div>
              </div>

              {/* Ruled Interface Viewer */}
              <div className="grid grid-cols-1 lg:grid-cols-12 border-t border-l border-border bg-background">
                {/* Left Index Selector Rail */}
                <div
                  role="tablist"
                  aria-label="Application interface pages"
                  className="lg:col-span-3 border-r border-b border-border flex lg:flex-col overflow-x-auto lg:overflow-x-visible"
                >
                  {SCREENS.map((s) => {
                    const isActive = screenId === s.id
                    return (
                      <button
                        key={s.id}
                        type="button"
                        role="tab"
                        aria-selected={isActive}
                        onClick={() => setScreenId(s.id)}
                        className={`flex items-center justify-between gap-3 px-4 py-3 text-left border-b border-border last:border-b-0 whitespace-nowrap flex-shrink-0 cursor-pointer transition-colors ${
                          isActive
                            ? "bg-foreground text-background font-semibold"
                            : "text-muted hover:text-foreground hover:bg-surface-hover"
                        }`}
                      >
                        <span className="flex items-center gap-3 text-[13px]">
                          <span className={`font-mono text-[10px] tabular-nums ${isActive ? "text-[var(--signal)]" : "opacity-60"}`}>
                            {s.idx}
                          </span>
                          <span>{s.label}</span>
                        </span>
                      </button>
                    )
                  })}
                </div>

                {/* Right High-Resolution Screenshot Stage */}
                <div className="lg:col-span-9 border-r border-b border-border flex flex-col">
                  <div className="p-2 sm:p-4 bg-surface flex-1 flex items-center justify-center">
                    <AnimatePresence mode="wait" initial={false}>
                      <motion.div
                        key={`${activeScreen.id}-${screenMode}`}
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        exit={{ opacity: 0 }}
                        transition={{ duration: 0.16, ease: "easeOut" }}
                        className="w-full border border-border overflow-hidden"
                      >
                        <Image
                          src={activeScreen[screenMode]}
                          alt={`${activeScreen.title} in ${screenMode} mode`}
                          width={1280}
                          height={800}
                          className="w-full h-auto block"
                        />
                      </motion.div>
                    </AnimatePresence>
                  </div>
                  <div className="border-t border-border px-5 sm:px-6 py-4 flex flex-wrap items-center justify-between gap-3">
                    <div>
                      <span className="text-sm font-semibold text-foreground">{activeScreen.title}</span>
                      <span className="text-xs text-muted ml-3 hidden sm:inline">{activeScreen.desc}</span>
                    </div>
                    <span className="font-mono text-[10px] uppercase tracking-[0.1em] text-muted tabular-nums">
                      {activeScreen.idx} / 11 · {screenMode}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </section>

          {/* ── 05 / ARCHITECTURE & COMPARISON TABLE ── */}
          <section id="architecture" className="scroll-mt-14 border-b border-border">
            <div className="mx-auto max-w-[1360px] px-5 sm:px-8 py-20 md:py-28 space-y-16">
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-10">
                <div className="lg:col-span-5 space-y-4">
                  <p className="swiss-index">05 / Why It Works</p>
                  <h2 className="text-3xl sm:text-4xl font-semibold tracking-[-0.035em] text-foreground text-balance leading-[1.06]">
                    Built to help you stay focused.
                  </h2>
                  <p className="text-sm text-muted leading-relaxed text-pretty max-w-[46ch]">
                    Most blockers are too easy to skip when you're tired. Digital Wellbeing gives you firm, simple limits that actually hold—while keeping Windows completely safe.
                  </p>
                </div>

                {/* Comparison Matrix */}
                <div className="lg:col-span-7 border-t border-l border-border">
                  <div className="grid grid-cols-12 bg-surface font-mono text-[10px] uppercase tracking-[0.1em] text-muted">
                    <div className="col-span-4 border-r border-b border-border p-3.5">Layer</div>
                    <div className="col-span-4 border-r border-b border-border p-3.5">Conventional</div>
                    <div className="col-span-4 border-r border-b border-border p-3.5 text-foreground">Digital Wellbeing</div>
                  </div>
                  {COMPARISON.map((row) => (
                    <div key={row.feature} className="grid grid-cols-12 text-xs sm:text-[13px]">
                      <div className="col-span-4 border-r border-b border-border p-3.5 font-medium text-foreground">
                        {row.feature}
                      </div>
                      <div className="col-span-4 border-r border-b border-border p-3.5 text-muted flex items-start gap-2">
                        <Minus className="w-3.5 h-3.5 mt-0.5 flex-shrink-0 opacity-60" aria-hidden="true" />
                        <span>{row.conventional}</span>
                      </div>
                      <div className="col-span-4 border-r border-b border-border p-3.5 text-foreground font-medium bg-surface/60 flex items-start gap-2">
                        <Check className="w-3.5 h-3.5 mt-0.5 flex-shrink-0 text-[var(--signal)]" aria-hidden="true" />
                        <span>{row.dw}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Three Architectural Pillars */}
              <div className="grid grid-cols-1 md:grid-cols-3 border-t border-l border-border">
                {PILLARS.map((p) => (
                  <div key={p.idx} className="border-r border-b border-border p-7 space-y-3 bg-surface">
                    <span className="font-mono text-xs text-[var(--signal)]">{p.idx}.</span>
                    <h3 className="text-base font-semibold tracking-[-0.01em] text-foreground">{p.title}</h3>
                    <p className="text-sm text-muted leading-relaxed text-pretty">{p.desc}</p>
                  </div>
                ))}
              </div>
            </div>
          </section>

          {/* ── 06 / FIELD NOTES (TESTIMONIALS) ── */}
          <TestimonialsSection />

          {/* ── 07 / TECHNICAL FAQ ── */}
          <FaqSection />

          {/* ── 08 / CLOSING SIGNAL BAND ── */}
          <section className="border-t border-border bg-surface text-foreground transition-colors duration-200">
            <div className="mx-auto max-w-[1360px] px-5 sm:px-8 py-20 md:py-28">
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 items-end">
                <div className="lg:col-span-8 space-y-5">
                  <p className="swiss-index tabular-nums">
                    08 / Install · Digital Wellbeing v{siteConfig.version}
                  </p>
                  <h2 className="text-4xl sm:text-5xl md:text-6xl font-semibold tracking-[-0.04em] leading-[0.98] text-foreground text-balance max-w-[14ch]">
                    Take back your attention.
                  </h2>
                  <p className="text-base text-muted max-w-[50ch] text-pretty leading-relaxed">
                    Free for Windows 10 &amp; 11. No account, no subscription, and your data never leaves your PC.
                  </p>
                </div>
                <div className="lg:col-span-4 flex flex-col sm:flex-row lg:flex-col items-stretch sm:items-center lg:items-stretch gap-3">
                  <a
                    href="/api/download"
                    className="inline-flex items-center justify-center gap-2.5 h-12 px-6 bg-[var(--signal)] text-slate-950 hover:opacity-90 active:scale-[0.98] transition-[transform,opacity] duration-150 text-sm font-semibold cursor-pointer"
                  >
                    <ArrowDownToLine className="w-4 h-4" aria-hidden="true" />
                    <span>Download Setup v{siteConfig.version}</span>
                  </a>
                  <a
                    href={siteConfig.links.releases}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center justify-center gap-2 h-12 px-6 bg-background text-foreground border border-border hover:bg-surface-hover active:scale-[0.98] transition-[transform,background-color,border-color] duration-150 text-sm font-medium"
                  >
                    <span>Release Notes &amp; Checksums</span>
                    <ArrowUpRight className="w-4 h-4" aria-hidden="true" />
                  </a>
                </div>
              </div>
            </div>
          </section>
        </main>
      </div>
    </MotionConfig>
  )
}
