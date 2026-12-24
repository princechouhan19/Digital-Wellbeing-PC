"use client"
import { useState, useEffect } from "react"
import Link from "next/link"
import Image from "next/image"
import { siteConfig } from "@/config/site"
import { Sun, Moon, Download } from "lucide-react"

export function Navbar() {
  const [theme, setTheme] = useState<"dark" | "light">("light")

  const applyTheme = (t: "dark" | "light") => {
    if (t === "light") {
      document.documentElement.classList.add("light")
      document.documentElement.classList.remove("dark")
      document.documentElement.style.colorScheme = "light"
    } else {
      document.documentElement.classList.add("dark")
      document.documentElement.classList.remove("light")
      document.documentElement.style.colorScheme = "dark"
    }
  }

  useEffect(() => {
    const saved = (localStorage.getItem("dw-website-theme")) as "dark" | "light" | null
    const initial = saved || "light"
    setTheme(initial)
    applyTheme(initial)
  }, [])

  const toggleTheme = () => {
    const next = theme === "dark" ? "light" : "dark"
    setTheme(next)
    localStorage.setItem("dw-website-theme", next)
    applyTheme(next)
  }

  return (
    <header className="sticky top-0 z-50 flex justify-center px-4 pointer-events-none bg-white/85 dark:bg-[#080a0d]/85 backdrop-blur-xl border-b border-slate-200/80 dark:border-white/10">
      <nav aria-label="Primary navigation" className="p-3 flex items-center justify-between gap-4 md:gap-8 pointer-events-auto max-w-7xl w-full transition-colors duration-200">
        {/* Left: Canonical Logo + Name */}
        <Link href="/" className="flex items-center gap-2.5 flex-shrink-0 group">
          <div className="relative w-7 h-7 flex-shrink-0 transition-transform duration-300 group-hover:scale-110">
            <Image
              src="/logo.png"
              alt="Digital Wellbeing"
              width={28}
              height={28}
              className="object-contain"
              priority
            />
          </div>
          <span className="font-bold text-base tracking-wide text-slate-900 dark:text-foreground">
            DIGITAL WELLBEING
          </span>
        </Link>

        {/* Center: Navigation Links */}
        <div className="hidden lg:flex items-center gap-6 text-sm font-medium text-slate-700 dark:text-foreground/70">
          <Link
            href="/#product"
            className="hover:text-slate-950 dark:hover:text-foreground transition-colors duration-200"
          >
            Product
          </Link>
          <Link
            href="/#capabilities"
            className="hover:text-slate-950 dark:hover:text-foreground transition-colors duration-200"
          >
            Capabilities
          </Link>
          <Link
            href="/about"
            className="hover:text-slate-950 dark:hover:text-foreground transition-colors duration-200"
          >
            About
          </Link>
          <Link
            href="/roadmap"
            className="hover:text-slate-950 dark:hover:text-foreground transition-colors duration-200"
          >
            Roadmap
          </Link>
          <Link
            href="/changelog"
            className="hover:text-slate-950 dark:hover:text-foreground transition-colors duration-200"
          >
            Changelog
          </Link>
        </div>

        {/* Right: Theme Toggle & CTA Pill */}
        <div className="flex items-center gap-2 flex-shrink-0">
          {/* Theme toggle */}
          <button
            type="button"
            onClick={toggleTheme}
            aria-label={theme === "dark" ? "Switch to light theme" : "Switch to dark theme"}
            aria-pressed={theme === "dark"}
            className="min-h-10 min-w-10 flex items-center justify-center rounded-full text-slate-700 dark:text-foreground/70 hover:text-slate-950 dark:hover:text-foreground hover:bg-black/[0.05] dark:hover:bg-white/[0.06] active:scale-[0.96] transition-[transform,color,background-color] duration-150 ease-out cursor-pointer"
            title={theme === "dark" ? "Switch to Light Theme" : "Switch to Dark Theme"}
          >
            {theme === "dark" ? (
              <Sun className="w-4 h-4 text-dw-amber" aria-hidden="true" />
            ) : (
              <Moon className="w-4 h-4 text-indigo-600" aria-hidden="true" />
            )}
          </button>

          <Link
            href={siteConfig.links.github}
            target="_blank"
            rel="noreferrer"
            className="hidden sm:inline-flex text-sm font-medium text-slate-700 dark:text-foreground/70 hover:text-slate-950 dark:hover:text-foreground transition-colors px-2.5 py-2 rounded-lg"
          >
            GitHub
          </Link>

          <a
            href="/api/download"
            className="flex items-center gap-1.5 px-4 py-2.5 rounded-lg text-sm font-semibold active:scale-[0.96] transition-[transform,opacity] duration-150 ease-out cursor-pointer bg-emerald-700 text-white dark:bg-emerald-500 dark:text-slate-950 hover:opacity-90"
            title="Download Digital Wellbeing for Windows"
          >
            <Download className="w-3.5 h-3.5" aria-hidden="true" />
            <span>Download</span>
          </a>
        </div>
      </nav>
    </header>
  )
}
