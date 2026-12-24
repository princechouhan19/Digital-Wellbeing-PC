"use client"

import { useState } from "react"
import { motion, AnimatePresence } from "framer-motion"
import { Plus, Minus } from "lucide-react"
import { siteConfig } from "@/config/site"

const FAQS = [
  {
    idx: "01",
    q: "Is Digital Wellbeing free?",
    a: "Yes. Download it, open it, and start using it right away—no sign-up, no subscription, and no email required.",
  },
  {
    idx: "02",
    q: "Where is my data stored?",
    a: "Everything stays privately on your Windows PC. Your screen time and focus history are never uploaded to the cloud.",
  },
  {
    idx: "03",
    q: "Is it safe for Windows?",
    a: "Yes. Essential Windows processes are always protected and can never be closed by Focus Mode or App Locker.",
  },
  {
    idx: "04",
    q: "What can the Dynamic Notch do?",
    a: "It gives you quick access to music controls, synced lyrics, focus timers, reminders, calendar, app usage, and battery status right at the top of your screen.",
  },
  {
    idx: "05",
    q: "Will it slow down my PC or games?",
    a: "No. It uses very little memory and pauses its animations automatically when idle.",
  },
  {
    idx: "06",
    q: "How do updates work?",
    a: "The app checks for new releases and updates in place while keeping all your settings, shortcuts, and history safe.",
  },
]

export function FaqSection() {
  const [openIdx, setOpenIdx] = useState<number | null>(0)

  return (
    <section id="faq" className="scroll-mt-20 border-t border-border">
      <div className="mx-auto max-w-[1360px] px-5 sm:px-8 py-20 md:py-28">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 items-start">
          <div className="lg:col-span-4 space-y-4 lg:sticky lg:top-24">
            <p className="swiss-index">07 / FAQ</p>
            <h2 className="text-3xl sm:text-4xl font-semibold tracking-[-0.03em] text-foreground text-balance leading-[1.08]">
              Quick answers.
            </h2>
            <p className="text-sm text-muted leading-relaxed text-pretty">
              Still have a question?{" "}
              <a
                href={siteConfig.links.contactSupport}
                target="_blank"
                rel="noreferrer"
                className="text-foreground font-medium underline underline-offset-4 decoration-border hover:decoration-foreground transition-colors"
              >
                Open an issue on GitHub
              </a>
              .
            </p>
          </div>

          <div className="lg:col-span-8 border-t border-border divide-y divide-border">
            {FAQS.map((item, idx) => {
              const isOpen = openIdx === idx
              return (
                <div key={item.idx}>
                  <button
                    type="button"
                    aria-expanded={isOpen}
                    onClick={() => setOpenIdx(isOpen ? null : idx)}
                    className="w-full py-5 sm:py-6 flex items-start justify-between gap-6 text-left cursor-pointer group"
                  >
                    <div className="flex items-baseline gap-4 sm:gap-6 min-w-0">
                      <span className="font-mono text-xs text-muted tabular-nums flex-shrink-0">
                        {item.idx}
                      </span>
                      <span className="text-base font-medium text-foreground group-hover:text-[var(--signal)] transition-colors">
                        {item.q}
                      </span>
                    </div>
                    <span className="mt-0.5 text-muted group-hover:text-foreground flex-shrink-0">
                      {isOpen ? (
                        <Minus className="w-4 h-4" aria-hidden="true" />
                      ) : (
                        <Plus className="w-4 h-4" aria-hidden="true" />
                      )}
                    </span>
                  </button>
                  <AnimatePresence initial={false}>
                    {isOpen && (
                      <motion.div
                        initial={{ height: 0, opacity: 0 }}
                        animate={{ height: "auto", opacity: 1 }}
                        exit={{ height: 0, opacity: 0 }}
                        transition={{ duration: 0.2, ease: [0.22, 1, 0.36, 1] }}
                        className="overflow-hidden"
                      >
                        <p className="pb-6 pl-9 sm:pl-11 pr-6 text-sm leading-relaxed text-muted text-pretty max-w-[65ch]">
                          {item.a}
                        </p>
                      </motion.div>
                    )}
                  </AnimatePresence>
                </div>
              )
            })}
          </div>
        </div>
      </div>
    </section>
  )
}
