# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [4.6.2] — 2026-12-25

### Changed
- **Shared Visual Layer Redesign**:
  - Refined shared buttons, inputs, tabs, cards, and disabled states in `ui/theme.py`.
  - Made page styling consistent across routed pages and prevented duplicate style appending on theme changes in `ui/primitives.py`.
  - Routed Notch common icons through the shared Feather-style SVG family in `ui/icons.py` and `ui/widgets/notch/icons.py`.
  - Updated `designsystem.md` to match the icon implementation.

## [4.6.1] — 2026-12-25

### Changed
- **Liquid Glass Redesign**: Updated UI surfaces with liquid glass styling.

## [4.6.0] — 2026-12-25

### Changed
- **Settings Page UI Redesign** (`ui/pages/settings.py`): Redesigned the Settings page to follow `designsystem.md` with a clearer page header, a contained category rail, calmer selection styling, and consistent card spacing, radii, and typography while preserving all 10 categories and existing controls.

## [4.5.7] — 2026-12-25

### Fixed
- **Settings Page Opening** (`ui/pages/settings.py`):
  - Fixed a bug preventing the Settings page from opening.

## [4.5.6] — 2026-12-24

### Fixed
- **Media Session Oscillation & Multi-Timestamp LRC** (`ui/dynamic_island/media_monitor.py`):
  - Keeps the currently playing session locked while it reports `Playing`, switching only when Windows reports newer playback activity from another session so old and new tracks never alternate every second.
  - Improved LRC parsing for lines with multiple timestamps while preserving plain-lyrics fallback via LRCLIB.

## [4.5.5] — 2026-12-24

### Fixed
- **Freshest Media Session Selection** (`ui/dynamic_island/media_monitor.py`):
  - Prefers Windows' current media session and selects the freshest timeline when choosing among multiple active sessions so stale YouTube tabs don't win.
- **Thread-Safe Weather Picker** (`ui/dynamic_island/weather_monitor.py`, `ui/pages/settings.py`):
  - Moved country, state, city, and coordinate lookups onto Qt workers and scoped city geocoding with selected state and country (with source links under the picker).

## [4.5.4] — 2026-12-24

### Fixed
- **Packaged EXE WinRT Media Sync** (`requirements.txt`, `digital_wellbeing.spec`):
  - Added the split WinRT Media Control & Storage Streams packages to `requirements.txt` and added WinRT foundation hidden imports to `digital_wellbeing.spec` so packaged builds sync YouTube & Spotify metadata, cover art, progress, and lyrics reliably.

### Added
- **3-Level World Weather Location Picker** (`ui/dynamic_island/weather_monitor.py`, `ui/pages/settings.py`):
  - Added cascading **Country → State → City** dropdowns in Settings covering all countries, states, and cities worldwide, resolving coordinates cleanly and updating the live Dynamic Notch Weather page.

## [4.5.3] — 2026-12-24

### Fixed
- **Live YouTube Media Sync in Dynamic Notch** (`ui/widgets/notch/island.py`):
  - Fixed PySide6 cross-thread signal marshalling by replacing `*args` with explicit `@Slot(str, str, str, str, bytes, float, float)` and `@Slot(list)` signatures on `_on_media_updated` and `_on_lyrics_list_updated`, so YouTube cover art, song name, artist, live progress bar, and synced lyrics update reliably.
  - Added clean shutdown of `MediaMonitor`, `NotificationMonitor`, and `WeatherMonitor` in `closeEvent()`.

### Added
- **What's New Release Notes in Settings → About & Updates** (`ui/pages/settings.py`, `ui/app.py`):
  - Displays the incoming version's release notes directly inside the update card whenever a new version is available.
- **Notch Weather City Dropdown & State Lookup** (`ui/dynamic_island/weather_monitor.py`, `ui/pages/settings.py`):
  - Added a 24-city preset dropdown (including Jaipur, Jodhpur, Udaipur, Kota, Ajmer, Bikaner, Alwar, Bhilwara, Sikar, Bharatpur) so users aren't misrouted by ISP gateways, plus state-to-capital lookup (`"Rajasthan"` → `Jaipur, Rajasthan`).
- **12-Hour / 24-Hour Clock Setting** (`ui/pages/settings.py`, `ui/widgets/notch/island.py`, `ui/widgets/notch/pages.py`):
  - Added **Use 24-Hour Clock** toggle to switch the Dynamic Notch between `9:05 PM` and `21:05` live.

## [4.5.2] — 2026-12-24

### Added
- **Dynamic Notch Weather Page** (`ui/dynamic_island/weather_monitor.py`, `ui/widgets/notch/pages.py`, `ui/widgets/notch/island.py`):
  - Added a dedicated **Weather** tab inside the Dynamic Notch with current temperature, feels like, humidity, wind speed, custom monochrome vector weather glyphs, and a 5-hour forecast strip.
  - Powered by free, no-key APIs (**Open-Meteo** for weather & geocoding; `ipwho.is` / `get.geojs.io` for one-click location detection).
  - Remembers user-chosen location or city in `SettingsManager` and refreshes automatically every 30 minutes.

