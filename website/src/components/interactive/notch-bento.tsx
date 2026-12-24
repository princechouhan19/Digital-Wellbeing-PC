"use client"

import { useEffect, useState } from "react"
import Image from "next/image"
import { motion, AnimatePresence } from "framer-motion"
import { ArrowUpRight, Pause, Play } from "lucide-react"
import { NotchCompanionSvg, type CompanionMood } from "./notch-companion-svg"

const SLIDE_MS = 3200
const MOODS: CompanionMood[] = ["attentive", "focused", "joy", "sleepy"]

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

const NOTCH_SHOTS: { id: NotchShotKey; idx: string; label: string; src: string; meta: string; alt: string }[] = [
  { id: "music", idx: "01", label: "Music", src: "/images/app/notch-music.png", meta: "Controls, cover art & progress bar", alt: "Dynamic Notch Music player view" },
  { id: "lyrics", idx: "02", label: "Lyrics", src: "/images/app/notch-lyrics.png", meta: "Synced lyrics matched to your song", alt: "Dynamic Notch synced Lyrics view" },
  { id: "timer", idx: "03", label: "Timer", src: "/images/app/notch-timer.png", meta: "Quick focus & break countdown", alt: "Dynamic Notch Focus Timer view" },
  { id: "reminders", idx: "04", label: "Reminders", src: "/images/app/notch-reminders.png", meta: "Check off tasks without leaving your app", alt: "Dynamic Notch Reminders view" },
  { id: "calendar", idx: "05", label: "Calendar", src: "/images/app/notch-calendar.png", meta: "Your month and today's schedule", alt: "Dynamic Notch Calendar view" },
  { id: "apps", idx: "06", label: "Apps", src: "/images/app/notch-apps.png", meta: "Top apps for today, 7 days, or 30 days", alt: "Dynamic Notch App Usage view" },
  { id: "devices", idx: "07", label: "Devices", src: "/images/app/notch-devices.png", meta: "Battery levels at a glance", alt: "Dynamic Notch Devices view" },
  { id: "charging", idx: "08", label: "Charging", src: "/images/app/notch-charging.png", meta: "Instant power & battery alerts", alt: "Dynamic Notch Charging pill" },
  { id: "closed", idx: "09", label: "Closed", src: "/images/app/notch-closed.png", meta: "Quiet resting bar with time & mascot", alt: "Dynamic Notch closed bar with mascot" },
]

