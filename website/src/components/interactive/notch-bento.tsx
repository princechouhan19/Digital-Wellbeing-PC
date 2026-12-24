"use client"

import { useState } from "react"
import Image from "next/image"
import { motion, AnimatePresence } from "framer-motion"
import { Sparkles, Cpu, HardDrive, ArrowUpRight } from "lucide-react"
import { NotchCompanionSvg, type CompanionMood } from "./notch-companion-svg"

type NotchShotKey =
  | "music"
  | "lyrics"
  | "timer"
  | "reminders"
  | "calendar"
  | "apps"
  | "devices"
  | "charging"
  | "closed"

const NOTCH_SHOTS: { id: NotchShotKey; label: string; src: string; alt: string }[] = [
  { id: "music", label: "Music", src: "/images/app/notch-music.png", alt: "Dynamic Notch Music player view" },
  { id: "lyrics", label: "Lyrics", src: "/images/app/notch-lyrics.png", alt: "Dynamic Notch synced Lyrics view with album-art color wash" },
  { id: "timer", label: "Timer", src: "/images/app/notch-timer.png", alt: "Dynamic Notch Focus Timer ring view" },
  { id: "reminders", label: "Reminders", src: "/images/app/notch-reminders.png", alt: "Dynamic Notch Reminders list view" },
  { id: "calendar", label: "Calendar", src: "/images/app/notch-calendar.png", alt: "Dynamic Notch Calendar month grid and agenda view" },
  { id: "apps", label: "Apps", src: "/images/app/notch-apps.png", alt: "Dynamic Notch Screen Time app usage view" },
  { id: "devices", label: "Devices", src: "/images/app/notch-devices.png", alt: "Dynamic Notch Devices and battery view" },
  { id: "charging", label: "Charging", src: "/images/app/notch-charging.png", alt: "Dynamic Notch compact Charging pill" },
  { id: "closed", label: "Closed", src: "/images/app/notch-closed.png", alt: "Dynamic Notch closed bar with procedural mascot" },
]

