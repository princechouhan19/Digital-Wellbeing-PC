"""
media_monitor.py — Reliable Windows GSMTC Media, Thumbnail & Lyrics Engine.

Fixes common YouTube / Chrome / Edge / Brave GSMTC issues on Windows:
- Scans ALL active sessions (prefers Playing status=4 over get_current_session()).
- Polls every 1.0s as a fallback because Chromium SPAs often skip property events.
- Uses Buffer + InputStreamOptions.READ_AHEAD + DataReader.from_buffer() for thumbnails
  so random-access streams never hang or return empty bytes.
- Caches thumbnail bytes per (title, artist) to avoid re-reading streams every tick.
- Computes true live position: timeline.position + (now_utc - timeline.last_updated_time).
- Normalizes YouTube titles/artists ("- Topic", "(Official Video)", "Artist - Song")
  and falls back to lrclib.net/api/search for synced (and plain-text) lyrics.
- Supports both `winrt` and `winsdk` packages transparently.
"""
from __future__ import annotations

import asyncio
import datetime
import io
import json
import re
import time
import urllib.parse
import urllib.request
from typing import Optional

from PySide6.QtCore import QThread, Signal
from PySide6.QtGui import QColor, QImage

from core.logger import logger

try:
    from PIL import Image
except ImportError:
    Image = None


def _import_smtc():
    """Import Windows SMTC & Streams from either winrt or winsdk."""
    try:
        from winrt.windows.media.control import (
            GlobalSystemMediaTransportControlsSessionManager as SM,
        )
        from winrt.windows.storage.streams import (
            Buffer,
            DataReader,
            InputStreamOptions,
        )
        return SM, Buffer, DataReader, InputStreamOptions
    except Exception:
        from winsdk.windows.media.control import (
            GlobalSystemMediaTransportControlsSessionManager as SM,
        )
        from winsdk.windows.storage.streams import (
            Buffer,
            DataReader,
            InputStreamOptions,
        )
        return SM, Buffer, DataReader, InputStreamOptions


def _extract_accent(image_data: bytes) -> str:
    if not image_data:
        return "#38BDF8"
    if Image is not None:
        try:
            image = Image.open(io.BytesIO(image_data)).convert("RGB").resize((32, 32))
            colors = image.getcolors(32 * 32) or []
            filtered = [c for c in colors if 60 < sum(c[1][:3]) < 680]
            if filtered:
                dom = max(filtered, key=lambda x: x[0])[1]
                return f"#{dom[0]:02x}{dom[1]:02x}{dom[2]:02x}"
            avg = image.resize((1, 1)).getpixel((0, 0))
            return f"#{avg[0]:02x}{avg[1]:02x}{avg[2]:02x}"
        except Exception:
            pass
    try:
        qimg = QImage()
        if qimg.loadFromData(image_data):
            col = QColor(qimg.scaled(1, 1).pixel(0, 0))
            if col.isValid():
                return col.name()
    except Exception:
        pass
    return "#38BDF8"