### Fixed
- **YouTube / Browser GSMTC Media Sync** (`ui/dynamic_island/media_monitor.py`):
  - Scans all active GSMTC sessions and prioritizes actively playing tabs (`status == 4`) instead of relying on stale `get_current_session()`.
  - Added a `1.0s` polling fallback for Chromium YouTube SPAs that skip property-change callbacks.
  - Replaced `DataReader.read_buffer()` with the reliable `Buffer` + `InputStreamOptions.READ_AHEAD` + `DataReader.from_buffer()` thumbnail reader with per-track caching.
  - Added live UTC drift correction for smooth, accurate playback position and synced lyrics.
  - Added transparent `winrt` / `winsdk` import fallback and stale-fetch race protection.

## [4.5.1] — 2026-12-24

### Fixed
- **Notch YouTube Music, Cover Art, Progress & Lyrics** (`ui/dynamic_island/media_monitor.py`, `ui/widgets/notch/island.py`):
  - Fixed `MediaMonitor`'s 7-tuple media signal unpacking so YouTube / browser track title, artist, album art thumbnail, and progress bar update reliably.
  - Added smooth frame-based playback progress advancement while playing.
  - Added YouTube title/artist normalization and `lrclib.net/api/search` fallback for synced (and plain-text) lyrics.
- **Notch Apps Panel Icons & Times** (`ui/widgets/notch/island.py`, `ui/widgets/notch/pages.py`):
  - Fixed `total_s` column key mismatch so real app usage durations display properly.
  - Hooked `AppIconProvider` into the Notch Apps panel to render real cached Windows app icons.

### Added
- **In-App Dynamic Notch Settings** (`ui/pages/settings.py`, `settings/manager.py`):
  - Added live settings for **Glass / OLED Black**, **Floating Pill Mode**, **Show Companion Mascot**, **Mascot Shape**, and **Mascot Color**.
- **Website Technical Swiss Redesign & Interactive Scroll Scale** (`website/`):
  - Redesigned the landing page in a clean Technical Swiss grid with clear, user-friendly copy.
  - Added an interactive right-edge ruler/vernier scale scrollbar, auto-advancing Notch slideshow, and fixed SVG companion eyes & light-mode theme contrast.

## [4.5.0] — 2026-12-24

### Added
- **Isle-Translated Dynamic Notch UI** (`ui/widgets/notch/`, `assets/notch_icons/`):
  - Rebuilt `AmbientNotch` from scratch as a modular, high-craft Python/PySide6 translation of `zickrian/isle` with exact quarter-circle concave ear/shoulder notch and floating pill silhouettes.
  - Added symplectic Euler spring physics (`stiffness=155`, `damping=25`, sub-stepped at `1/240s`), interruptible `ViewTransition` cross-fades/slides, and a single auto-sleeping 60Hz animation timer (`0%` idle CPU).
  - Added 56 crisp monochrome SVG icons tinted dynamically via `QSvgRenderer` with caching.
  - Added full panel suite: **Music & Lyrics** (with `12×12` dominant album-art color wash), **Notifications**, **Timer / Focus**, **Reminders**, **Shelf** (Clipboard & Files drop tray), **Calendar**, **Apps / Screen Time**, **Devices**, and compact **Charging / Notification pills**.
  - Added procedural companion **BotMascot** (`mascot.py`) with 8 morphing body shapes, 11 preset colors, 3D gaze-tracked eyes, radial/specular lighting, blinking, breathing, and gestures (`nod`, `shake`, `hop`).
  - Right-click menu to toggle **Glass / OLED Black**, **Docked Notch / Floating Pill**, **Mascot Shape**, and **Mascot Color**.

### Improved
- **Installer Setup Wizard UX** (`installer/installer_app.py`):
  - Modernized the dark setup wizard with a structured numbered/check step rail, smooth fade transitions between steps, feature cards with accent icon badges, clickable option cards for shortcuts and autostart, live percentage readout on the install progress bar, and an upgraded `UpdateWindow` card.
  - Fixed a duplicate `InstallWorker.start()` call that could trigger double-connect warnings during installation.

## [4.4.6] — 2026-12-08

### Added
- **YouTube Keyword Overlay & Click Blocker** (`protection/focus_manager.py`, `assets/browser_extension/`):
  - Wired `ContentGuard` custom blocklist keywords into the `/v1/rules` loopback bridge endpoint (`content_guard_enabled`, `blocked_keywords`).
  - Added `content/youtube_keyword_blocker.js` to the companion Manifest V3 browser extension to overlay blocked YouTube video cards and prevent clicks on matching keywords.

### Improved
- **Website Accessibility, Motion & Performance** (`website/`):
  - Added `:focus-visible` ring styling, `prefers-reduced-motion` support (`MotionConfig reducedMotion="user"` and CSS media queries), and proper ARIA tab/pressed semantics.
  - Added `next/dynamic` lazy loading for `SoftwareDemo` and `CapabilitiesCanvas`, staggered hero entrance, and consistent section container edges.

## [4.4.5] — 2026-11-02