export function NotchBento() {
  const [active, setActive] = useState<NotchShotKey>("music")
  const [mood, setMood] = useState<CompanionMood>("attentive")

  const current = NOTCH_SHOTS.find((s) => s.id === active) ?? NOTCH_SHOTS[0]

  return (
    <div className="grid grid-cols-1 md:grid-cols-6 gap-4 text-left">
      {/* HERO TILE (4 cols): Real v4.5.0 Dynamic Notch Screenshots */}
      <div className="md:col-span-4 rounded-3xl border border-slate-200 dark:border-white/[0.08] bg-white dark:bg-[#0e1217] p-6 md:p-8 flex flex-col justify-between gap-5 min-h-[340px]">
        <div className="flex flex-col gap-4">
          <div className="space-y-1.5 max-w-lg">
            <h3 className="text-xl md:text-2xl font-semibold tracking-[-0.02em] text-slate-950 dark:text-foreground">
              The new Dynamic Notch.
            </h3>
            <p className="text-sm text-slate-600 dark:text-foreground/70 text-pretty">
              Real captures from v4.5.0 — spring physics, monochrome SVG icons, album-art tinting, and a 60Hz loop that sleeps at idle.
            </p>
          </div>
          <div
            role="tablist"
            aria-label="Dynamic Notch screenshot views"
            className="flex flex-wrap items-center gap-1.5"
          >
            {NOTCH_SHOTS.map((s) => (
              <button
                key={s.id}
                type="button"
                role="tab"
                aria-selected={active === s.id}
                onClick={() => setActive(s.id)}
                className={`px-3 py-1 rounded-full text-xs font-medium cursor-pointer transition-[color,background-color,border-color] duration-150 border ${
                  active === s.id
                    ? "bg-slate-900 text-white border-slate-900 dark:bg-white dark:text-slate-950 dark:border-white"
                    : "bg-slate-50 text-slate-600 border-slate-200 hover:text-slate-950 dark:bg-white/[0.04] dark:text-foreground/70 dark:border-white/[0.08] dark:hover:text-white"
                }`}
              >
                {s.label}
              </button>
            ))}
          </div>
        </div>

        {/* Real captured notch screenshot */}
        <div className="relative w-full rounded-2xl overflow-hidden border border-slate-200/80 dark:border-white/10 bg-[#0b1618] flex items-start justify-center min-h-[160px]">
          <AnimatePresence mode="wait" initial={false}>
            <motion.div
              key={current.id}
              initial={{ opacity: 0, y: 6 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -6 }}
              transition={{ duration: 0.2, ease: [0.22, 1, 0.36, 1] }}
              className="w-full"
            >
              <Image
                src={current.src}
                alt={current.alt}
                width={840}
                height={250}
                className="w-full h-auto block"
              />
            </motion.div>
          </AnimatePresence>
        </div>
      </div>

      {/* STAT TILE (2 cols): Calm big number */}
      <div className="md:col-span-2 rounded-3xl border border-slate-200 dark:border-white/[0.08] bg-slate-50 dark:bg-[#0e1217] p-6 md:p-8 flex flex-col justify-between gap-6">
        <div className="flex items-center justify-between text-slate-500 dark:text-foreground/55">
          <span className="text-xs font-medium uppercase tracking-[0.08em]">Idle Footprint</span>
          <Cpu className="w-4 h-4 text-emerald-600 dark:text-emerald-400" aria-hidden="true" />
        </div>
        <div className="space-y-1">
          <p className="text-5xl md:text-6xl font-semibold tracking-[-0.04em] text-slate-950 dark:text-foreground tabular-nums leading-none">
            &lt;25<span className="text-2xl font-medium text-slate-500 dark:text-foreground/50 ml-1">MB</span>
          </p>
          <p className="text-sm text-slate-600 dark:text-foreground/70 pt-2 text-pretty">
            Single 60Hz loop that stops completely once animations settle.
          </p>
        </div>
      </div>

      {/* MASCOT TILE (2 cols): Crisp SVG Notch Companion */}
      <div className="md:col-span-2 rounded-3xl border border-slate-200 dark:border-white/[0.08] bg-white dark:bg-[#0e1217] p-6 flex flex-col justify-between gap-4">
        <div className="flex items-center justify-between">
          <span className="text-sm font-semibold text-slate-950 dark:text-foreground">SVG Notch Companion</span>
          <Sparkles className="w-4 h-4 text-emerald-600 dark:text-emerald-400" aria-hidden="true" />
        </div>
        <div className="flex items-center justify-center py-1 rounded-2xl bg-slate-950 border border-white/10">
          <NotchCompanionSvg mood={mood} size={92} />
        </div>
        <div className="flex flex-wrap items-center justify-center gap-1.5">
          {(["attentive", "focused", "joy", "sleepy"] as const).map((m) => (
            <button
              key={m}
              type="button"
              onClick={() => setMood(m)}
              className={`px-2.5 py-1 rounded-full text-xs font-medium capitalize cursor-pointer transition-[color,background-color] duration-150 ${
                mood === m
                  ? "bg-slate-900 text-white dark:bg-white dark:text-slate-950"
                  : "bg-slate-100 text-slate-600 dark:bg-white/[0.06] dark:text-foreground/65 hover:text-slate-950 dark:hover:text-white"
              }`}
            >
              {m}
            </button>
          ))}
        </div>
      </div>

      {/* STATEMENT TILE (4 cols): Calm contrast tile */}
      <div className="md:col-span-4 rounded-3xl border border-slate-900 dark:border-white/[0.08] bg-slate-950 text-white p-6 md:p-8 flex flex-col sm:flex-row sm:items-end justify-between gap-6">
        <div className="space-y-2 max-w-md">
          <div className="inline-flex items-center gap-2 text-xs font-medium text-emerald-400">
            <HardDrive className="w-4 h-4" aria-hidden="true" />
            <span>Local-First Architecture</span>
          </div>
          <h3 className="text-2xl md:text-3xl font-semibold tracking-[-0.03em] leading-[1.15] text-balance">
            Your attention history belongs to you, not a server.
          </h3>
        </div>
        <a
          href="/changelog"
          className="inline-flex items-center gap-1.5 text-sm font-medium text-white/85 hover:text-white underline underline-offset-4 decoration-white/30 hover:decoration-white flex-shrink-0 transition-colors"
        >
          <span>See v4.5.0 notes</span>
          <ArrowUpRight className="w-4 h-4" aria-hidden="true" />
        </a>
      </div>
    </div>
  )
}
