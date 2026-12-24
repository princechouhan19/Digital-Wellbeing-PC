<div align="center">

<img src="assets/icons/app_logo.png" alt="Digital Wellbeing Logo" width="120" style="border-radius: 24px;" />

# Digital Wellbeing for Windows

### A calmer relationship with your PC.

Digital Wellbeing tracks your screen time, protects your attention, and filters the web — all locally, with an Apple-grade interface inspired by macOS Sequoia.

[![Release](https://img.shields.io/badge/Release-v4.5.0-0A84FF.svg?style=flat-square)](https://github.com/princechouhan19/Digital-Wellbeing-PC/releases)
[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.13-30D158.svg?style=flat-square)](https://www.python.org/)
[![GUI](https://img.shields.io/badge/GUI-PySide6%20%28Qt%29-BF5AF2.svg?style=flat-square)](https://www.qt.io/)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011%20x64-007AFF.svg?style=flat-square)](https://www.microsoft.com/windows)
[![Privacy](https://img.shields.io/badge/Privacy-100%25%20Local--First-30D158.svg?style=flat-square)](PRIVACY.md)
[![License](https://img.shields.io/badge/License-MIT-FF9F0A.svg?style=flat-square)](LICENSE)

[**Download Installer (v4.5.0)**](https://digitalwellbeing.vercel.app) • [**User Guide**](docs/USER_GUIDE.md) • [**Architecture**](docs/ARCHITECTURE.md) • [**Roadmap**](ROADMAP.md) • [**Contributing**](CONTRIBUTING.md) • [**Website**](https://digitalwellbeing.vercel.app)

</div>

---

## Overview

Digital Wellbeing helps you understand and reclaim your computer time. It monitors active windows, user idle periods, and daily/weekly/monthly application usage — transforming raw data into actionable boundaries: **Focus sessions**, **daily app limits**, **website blocking**, and **system-wide adult content filtering**.

Tracking runs quietly in the background with negligible CPU footprint; the **Aurora interface** is ready whenever you need insight or focus.

> **100% Local-First:** No user account, no cloud telemetry, no analytics tracking. All data is persisted strictly to a local SQLite database on your machine.

---

## Screenshots & Interface Showcase

### Desktop Dynamic Notch (`v4.5.0` Isle Engine)

| Music Player | Synced Lyrics & Color Wash |
| :---: | :---: |
| <img src="docs/screenshots/notch-music.png" alt="Dynamic Notch Music" width="100%" /> | <img src="docs/screenshots/notch-lyrics.png" alt="Dynamic Notch Lyrics" width="100%" /> |
| *Spring-animated OLED/Glass notch with album art, seekbar & monochrome SVG icons* | *12×12 dominant album-art wash gradient with synced scrolling lyrics* |

| Focus Timer Ring | Reminders & Tasks |
| :---: | :---: |
| <img src="docs/screenshots/notch-timer.png" alt="Dynamic Notch Timer" width="100%" /> | <img src="docs/screenshots/notch-reminders.png" alt="Dynamic Notch Reminders" width="100%" /> |
| *104×104 countdown ring synced with FocusManager, Work/Break steppers & Pause* | *Interactive check rings synced with Smart Tasks* |

| Calendar & Agenda | Screen Time & Devices |
| :---: | :---: |
| <img src="docs/screenshots/notch-calendar.png" alt="Dynamic Notch Calendar" width="100%" /> | <img src="docs/screenshots/notch-devices.png" alt="Dynamic Notch Devices" width="100%" /> |
| *Month grid with today highlight & daily agenda* | *Connected Bluetooth & battery cards with dual-tone battery indicator* |

| App Usage Strip | Charging Pill |
| :---: | :---: |
| <img src="docs/screenshots/notch-apps.png" alt="Dynamic Notch Apps" width="100%" /> | <img src="docs/screenshots/notch-charging.png" alt="Dynamic Notch Charging Pill" width="100%" /> |
| *Today / 7 days / 30 days screen-time bars* | *Compact charging alert pill with animated ring & percentage* |

| Closed Bar & Procedural Companion Mascot |
| :---: |
| <img src="docs/screenshots/notch-closed.png" alt="Dynamic Notch Closed Mascot" width="420" /> |
| *0% idle CPU auto-sleeping 60Hz loop with procedural 3D gaze-tracked companion mascot* |

---

### Dashboard & Focus Cockpit

| Dashboard (Dark Mode) | Focus Mode & Attention Blocker |
| :---: | :---: |
| <img src="docs/screenshots/home-dark.png" alt="Dark Mode Dashboard" width="100%" /> | <img src="docs/screenshots/focus-dark.png" alt="Focus Mode" width="100%" /> |
| *Daily screen time, top applications, categories & quick focus controls* | *Allowlist presets, process locking & hosts-based website blocking* |

---

### Usage, Websites & Deep Analytics

| Usage & Hourly Activity | Websites Tracker |
| :---: | :---: |
| <img src="docs/screenshots/usage-dark.png" alt="Usage & Hourly Activity" width="100%" /> | <img src="docs/screenshots/websites-dark.png" alt="Websites Tracker" width="100%" /> |
| *Hourly active distribution & daily app breakdown* | *Domain-level browser tracking with historical navigation* |

| Insights & Trends | Session History |
| :---: | :---: |
| <img src="docs/screenshots/insights-dark.png" alt="Insights" width="100%" /> | <img src="docs/screenshots/history-dark.png" alt="Session History" width="100%" /> |
| *Weekly, monthly & yearly analytics and category insights* | *Chronological activity log across apps and dates* |

---

### Smart Tasks, Timers & Boundaries

| Smart Tasks & Routines | App Timer Quotas |
| :---: | :---: |
| <img src="docs/screenshots/tasks-dark.png" alt="Smart Tasks" width="100%" /> | <img src="docs/screenshots/app-timer-dark.png" alt="App Timer" width="100%" /> |
| *Scheduled routines linked directly to Focus & the Dynamic Notch* | *Per-app daily limits with automatic enforcement* |

| App Locker & Windows Hello | SleepGuard Bedtime Protection |
| :---: | :---: |
| <img src="docs/screenshots/app-locker-dark.png" alt="App Locker" width="100%" /> | <img src="docs/screenshots/sleepguard-dark.png" alt="SleepGuard" width="100%" /> |
| *Biometric / PIN protection for sensitive applications* | *Smart inactivity detection with media-aware bedtime protection* |

---

### Settings & Themes

| Dark Mode Settings | Light Mode Dashboard |
| :---: | :---: |
| <img src="docs/screenshots/settings-dark.png" alt="Settings" width="100%" /> | <img src="docs/screenshots/home-light.png" alt="Light Mode Dashboard" width="100%" /> |
| *Categorized preferences, privacy controls & in-app updates* | *Full Light & Dark theme parity across every view* |

---

## Key Features

### 1. Smart Routine & Task Management
- **Strict Time Window Scheduling**: Set exact start and end times (e.g. 5:50 PM to 7:00 PM Gym) with automatic duration calculation and midnight-crossing support.
- **Weekly Schedule & Routine Matrix**: Configure recurring days (`M`, `T`, `W`, `T`, `F`, `S`, `S`) with custom day-specific notes (e.g. Monday Chest+Biceps, Tuesday Back+Triceps) and presets (Gym, College, Deep Work, Sleep).
- **Apple Design System Task Analytics**:
  - `DailyActivityRingWidget`: Multi-layer activity completion rings for daily productivity visualization.
  - `MonthlyTrendLineGraphWidget`: Smooth cubic Bézier spline line chart charting 30-day task completion velocity.
  - `WaterIntakeWidget`: Interactive daily hydration tracker with 500 mL and 1,000 mL quick checkpoints.
- **Visual Process Selector**: Choose target applications directly from running system processes or presets (`VS Code`, `Chrome`, `Spotify`) via `ProcessPickerDialog` without manual typing.
- **Process-Linked Time Calibration**: Measures real active foreground seconds inside linked applications against planned durations, with direct one-click Focus mode engagement.

### 2. Ambient Desktop Dynamic Notch (Nectar & Apple-Inspired)
- **Fluid Screen-Edge Pill**: A floating pill (`260x32px`) rests seamlessly at the top edge of your primary screen with spring expand-on-hover (`440x200px`) using Apple-style spring animations.
- **WASAPI Audio Peak Spectrum Visualizer**: Real-time soundbar spectrum analyzer driven by Windows WASAPI audio stream peaks, synchronized with music and video dynamics.
- **Apple HIG Battery Widget**: Vector battery glyph with precise charging bolt indicator and percentage.
- **Live Focus & Task Synchronization**: Full bi-directional sync with Smart Tasks — select tasks, start focus sessions, and complete items directly from the desktop notch.
- **Unobtrusive Media Awareness**: Automatically passes mouse events and hides during fullscreen video playback and games.

### 3. Intelligent SleepGuard with Media & Lecture Awareness
- **Hero Card Redesign**: Complete UI visual overhaul with semantic status indicators, circadian warmth controls, and instant safety test modals.
- **Media Player & Video Detection**: Avoids false-positive sleep triggers while enjoying movies or videos in VLC, MPV, MPC, PotPlayer, Plex, or streaming platforms (YouTube, Netflix, Prime Video).
- **Lecture & Study Protection**: Detects online lectures (Coursera, edX, Udemy, Khan Academy), PDF viewers (Acrobat, Sumatra), and note-taking suites (OneNote, Obsidian, Notion) so study sessions are never interrupted.
- **Circadian Display Warm-Up**: Reversible per-monitor gamma ramps shift color temperature toward warm targets before bedtime.

### 4. Parental Controls & Doomscrolling Guard
- **Anti-Doomscrolling Shield**: One-click toggles block addicting short-form feeds including YouTube Shorts (`youtube.com/shorts`), Instagram Reels (`instagram.com/reels`), and TikTok.
- **Battle Royale & Gaming Blocker**: Restrict high-distraction games including Free Fire, PUBG, BGMI, Valorant, CS2, Fortnite, and Roblox.
- **Custom Content Blocker**: Easily blacklist arbitrary distracting domains, games, or keywords.
- **Productivity Defaults**: Enforce daily screen time targets and automatically engage Focus on system startup.

### 5. Interactive Period Insights & Historical Navigation
- **Interactive Period Analytics**: Switch smoothly between Weekly, Monthly, and Yearly aggregates with automatic period-over-period comparisons (`VS PREVIOUS PERIOD`, `PEAK DAY`, and productivity trend scores).
- **Historical Date Browsing**: Intuitive `‹` `[Date]` `›` calendar controls on both the **Activity** and **Websites** pages enable easy retrospective analysis of past days.

### 6. Clean Session Diagnostics & Dev Logs
- **Professional System Diagnostics**: Overhauled Dev Logs page into a clean "Session Logs" surface displaying live WinEvent hook latency, wakeup events, database flush ticks, and memory metrics.
- **Strict Copywriting**: Zero emojis and concise technical diagnostics for clean operational debugging.

### 7. Aurora Design System
- Built to Apple Human Interface Guidelines (HIG) standards: SF-metric typography (bundled Inter & Inter Display), refined materials, fluid spring animations, and Apple system color tokens (`#0A84FF` / `#007AFF`).
- Seamless support for Dark Mode, Light Mode, and automatic Windows System appearance matching.
- Haptics-lite sound feedback utilizing native Windows system audio cues.

### 8. Intelligent Screen Time Tracking
- Real-time foreground application tracking (process binary, path, and window title) driven by `SetWinEventHook` foreground/title notifications instead of a 500 ms polling loop.
- Wraparound-safe idle detection via `GetLastInputInfo`.
- Cached UI Automation fallback for active browser tab domain extraction across **Chrome**, **Edge**, **Brave**, **Firefox**, **Opera**, and **Vivaldi**.
- Crash-safe 30-second heartbeat database synchronization ensuring zero data loss.
- Detection of native Win32 power management events (Lock, Unlock, Sleep, Resume, Shutdown).
- Lazy Qt page construction keeps cold startup around 0.2 s; see [`docs/PERFORMANCE.md`](docs/PERFORMANCE.md) for measured numbers.

### 9. SafeBrowse Content Shield
- System-wide adult content filter blocking over 100,000+ adult and malicious domains at the DNS resolution layer.
- Powered by open-source, community-curated blocklists (**StevenBlack/hosts**, MIT License).
- Ships with an offline seed list enabling immediate filtering from first launch.
- Automatic weekly background synchronization with dedicated, atomic hosts-file management (`# DW-SAFEBROWSE`).
- **Zero packet sniffing or local VPNs:** Functions safely in every browser, normal and private/incognito windows alike.

### 10. Focus Mode & Distraction Blocker
- Curated presets: *Study*, *Work*, *Movie*, *Deep Focus*, and *Custom*, with modernized pill-rounded action buttons (`999px`).
- Strict **Allowlist Mode** (only approved applications run) or **Blocklist Mode** (restricts distracting apps).
- **Granular sub-path rules** — block `youtube.com/shorts` or `reddit.com/r/all` while allowing `reddit.com/r/programming`.
- **Recurring Focus schedules** — weekday/time/mode blocks auto-start, and join the remaining block if you open the app late.
- **Session recap** — after every session see blocked interruptions, fragmentation vs. your baseline, and the best next focus window.
- **Strict Lockout**: optional non-cancelable sessions with a persisted deadline and emergency exit cooldown.

### 11. Attention Quality & Flow Analytics
- **Focus Fragmentation Index** — switches per active hour charted across the day.
- **Flow Continuity Tracker** — highlights sustained 45+ minute productive runs in programming, writing, and study tools.
- **Weekly attention report** — 7×24 heatmap, flow streaks, best/worst hours, CSV/PDF export, and clipboard summary.
- **Real-time nudge** — after 12 switches in 30 minutes, a one-click 10-minute Focus reset appears.
- **Command palette** — `Ctrl+K` for navigation, Focus starts, rules, schedules, and the weekly report.

### 12. App Locker with Windows Hello
- Protect sensitive applications behind biometric authentication.
- Direct integration with native Windows Hello via WinRT (`UserConsentVerifier`) for instant facial or fingerprint unlock.
- Salted PBKDF2 / SHA-256 local PIN fallback when biometric hardware is unavailable.
- Configurable authentication frequencies: *Every Launch*, *5 Minutes*, *15 Minutes*, or *Until Application Closes*.

### 13. Unified App & Website Timers
- Configure daily usage quotas for specific software or web domains.
- Non-intrusive toast notifications when approaching limits (80% warning threshold).
- Graceful countdown dialogs and hard lockouts when daily time expires.

---

## Architecture Overview

Digital Wellbeing follows a clean, decoupled architecture:

```mermaid
flowchart TD
    subgraph UI ["Aurora UI Layer (PySide6)"]
        MW["MainWindow & Sidebar (13 Pages)"]
        NOTCH["Ambient Desktop Notch (Nectar Dynamic Island)"]
        OB["Onboarding Flow (5 Steps)"]
        DS["Aurora Design System & Theme Engine"]
        CW["Custom Widgets & PyQtGraph"]
    end

    subgraph CoreEngine ["Tracking & Protection Core"]
        TM["TrackingManager (Daemon Thread)"]
        FT["ForegroundTracker (Win32)"]
        IT["IdleTracker (GetLastInputInfo)"]
        BT["BrowserDomainTracker (UI Automation)"]
        FM["FocusManager (Session Enforcement)"]
        AL["AppLocker (Biometric / PIN Guard)"]
        CB["SafeBrowse Content Shield"]
        SG["SleepGuard (Burnout / Inactivity)"]
    end

    subgraph Security ["Security & OS Subsystems"]
        WH["Windows Hello (WinRT Biometrics)"]
        EH["Elevated Helper (One-Shot UAC Helper)"]
        HOSTS["Windows hosts File\n(C:\\Windows\\...\\hosts)"]
        NOTIF["Windows Toast Subsystem (WinRT)"]
    end

    subgraph Persistence ["Data & Local Storage"]
        REPO["Repository & Transactions"]
        DB[("SQLite Database (WAL Mode)\ndigital_wellbeing.db")]
        SETTINGS["SettingsManager (JSON Config)"]
    end

    MW --> TM
    MW --> FM
    MW --> AL
    MW --> CB
    MW --> REPO

    TM --> FT
    TM --> IT
    TM --> BT
    TM --> SG
    TM --> REPO

    FM --> EH
    CB --> EH
    EH --> HOSTS
    AL --> WH

    REPO --> DB
    TM --> NOTIF
    FM --> NOTIF
```

For full architectural details, consult the [Architecture Documentation](docs/ARCHITECTURE.md).

---

## Installation

### Standard Windows Installer (Recommended)
Download and run the installer from the [Releases page](https://digitalwellbeing.vercel.app):
```text
DigitalWellbeingSetup-4.5.0.exe
```

### Running from Source

#### Prerequisites
- Windows 10 (version 1809+) or Windows 11 (64-bit)
- Python 3.11, 3.12, or 3.13 (64-bit)
- Git for Windows

```powershell
# 1. Clone the repository
git clone https://github.com/princechouhan19/Digital-Wellbeing-PC.git
cd digital-wellbeing

# 2. Create and activate a virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt
```

---

## Running the Application

### 1. Interactive GUI
Launch the main desktop application:
```powershell
python main.py
```

### 2. Minimized to System Tray
Launch directly to the system notification area (ideal for startup / Task Scheduler):
```powershell
python main.py --background
```

### 3. Headless Tracking Service
Run tracking in the background with zero GUI memory overhead (~15–25 MB RAM):
```powershell
python main.py --service
```

### 4. Elevated Helper
Perform privileged hosts operations via User Account Control (UAC):
```powershell
python main.py --elevated-helper --action focus-apply --domains "reddit.com,youtube.com"
```

For full details on CLI flags, see the [CLI Reference](docs/CLI_REFERENCE.md).

---

## Building from Source

Digital Wellbeing provides an automated build script (`build.py`):

```powershell
# Compiles PyInstaller binary and generates Inno Setup installer
python build.py
```

To build standalone binaries manually with PyInstaller:
```powershell
pyinstaller digital_wellbeing.spec --clean --noconfirm
```
The output will be generated at `dist/DigitalWellbeing/DigitalWellbeing.exe`.

---

## Project Structure

```
digital-wellbeing/
├── main.py                      # Application entry point (GUI, service, UAC helper)
├── core/                        # Global constants, versioning, logger
│   ├── constants.py             # Enums, Apple system color tokens, timing constants
│   ├── logger.py                # Rotating logger
│   └── version.py               # Version accessor
├── database/                    # SQLite local persistence engine
│   ├── schema.py                # Table schemas and DDL migrations
│   ├── models.py                # Dataclasses and models
│   └── repository.py            # SQLite WAL mode repository, transactions, queries
├── tracker/                     # Screen time, foreground, and session monitoring
│   ├── foreground.py            # Win32 foreground window & process tracker
│   ├── idle.py                  # User idle detection via GetLastInputInfo
│   ├── browser_domain.py        # Active browser tab domain extraction (UI Automation)
│   ├── categorizer.py           # Process-to-category classification engine
│   ├── media_awareness.py       # Active video player, lecture & note application detector
│   ├── sleepguard.py            # Inactivity and late-night rest detector
│   └── manager.py               # Background TrackingManager coordinator thread
├── protection/                  # Focus, limits, SafeBrowse, and access control
│   ├── focus_manager.py         # Focus session management and allowlist/blocklist rules
│   ├── content_guard.py         # Doomscrolling & gaming content blocker
│   ├── app_locker.py            # Biometric & PIN app protection guard
│   ├── content_blocker.py       # SafeBrowse adult content hosts manager
│   ├── windows_hello.py         # WinRT UserConsentVerifier biometric integration
│   ├── pin.py                   # Salted PBKDF2 PIN hashing and verification
│   ├── website_blocker.py       # Focus website hosts file blocker
│   └── elevated_helper.py       # One-shot privileged helper for UAC operations
├── analytics/                   # Aggregation and analytics engine
│   └── engine.py                # Screen time computation, trends, daily stats
├── ui/                          # Aurora Apple-grade PySide6 graphical interface
│   ├── app.py                   # DigitalWellbeingApp lifecycle & QApplication wrapper
│   ├── main_window.py           # Main window chrome, sidebar, and layout
│   ├── design_system.py         # Aurora design system tokens, fonts, and metrics
│   ├── theme.py                 # Dynamic dark/light QSS stylesheets
│   ├── onboarding.py            # 5-step interactive onboarding experience
│   ├── pages/                   # 13 application pages (Dashboard, Tasks, Focus, etc.)
│   └── widgets/                 # Reusable Aurora widgets (Ambient Notch, Rings, Cards)
├── notifications/               # Native Windows toast notifications
│   └── notifier.py              # WinRT / Windows toast notification dispatcher
└── utils/                       # System helpers, autostart, updater, elevation
    ├── elevation.py             # UAC elevation launcher (ShellExecuteEx)
    ├── autostart.py             # Windows Registry Run key manager
    ├── updater.py               # GitHub Releases auto-update checker & SHA-256 verifier
    └── csv_exporter.py          # CSV activity history export
```

---

## Documentation Index

- 📘 [**User Guide**](docs/USER_GUIDE.md): Complete end-user manual for all features and settings.
- 📐 [**Architecture Guide**](docs/ARCHITECTURE.md): Deep dive into subsystems, threading, and data models.
- 🛠️ [**Developer Guide**](docs/DEVELOPER_GUIDE.md): Development setup, coding guidelines, and testing.
- 💻 [**CLI Reference**](docs/CLI_REFERENCE.md): Command line flags and headless service documentation.
- 🔍 [**Troubleshooting**](docs/TROUBLESHOOTING.md): Solutions for permissions, antivirus false positives, and Windows Hello.
- 🔒 [**Security Policy**](SECURITY.md): Vulnerability reporting, threat modeling, and defense-in-depth principles.
- 🛡️ [**Privacy Policy**](PRIVACY.md): Detailed local-first data guarantees and privacy architecture.
- ⚖️ [**Legal Notices**](LEGAL.md): Third-party software licenses, trademarks, and disclaimers.
- 🤝 [**Contributing Guidelines**](CONTRIBUTING.md): How to contribute, report bugs, and propose features.
- 📜 [**Code of Conduct**](CODE_OF_CONDUCT.md): Community standards and enforcement pledge.
- 🗺️ [**Product Roadmap**](ROADMAP.md): Upcoming features, Connect with Phone, and engine optimizations.

---

## Browser Extension

The companion Manifest V3 browser extension is located at [`assets/browser_extension/`](assets/browser_extension/manifest.json). Load it as an unpacked extension in Chrome/Edge/Brave to enable sub-path Focus rules, feed shielding, and YouTube keyword overlay blocking synced from the desktop app's Content Guard blocklist.

---

## Security & Privacy Guarantee

- **Zero Cloud Storage:** Everything is stored locally in `%LOCALAPPDATA%\DigitalWellbeing\digital_wellbeing.db`.
- **Zero Telemetry by Default:** Telemetry is strictly opt-in and disabled by default.
- **Biometric Security:** Biometric credentials are authenticated entirely by the Windows OS; no biometric data ever touches application memory.
- **Atomic Hosts Updates:** All hosts updates create an atomic backup (`hosts.dw.bak`) before modification and are restored cleanly upon exit or uninstallation.

---

## License

Digital Wellbeing for Windows is open-source software licensed under the **[MIT License](LICENSE)**.

```
Copyright (c) 2026 Prince Chouhan and Digital Wellbeing Contributors
```
