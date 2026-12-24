const NOTES = [
  {
    quote:
      "Every browser blocker I tried took two clicks to bypass. Having a focus lock that actually closes distracting clients at the process level ended the late-night negotiation.",
    author: "Rohan K.",
    role: "Computer Science Student",
  },
  {
    quote:
      "The new v4.5.0 notch feels native on Windows. I keep music, my 25-minute timer, and quick reminders in one quiet strip without switching windows.",
    author: "Meera S.",
    role: "Product Designer",
  },
  {
    quote:
      "No account, no subscription, and my activity stays inside a local SQLite file I can inspect anytime. That alone sets it apart from every screen-time app I tested.",
    author: "Daniel T.",
    role: "Software Engineer",
  },
]

export function TestimonialsSection() {
  return (
    <section
      id="notes"
      className="scroll-mt-28 py-24 md:py-32 border-t border-slate-200 dark:border-white/[0.08] bg-white dark:bg-[#080a0d]"
    >
      <div className="container mx-auto px-4 sm:px-6 max-w-6xl">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 mb-12">
          <div className="space-y-2 max-w-xl">
            <p className="text-xs font-medium uppercase tracking-[0.12em] text-emerald-700 dark:text-emerald-400">
              Early community notes
            </p>
            <h2 className="text-3xl md:text-5xl font-semibold tracking-[-0.03em] text-slate-950 dark:text-foreground text-balance">
              Built for people who guard their time.
            </h2>
          </div>
          <p className="text-sm text-slate-600 dark:text-foreground/65 max-w-xs text-pretty">
            Representative feedback from early Windows testers running Digital Wellbeing daily.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 border-t border-b border-slate-200 dark:border-white/[0.09] divide-y md:divide-y-0 md:divide-x divide-slate-200 dark:divide-white/[0.09]">
          {NOTES.map((item) => (
            <figure
              key={item.author}
              className="py-8 md:py-10 md:px-8 first:md:pl-0 last:md:pr-0 flex flex-col justify-between gap-8 text-left"
            >
              <blockquote className="text-base leading-relaxed text-slate-800 dark:text-foreground/85 text-pretty">
                “{item.quote}”
              </blockquote>
              <figcaption className="space-y-0.5">
                <p className="text-sm font-semibold text-slate-950 dark:text-foreground">
                  {item.author}
                </p>
                <p className="text-xs text-slate-600 dark:text-foreground/60">
                  {item.role}
                </p>
              </figcaption>
            </figure>
          ))}
        </div>
      </div>
    </section>
  )
}