### Added
- **Apple Liquid Glass Aesthetic** (`ui/styles/focus.py`, `ui/widgets/focus_timer.py`, `settings/manager.py`, `ui/pages/settings.py`):
  - Researched Apple VisionOS and macOS Sequoia Liquid Glass design system principles: frosted translucency (`rgba(24, 24, 30, 0.78)`), optical refraction, specular highlights (`border-top: 1px solid rgba(255, 255, 255, 0.28)`), and physical functional layering.
  - Implemented authentic Apple Liquid Glass styling on the Focus Page (`ui/widgets/focus_timer.py` and `ui/styles/focus.py`):
    - Frosted glass cards with dual-layer specular edge lighting and drop shadows.
    - Glass capsule pill selectors for focus modes with ambient neon glow.
    - Tactile glass buttons with subtle optical luminescence and top specular reflection.
    - Apple Focus Ring countdown dial with radial glass lens fill, specular reflection sheen, and vibrant neon gradient stroke.
  - Added "Liquid Glass Aesthetic" toggle switch under Personalization / Appearance in the Settings page (`SettingsManager.liquid_glass_enabled`), allowing users to toggle between Liquid Glass and the classic solid dark/light design system.

### Fixed
- **Smart Task Dialog Horizontal Overflow & Clipping** (`ui/pages/tasks.py`):
  - Fixed horizontal clipping in `TaskEditDialog` where Category and Duration were cut off and Saturday/Sunday were pushed off-screen.
  - Constrained `_quick_apps_combo` with `AdjustToMinimumContentsLengthWithIcon` and text elision to prevent wide running process names from expanding the scroll viewport.
  - Set compact responsive sizing for Category dropdown (`fixedWidth: 115px`), Start/End times (`85px`), Duration spinbox (`80px`), and 7 repeat day buttons (`min: 32px, max: 76px`).
  - Constrained per-day note input fields to prevent placeholder text from forcing grid expansion.
  - Dialog now fits cleanly within standard screen resolutions (down to 560px width) with zero horizontal clipping.
- **Dynamic Island Desktop Notch Screen Centering & Smooth Expansion** (`ui/widgets/ambient_notch.py`):
  - Anchored Dynamic Island strictly to `QApplication.primaryScreen()` instead of cursor position (`QCursor.pos()`), ensuring the notch stays locked to the physical top-center of the primary monitor across all mouse movements and multi-monitor setups.
  - Added smooth cross-fade transitions via `QGraphicsOpacityEffect` and `QEasingCurve.Type.OutCubic` on expanded feature panels to eliminate sudden size pops when opening/closing the island.

## [4.4.4] — 2026-11-01

### Fixed
- **Dynamic Island Desktop Notch Module Error Fix** (`ui/dynamic_island/weather_monitor.py`, `ui/dynamic_island/media_monitor.py`):
  - Completely replaced all external `requests` dependencies with Python's built-in `urllib.request` and `json` in `weather_monitor.py` and `media_monitor.py`.
  - Fixed `Failed to initialize AmbientNotch: No module named 'requests'` and `Failed to toggle AmbientNotch: No module named 'requests'`, ensuring Dynamic Island launches cleanly out of the box with zero missing dependencies.
  - Added `requests>=2.31.0` to `requirements.txt` for extra environment resilience.
- **Smart Tasks Edit/New Dialog Viewport Fix** (`ui/pages/tasks.py`):
  - Set dynamic responsive dialog dimensions (`min-width: 680px`, `min-height: 640px`, default `700x720px`) with resizable boundaries.
  - Eliminated horizontal and right-edge clipping on high-DPI scaling (125%/150%), ensuring Category dropdown, Start/End times, Duration, all 7 repeat day buttons (`M`, `T`, `W`, `T`, `F`, `S`, `S`), and day-specific notes are fully displayed without truncation.

### Enhanced
- **Seamless 1-Click In-App Updates** (`installer/installer_app.py`, `utils/updater.py`):
  - Built dedicated `UpdateWindow` mini progress card for in-app updates that preserves existing user desktop shortcuts, autostart preferences, database, and configurations without re-prompting.
  - Configured updater to pass `--update --silent /SILENT` so in-app updates perform an instant, silent in-place upgrade and automatic relaunch without cycling through the 5-step fresh install wizard.
  - Enhanced installer welcome screen to detect existing installations and provide an instant 1-click **"Update Now (v4.4.4)"** button that skips license and destination selection.

## [4.4.3] — 2026-11-01

### Fixed
- **Smart Task Dialog UI Cutoff Fix** (`ui/pages/tasks.py`):
  - Fixed horizontal and vertical clipping on task creation and edit modals by expanding dialog dimensions to `640x680px`.
  - Re-architected action buttons into a sticky `#dialog_footer` at the bottom of the dialog outside the scroll container, ensuring `Cancel` and `Save Changes` / `Create Smart Task` are always visible.
  - Set `scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)` and refined vertical scrollbar geometry.
  - Made repeat day buttons (`M`, `T`, `W`, `T`, `F`, `S`, `S`) expanding with compact padding so all 7 days fit cleanly (~75px each) without horizontal overflow or label clipping.
  - Reorganized per-day routine notes matrix into an Apple-style 2-column grid (`QGridLayout`) with Mon–Sat paired and Sunday spanning below, cutting vertical space in half.
