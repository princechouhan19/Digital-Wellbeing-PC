"use client"

import { motion } from "framer-motion"

export type CompanionMood = "attentive" | "focused" | "joy" | "sleepy"

interface NotchCompanionSvgProps {
  mood?: CompanionMood
  size?: number
  className?: string
}

/**
 * Crisp SVG translation of Digital Wellbeing's procedural BotMascot
 * (from ui/widgets/notch/mascot.py / zickrian/isle bot.rs).
 */
export function NotchCompanionSvg({
  mood = "attentive",
  size = 84,
  className = "",
}: NotchCompanionSvgProps) {
  const isJoy = mood === "joy"
  const isFocused = mood === "focused"
  const isSleepy = mood === "sleepy"

  return (
    <motion.svg
      width={size}
      height={size}
      viewBox="0 0 100 100"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-label={`Notch companion mascot (${mood})`}
      animate={
        isJoy
          ? { y: [0, -5, 0], scale: [1, 1.05, 1] }
          : { y: [0, -2, 0] }
      }
      transition={
        isJoy
          ? { duration: 0.45, ease: [0.22, 1, 0.36, 1] }
          : { duration: 3.4, repeat: Infinity, ease: "easeInOut" }
      }
    >
      <defs>
        {/* 3-stop radial body lighting matching mascot.py */}
        <radialGradient
          id="dwMascotBody"
          cx="34%"
          cy="30%"
          r="72%"
          fx="30%"
          fy="26%"
        >
          <stop offset="0%" stopColor="#FFFFFF" />
          <stop offset="48%" stopColor="#F0F2F7" />
          <stop offset="100%" stopColor="#C4CBD9" />
        </radialGradient>

        {/* Bottom caught emerald-blue glow */}
        <linearGradient id="dwMascotGlow" x1="50%" y1="62%" x2="50%" y2="100%">
          <stop offset="0%" stopColor="#10B981" stopOpacity="0" />
          <stop offset="100%" stopColor="#38BDF8" stopOpacity="0.42" />
        </linearGradient>

        {/* Top-left specular glint */}
        <radialGradient id="dwMascotSpec" cx="32%" cy="28%" r="28%">
          <stop offset="0%" stopColor="#FFFFFF" stopOpacity="0.78" />
          <stop offset="100%" stopColor="#FFFFFF" stopOpacity="0" />
        </radialGradient>

        {/* Outer rim stroke */}
        <linearGradient id="dwMascotRim" x1="50%" y1="0%" x2="50%" y2="100%">
          <stop offset="0%" stopColor="#FFFFFF" stopOpacity="0.85" />
          <stop offset="50%" stopColor="#FFFFFF" stopOpacity="0.12" />
          <stop offset="100%" stopColor="#38BDF8" stopOpacity="0.55" />
        </linearGradient>

        <clipPath id="dwMascotClip">
          <path d="M50 18C61.5 18 70.2 24.1 73.1 33.4C81.8 35.6 88 43.2 88 52.6C88 64.2 78.6 73.5 66.8 73.5H33.2C20.9 73.5 11.5 64 11.5 52.4C11.5 42.3 18.8 34 28.4 32.1C31.7 23.7 40.1 18 50 18Z" />
        </clipPath>
      </defs>

      {/* Soft ground shadow */}
      <ellipse cx="50" cy="83" rx="26" ry="5" fill="#10B981" fillOpacity="0.16" />

      {/* Main cloud silhouette (clipped lighting layers) */}
      <g clipPath="url(#dwMascotClip)">
        <path
          d="M50 18C61.5 18 70.2 24.1 73.1 33.4C81.8 35.6 88 43.2 88 52.6C88 64.2 78.6 73.5 66.8 73.5H33.2C20.9 73.5 11.5 64 11.5 52.4C11.5 42.3 18.8 34 28.4 32.1C31.7 23.7 40.1 18 50 18Z"
          fill="url(#dwMascotBody)"
        />
        <rect x="0" y="42" width="100" height="40" fill="url(#dwMascotGlow)" />
        <ellipse cx="32" cy="30" rx="22" ry="18" fill="url(#dwMascotSpec)" />
      </g>

      {/* Crisp rim stroke */}
      <path
        d="M50 18C61.5 18 70.2 24.1 73.1 33.4C81.8 35.6 88 43.2 88 52.6C88 64.2 78.6 73.5 66.8 73.5H33.2C20.9 73.5 11.5 64 11.5 52.4C11.5 42.3 18.8 34 28.4 32.1C31.7 23.7 40.1 18 50 18Z"
        stroke="url(#dwMascotRim)"
        strokeWidth="1.8"
      />

      {/* Expressive 3D eyes */}
      {isJoy ? (
        <g stroke="#14161D" strokeWidth="4.2" strokeLinecap="round" fill="none">
          <path d="M35.5 52.5C37.2 46.5 42.8 46.5 44.5 52.5" />
          <path d="M55.5 52.5C57.2 46.5 62.8 46.5 64.5 52.5" />
        </g>
      ) : (
        <g fill="#14161D">
          <rect
            x="36"
            y={isSleepy ? 49 : isFocused ? 46 : 42.5}
            width="8.5"
            height={isSleepy ? 4.5 : isFocused ? 10 : 15}
            rx="4.25"
            style={{ transition: "y 220ms cubic-bezier(0.22, 1, 0.36, 1), height 220ms cubic-bezier(0.22, 1, 0.36, 1)" }}
          />
          <rect
            x="55.5"
            y={isSleepy ? 49 : isFocused ? 46 : 42.5}
            width="8.5"
            height={isSleepy ? 4.5 : isFocused ? 10 : 15}
            rx="4.25"
            style={{ transition: "y 220ms cubic-bezier(0.22, 1, 0.36, 1), height 220ms cubic-bezier(0.22, 1, 0.36, 1)" }}
          />
        </g>
      )}
    </motion.svg>
  )
}
