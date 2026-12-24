const NOTES = [
  {
    idx: "01",
    quote:
      "Every browser blocker I tried took two clicks to skip. Having a focus lock that actually keeps distracting apps closed changed my evenings.",
    author: "Rohan K.",
    role: "Student",
    setup: "Focus Mode",
  },
  {
    idx: "02",
    quote:
      "The notch feels like it belongs on Windows. I keep music, my focus timer, and quick reminders right at the top without switching windows.",
    author: "Meera S.",
    role: "Designer",
    setup: "Dynamic Notch",
  },
  {
    idx: "03",
    quote:
      "No sign-up, no subscription, and all my history stays on my own computer. It's the simplest screen-time app I've used.",
    author: "Daniel T.",
    role: "Developer",
    setup: "Private & Offline",
  },
]

export function TestimonialsSection() {
  return (
    <section id="notes" className="scroll-mt-20 border-t border-border">
      <div className="mx-auto max-w-[1360px] px-5 sm:px-8 py-20 md:py-28">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 mb-14 items-end">
          <div className="lg:col-span-7 space-y-3">
            <p className="swiss-index">06 / User Notes</p>
            <h2 className="text-3xl sm:text-4xl md:text-5xl font-semibold tracking-[-0.035em] text-foreground text-balance leading-[1.06]">
              Simple tools people actually keep using.
            </h2>
          </div>
          <p className="lg:col-span-5 text-sm text-muted max-w-sm lg:justify-self-end text-pretty">
            Feedback from people using Digital Wellbeing on Windows every day.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 border-t border-l border-border">
          {NOTES.map((item) => (
            <figure
              key={item.idx}
              className="border-r border-b border-border p-7 sm:p-9 bg-surface flex flex-col justify-between gap-10"
            >
              <div className="space-y-6">
                <span className="font-mono text-xs text-[var(--signal)] tabular-nums">
                  {item.idx}
                </span>
                <blockquote className="text-[15px] leading-[1.65] text-foreground text-pretty">
                  “{item.quote}”
                </blockquote>
              </div>
              <figcaption className="border-t border-border pt-4 flex items-end justify-between gap-4">
                <div>
                  <p className="text-sm font-semibold text-foreground">{item.author}</p>
                  <p className="text-xs text-muted">{item.role}</p>
                </div>
                <span className="font-mono text-[10px] uppercase tracking-[0.06em] text-muted text-right">
                  {item.setup}
                </span>
              </figcaption>
            </figure>
          ))}
        </div>
      </div>
    </section>
  )
}