- **Dynamic Island Desktop Notch Startup Fix** (`ui/dynamic_island/media_monitor.py`, `requirements.txt`):
  - Fixed startup failure `Failed to initialize AmbientNotch: No module named 'PIL'` by wrapping PIL imports defensively with a PySide6 native `QImage` fallback algorithm for dominant album art accent color extraction.
  - Added `Pillow>=10.0.0` to project requirements for high-performance image processing when available.

## [4.4.2] — 2026-11-01

The **Smart Routines & Apple Activity Rings** release — Strict start/end scheduling, day-specific workout and lecture routines, interactive Apple health-style activity charts, water intake checkpoints, and live Dynamic Island synchronization.

### Added
- **Strict Time Window Scheduling** (`ui/pages/tasks.py`, `database/schema.py`, `database/repository.py`):
  - Added Start Time and End Time fields (`start_time`, `end_time`) with automatic duration calculation and midnight-crossing support.
  - Strict time window toggle allowing flexible or rigid time commitments.
- **Weekly Schedule & Day-Specific Routine Notes** (`ui/pages/tasks.py`, `database/schema.py`):
  - 7-day repeat selector (`M`, `T`, `W`, `T`, `F`, `S`, `S`) with quick preset chips (`Every Day`, `Mon – Fri`, `Mon – Sat`, `Weekends`, `Clear`).
  - Day-specific routine notes matrix stored in JSON (`day_notes_json`) for day-by-day workout splits (e.g. Monday Chest+Biceps, Tuesday Back+Triceps) and daily college lecture topics.
  - Quick routine templates: Gym Session, College Lectures & Labs, Bath & Morning Reset, Deep Work Coding Block, and Sleep Recovery.
- **Apple Design System Task Analytics** (`ui/widgets/apple_task_charts.py`):
  - `DailyActivityRingWidget`: Circular multi-layer completion progress ring showing daily task completion percentage.
  - `MonthlyTrendLineGraphWidget`: Smooth cubic Bézier spline line chart illustrating 30-day task completion velocity.
  - `WaterIntakeWidget`: Interactive daily hydration tracker with 500 mL and 1,000 mL quick-add checkpoints, progress bar, and completion badges.
- **Visual Target Application Picker** (`ui/pages/tasks.py`, `ui/widgets/process_picker.py`):
  - Visual app picker dropdown populated from currently running system processes and common software presets (`Chrome`, `VS Code`, `Spotify`, `Discord`, `Notion`, etc.).
  - Browse dialog integration with `ProcessPickerDialog` to select any executable without manual typing.
- **Live Dynamic Island Task Synchronization** (`ui/dynamic_island/notch.py`, `ui/pages/tasks.py`):
  - Real-time bi-directional sync between database `smart_tasks` and the Desktop Dynamic Island.
  - Desktop Notch task selection combobox displaying pending tasks with direct Start and Complete buttons.

## [4.4.1] — 2026-10-31

The **Dynamic Island Audio & Precision Visualizer** release — Real-time WASAPI soundbar audio spectrum visualizer, Apple HIG battery indicator, and improved screen-edge centering.

### Added
- **WASAPI Audio Peak Visualizer** (`ui/dynamic_island/audio_visualizer.py`):
  - Real-time multi-band soundbar spectrum analyzer driven by Windows WASAPI audio stream peaks.
  - Reactive bouncing bars synchronized with pitch and volume dynamics of currently playing music and video.
- **Apple HIG Battery Widget** (`ui/dynamic_island/battery_widget.py`):
  - Precision battery percentage indicator with custom Apple-style vector battery glyph and active charging bolt icon.
- **Enhanced Desktop Notch Geometry & Overflow Handling** (`ui/dynamic_island/notch.py`):
  - Perfect screen-edge centering on primary display.
  - Smooth marquee scrolling for long song titles and YouTube video names.

## [4.4.0] — 2026-10-29

The **Flow & Dynamic Island** release — Smart To-Do List integration, Nectar-inspired Ambient Desktop Notch, media & lecture awareness in SleepGuard, parental & doomscrolling controls, interactive period insights, and historical date navigation.

### Added
- **Smart To-Do List Integration** (`ui/pages/tasks.py`, `database/schema.py`, `database/repository.py`):
  - GTD task queue integrated into the local database schema (`smart_tasks`).
  - Target process linking: associate tasks with executable files (e.g. `code.exe`, `cursor.exe`, `figma.exe`).
  - Time tracking calibration: dynamically measures active foreground time in linked applications vs. estimated durations.
  - Direct Focus Mode integration: start an attention-locked Focus session directly targeting any selected task.
