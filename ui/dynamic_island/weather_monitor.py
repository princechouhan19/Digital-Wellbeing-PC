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


# Preset cities (label, lat, lon) for instant selection without IP-gateway inaccuracies
PRESET_CITIES: list[tuple[str, float, float]] = [
    ("Jaipur, Rajasthan", 26.9124, 75.7873),
    ("Jodhpur, Rajasthan", 26.2389, 73.0243),
    ("Udaipur, Rajasthan", 24.5854, 73.7125),
    ("Kota, Rajasthan", 25.2138, 75.8648),
    ("Ajmer, Rajasthan", 26.4499, 74.6399),
    ("Bikaner, Rajasthan", 28.0229, 73.3119),
    ("Alwar, Rajasthan", 27.5530, 76.6346),
    ("Bhilwara, Rajasthan", 25.3407, 74.6313),
    ("Sikar, Rajasthan", 27.6094, 75.1399),
    ("Bharatpur, Rajasthan", 27.2152, 77.4926),
    ("New Delhi, India", 28.6139, 77.2090),
    ("Mumbai, India", 19.0760, 72.8777),
    ("Bengaluru, India", 12.9716, 77.5946),
    ("Hyderabad, India", 17.3850, 78.4867),
    ("Chennai, India", 13.0827, 80.2707),
    ("Kolkata, India", 22.5726, 88.3639),
    ("Pune, India", 18.5204, 73.8567),
    ("Ahmedabad, India", 23.0225, 72.5714),
    ("London, UK", 51.5072, -0.1276),
    ("New York, USA", 40.7128, -74.0060),
    ("San Francisco, USA", 37.7749, -122.4194),
    ("Dubai, UAE", 25.2048, 55.2708),
    ("Singapore", 1.3521, 103.8198),
    ("Tokyo, Japan", 35.6762, 139.6503),
]

_STATE_TO_CAPITAL: dict[str, str] = {
    "rajasthan": "Jaipur",
    "maharashtra": "Mumbai",
    "karnataka": "Bengaluru",
    "tamil nadu": "Chennai",
    "gujarat": "Ahmedabad",
    "telangana": "Hyderabad",
    "west bengal": "Kolkata",
    "uttar pradesh": "Lucknow",
    "madhya pradesh": "Bhopal",
    "punjab": "Chandigarh",
    "haryana": "Chandigarh",
    "kerala": "Kochi",
    "bihar": "Patna",
    "delhi": "New Delhi",
}


def fetch_world_countries() -> list[str]:
    """Fetch all world countries from free CountriesNow API (with instant fallback)."""
    try:
        req = urllib.request.Request(
            "https://countriesnow.space/api/v0.1/countries/iso",
            headers={"User-Agent": "DigitalWellbeing/4.5.3"},
        )
        with urllib.request.urlopen(req, timeout=6) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        names = sorted({str(item.get("name", "")).strip() for item in data.get("data", []) if item.get("name")})
        if names:
            return names
    except Exception:
        pass
    return [
        "Australia", "Brazil", "Canada", "France", "Germany", "India",
        "Japan", "Singapore", "United Arab Emirates", "United Kingdom", "United States",
    ]


def fetch_country_states(country: str) -> list[str]:
    """Fetch all states/regions for a country from free CountriesNow API."""
    if not country:
        return []
    try:
        payload = json.dumps({"country": country}).encode("utf-8")
        req = urllib.request.Request(
            "https://countriesnow.space/api/v0.1/countries/states",
            data=payload,
            headers={"Content-Type": "application/json", "User-Agent": "DigitalWellbeing/4.5.3"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=6) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        states = sorted({str(s.get("name", "")).strip() for s in data.get("data", {}).get("states", []) if s.get("name")})
        if states:
            return states
    except Exception:
        pass
    return []


def fetch_state_cities(country: str, state: str) -> list[str]:
    """Fetch all cities for a (country, state) pair from free CountriesNow API."""
    if not country or not state:
        return []
    try:
        payload = json.dumps({"country": country, "state": state}).encode("utf-8")
        req = urllib.request.Request(
            "https://countriesnow.space/api/v0.1/countries/state/cities",
            data=payload,
            headers={"Content-Type": "application/json", "User-Agent": "DigitalWellbeing/4.5.3"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=6) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        cities = sorted({str(c).strip() for c in data.get("data", []) if str(c).strip()})
        if cities:
            return cities
    except Exception:
        pass
    return []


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

    @staticmethod
    def resolve_location(city: str, state: str = "", country: str = "") -> tuple[bool, str, float, float]:
        """Resolve an exact picker selection to coordinates via Open-Meteo/GeoNames."""
        try:
            raw = city.strip()
            lookup_city = _STATE_TO_CAPITAL.get(raw.lower(), raw) if not state else raw
            # Open-Meteo accepts a city plus its country or admin1 in the name
            # search. We filter the returned records by both fields below.
            query = f"{lookup_city}, {state or country}" if (state or country) else lookup_city
            q = urllib.parse.quote(query)
            geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={q}&count=100&language=en&format=json"
            req = urllib.request.Request(geo_url, headers={"User-Agent": "DigitalWellbeing/4.5.2"})
            with urllib.request.urlopen(req, timeout=6) as resp:
                res = json.loads(resp.read().decode("utf-8"))
            if res.get("results"):
                results = res["results"]
                norm = lambda value: " ".join(str(value or "").casefold().split())
                if country:
                    results = [r for r in results if norm(r.get("country")) == norm(country)]
                if state:
                    results = [r for r in results if norm(r.get("admin1")) == norm(state)]
                result = next((r for r in results if norm(r.get("name")) == norm(city)), None)
                if result is None and results:
                    result = results[0]
                if result:
                    admin = result.get("admin1") or result.get("country", "")
                    display = f"{result['name']}, {admin}".strip(", ")
                    return True, display, float(result["latitude"]), float(result["longitude"])
            return False, f"City not found for '{raw}'. Try a city like Jaipur or Jodhpur.", 0.0, 0.0
        except Exception as exc:
            return False, str(exc), 0.0, 0.0

    def set_location(self, city: str, state: str = "", country: str = "") -> tuple[bool, str, float, float]:
        ok, display, lat, lon = self.resolve_location(city, state, country)
        if ok:
            self.set_coords(display, lat, lon)
        return ok, display, lat, lon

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
