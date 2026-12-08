"use client"
import { useState } from "react"
import dynamic from "next/dynamic"
import { motion, AnimatePresence, MotionConfig } from "framer-motion"
import Image from "next/image"
import {
  ShieldCheck,
  Cpu,
  Moon,
  Sun,
  HardDrive,
  EyeOff,
  Terminal,
  Zap,
  Palette,
  Download,
  Sparkles,
} from "lucide-react"

const SoftwareDemo = dynamic(
  () => import("@/components/interactive/software-demo").then((m) => m.SoftwareDemo),
  {
    loading: () => (
      <div className="w-full h-[640px] rounded-3xl border border-slate-200 dark:border-white/10 bg-slate-100/60 dark:bg-white/[0.02] animate-pulse" />
    ),
  }
)

const CapabilitiesCanvas = dynamic(
  () => import("@/components/interactive/capabilities-canvas").then((m) => m.CapabilitiesCanvas),
  {
    loading: () => (
      <div className="w-full h-[480px] rounded-3xl border border-slate-200 dark:border-white/10 bg-slate-100/60 dark:bg-white/[0.02] animate-pulse" />
    ),
  }
)

const THEME_SCREEN_KEYS = ["home", "usage", "focus", "insights", "settings"] as const
type ThemeScreenKey = (typeof THEME_SCREEN_KEYS)[number]

const THEME_SCREENS: Record<
  ThemeScreenKey,
  { title: string; desc: string; dark: string; light: string }
> = {
  home: {
    title: "Dashboard & Realtime Activity",
    desc: "Personalized greeting, instant glance at daily screen time, active app breakdown, and quick focus controls.",
    dark: "/images/app/home-dark.png",
    light: "/images/app/home-light.png",
  },
  usage: {
    title: "Usage & Hourly Intensity",
    desc: "Precise hourly active distribution, 1-day, 7-day, and 30-day activity trends, and modern category breakdowns.",
    dark: "/images/app/usage-dark.png",
    light: "/images/app/usage-light.png",
  },
  focus: {
    title: "Focus Mode & Preflight Enforcement",
    desc: "Process-level application allowlisting and hosts-based website distraction blocking.",
    dark: "/images/app/focus-dark.png",
    light: "/images/app/focus-light.png",
  },
  insights: {
    title: "Foreground Intelligence & Trends",
    desc: "Category distributions, weekly screen time patterns, and high-contrast analytical charts.",
    dark: "/images/app/insights-dark.png",
    light: "/images/app/insights-light.png",
  },
  settings: {
    title: "Categorized Preferences & Privacy",
    desc: "Display name customization, clean segmented theme controls, SleepGuard timing, and local database management.",
    dark: "/images/app/settings-dark.png",
    light: "/images/app/settings-light.png",
  },
}