- **Ambient Desktop Dynamic Notch** (`ui/widgets/ambient_notch.py`):
  - Inspired by [kua8/Nectar](https://github.com/kua8/Nectar), a physics-animated screen-edge dynamic island overlay for Windows.
  - Compact resting pill (`260x32px`) at the top screen edge with fluid spring expand-on-hover (`440x200px`).
  - Real-time display of active focus countdowns, active tasks, tool tags, and animated reactive flow dot.
  - Intelligent passthrough: automatically suppresses hover expansion and stays unobtrusive during fullscreen games or media.
- **SleepGuard Media, Lecture & Notes Awareness** (`tracker/media_awareness.py`):
  - Multi-engine detection preventing accidental sleep or workstation locking while watching videos in VLC, MPV, MPC, PotPlayer, Plex, Kodi, or browser video streams (YouTube, Netflix, Prime).
  - Lecture and learning detection for Coursera, edX, Udemy, Khan Academy, PDF textbooks (Acrobat, Sumatra), and note-taking apps (OneNote, Obsidian, Notion).
  - Explicit gaming exclusion to ensure high-distraction games do not prevent sleep triggers.
- **Parental Controls & Doomscrolling Shield** (`protection/content_guard.py`, `ui/pages/settings.py`):
  - Anti-doomscrolling toggles blocking short-form video feeds: YouTube Shorts, Instagram Reels, TikTok.
  - Esports & gaming blocker restricting Battle Royale titles: Free Fire, PUBG, BGMI, Valorant, CS2, Fortnite, and Roblox.
  - Custom user-defined distraction blacklist and productivity startup automations.
- **Interactive Period Analytics** (`ui/pages/insights.py`):
  - Segmented Weekly, Monthly, and Yearly switcher.
  - Automated period-over-period comparisons (`VS PREVIOUS PERIOD`, `PEAK DAY`, and productivity trend scores).
- **Historical Date Navigation** (`ui/pages/activity.py`, `ui/pages/websites.py`):
  - Added interactive `‹` `[Date]` `›` calendar controls to both Activity and Websites dashboards for seamless retrospective analysis.

### Changed
- **SleepGuard Page Redesign** (`ui/pages/sleepguard_page.py`):
  - Overhauled with modern Apple HIG hero card layout, semantic status chips, real-time media detection dot, and instant safety test preview modal.
- **Session Logs & Diagnostics Overhaul** (`ui/pages/debug.py`):
  - Renamed Dev Logs to "Session Logs" with an emoji-free, professional copywriting style.
  - Added a live "System Diagnostics" panel displaying event hook status, event wakeups, flush ticks, and memory metrics.
- **Focus UI Polish** (`ui/styles/focus.py`):
  - Modernized primary "Start Focus" CTA button with full pill border radius (`999px`).

### Fixed
- Fixed `AttributeError: 'DailyPoint' object has no attribute 'duration_s'` crash when switching aggregate periods in Insights.

## [4.3.2] — 2026-10-26

### Changed
- **Focus suite split** — the setup cockpit and active Focus cockpit now live in `focus_setup_view.py` and `focus_active_view.py` as focused mixins. `FocusTimerWidget` is reduced to orchestration and state sync.
- **External Focus theme** — the suite stylesheet moved to `ui/styles/focus.py` (`build_focus_stylesheet`), removing ~250 lines of inline QSS from the widget.
- Added source-level regressions for the extracted modules and stylesheet.

## [4.3.1] — 2026-10-26

### Added
- **UI density setting** — Appearance → Interface Density (Comfortable / Compact). Compact mode tightens page margins to `24/20` and section spacing to `18 px` across already-open and newly opened pages.
- **PageScaffold / Card / Button primitives** adopted by the recap and report surfaces.

### Fixed
- Responsive Focus layout now fits at 1024 px; geometry tests cover 1024/1280/1440.
- Release automation: `tools/bump_version.py`, optional `installer/sign_artifact.ps1`, and the GitHub Actions release workflow.

## [4.3.0] — 2026-10-26

The **Momentum** release — post-session recaps, recurring Focus blocks, weekly attention reporting, a safe lockout exit, live fragmentation nudges, rule packs, and a command palette.

### Added
- **Focus Session Recap** — every session now persists duration, blocked apps/sites, interruptions, fragmentation vs. a seven-day baseline, and the best next focus window. The recap dialog includes Today / Yesterday / Previous 7 days history.
- **Recurring Focus schedules** — weekday/time/mode blocks with automatic start, mid-window joining, and duplicate-run protection. Managed from Focus → Session Protection → Schedules.
- **Weekly Attention Report** — seven-day fragmentation heatmap, average index, flow time, current/best flow streaks, best/worst hours, plus CSV, PDF, and clipboard summary export. Available from Insights → Weekly report, `Ctrl+K`, or the command palette.
- **Safe Lockout emergency exit** — hold for 10 seconds, confirm the PIN, then wait through a 15-minute cooldown. Lockout now requires a configured PIN.
- **Real-time fragmentation nudge** — after 12 switches in 30 minutes, a non-intrusive one-click 10-minute Focus reset appears (90-minute cooldown, suppressed during Focus and idle).
- **Rule packs & portability** — Study / Deep Work / Evening URL-rule presets plus JSON import/export in the Web Rules editor.
- **Command palette & shortcuts** — `Ctrl+K` actions, `Ctrl+Shift+F` quick 25-minute Focus, `Ctrl+Shift+R` last session recap.
- **UI primitives** — `PageScaffold`, `Card`, and `Button` in `ui/primitives.py`, with a density-aware scaffold foundation.
- **Release automation** — `tools/bump_version.py`, optional code-signing hook (`installer/sign_artifact.ps1`), and a GitHub Actions workflow that builds/uploads the installer, uninstaller, portable zip, and checksums.

### Fixed
- **Unified page rhythm** — every main page now uses the same `32/28/32/28` content margins and `24 px` section gap. The Focus page no longer wraps its suite in a narrow, centered `maxWidth(1180)` container; it fills the same content column as Dashboard, Insights, Settings, and the other pages.
- **Focus card consistency** — mode, session, guardrails, and protection cards use the standard `14 px` corner radius and `20/18 px` inner padding; the Focus title now matches the `26 px` page-title scale.
- **Responsive Focus layout** — mode cards, the session dial, and guardrail tabs fit at 1024 px; geometry regression tests cover 1024/1280/1440.
- **Rounded controls** — standard Focus buttons/inputs/tabs now use the `10 px` radius token; primary CTAs and pills use the full pill radius. Mode cards are responsive and hide subtitles below `880 px` instead of overflowing.
- Added `docs/UX_GUIDELINES.md` and `tests/test_ux_consistency.py` to prevent page-rhythm drift.

## [4.2.0] — 2026-10-23

The **Attention** release — event-driven performance work, granular web rules, flow analytics, circadian display warm-up, strict lockout, and a redesigned Focus page.

### Changed
- **Event-driven tracking engine** — the 500 ms polling loop is replaced by `SetWinEventHook` notifications for foreground and title changes (`tracker/win_events.py`), with event coalescing, a 2 s accounting tick, a 5 s safety poll, and automatic 500 ms fallback when hooks are unavailable. Foreground re-reads drop from 2/s to ≤0.2/s.
- **Lazy Qt page instantiation** — `MainWindow` now builds only the landing page at startup and constructs the other twelve pages on first navigation (`_ensure_page`). Cold construction drops from 2522 ms to ~185 ms, and startup widgets from 1766 to 95. Legacy `window._settings_page`-style access still works through lazy properties.
- **Deferred dashboard analytics** — the first dashboard query/row build runs on the first event-loop turn, so the window shell paints first.
- **SQLite tuning** — adaptive `PRAGMA mmap_size` (32–256 MB by database size, disabled on 32-bit), `busy_timeout=5000`, `wal_autocheckpoint=1000`, and `PRAGMA optimize` on close.
- **Browser UIA fallback** — replaced per-call thread spawning with a single bounded worker, latest-request-wins coalescing, a 30 s positive TTL, 45 s stale-while-revalidate, negative-cache backoff (5–120 s), and a 256-entry LRU. 100 unresolved-title calls now produce one UIA query.
- **Hot-path caches** — browser title→domain parsing is memoised; adult-content keyword matching uses one compiled alternation and memoised `(title, domain)` classification; the settings lookup only runs after a positive match; XInput/joystick probing is throttled to 2 s.
- **Focus page redesign** — removed the single nested cockpit card. Mode selection, session/timer, a tabbed guardrails panel (Apps / Websites / URL rules), and Session Protection are now separate cards. The URL rules tab shows local bridge status; the active view hides the stop action during lockout.
- **SleepGuard** now includes the Circadian display card beneath its power configuration.

### Added
- Composite SQLite indexes: `app_sessions(process_name, start_time)`, `app_sessions(category, start_time)`, `website_sessions(domain, start_time)`, `website_sessions(browser_process, start_time)`.
- `TrackingManager.get_performance_stats()` for Dev Mode diagnostics (hook availability, event wakeups, ticks, foreground queries).
- `docs/PERFORMANCE.md` with methodology and before/after measurements, plus `tools/benchmark_performance.py` to reproduce them.
- `tests/test_performance_optimizations.py` covering the watcher, throttled polling, idle probe, UIA cache, classifier cache, SQLite tuning, and lazy pages.
- **Granular sub-path web filtering** — `protection/url_rules.py` (host + path allow/block with most-specific-match resolution), a token-protected loopback bridge (`protection/extension_bridge.py`), an optional MV3 extension (`assets/browser_extension/`), and a Focus → Guardrails → URL rules editor. 100 unresolved-title calls still leave the app fully local; URLs are never logged.
- **Focus Fragmentation Index** — hourly task-switch analytics (`AnalyticsEngine.get_focus_fragmentation`) with an Apple-style bar card on Insights.
- **Flow Continuity Tracker** — merges productive programming/writing/study sessions across ≤2-minute gaps and highlights 45+ minute flow blocks (`AnalyticsEngine.get_flow_analytics`).
- **Circadian display warm-up** — reversible per-monitor gamma ramps driven by the SleepGuard bedtime (`protection/circadian.py`), with bedtime/lead/warmth controls on the SleepGuard page.
- **Strict Lockout mode** — optional non-cancelable Focus session with persisted deadline, close/minimize/tray-quit guards, and a best-effort relaunch watchdog (`protection/focus_watchdog.py`). The UI explicitly states that administrator/Safe Mode termination cannot be prevented.
- `docs/ATTENTION_WELLNESS.md` describing rule semantics, bridge endpoints, flow definitions, circadian schedule, lockout guarantees/limits, and the Focus layout.
- `tests/test_attention_wellness_features.py` covering URL rules, bridge round-trip, fragmentation/flow, circadian phases, lockout persistence, and the redesigned Focus page.

### Re-scoped
- The planned `dw_native.pyd` extension was not built: the hot Win32 calls are already native `ctypes` calls, COM/UIA traversal would not be removed by a C shim, and a per-Python-ABI binary adds significant packaging risk. The `< 15 MB` resident-RAM target is not achievable for a PySide6 application; lazy loading instead cuts first-paint RSS from ~178 MB to ~75 MB. See `docs/PERFORMANCE.md` for details.

## [4.1.0] — 2026-10-22

The **Digital Wellbeing** release — full rebrand to the product's real name, a first-run onboarding experience, the SafeBrowse content filter, and a batch of reliability fixes.

### Added
- **First-run onboarding** (`ui/onboarding.py`) — a five-step Apple-style welcome (greeting & name, live theme preview, personal goals, SafeBrowse opt-in, summary) with animated step transitions and progress dots. Replaces the old single name-prompt dialog; users who completed the v3 prompt migrate automatically.
- **SafeBrowse content filter** (`protection/content_blocker.py`) — system-wide adult content blocking:
  - Open-source blocklists (StevenBlack/hosts, MIT) with three coverage presets plus any custom hosts-format URL.
  - Curated offline seed list so filtering is active immediately, before the first sync.
  - Weekly background auto-refresh; lists cached in AppData for fully offline blocking.
  - Dedicated hosts-file section (`# DW-SAFEBROWSE`) that coexists safely with Focus Mode blocks; atomic backup + DNS flush; crash recovery on startup.
  - Settings card (`ui/widgets/safebrowse_section.py`) with live status, source picker, and manual sync.
- **Elevation infrastructure** (`utils/elevation.py`, `protection/elevated_helper.py`) — single-action UAC elevated helper for hosts operations with a JSON status handshake; Focus Mode now falls back to elevation when a direct hosts write is denied.
- **Opt-in anonymous stats** (`tracker/telemetry.py` rewrite) — the heartbeat is now off by default behind a Settings toggle, uses stdlib `urllib`, and requires an explicitly configured endpoint.

### Changed
- **Product renamed to "Digital Wellbeing"** across every surface: window titles, sidebar wordmark (DIGITAL / WELLBEING lockup), tray menu, dialogs, installer metadata, executable version info, website copy, and documentation. Legacy brand-named assets removed (`/logo.png` now canonical).
- **Settings copy** rewritten in Apple HIG tone: sentence-case section headers with a calmer eyebrow style, refined privacy architecture copy, removed emoji from status text.
- **Installer** produces `DigitalWellbeingSetup-<version>.exe`; Start Menu / Startup / desktop shortcuts and registry DisplayName now read "Digital Wellbeing".
- **Website** design tokens renamed from legacy `nyw-*` to neutral `dw-*`; support links route through GitHub Issues; SEO/canonical metadata updated.

### Fixed
- **Empty allowlist fail-open** — starting Focus in an allowlist mode (Study/Work/Movie/Deep) with no configured apps no longer blocks every user-facing application.
- **Duplicate browser registry** — `tracker/foreground.py` defined `BROWSER_PROCESSES` twice (the second silently shadowed the first); merged into one canonical 16-browser frozenset.
- **Broken `--elevated-helper`** — `main.py` referenced a non-existent `FocusManager.run_elevated_action`; now wired to the real `protection.elevated_helper` with an action allow-list.
- **Telemetry crash & drift** — the heartbeat used an unimported `requests` module and a dead endpoint; rewritten as opt-in with `urllib` and no hard-coded endpoint.
- **Missing WinRT dependencies** — `winrt-Windows.UI.Notifications` and `winrt-Windows.Data.Xml.Dom` added to requirements so toast notifications have their declared imports.
- **Hosts-file legacy migration** — managed blocks written by any older release format are now detected generically and migrated to the current delimiters on next write.

## [4.0.0] — 2026-10-21

The **Aurora** release — a ground-up Apple design system for Digital Wellbeing, replacing the v3 "NYW Deep Obsidian" language.

### Added
- **Aurora design system** (`ui/design_system.py`) — single source of truth for the new visual language: Apple system palette (light + dark), SF-metric type scale, radius scale (6/8/10/14/18/20), spacing scale, motion timing, and font bootstrap.
- **Bundled Inter & Inter Display fonts** (`assets/fonts/`) — SF Pro-metric typography, loaded at app startup (no longer dependent on Segoe UI Variable).
- **Haptics-lite** (`ui/feedback.py`) — semantic system sounds (tap / success / warning / error) via the native Windows sound scheme, plus a soft visual pulse for touch feedback. Toggle added to Settings → Appearance ("Interaction Sounds", on by default, `sound_feedback` setting).
- **SegmentedControl** widget — Apple-style segmented control with sliding selection (used for tabs and mode pickers).
- **Apple-style chart renderer** (`ui/widgets/charts.py`) — custom rounded-top gradient bars with a spring-out entrance animation replacing flat pyqtgraph rectangles; Inter axis ticks; hairline axes.
- **Donut sweep-in animation** — the category ring now draws itself clockwise on data refresh (Apple-activity-ring style) with theme-aware category colors.
- **Aurora page transitions** — pages rise 14px while fading in (260ms, quintic-out) instead of the old plain cross-fade.

### Changed
- **Accent color**: Tailwind Emerald `#10B981` → **Apple systemBlue** (`#0A84FF` dark / `#007AFF` light), applied app-wide via the token hub; ~280 hardcoded legacy hex/rgba values migrated to the Apple palette across 25+ files.
- **Category colors** now use the Apple system palette with dedicated light/dark variants (`CATEGORY_COLORS` / `CATEGORY_COLORS_LIGHT` / `get_category_colors()`).
- **Typography** normalized to the Apple hierarchy: Bold (700) display numerals in Inter Display with tight tracking, Semibold (600) emphasis, Regular (400) body; removed 800/900 weights and oddball sizes.
- **Radius scale** normalized (15 ad-hoc values → 6-step scale); cards 14px, hero cards 18px, controls 10px.
- **Surfaces**: soft-translucent Apple layering — opaque `#232326` cards on a `#1A1A1C` backdrop (dark) and white cards on `#F5F5F7` (light); hairline separators; iOS-style toggle (51×31, squish animation).
- **Sidebar** restyled as an Apple source list: tinted selection pill without borders, micro uppercase section headers, hairline separator.
- **Icons**: emoji/glyph buttons replaced with the SVG icon set (🧘/▶/■/↻/↺/← removed); new back/chevron/pause/download/trash/edit/zap icons.
- **Window/chrome**: tray menu, tooltips, menus, scrollbars, inputs, checkboxes and combo popups restyled to Apple patterns; Mica kept as a subtle backdrop under the solid base coat.
- Version metadata (version.json, file_version_info.txt) bumped to 4.0.0.

### Removed
- **Dead stylesheets**: `ui/theme/styles.qss`, `assets/styles/dark_theme.qss`, `assets/styles/light_theme.qss` — three fossilized design languages that no code loaded.

### Fixed
- PIN input in Settings was styled with a gradient string as `background-color` (invalid QSS) — now uses the proper input token.
- Debug `print()` on every app-row click removed.
- `test_theme_system.py` re-pinned to Aurora token values; new `test_aurora_design_system` test guards the palette/scales/category maps.

## [3.1.5] — 2026-08-30
### Added
- **Insights & Analytics** — Substantially improved data visualization, usage metrics, and historical reporting pages.
- **Settings UI** — Cleaned up the settings architecture to be premium, responsive, and functional.
- **SleepGuard** — Enhanced stability and shutdown warning presentation.

### Changed
- **Focus Mode** — Focus Mode is currently an Application-Only blocker. Website blocking has been temporarily disabled while the enforcement architecture undergoes refinement.

### Fixed
- **App Locker** — General stability and reliability improvements for native Windows Hello authentication integration.
- **Installer & Startup** — Stable and robust installer with automatic process termination on updates and clean application lifecycle management.
### Fixed
- Fixed App Locker UI obscuring the native Windows Hello authentication prompt by intelligently dropping topmost window privileges and presenting a minimal status surface while OS verification is active.

## [3.1.0] — 2026-08-23
### Added
- **App Locker** — Persistent per-application protection using Windows Hello (face, fingerprint, PIN) with NYW PIN as fallback.
- **Windows Hello integration** — Native WinRT `UserConsentVerifier` API via async QThread bridge; never blocks UI.
- **Authentication dialog** — Premium lock dialog with Windows Hello button, PIN fallback toggle, all result states handled gracefully.
- **Process picker** — Running-process browser + .exe file picker to add applications to the lock list.
- **App Locker page** — Dedicated sidebar navigation item (🔒 App Locker) with full settings (method, duration, locked app list).
- **Temporary access grants** — Once / 5 min / 15 min (default) / Until app closes. Grants are in-memory only (cleared on restart for safety).
- **Security guards** — Disabling App Locker, removing apps, or changing settings all require authentication.
- **SYSTEM_SAFE list** — explorer.exe, dwm.exe, csrss.exe, lsass.exe, NYW itself, and other critical Windows processes cannot be locked.
- App Locker configuration persists in SQLite (`app_locker_apps` table) and survives crashes/restarts.

### Fixed
- **Strict Focus Mode PIN unlock** — Correct PIN now properly stops Focus Mode. Fixed double-verification bug where `stop_focus()` re-checked PIN after dialog already validated it.

### Changed
- Navigation sidebar renumbered: App Locker = page 3, Settings = page 4, Dev = page 5.
- `requirements.txt` — Added `winrt-Windows.Security.Credentials.UI>=3.2.1`.

## [Unreleased]
### Added
- Initial project structure for Digital Wellbeing.
- PySide6 UI and Win32 tracking services.
- Local SQLite database implementation for crash-safe analytics.