export function NotchBento() {
  const [active, setActive] = useState<NotchShotKey>("lyrics")
  const [mood, setMood] = useState<CompanionMood>("attentive")
  const [playing, setPlaying] = useState(true)
  const [pausedByHover, setPausedByHover] = useState(false)

  useEffect(() => {
    if (!playing || pausedByHover) return
    if (typeof window !== "undefined" && window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      return
    }
    const id = window.setInterval(() => {
      setActive((prev) => {
        const i = NOTCH_SHOTS.findIndex((s) => s.id === prev)
        return NOTCH_SHOTS[(i + 1) % NOTCH_SHOTS.length].id
      })
      setMood((prev) => MOODS[(MOODS.indexOf(prev) + 1) % MOODS.length])
    }, SLIDE_MS)
    return () => window.clearInterval(id)
  }, [playing, pausedByHover, active])

  const current = NOTCH_SHOTS.find((s) => s.id === active) ?? NOTCH_SHOTS[0]

  return (
    <div className="border-t border-l border-border grid grid-cols-1 lg:grid-cols-12">
      {/* Left Rail: SVG Notch Companion & Physics Spec */}
      <div className="lg:col-span-4 border-r border-b border-border p-6 sm:p-8 flex flex-col justify-between gap-8 bg-surface">
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <span className="swiss-index">Companion</span>
            <span className="font-mono text-[10px] uppercase tracking-[0.1em] text-emerald-700 dark:text-emerald-400">
              Interactive
            </span>
          </div>
          <h3 className="text-xl font-semibold tracking-[-0.02em] text-foreground">
            Your Desk Companion
          </h3>
          <p className="text-sm text-muted leading-relaxed text-pretty">
            A calm little friend that lives inside your notch, reacts to your focus state, and can be customized with different shapes and colors.
          </p>
        </div>

        {/* Dark specimen frame for SVG companion */}
        <div className="bg-[#08090b] border border-border p-6 flex items-center justify-center min-h-[156px]">
          <NotchCompanionSvg mood={mood} size={104} />
        </div>

        <div className="space-y-3">
          <span className="swiss-index block">Trigger Expression</span>
          <div className="grid grid-cols-4 border-t border-l border-border">
            {(["attentive", "focused", "joy", "sleepy"] as const).map((m) => (
              <button
                key={m}
                type="button"
                onClick={() => setMood(m)}
                className={`py-2 text-[11px] font-mono uppercase tracking-[0.06em] border-r border-b border-border cursor-pointer transition-colors ${
                  mood === m
                    ? "bg-foreground text-background font-semibold"
                    : "bg-transparent text-muted hover:text-foreground hover:bg-surface-hover"
                }`}
              >
                {m}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Right Stage: Real Captured v4.5.0 Notch Views (Auto Slideshow) */}
      <div
        onMouseEnter={() => setPausedByHover(true)}
        onMouseLeave={() => setPausedByHover(false)}
        className="lg:col-span-8 border-r border-b border-border flex flex-col bg-background"
      >
        {/* Horizontal underline tab strip */}
        <div
          role="tablist"
          aria-label="Dynamic Notch captured views"
          className="flex items-center overflow-x-auto border-b border-border px-2 sm:px-4"
        >
          {NOTCH_SHOTS.map((s) => {
            const isActive = active === s.id
            return (
              <button
                key={s.id}
                type="button"
                role="tab"
                aria-selected={isActive}
                onClick={() => setActive(s.id)}
                className={`relative px-3 sm:px-4 py-4 text-xs font-medium whitespace-nowrap flex items-center gap-2 cursor-pointer transition-colors flex-shrink-0 ${
                  isActive ? "text-foreground" : "text-muted hover:text-foreground"
                }`}
              >
                <span className="font-mono text-[10px] opacity-60 tabular-nums">{s.idx}</span>
                <span>{s.label}</span>
                {isActive && (
                  <motion.span
                    key={`progress-${active}-${playing && !pausedByHover ? "run" : "stop"}`}
                    layoutId="notch-tab-underline"
                    transition={{ type: "spring", stiffness: 380, damping: 34 }}
                    className="absolute bottom-0 inset-x-0 h-[2px] bg-border overflow-hidden"
                  >
                    <motion.span
                      className="block h-full bg-[var(--signal)] origin-left"
                      initial={{ scaleX: 0 }}
                      animate={{ scaleX: playing && !pausedByHover ? 1 : 0.35 }}
                      transition={
                        playing && !pausedByHover
                          ? { duration: SLIDE_MS / 1000, ease: "linear" }
                          : { duration: 0.2 }
                      }
                    />
                  </motion.span>
                )}
              </button>
            )
          })}
        </div>

        {/* Captured Screenshot Frame */}
        <div className="flex-1 bg-[#0b1618] flex items-center justify-center p-4 sm:p-8 min-h-[280px]">
          <AnimatePresence mode="wait" initial={false}>
            <motion.div
              key={current.id}
              initial={{ opacity: 0, y: 6 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -6 }}
              transition={{ duration: 0.18, ease: [0.22, 1, 0.36, 1] }}
              className="w-full max-w-[780px] border border-white/10 overflow-hidden shadow-2xl"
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

        {/* Specimen metadata footer bar */}
        <div className="border-t border-border px-5 sm:px-8 py-4 flex flex-wrap items-center justify-between gap-3 bg-surface">
          <div className="flex items-center gap-3 font-mono text-xs tabular-nums">
            <span className="text-[var(--signal)] font-semibold">{current.idx} / 09</span>
            <span className="text-foreground font-medium">{current.label}</span>
            <span className="text-muted hidden sm:inline">— {current.meta}</span>
          </div>
          <div className="flex items-center gap-4">
            <button
              type="button"
              onClick={() => setPlaying((p) => !p)}
              aria-label={playing ? "Pause notch slideshow" : "Play notch slideshow"}
              aria-pressed={!playing}
              className="inline-flex items-center gap-1.5 font-mono text-[10px] uppercase tracking-[0.08em] text-muted hover:text-foreground border border-border px-2 py-1 cursor-pointer transition-colors"
            >
              {playing ? <Pause className="w-3 h-3" aria-hidden="true" /> : <Play className="w-3 h-3" aria-hidden="true" />}
              <span>{playing ? (pausedByHover ? "Hover" : "Auto") : "Paused"}</span>
            </button>
            <a
              href="/changelog"
              className="inline-flex items-center gap-1 font-mono text-[11px] uppercase tracking-[0.08em] text-muted hover:text-foreground transition-colors"
            >
              <span>What&apos;s New</span>
              <ArrowUpRight className="w-3.5 h-3.5" aria-hidden="true" />
            </a>
          </div>
        </div>
      </div>
    </div>
  )
}
