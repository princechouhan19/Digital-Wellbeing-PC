"use client"

import { useState } from "react"
import { motion, AnimatePresence } from "framer-motion"
import { Plus } from "lucide-react"
import { siteConfig } from "@/config/site"

const FAQS = [
  {
    q: "Is Digital Wellbeing really free with no account required?",
    a: "Yes. Download the installer, launch the app, and start tracking immediately. There is no sign-in, no subscription, and no email gate.",
  },
  {
    q: "Where does my screen-time and app usage data live?",
    a: "Everything is stored locally on your Windows PC in a standard SQLite database inside your AppData folder. Nothing is uploaded to any cloud server.",
  },
  {
    q: "Will App Locker or Focus Mode ever close Windows system apps?",
    a: "No. Critical system processes such as explorer.exe, dwm.exe, and core Windows services are strictly protected and excluded from termination rules.",
  },
  {
    q: "What is new in the v4.5.0 Dynamic Notch?",
    a: "The notch was rebuilt from the ground up with spring physics, monochrome SVG icons, OLED Black & Glass themes, synced lyrics with album-art tinting, a Focus ring, Reminders, Clipboard/File shelf, and an optional procedural mascot.",
  },
  {
    q: "Does the notch slow down games or use CPU while idle?",
    a: "No. The notch runs a single 60Hz animation timer that stops completely once transitions settle, keeping idle CPU usage at 0%.",
  },
  {
    q: "How do updates work after I install it?",
    a: "Digital Wellbeing checks GitHub Releases for new versions and includes a streamlined in-app updater that preserves your shortcuts, settings, and local history.",
  },
]

export function FaqSection() {
  const [openIdx, setOpenIdx] = useState<number | null>(0)

  return (
    <section
      id="faq"
      className="scroll-mt-28 py-24 md:py-32 border-t border-slate-200 dark:border-white/[0.08] bg-slate-50/70 dark:bg-[#07090c]"
    >
      <div className="container mx-auto px-4 sm:px-6 max-w-6xl">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 items-start text-left">
          <div className="lg:col-span-4 space-y-4 lg:sticky lg:top-28">
            <p className="text-xs font-medium uppercase tracking-[0.12em] text-emerald-700 dark:text-emerald-400">
              Questions
            </p>
            <h2 className="text-3xl md:text-4xl font-semibold tracking-[-0.03em] text-slate-950 dark:text-foreground text-balance">
              Straight answers before you install.
            </h2>
            <p className="text-sm text-slate-600 dark:text-foreground/70 leading-relaxed text-pretty">
              Still wondering about privacy, permissions, or compatibility?{" "}
              <a
                href={siteConfig.links.contactSupport}
                target="_blank"
                rel="noreferrer"
                className="text-emerald-700 dark:text-emerald-400 font-medium underline underline-offset-4 hover:opacity-80"
              >
                Open an issue on GitHub
              </a>
              .
            </p>
          </div>

          <div className="lg:col-span-8 divide-y divide-slate-200 dark:divide-white/[0.09] border-t border-b border-slate-200 dark:border-white/[0.09]">
            {FAQS.map((item, idx) => {
              const isOpen = openIdx === idx
              return (
                <div key={item.q}>
                  <button
                    type="button"
                    aria-expanded={isOpen}
                    onClick={() => setOpenIdx(isOpen ? null : idx)}
                    className="w-full py-5 flex items-center justify-between gap-6 text-left cursor-pointer group"
                  >
                    <span className="text-base font-medium text-slate-950 dark:text-foreground group-hover:text-emerald-700 dark:group-hover:text-emerald-400 transition-colors">
                      {item.q}
                    </span>
                    <span
                      className={`w-7 h-7 rounded-full border border-slate-300 dark:border-white/15 flex items-center justify-center flex-shrink-0 transition-transform duration-200 ease-[cubic-bezier(0.22,1,0.36,1)] ${
                        isOpen ? "rotate-45 border-emerald-600 dark:border-emerald-400 text-emerald-700 dark:text-emerald-400" : "text-slate-600 dark:text-foreground/65"
                      }`}
                    >
                      <Plus className="w-3.5 h-3.5" aria-hidden="true" />
                    </span>
                  </button>
                  <AnimatePresence initial={false}>
                    {isOpen && (
                      <motion.div
                        initial={{ height: 0, opacity: 0 }}
                        animate={{ height: "auto", opacity: 1 }}
                        exit={{ height: 0, opacity: 0 }}
                        transition={{ duration: 0.22, ease: [0.22, 1, 0.36, 1] }}
                        className="overflow-hidden"
                      >
                        <p className="pb-6 pr-10 text-sm leading-relaxed text-slate-700 dark:text-foreground/75 text-pretty max-w-[65ch]">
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
