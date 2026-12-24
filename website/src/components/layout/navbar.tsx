"use client"
import { useState, useEffect } from "react"
import Link from "next/link"
import Image from "next/image"
import { siteConfig } from "@/config/site"
import { Sun, Moon, ArrowDownToLine } from "lucide-react"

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
    const saved = localStorage.getItem("dw-website-theme") as "dark" | "light" | null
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
    <header className="sticky top-0 z-50 bg-background/95 backdrop-blur-md border-b border-border">
      <nav
        aria-label="Primary navigation"
        className="mx-auto max-w-[1360px] h-14 px-5 sm:px-8 flex items-center justify-between gap-6"
      >
        {/* Left: Swiss wordmark + version index */}
        <Link href="/" className="flex items-center gap-3 flex-shrink-0 group">
          <Image
            src="/logo.png"
            alt="Digital Wellbeing"
            width={22}
            height={22}
            className="object-contain"
            priority
          />
          <span className="font-semibold text-sm tracking-[-0.02em] text-foreground">
            Digital Wellbeing
          </span>
          <span className="hidden sm:inline-block font-mono text-[10px] tracking-[0.08em] text-muted border border-border px-1.5 py-0.5 tabular-nums">
            v{siteConfig.version}
          </span>
        </Link>

        {/* Center: Navigation Links */}
        <div className="hidden lg:flex items-center gap-7 text-[13px] font-medium text-muted">
          <Link href="/#notch" className="hover:text-foreground transition-colors">
            Notch
          </Link>
          <Link href="/#matrix" className="hover:text-foreground transition-colors">
            Interface
          </Link>
          <Link href="/#architecture" className="hover:text-foreground transition-colors">
            Architecture
          </Link>
          <Link href="/#faq" className="hover:text-foreground transition-colors">
            FAQ
          </Link>
          <Link href="/changelog" className="hover:text-foreground transition-colors">
            Changelog
          </Link>
        </div>

        {/* Right: Controls */}
        <div className="flex items-center gap-2 flex-shrink-0">
          <button
            type="button"
            onClick={toggleTheme}
            aria-label={theme === "dark" ? "Switch to light theme" : "Switch to dark theme"}
            aria-pressed={theme === "dark"}
            className="h-9 w-9 flex items-center justify-center border border-transparent hover:border-border text-muted hover:text-foreground active:scale-[0.96] transition-[transform,color,border-color] duration-150 cursor-pointer"
          >
            {theme === "dark" ? (
              <Sun className="w-4 h-4" aria-hidden="true" />
            ) : (
              <Moon className="w-4 h-4" aria-hidden="true" />
            )}
          </button>

          <Link
            href={siteConfig.links.github}
            target="_blank"
            rel="noreferrer"
            className="hidden sm:inline-flex items-center h-9 px-3 text-[13px] font-medium text-muted hover:text-foreground transition-colors"
          >
            GitHub
          </Link>

          <a
            href="/api/download"
            className="inline-flex items-center gap-2 h-9 px-4 bg-foreground text-background hover:opacity-85 active:scale-[0.97] transition-[transform,opacity] duration-150 text-[13px] font-medium cursor-pointer"
          >
            <ArrowDownToLine className="w-3.5 h-3.5" aria-hidden="true" />
            <span>Download</span>
          </a>
        </div>
      </nav>
    </header>
  )
}
