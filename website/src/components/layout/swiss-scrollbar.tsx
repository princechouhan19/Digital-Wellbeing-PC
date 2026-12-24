"use client"

import { useEffect, useRef, useState } from "react"
import { motion, useScroll, useSpring } from "framer-motion"

const SECTIONS = [
  { id: "product", idx: "01", label: "Hero" },
  { id: "notch", idx: "03", label: "Notch" },
  { id: "matrix", idx: "04", label: "Interface" },
  { id: "architecture", idx: "05", label: "Architecture" },
  { id: "notes", idx: "06", label: "Notes" },
  { id: "faq", idx: "07", label: "FAQ" },
]

const MINOR_TICKS = 36

export function SwissScrollbar() {
  const trackRef = useRef<HTMLDivElement>(null)
  const [pct, setPct] = useState(0)
  const [activeIdx, setActiveIdx] = useState("01")
  const [hovered, setHovered] = useState(false)
  const [dragging, setDragging] = useState(false)

  const { scrollYProgress } = useScroll()
  const smoothProgress = useSpring(scrollYProgress, {
    stiffness: 320,
    damping: 36,
    restDelta: 0.001,
  })

  useEffect(() => {
    const unsub = scrollYProgress.on("change", (latest) => {
      setPct(Math.round(latest * 100))
      if (latest > 0.92) {
        setActiveIdx("08")
        return
      }
      // Track active visible section
      let current = "01"
      for (const s of SECTIONS) {
        const el = document.getElementById(s.id)
        if (!el) continue
        const rect = el.getBoundingClientRect()
        if (rect.top <= window.innerHeight * 0.42) {
          current = s.idx
        }
      }
      setActiveIdx(current)
    })
    return () => unsub()
  }, [scrollYProgress])

  const scrollToClientY = (clientY: number) => {
    const track = trackRef.current
    if (!track) return
    const rect = track.getBoundingClientRect()
    const ratio = Math.max(0, Math.min(1, (clientY - rect.top) / Math.max(1, rect.height)))
    const maxScroll = Math.max(0, document.documentElement.scrollHeight - window.innerHeight)
    window.scrollTo({ top: ratio * maxScroll, behavior: "auto" })
  }

  const handlePointerDown = (e: React.PointerEvent<HTMLDivElement>) => {
    e.currentTarget.setPointerCapture(e.pointerId)
    setDragging(true)
    scrollToClientY(e.clientY)
  }

  const handlePointerMove = (e: React.PointerEvent<HTMLDivElement>) => {
    if (!dragging) return
    scrollToClientY(e.clientY)
  }

  const handlePointerUp = (e: React.PointerEvent<HTMLDivElement>) => {
    if (dragging) {
      e.currentTarget.releasePointerCapture(e.pointerId)
      setDragging(false)
    }
  }

  const jumpTo = (id: string) => {
    const el = document.getElementById(id)
    if (el) {
      el.scrollIntoView({ behavior: "smooth", block: "start" })
    }
  }

  return (
    <aside
      aria-label="Page scroll scale"
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
      className="hidden md:flex fixed right-0 top-14 bottom-0 z-40 flex-col justify-between items-end py-4 select-none pointer-events-none"
    >
      {/* Interactive Ruler Rail */}
      <div
        ref={trackRef}
        onPointerDown={handlePointerDown}
        onPointerMove={handlePointerMove}
        onPointerUp={handlePointerUp}
        onPointerCancel={handlePointerUp}
        role="slider"
        aria-label="Document scroll position"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={pct}
        tabIndex={0}
        onKeyDown={(e) => {
          const step = window.innerHeight * 0.65
          if (e.key === "ArrowDown" || e.key === "PageDown") {
            e.preventDefault()
            window.scrollBy({ top: step, behavior: "smooth" })
          } else if (e.key === "ArrowUp" || e.key === "PageUp") {
            e.preventDefault()
            window.scrollBy({ top: -step, behavior: "smooth" })
          }
        }}
        className={`relative h-full border-l border-border bg-background/80 backdrop-blur-sm pointer-events-auto cursor-ns-resize transition-[width] duration-200 ease-[cubic-bezier(0.22,1,0.36,1)] ${
          hovered || dragging ? "w-11" : "w-6"
        }`}
      >
        {/* Top percentage readout */}
        <span className="absolute -top-0.5 right-1.5 font-mono text-[9px] leading-none text-muted tabular-nums pt-1">
          {pct.toString().padStart(2, "0")}
        </span>

        {/* Minor ruler graduation ticks */}
        <div className="absolute inset-x-0 top-6 bottom-6 flex flex-col justify-between items-end pointer-events-none">
          {Array.from({ length: MINOR_TICKS + 1 }).map((_, i) => {
            const isMajor = i % 6 === 0
            return (
              <span
                key={i}
                className={`block bg-foreground transition-opacity ${
                  isMajor ? "w-3 h-px opacity-45" : "w-1.5 h-px opacity-18"
                }`}
              />
            )
          })}
        </div>

        {/* Continuous vernier needle + live index */}
        <motion.div
          className="absolute inset-x-0 top-6 bottom-6 pointer-events-none"
          style={{ position: "absolute" }}
        >
          <motion.div
            className="absolute right-0 w-full flex items-center justify-end"
            style={{
              top: 0,
              height: "100%",
              y: 0,
            }}
          >
            {/* Dynamic progress hairline fill */}
            <motion.div
              className="absolute top-0 right-0 w-[2px] h-full bg-[var(--signal)] origin-top"
              style={{ scaleY: smoothProgress }}
            />
          </motion.div>

          {/* Moving caliper indicator */}
          <div
            className="absolute right-0 -translate-y-1/2 flex items-center gap-1 transition-[top] duration-75"
            style={{ top: `${pct}%` }}
          >
            {(hovered || dragging) && (
              <span className="font-mono text-[9px] font-semibold bg-foreground text-background px-1 py-0.5 leading-none tabular-nums mr-0.5">
                {activeIdx}
              </span>
            )}
            <span className="block w-4 h-[2px] bg-[var(--signal)]" />
          </div>
        </motion.div>

        {/* Expandable quick-jump section ticks on hover */}
        {(hovered || dragging) && (
          <div className="absolute right-12 top-6 flex flex-col gap-1 pointer-events-auto">
            {SECTIONS.map((s) => {
              const isCur = activeIdx === s.idx
              return (
                <button
                  key={s.id}
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation()
                    jumpTo(s.id)
                  }}
                  className={`flex items-center gap-2 px-2 py-1 text-[10px] font-mono uppercase tracking-[0.08em] border cursor-pointer whitespace-nowrap transition-colors ${
                    isCur
                      ? "bg-foreground text-background border-foreground"
                      : "bg-background/95 text-muted border-border hover:text-foreground"
                  }`}
                >
                  <span className={isCur ? "text-[var(--signal)]" : "opacity-60"}>{s.idx}</span>
                  <span>{s.label}</span>
                </button>
              )
            })}
          </div>
        )}

        {/* Bottom scale marker */}
        <span className="absolute bottom-1 right-1.5 font-mono text-[9px] leading-none text-muted tabular-nums">
          %
        </span>
      </div>
    </aside>
  )
}