class MediaMonitor(QThread):
    # args: (status, title, artist, accent_color_hex, thumb_bytes, position_sec, duration_sec)
    media_updated = Signal(str, str, str, str, bytes, float, float)
    lyrics_updated = Signal(str)
    lyrics_list_updated = Signal(list)  # list[tuple[float, str]]

    def __init__(self, parent=None):
        super().__init__(parent)
        self._is_running = True
        self.loop: Optional[asyncio.AbstractEventLoop] = None
        self.manager = None
        self.current_session = None
        self.lyrics: list[tuple[float, str]] = []
        self.last_lyric_sent = ""
        self.current_title = ""
        self.current_artist = ""
        self.last_state = ""
        self._cached_thumb_key: tuple[str, str] = ("", "")
        self._cached_thumb_bytes: bytes = b""
        self._cached_accent: str = "#38BDF8"
        self._last_poll_ts: float = 0.0
        self._Buffer = None
        self._DataReader = None
        self._InputStreamOptions = None

    def run(self):
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        try:
            self.loop.run_until_complete(self.monitor_media())
        except Exception as exc:
            logger.debug("MediaMonitor loop exited: %s", exc)
        finally:
            try:
                self.loop.close()
            except Exception:
                pass

    async def monitor_media(self):
        try:
            SM, Buffer, DataReader, InputStreamOptions = _import_smtc()
            self._Buffer = Buffer
            self._DataReader = DataReader
            self._InputStreamOptions = InputStreamOptions
            self.manager = await SM.request_async()
            try:
                self.manager.add_sessions_changed(self.on_sessions_changed)
            except Exception:
                pass
            await self.update_media_info(force_thumb=True)
        except Exception as exc:
            logger.warning("MediaMonitor GSMTC unavailable: %s", exc)
            return

        while self._is_running:
            now = time.monotonic()
            # Poll every 1.0s — Chromium/YouTube often omits property-change callbacks
            if now - self._last_poll_ts >= 1.0:
                self._last_poll_ts = now
                await self.update_media_info(force_thumb=False)
            await self.check_lyric_sync()
            await asyncio.sleep(0.10)

    def _pick_best_session(self):
        """Keep one active session stable and switch on newer playback activity."""
        if not self.manager:
            return None
        try:
            sessions = list(self.manager.get_sessions() or [])
        except Exception:
            sessions = []

        ranked = []
        for s in sessions:
            try:
                info = s.get_playback_info()
                st = int(info.playback_status) if info else -1
            except Exception:
                continue
            if st not in (4, 5):
                continue
            try:
                timeline = s.get_timeline_properties()
                updated = timeline.last_updated_time
                if updated is not None:
                    if updated.tzinfo is None:
                        updated = updated.replace(tzinfo=datetime.timezone.utc)
                    stamp = updated.timestamp()
                else:
                    stamp = 0.0
            except Exception:
                stamp = 0.0
            ranked.append((st, stamp, s))

        def session_status(session):
            try:
                info = session.get_playback_info()
                return int(info.playback_status) if info else -1
            except Exception:
                return -1

        def session_stamp(session):
            try:
                updated = session.get_timeline_properties().last_updated_time
                if updated is None:
                    return 0.0
                if updated.tzinfo is None:
                    updated = updated.replace(tzinfo=datetime.timezone.utc)
                return updated.timestamp()
            except Exception:
                return 0.0

        try:
            cur = self.manager.get_current_session()
        except Exception:
            cur = None

        # Keep the selected session while it remains Playing. GSMTC can report
        # more than one browser/player as Playing, and its current-session
        # pointer may alternate during polling. Switch only when Windows points
        # to a different Playing session whose timeline was updated later.
        selected_status = session_status(self.current_session) if self.current_session is not None else -1
        if selected_status == 4:
            if cur is not None and cur is not self.current_session and session_status(cur) == 4:
                if session_stamp(cur) > session_stamp(self.current_session) + 0.5:
                    return cur
            return self.current_session

        if cur is not None and session_status(cur) in (4, 5):
            return cur

        playing = [entry for entry in ranked if entry[0] == 4]
        if playing:
            return max(playing, key=lambda entry: entry[1])[2]
        if ranked:
            return max(ranked, key=lambda entry: entry[1])[2]
        return None

    def subscribe_to_current_session(self):
        try:
            new_session = self._pick_best_session()
            if new_session is None:
                self.current_session = None
                return
            self.current_session = new_session
            try:
                self.current_session.add_media_properties_changed(self.on_properties_changed)
                self.current_session.add_playback_info_changed(self.on_playback_changed)
                self.current_session.add_timeline_properties_changed(self.on_playback_changed)
            except Exception:
                pass
        except Exception:
            self.current_session = None

    def on_sessions_changed(self, sender, args):
        if self.loop and self._is_running:
            asyncio.run_coroutine_threadsafe(self.update_media_info(force_thumb=True), self.loop)

    def on_properties_changed(self, sender, args):
        if self.loop and self._is_running:
            asyncio.run_coroutine_threadsafe(self.update_media_info(force_thumb=True), self.loop)

    def on_playback_changed(self, sender, args):
        if self.loop and self._is_running:
            asyncio.run_coroutine_threadsafe(self.update_media_info(force_thumb=False), self.loop)

    async def _read_thumbnail(self, thumb_ref) -> bytes:
        """StackOverflow-verified non-hanging WinRT stream reader."""
        if not thumb_ref or self._Buffer is None:
            return b""
        stream = None
        try:
            stream = await thumb_ref.open_read_async()
            size = int(getattr(stream, "size", 0) or 0)
            if size <= 0 or size > 10_000_000:
                return b""
            buf = self._Buffer(size)
            await stream.read_async(buf, size, self._InputStreamOptions.READ_AHEAD)
            length = int(getattr(buf, "length", 0) or 0)
            if length <= 0:
                return b""
            reader = self._DataReader.from_buffer(buf)
            try:
                raw = reader.read_bytes(length)
                if raw:
                    return bytes(raw)
            except Exception:
                pass
            return bytes(bytearray(reader.read_byte() for _ in range(length)))
        except Exception as exc:
            logger.debug("MediaMonitor thumbnail read failed: %s", exc)
            return b""
        finally:
            if stream is not None:
                try:
                    stream.close()
                except Exception:
                    pass

    def _compute_live_position(self, timeline, playing: bool) -> tuple[float, float]:
        if not timeline:
            return 0.0, 0.0
        try:
            pos_base = float(timeline.position.total_seconds())
            dur = float(timeline.end_time.total_seconds())
            if playing and timeline.last_updated_time is not None:
                now_utc = datetime.datetime.now(datetime.timezone.utc)
                last_upd = timeline.last_updated_time
                if last_upd.tzinfo is None:
                    last_upd = last_upd.replace(tzinfo=datetime.timezone.utc)
                delta = (now_utc - last_upd).total_seconds()
                if 0.0 <= delta < 86400.0:
                    pos_base += delta
            if dur > 0.0:
                pos_base = max(0.0, min(dur, pos_base))
            return max(0.0, pos_base), max(0.0, dur)
        except Exception:
            return 0.0, 0.0

    async def check_lyric_sync(self):
        if not self.current_session or not self.lyrics:
            return
        try:
            info = self.current_session.get_playback_info()
            playing = info is not None and int(info.playback_status) == 4
            timeline = self.current_session.get_timeline_properties()
            pos_sec, _ = self._compute_live_position(timeline, playing)
            current_line = ""
            for ts, text in self.lyrics:
                if pos_sec >= ts:
                    current_line = text
                else:
                    break
            if current_line != self.last_lyric_sent:
                self.last_lyric_sent = current_line
                self.lyrics_updated.emit(current_line)
        except Exception:
            pass

    async def update_media_info(self, force_thumb: bool = False):
        try:
            best = self._pick_best_session()
            if best is None:
                if self.last_state != "Idle":
                    self.current_session = None
                    self.current_title = ""
                    self.current_artist = ""
                    self.last_state = "Idle"
                    self.lyrics = []
                    self._cached_thumb_key = ("", "")
                    self._cached_thumb_bytes = b""
                    self.lyrics_list_updated.emit([])
                    self.media_updated.emit("Idle", "", "", "#000000", b"", 0.0, 0.0)
                return

            session_changed = best is not self.current_session
            if session_changed:
                self.current_session = best
                try:
                    best.add_media_properties_changed(self.on_properties_changed)
                    best.add_playback_info_changed(self.on_playback_changed)
                    best.add_timeline_properties_changed(self.on_playback_changed)
                except Exception:
                    pass

            info = best.get_playback_info()
            status = int(info.playback_status) if info else -1
            state_str = "Playing" if status == 4 else ("Paused" if status == 5 else "Idle")

            if state_str not in ("Playing", "Paused"):
                if self.last_state != "Idle":
                    self.current_title = ""
                    self.current_artist = ""
                    self.last_state = "Idle"
                    self.lyrics = []
                    self.lyrics_list_updated.emit([])
                    self.media_updated.emit("Idle", "", "", "#000000", b"", 0.0, 0.0)
                return

            props = await best.try_get_media_properties_async()
            title = (props.title or "").strip() if props else ""
            artist = (props.artist or "").strip() if props else ""
            if not title:
                title = "Playing Media"

            key = (title, artist)
            track_changed = session_changed or (title != self.current_title) or (artist != self.current_artist)

            # Read thumbnail only on track change, missing cache, or forced property update
            if force_thumb or track_changed or key != self._cached_thumb_key or not self._cached_thumb_bytes:
                raw_thumb = await self._read_thumbnail(props.thumbnail if props else None)
                if raw_thumb:
                    self._cached_thumb_key = key
                    self._cached_thumb_bytes = raw_thumb
                    self._cached_accent = _extract_accent(raw_thumb)
                elif track_changed:
                    self._cached_thumb_key = key
                    self._cached_thumb_bytes = b""
                    self._cached_accent = "#38BDF8"

            timeline = best.get_timeline_properties()
            position_sec, duration_sec = self._compute_live_position(timeline, state_str == "Playing")

            if track_changed:
                self.current_title = title
                self.current_artist = artist
                self.lyrics = []
                self.last_lyric_sent = ""
                self.lyrics_updated.emit("")
                self.lyrics_list_updated.emit([])
                if title and title != "Playing Media":
                    asyncio.create_task(self.fetch_lyrics(artist, title))

            self.last_state = state_str
            self.media_updated.emit(
                state_str,
                title,
                artist,
                self._cached_accent,
                self._cached_thumb_bytes,
                position_sec,
                duration_sec,
            )
        except Exception as exc:
            logger.debug("MediaMonitor update_media_info error: %s", exc)

    async def fetch_lyrics(self, artist: str, title: str):
        if not title:
            return
        req_key = (artist, title)

        def clean_youtube_meta(raw_artist: str, raw_title: str) -> list[tuple[str, str]]:
            a = re.sub(r"\s*-\s*Topic$", "", raw_artist or "", flags=re.IGNORECASE).strip()
            a = re.sub(r"\b(VEVO|Official)\b", "", a, flags=re.IGNORECASE).strip()
            t = re.sub(r"\(.*?\)|\[.*?\]|\{.*?\}", "", raw_title or "").strip()
            t = re.sub(r"\s*\|\s*.*$", "", t).strip()
            t = re.sub(
                r"\s*(official\s*(music\s*)?video|lyric\s*video|lyrics|audio|hd|4k|mv|full\s*song)\s*$",
                "",
                t,
                flags=re.IGNORECASE,
            ).strip()
            t = re.sub(r"\s+(ft\.?|feat\.?|featuring)\s+.*$", "", t, flags=re.IGNORECASE).strip()

            candidates: list[tuple[str, str]] = []
            for sep in (" - ", " – ", " — "):
                if sep in t:
                    left, right = t.split(sep, 1)
                    left, right = left.strip(), right.strip()
                    if left and right:
                        candidates.append((left, right))
                        candidates.append((right, left))
            if a and t:
                candidates.append((a, t))
            if t:
                candidates.append(("", t))
            return candidates

        def _http_json(url: str):
            req = urllib.request.Request(url, headers={"User-Agent": "DigitalWellbeing/4.5.1"})
            with urllib.request.urlopen(req, timeout=5) as resp:
                if resp.status == 200:
                    return json.loads(resp.read().decode("utf-8"))
            return None

        def do_fetch():
            candidates = clean_youtube_meta(artist, title)
            for cand_a, cand_t in candidates:
                if not cand_a or not cand_t:
                    continue
                try:
                    params = urllib.parse.urlencode({"artist_name": cand_a, "track_name": cand_t})
                    data = _http_json(f"https://lrclib.net/api/get?{params}")
                    if isinstance(data, dict):
                        if data.get("syncedLyrics"):
                            parsed = self.parse_lrc(data["syncedLyrics"])
                            if parsed:
                                return parsed
                        plain = data.get("plainLyrics")
                        if plain:
                            lines = [ln.strip() for ln in plain.splitlines() if ln.strip()]
                            if lines:
                                return [(float(i * 4.0), ln) for i, ln in enumerate(lines[:80])]
                except Exception:
                    continue

            for cand_a, cand_t in candidates:
                q = f"{cand_a} {cand_t}".strip()
                if not q:
                    continue
                try:
                    params = urllib.parse.urlencode({"q": q})
                    results = _http_json(f"https://lrclib.net/api/search?{params}")
                    if isinstance(results, list):
                        for item in results:
                            lrc = item.get("syncedLyrics") if isinstance(item, dict) else None
                            if lrc:
                                parsed = self.parse_lrc(lrc)
                                if parsed:
                                    return parsed
                        for item in results:
                            plain = item.get("plainLyrics") if isinstance(item, dict) else None
                            if plain:
                                lines = [ln.strip() for ln in plain.splitlines() if ln.strip()]
                                if lines:
                                    return [(float(i * 4.0), ln) for i, ln in enumerate(lines[:80])]
                except Exception:
                    continue
            return []

        lyrics_result = await self.loop.run_in_executor(None, do_fetch)
        # Only emit if this track is still active
        if lyrics_result and (self.current_artist, self.current_title) == req_key:
            self.lyrics = lyrics_result
            self.lyrics_list_updated.emit(lyrics_result)

    @staticmethod
    def parse_lrc(lrc_text: str) -> list[tuple[float, str]]:
        parsed = []
        for line in lrc_text.splitlines():
            stamps = re.findall(r"\[(\d+):(\d+(?:\.\d+)?)\]", line)
            txt = re.sub(r"\[\d+:\d+(?:\.\d+)?\]", "", line).strip()
            if txt:
                for mins, secs in stamps:
                    parsed.append((float(mins) * 60 + float(secs), txt))
        return sorted(parsed, key=lambda x: x[0])

    def stop(self):
        self._is_running = False
        self.wait(800)