export default function Home() {
  const [themeSectionMode, setThemeSectionMode] = useState<"dark" | "light">("dark")
  const [themeSectionScreen, setThemeSectionScreen] = useState<ThemeScreenKey>("home")

  return (
    <MotionConfig reducedMotion="user">
    <div className="flex flex-col min-h-screen bg-background text-foreground transition-colors duration-300">
      <main className="flex-1">
        
        {/* ===================================================
            HERO SECTION WITH LIVE INTERACTIVE SOFTWARE DEMO
        =================================================== */}
        <section className="relative pt-24 pb-16 md:pt-32 md:pb-24 overflow-hidden text-left">
          {/* Ambient Glow / Radial Gradients */}
          <div className="absolute top-1/4 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[720px] h-[380px] bg-gradient-to-tr from-dw-emerald/15 via-dw-amber/10 to-transparent blur-[150px] pointer-events-none -z-10" />

          <div className="container mx-auto px-4 sm:px-6 max-w-6xl">
            <div className="space-y-8">
              {/* Category Pill Tag */}
              <motion.div
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3, ease: "easeOut", delay: 0 }}
                className="inline-flex items-center gap-2 text-xs sm:text-sm font-mono uppercase tracking-[0.12em] text-slate-700 dark:text-foreground/80"
              >
                <span className="w-1.5 h-1.5 rounded-full bg-dw-emerald animate-pulse motion-reduce:animate-none" aria-hidden="true" />
                <span>Windows 10 & 11 (64-bit) · Native PySide6</span>
              </motion.div>

              {/* Bold Headline */}
              <div className="grid lg:grid-cols-12 gap-10 lg:gap-8 items-center">
              <motion.div
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3, ease: "easeOut", delay: 0.1 }}
                className="lg:col-span-5 space-y-6"
              >
              <h1 className="text-5xl sm:text-6xl md:text-7xl font-semibold tracking-[-0.055em] text-slate-950 dark:text-foreground leading-[1.02] max-w-xl">
                Make room for <span className="text-emerald-700 dark:text-emerald-400">what matters.</span>
              </h1>

              {/* Subtext */}
              <p className="text-base sm:text-lg text-slate-700 dark:text-foreground/75 max-w-lg leading-relaxed font-normal">
                A quieter, more intentional way to use your Windows PC. Understand your habits, set boundaries, and protect your focus — with your data kept on your device.
              </p>

              {/* Primary Download CTAs */}
              <div className="pt-1 pb-1 flex flex-wrap items-center gap-3">
                <a
                  href="/api/download"
                  className="inline-flex items-center gap-3 px-6 py-3.5 rounded-xl text-sm sm:text-base font-semibold active:scale-[0.96] transition-[transform,background-color] duration-150 ease-out bg-emerald-700 text-white hover:bg-emerald-800 dark:bg-emerald-500 dark:text-slate-950 dark:hover:bg-emerald-400 cursor-pointer group"
                  title="Download for Windows"
                >
                  <Download className="w-5 h-5 transition-transform duration-200 group-hover:-translate-y-0.5" aria-hidden="true" />
                  <span>Download for Windows</span>
                </a>
                <a
                  href="https://github.com/princechouhan19/Digital-Wellbeing-PC"
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-2 px-4 py-3.5 rounded-xl text-sm font-semibold active:scale-[0.96] transition-[transform,color] duration-150 ease-out text-slate-800 dark:text-foreground underline underline-offset-4 decoration-slate-300 hover:decoration-current"
                >
                  <span>View on GitHub</span>
                </a>
              </div>

              <p className="text-sm text-slate-600 dark:text-foreground/70">
                Free for Windows 10 &amp; 11 · No account required
              </p>
              </motion.div>
              <motion.div
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3, ease: "easeOut", delay: 0.2 }}
                className="lg:col-span-7 relative"
              >
                <div className="absolute -inset-5 rounded-[2rem] bg-emerald-100/70 dark:bg-emerald-950/30 blur-2xl -z-10 pointer-events-none" />
                <div className="rounded-2xl border border-slate-200 bg-white p-2 shadow-2xl shadow-slate-900/10 dark:border-white/10 dark:bg-[#10151b]">
                  <Image src="/images/app/home-light.png" alt="Digital Wellbeing dashboard showing daily activity and focus controls" width={1600} height={1000} priority className="w-full rounded-xl" />
                </div>
              </motion.div>
              </div>

              {/* Interactive App Banner / Prompt */}
              <div className="pt-8 pb-2 flex flex-col items-start gap-2">
                <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-dw-emerald/10 border border-dw-emerald/30 text-xs sm:text-sm font-mono text-dw-emerald font-semibold uppercase tracking-wide">
                  <Sparkles className="w-3.5 h-3.5" aria-hidden="true" />
                  <span>Interactive Live Software Demo · Click Below to Test</span>
                </div>
                <p className="text-sm text-slate-600 dark:text-foreground/70 max-w-lg">
                  Interact with real app pages: switch between modules, start a focus sprint, test PIN unlocking, adjust quotas, and toggle themes.
                </p>
              </div>

              {/* ===================================================
                  REAL INTERACTIVE SOFTWARE APPLICATION PREVIEW
              =================================================== */}
              <div id="product" className="scroll-mt-28">
                <SoftwareDemo />
              </div>

              {/* Native Architecture Spec Badges */}
              <div className="pt-4 flex flex-wrap items-center justify-start gap-x-8 gap-y-3 text-sm text-slate-600 dark:text-foreground/75">
                <div className="flex items-center gap-2">
                  <Cpu className="w-4 h-4 text-dw-emerald" aria-hidden="true" />
                  <span>Sub-25MB RAM Footprint</span>
                </div>
                <div className="flex items-center gap-2">
                  <Zap className="w-4 h-4 text-dw-amber" aria-hidden="true" />
                  <span>0% Idle CPU Overhead</span>
                </div>
                <div className="flex items-center gap-2">
                  <HardDrive className="w-4 h-4 text-indigo-400" aria-hidden="true" />
                  <span>100% Local SQLite Storage</span>
                </div>
                <div className="flex items-center gap-2">
                  <EyeOff className="w-4 h-4 text-emerald-400" aria-hidden="true" />
                  <span>Zero Cloud Telemetry</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* ===================================================
            SECTION 02: CORE CAPABILITIES (INTERACTIVE CANVAS)
        =================================================== */}
        <section id="capabilities" className="scroll-mt-28 py-24 md:py-32 border-t border-slate-200 dark:border-border bg-slate-50/60 dark:bg-[#07090c] relative">
          <div className="container mx-auto px-4 sm:px-6 max-w-6xl text-center">
            <div className="max-w-2xl mx-auto mb-14 space-y-3">
              <span className="text-xs sm:text-sm font-mono tracking-[0.14em] text-dw-emerald uppercase font-semibold">
                SYSTEM ARCHITECTURE
              </span>
              <h2 className="text-3xl md:text-5xl font-bold tracking-tight text-slate-900 dark:text-foreground">
                Engineered for focus. Tested for safety.
              </h2>
              <p className="text-base md:text-lg text-slate-700 dark:text-foreground/75 leading-relaxed">
                Explore the foundational capabilities engineered to give you complete mechanical control over your operating system.
              </p>
            </div>

            {/* Interactive Tabbed Capabilities Canvas */}
            <CapabilitiesCanvas />
          </div>
        </section>

        {/* ===================================================
            SECTION 03: THEME THAT FITS YOUR WORKSPACE
        =================================================== */}
        <section id="themes" className="scroll-mt-28 py-24 md:py-32 border-t border-slate-200 dark:border-border relative">
          <div className="container mx-auto px-4 sm:px-6 max-w-6xl">
            <div className="text-center max-w-2xl mx-auto mb-12 space-y-3">
              <span className="text-xs sm:text-sm font-mono tracking-[0.14em] text-dw-amber uppercase font-semibold flex items-center justify-center gap-1.5">
                <Palette className="w-3.5 h-3.5" aria-hidden="true" />
                <span>THEME THAT FITS YOUR WORKSPACE</span>
              </span>
              <h2 className="text-3xl md:text-5xl font-bold tracking-tight text-slate-900 dark:text-foreground">
                Crafted for day and night.
              </h2>
              <p className="text-base md:text-lg text-slate-700 dark:text-foreground/75 leading-relaxed">
                Digital Wellbeing supports Dark and Light themes, with clean typography, high-contrast analytics, and soft translucent materials tailored to any ambient lighting.
              </p>
            </div>

            {/* Screen Selector & Theme Selector Bar */}
            <div className="flex flex-col sm:flex-row items-center justify-between gap-4 mb-6 p-2 rounded-2xl glass-card border border-slate-200 dark:border-border shadow-sm">
              {/* Screen Tabs */}
              <div role="tablist" aria-label="Application screens" className="flex items-center gap-1.5 overflow-x-auto no-scrollbar w-full sm:w-auto">
                {THEME_SCREEN_KEYS.map((scr) => (
                  <button
                    key={scr}
                    type="button"
                    role="tab"
                    aria-selected={themeSectionScreen === scr}
                    onClick={() => setThemeSectionScreen(scr)}
                    className={`px-3.5 py-2 rounded-xl text-xs font-semibold capitalize cursor-pointer active:scale-[0.96] transition-[transform,colors] duration-150 ease-out ${
                      themeSectionScreen === scr
                        ? "bg-slate-900 text-white dark:bg-foreground/10 dark:text-foreground border border-slate-800 dark:border-border shadow-xs"
                        : "text-slate-700 dark:text-foreground/70 hover:text-slate-950 dark:hover:text-foreground"
                    }`}
                  >
                    {scr}
                  </button>
                ))}
              </div>

              {/* Mode Toggle */}
              <div className="inline-flex items-center gap-1 p-1 rounded-xl bg-slate-100 dark:bg-surface border border-slate-200 dark:border-border">
                <button
                  type="button"
                  aria-pressed={themeSectionMode === "dark"}
                  onClick={() => setThemeSectionMode("dark")}
                  className={`px-3 py-1.5 rounded-lg text-xs font-semibold cursor-pointer active:scale-[0.96] transition-[transform,colors] duration-150 ease-out flex items-center gap-1.5 ${
                    themeSectionMode === "dark"
                      ? "bg-slate-900 text-white dark:bg-white/[0.12] dark:text-foreground border border-slate-800 dark:border-white/20 shadow-xs"
                      : "text-slate-700 dark:text-foreground/70 hover:text-slate-950 dark:hover:text-foreground"
                  }`}
                >
                  <Moon className="w-3 h-3 text-indigo-400" aria-hidden="true" />
                  <span>Dark</span>
                </button>
                <button
                  type="button"
                  aria-pressed={themeSectionMode === "light"}
                  onClick={() => setThemeSectionMode("light")}
                  className={`px-3 py-1.5 rounded-lg text-xs font-semibold cursor-pointer active:scale-[0.96] transition-[transform,colors] duration-150 ease-out flex items-center gap-1.5 ${
                    themeSectionMode === "light"
                      ? "bg-dw-emerald/15 text-dw-emerald-dark dark:text-dw-emerald border border-dw-emerald/30 shadow-xs font-bold"
                      : "text-slate-700 dark:text-foreground/70 hover:text-slate-950 dark:hover:text-foreground"
                  }`}
                >
                  <Sun className="w-3 h-3 text-dw-amber" aria-hidden="true" />
                  <span>Light</span>
                </button>
              </div>
            </div>

            {/* Showcase Display Card */}
            <div className="glass-card rounded-3xl p-3 md:p-5 border border-slate-200 dark:border-border shadow-xl space-y-4">
              <div className="relative rounded-2xl overflow-hidden bg-slate-950 border border-slate-200 dark:border-border aspect-[16/10] md:aspect-[16/9]">
                <AnimatePresence mode="wait" initial={false}>
                  <motion.div
                    key={`${themeSectionScreen}-${themeSectionMode}`}
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    transition={{ duration: 0.2, ease: "easeOut" }}
                    className="relative w-full h-full"
                  >
                    <Image
                      src={THEME_SCREENS[themeSectionScreen][themeSectionMode]}
                      alt={`${THEME_SCREENS[themeSectionScreen].title} in ${themeSectionMode} mode`}
                      fill
                      sizes="(max-width: 1200px) 100vw, 1200px"
                      className="object-cover object-top"
                    />
                  </motion.div>
                </AnimatePresence>
              </div>

              <div className="pt-2 px-3 flex flex-col sm:flex-row items-center justify-between gap-2 text-xs">
                <div>
                  <span className="font-bold text-slate-900 dark:text-foreground">{THEME_SCREENS[themeSectionScreen].title}</span>
                  <span className="text-slate-700 dark:text-foreground/75 ml-2 font-normal hidden md:inline">{THEME_SCREENS[themeSectionScreen].desc}</span>
                </div>
                <span className="font-mono text-slate-600 dark:text-foreground/65 text-[11px]">
                  Windows Desktop Application · {themeSectionMode === "dark" ? "Aurora Dark" : "Aurora Light"}
                </span>
              </div>
            </div>
          </div>
        </section>

        {/* ===================================================
            SECTION 04: PHILOSOPHY & DIGITAL WELLBEING STORY
        =================================================== */}
        <section id="philosophy" className="scroll-mt-28 py-24 md:py-32 border-t border-slate-200 dark:border-border bg-slate-50/60 dark:bg-[#07090c] relative">
          <div className="container mx-auto px-4 sm:px-6 max-w-6xl">
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
              <div className="lg:col-span-6 space-y-6 text-left">
                <span className="text-[11px] font-mono tracking-[0.2em] text-dw-amber uppercase font-semibold">
                  HONEST WELLBEING
                </span>
                <h2 className="text-3xl md:text-4xl font-bold tracking-tight text-slate-900 dark:text-foreground leading-tight">
                  Why conventional blockers fail.
                </h2>
                <div className="space-y-4 text-sm md:text-base text-slate-700 dark:text-foreground/80 leading-relaxed">
                  <p>
                    Conventional website blockers ask you to negotiate with yourself every ten minutes. They rely on browser extensions you can disable in two clicks, and barrage you with patronizing &quot;productivity scores&quot;.
                  </p>
                  <p>
                    Willpower is a finite resource. When you are mentally exhausted at 4:00 PM, you will click past an extension block every single time.
                  </p>
                  <p>
                    Digital Wellbeing operates on a mechanical principle: <strong>if the distracting app is locked or suspended at the process level, there is nothing left to negotiate.</strong> You return to your work because there is nothing else on the table.
                  </p>
                </div>
              </div>

              <div className="lg:col-span-6">
                <div className="space-y-4">
                  <div className="p-6 rounded-2xl glass-card border border-slate-200 dark:border-border text-left hover:-translate-y-0.5 transition-transform duration-200 ease-out">
                    <h3 className="text-base font-bold text-slate-900 dark:text-foreground uppercase tracking-wide flex items-center gap-2">
                      <Zap className="w-4 h-4 text-dw-amber" aria-hidden="true" />
                      <span>Zero Friction Negotiation</span>
                    </h3>
                    <p className="text-sm text-slate-700 dark:text-foreground/75 mt-2 leading-relaxed">
                      Lock your game clients and social platforms into Deep Focus sessions. The barrier is physical and intentional, not psychological.
                    </p>
                  </div>

                  <div className="p-6 rounded-2xl glass-card border border-slate-200 dark:border-border text-left hover:-translate-y-0.5 transition-transform duration-200 ease-out">
                    <h3 className="text-base font-bold text-slate-900 dark:text-foreground uppercase tracking-wide flex items-center gap-2">
                      <Terminal className="w-4 h-4 text-dw-emerald" aria-hidden="true" />
                      <span>Protected Process Architecture</span>
                    </h3>
                    <p className="text-sm text-slate-700 dark:text-foreground/75 mt-2 leading-relaxed">
                      Windows system processes (`explorer.exe`, `dwm.exe`, background services) are strictly immune to termination, keeping your PC stable.
                    </p>
                  </div>

                  <div className="p-6 rounded-2xl glass-card border border-slate-200 dark:border-border text-left hover:-translate-y-0.5 transition-transform duration-200 ease-out">
                    <h3 className="text-base font-bold text-slate-900 dark:text-foreground uppercase tracking-wide flex items-center gap-2">
                      <Moon className="w-4 h-4 text-indigo-500" aria-hidden="true" />
                      <span>Circadian Sleep Guard</span>
                    </h3>
                    <p className="text-sm text-slate-700 dark:text-foreground/75 mt-2 leading-relaxed">
                      Prevents late-night passive video bingeing by safely sleeping the computer when user inactivity is verified.
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* ===================================================
            SECTION 05: PRIVACY GUARANTEE
        =================================================== */}
        <section id="privacy" className="scroll-mt-28 py-24 md:py-32 border-t border-slate-200 dark:border-border relative">
          <div className="container mx-auto px-4 sm:px-6 max-w-6xl">
            <div className="text-center max-w-2xl mx-auto mb-16 space-y-3">
              <span className="text-xs sm:text-sm font-mono tracking-[0.14em] text-dw-emerald uppercase font-semibold">
                PRIVACY FIRST · LOCAL ONLY
              </span>
              <h2 className="text-3xl md:text-5xl font-bold tracking-tight text-slate-900 dark:text-foreground">
                Your data never leaves your hard drive.
              </h2>
              <p className="text-base md:text-lg text-slate-700 dark:text-foreground/75 leading-relaxed">
                Privacy is not a feature we toggle on. It is the fundamental architecture of Digital Wellbeing.
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 text-left">
              <div className="p-6 rounded-2xl glass-card border border-slate-200 dark:border-border space-y-3 hover:-translate-y-0.5 transition-transform duration-200 ease-out">
                <HardDrive className="w-6 h-6 text-dw-emerald" aria-hidden="true" />
                <h3 className="text-base font-bold text-slate-900 dark:text-foreground">100% Local SQLite</h3>
                <p className="text-sm text-slate-700 dark:text-foreground/75 leading-relaxed">
                  Every application timestamp and session event is committed directly to a local SQLite database in your user folder.
                </p>
              </div>

              <div className="p-6 rounded-2xl glass-card border border-slate-200 dark:border-border space-y-3 hover:-translate-y-0.5 transition-transform duration-200 ease-out">
                <EyeOff className="w-6 h-6 text-dw-amber" aria-hidden="true" />
                <h3 className="text-base font-bold text-slate-900 dark:text-foreground">No Telemetry or Tracking</h3>
                <p className="text-sm text-slate-700 dark:text-foreground/75 leading-relaxed">
                  No telemetry pings, no usage beacons, no analytics servers, and no third-party data broker partnerships.
                </p>
              </div>

              <div className="p-6 rounded-2xl glass-card border border-slate-200 dark:border-border space-y-3 hover:-translate-y-0.5 transition-transform duration-200 ease-out">
                <ShieldCheck className="w-6 h-6 text-indigo-500" aria-hidden="true" />
                <h3 className="text-base font-bold text-slate-900 dark:text-foreground">No Account Required</h3>
                <p className="text-sm text-slate-700 dark:text-foreground/75 leading-relaxed">
                  The desktop app functions completely offline without sign-in, cloud sync, or remote dependencies.
                </p>
              </div>
            </div>
          </div>
        </section>

        {/* ===================================================
            SECTION 06: GET THE APP / DOWNLOAD CTA
        =================================================== */}
        <section className="py-24 md:py-36 border-t border-slate-200 dark:border-border bg-slate-50/60 dark:bg-[#07090c] relative overflow-hidden text-center">
          <div className="container mx-auto px-4 sm:px-6 max-w-3xl space-y-8">
            <div className="w-16 h-16 rounded-full mx-auto relative flex-shrink-0 mb-4">
              <Image
                src="/logo.png"
                alt="Digital Wellbeing logo"
                width={64}
                height={64}
                className="object-contain"
              />
            </div>

            <div className="space-y-3">
              <h2 className="text-3xl md:text-5xl font-bold tracking-tight text-slate-900 dark:text-foreground">
                Experience intentional computing.
              </h2>
              <p className="text-base md:text-lg text-slate-700 dark:text-foreground/75 max-w-lg mx-auto leading-relaxed">
                Digital Wellbeing is free to download and local-first. No account, email signup, or cloud sync is required.
              </p>
            </div>

            <div className="pt-4 flex flex-col items-center gap-3">
              <a
                href="/api/download"
                className="inline-flex items-center gap-3 px-8 py-4 rounded-full text-sm sm:text-base font-semibold active:scale-[0.96] transition-[transform,opacity] duration-150 ease-out bg-slate-900 text-white dark:bg-foreground dark:text-background hover:opacity-90 shadow-xl glow-emerald cursor-pointer group"
                title="Download for Windows"
              >
                <Download className="w-5 h-5 transition-transform duration-200 group-hover:-translate-y-0.5" aria-hidden="true" />
                <span>Download for Windows</span>
              </a>
              <p className="text-sm text-slate-600 dark:text-foreground/70 font-medium">
                Windows 10 / Windows 11 (64-bit) · Independent Software
              </p>
            </div>
          </div>
        </section>

      </main>
    </div>
    </MotionConfig>
  )
}
