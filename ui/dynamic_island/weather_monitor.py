"""
weather_monitor.py — Real-time Weather Forecaster via Open-Meteo for Dynamic Island.
Supports one-click auto-location detection (IP geolocation) and manual city search.
"""
from __future__ import annotations

import datetime
import json
import time
import urllib.parse
import urllib.request
from PySide6.QtCore import QThread, Signal


class WeatherMonitor(QThread):
    weather_updated = Signal(dict)

    def __init__(self, city: str = "", lat: float = 0.0, lon: float = 0.0, parent=None):
        super().__init__(parent)
        self.city = city
        self.lat = lat
        self.lon = lon
        self.running = True
        self.force_update = False
        self.update_interval = 1800  # 30 min

    def auto_detect_location(self) -> tuple[bool, str, float, float]:
        """Detect approximate city, lat, and lon via HTTPS IP geolocation."""
        for url in ("https://ipwho.is/", "https://get.geojs.io/v1/ip/geo.json"):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "DigitalWellbeing/4.5.1"})
                with urllib.request.urlopen(req, timeout=6) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                if "ipwho.is" in url and data.get("success", True):
                    city = data.get("city", "")
                    country = data.get("country", "")
                    lat = float(data.get("latitude", 0.0))
                    lon = float(data.get("longitude", 0.0))
                    if lat != 0.0 or lon != 0.0:
                        self.city = f"{city}, {country}".strip(", ") or "Current Location"
                        self.lat = lat
                        self.lon = lon
                        self.refresh()
                        return True, self.city, lat, lon
                elif "geojs.io" in url:
                    city = data.get("city", "")
                    country = data.get("country", "")
                    lat = float(data.get("latitude", 0.0))
                    lon = float(data.get("longitude", 0.0))
                    if lat != 0.0 or lon != 0.0:
                        self.city = f"{city}, {country}".strip(", ") or "Current Location"
                        self.lat = lat
                        self.lon = lon
                        self.refresh()
                        return True, self.city, lat, lon
            except Exception:
                continue
        return False, "Could not detect location", 0.0, 0.0

    def set_location(self, city: str) -> tuple[bool, str, float, float]:
        try:
            q = urllib.parse.quote(city.strip())
            geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={q}&count=1&language=en&format=json"
            req = urllib.request.Request(geo_url, headers={"User-Agent": "DigitalWellbeing/4.5.1"})
            with urllib.request.urlopen(req, timeout=6) as resp:
                res = json.loads(resp.read().decode("utf-8"))
            if res.get("results"):
                result = res["results"][0]
                country = result.get("country", "")
                self.city = f"{result['name']}, {country}".strip(", ")
                self.lat = float(result["latitude"])
                self.lon = float(result["longitude"])
                self.refresh()
                return True, self.city, self.lat, self.lon
            return False, "City not found", 0.0, 0.0
        except Exception as e:
            return False, str(e), 0.0, 0.0

    def set_coords(self, city: str, lat: float, lon: float) -> None:
        self.city = city
        self.lat = float(lat)
        self.lon = float(lon)
        self.refresh()

    def refresh(self):
        self.force_update = True

    @staticmethod
    def get_weather_kind(code: int) -> str:
        if code == 0:
            return "sun"
        if code in (1, 2):
            return "partly"
        if code in (3, 45, 48):
            return "cloud"
        if code in (51, 53, 55, 61, 63, 65, 80, 81, 82):
            return "rain"
        if code in (71, 73, 75):
            return "snow"
        if code in (95, 96, 99):
            return "storm"
        return "cloud"

    @staticmethod
    def get_weather_desc(code: int) -> str:
        mapping = {
            0: "Clear Sky",
            1: "Mainly Clear",
            2: "Partly Cloudy",
            3: "Overcast",
            45: "Fog",
            48: "Rime Fog",
            51: "Light Drizzle",
            53: "Drizzle",
            55: "Dense Drizzle",
            61: "Light Rain",
            63: "Rain",
            65: "Heavy Rain",
            71: "Light Snow",
            73: "Snow",
            75: "Heavy Snow",
            80: "Rain Showers",
            81: "Showers",
            82: "Heavy Showers",
            95: "Thunderstorm",
            96: "Storm & Hail",
            99: "Severe Storm",
        }
        return mapping.get(code, "Clear")

    def fetch_now(self) -> dict | None:
        if self.lat == 0.0 and self.lon == 0.0:
            return None
        try:
            url = (
                f"https://api.open-meteo.com/v1/forecast"
                f"?latitude={self.lat}&longitude={self.lon}"
                f"&current=temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m,is_day"
                f"&hourly=temperature_2m,weather_code"
                f"&timezone=auto&forecast_days=2"
            )
            req = urllib.request.Request(url, headers={"User-Agent": "DigitalWellbeing/4.5.1"})
            with urllib.request.urlopen(req, timeout=7) as resp:
                res = json.loads(resp.read().decode("utf-8"))
            cur = res.get("current") or {}
            if not cur:
                return None
            hourly = res.get("hourly") or {}
            times = hourly.get("time", [])
            temps = hourly.get("temperature_2m", [])
            wcodes = hourly.get("weather_code", [])
            now_hour = (cur.get("time") or "")[:13] + ":00"
            start_idx = times.index(now_hour) if now_hour in times else 0
            hourly_data = []
            for i in range(1, 6):
                idx = start_idx + i
                if idx < len(times) and idx < len(temps):
                    dt = datetime.datetime.strptime(times[idx], "%Y-%m-%dT%H:%M")
                    cw = int(wcodes[idx]) if idx < len(wcodes) else 0
                    hourly_data.append({
                        "time": dt.strftime("%I%p").lstrip("0"),
                        "temp": f"{int(round(temps[idx]))}°",
                        "kind": self.get_weather_kind(cw),
                    })
            code = int(cur.get("weather_code", 0))
            return {
                "city": self.city or "Current Location",
                "temp": f"{int(round(cur.get('temperature_2m', 0)))}°",
                "feels_like": f"{int(round(cur.get('apparent_temperature', 0)))}°",
                "humidity": f"{int(round(cur.get('relative_humidity_2m', 0)))}%",
                "wind": f"{int(round(cur.get('wind_speed_10m', 0)))} km/h",
                "desc": self.get_weather_desc(code),
                "kind": self.get_weather_kind(code),
                "is_day": bool(cur.get("is_day", 1)),
                "hourly": hourly_data,
            }
        except Exception:
            return None

    def run(self):
        time_since_last = self.update_interval
        while self.running:
            if (self.lat != 0.0 or self.lon != 0.0) and (time_since_last >= self.update_interval or self.force_update):
                self.force_update = False
                time_since_last = 0
                data = self.fetch_now()
                if data:
                    self.weather_updated.emit(data)
            time.sleep(0.5)
            time_since_last += 0.5

    def stop(self):
        self.running = False
        self.wait(600)
