# -*- coding: utf-8 -*-
"""
ULTRON Weather Module
=====================
Wetter-Informationen via OpenWeatherMap & Open-Meteo
"""

import os
import json
import requests
from typing import Dict, Optional, List
from datetime import datetime, timedelta

class WeatherService:
    """Wetter-Service fuer ULTRON"""
    
    def __init__(self, config_path: str = "config.json"):
        self.config = self._load_config(config_path)
        
        # OpenWeatherMap API
        self.owm_api_key = os.getenv("OPENWEATHERMAP_API_KEY") or self.config.get("weather", {}).get("api_key", "")
        
        # Standard-Standort
        self.default_city = self.config.get("weather", {}).get("city", "Berlin")
        self.default_country = self.config.get("weather", {}).get("country", "DE")
        
        # Wetter-Icons (ASCII)
        self.weather_icons = {
            "clear": "[sunny]",
            "clouds": "[cloudy]",
            "rain": "[rain]",
            "drizzle": "[drizzle]",
            "thunderstorm": "[storm]",
            "snow": "[snow]",
            "mist": "[mist]",
            "fog": "[fog]",
            "haze": "[haze]",
        }
        
        # Wind-Richtungen
        self.wind_directions = {
            "N": "Nord", "NE": "Nordost", "E": "Ost", "SE": "Suedost",
            "S": "Sued", "SW": "Suedwest", "W": "West", "NW": "Nordwest"
        }
    
    def _load_config(self, path: str) -> dict:
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    
    def _get_wind_direction(self, degrees: float) -> str:
        """Konvertiert Windrichtung in Text"""
        directions = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
        idx = round(degrees / 45) % 8
        return self.wind_directions[directions[idx]]
    
    def _get_weather_icon(self, condition: str) -> str:
        """Gibt passendes Wetter-Icon zurueck"""
        condition = condition.lower()
        for key, icon in self.weather_icons.items():
            if key in condition:
                return icon
        return "[temp]"
    
    # ===== OPEN-METEO (KOSTENLOS, KEIN API KEY) =====
    
    def get_weather_free(self, city: str = None) -> dict:
        """Holt Wetter via Open-Meteo (kostenlos)"""
        city = city or self.default_city
        
        # Erst Koordinaten holen
        coords = self._geocode_city(city)
        if not coords:
            return {"error": f"Stadt '{city}' nicht gefunden"}
        
        try:
            url = "https://api.open-meteo.com/v1/forecast"
            params = {
                "latitude": coords["lat"],
                "longitude": coords["lon"],
                "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m,wind_direction_10m",
                "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,weather_code",
                "timezone": "Europe/Berlin",
                "forecast_days": 7
            }
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            current = data.get("current", {})
            daily = data.get("daily", {})
            
            # Wetter-Code zu Text
            weather_codes = {
                0: "Klar", 1: "Ueberwiegend klar", 2: "Teilweise bewoelkt", 3: "Bewoelkt",
                45: "Nebel", 48: "Reifnebel",
                51: "Leichter Nieselregen", 53: "Nieselregen", 55: "Starker Nieselregen",
                61: "Leichter Regen", 63: "Regen", 65: "Starker Regen",
                71: "Leichter Schnee", 73: "Schnee", 75: "Starker Schnee",
                80: "Regenschauer", 81: "Schauer", 82: "Starke Schauer",
                95: "Gewitter", 96: "Gewitter mit Hagel", 99: "Schweres Gewitter"
            }
            
            weather_code = current.get("weather_code", 0)
            condition = weather_codes.get(weather_code, "Unbekannt")
            
            return {
                "city": city,
                "country": coords.get("country", ""),
                "temperature": current.get("temperature_2m"),
                "feels_like": current.get("apparent_temperature"),
                "humidity": current.get("relative_humidity_2m"),
                "condition": condition,
                "wind_speed": current.get("wind_speed_10m"),
                "wind_direction": self._get_wind_direction(current.get("wind_direction_10m", 0)),
                "precipitation": current.get("precipitation", 0),
                "forecast": [
                    {
                        "date": daily["time"][i] if daily.get("time") else "",
                        "max": daily["temperature_2m_max"][i] if daily.get("temperature_2m_max") else 0,
                        "min": daily["temperature_2m_min"][i] if daily.get("temperature_2m_min") else 0,
                        "condition": weather_codes.get(daily["weather_code"][i] if daily.get("weather_code") else 0, "")
                    }
                    for i in range(min(7, len(daily.get("time", []))))
                ]
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def _geocode_city(self, city: str) -> Optional[dict]:
        """Findet Koordinaten fuer eine Stadt"""
        try:
            url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=de"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            if data.get("results"):
                result = data["results"][0]
                return {
                    "lat": result["latitude"],
                    "lon": result["longitude"],
                    "name": result["name"],
                    "country": result.get("country", "")
                }
        except:
            pass
        return None
    
    # ===== OPENWEATHERMAP (MIT API KEY) =====
    
    def get_weather_owm(self, city: str = None) -> dict:
        """Holt Wetter via OpenWeatherMap"""
        if not self.owm_api_key:
            return self.get_weather_free(city)  # Fallback
        
        city = city or self.default_city
        
        try:
            url = "https://api.openweathermap.org/data/2.5/weather"
            params = {
                "q": f"{city},{self.default_country}",
                "appid": self.owm_api_key,
                "units": "metric",
                "lang": "de"
            }
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if data.get("cod") != 200:
                return {"error": data.get("message", "API Fehler")}
            
            weather = data.get("weather", [{}])[0]
            main = data.get("main", {})
            wind = data.get("wind", {})
            
            return {
                "city": data.get("name", city),
                "country": data.get("sys", {}).get("country", ""),
                "temperature": main.get("temp"),
                "feels_like": main.get("feels_like"),
                "humidity": main.get("humidity"),
                "condition": weather.get("description", "").title(),
                "condition_id": weather.get("main", ""),
                "wind_speed": wind.get("speed", 0) * 3.6,  # m/s zu km/h
                "wind_direction": self._get_wind_direction(wind.get("deg", 0)),
                "pressure": main.get("pressure"),
                "visibility": data.get("visibility", 0) / 1000,  # m zu km
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def get_forecast_owm(self, city: str = None, days: int = 5) -> List[dict]:
        """Holt Vorhersage via OpenWeatherMap"""
        if not self.owm_api_key:
            weather = self.get_weather_free(city)
            return weather.get("forecast", [])
        
        city = city or self.default_city
        
        try:
            url = "https://api.openweathermap.org/data/2.5/forecast"
            params = {
                "q": f"{city},{self.default_country}",
                "appid": self.owm_api_key,
                "units": "metric",
                "lang": "de"
            }
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if data.get("cod") != "200":
                return []
            
            # Gruppiere nach Tag
            daily = {}
            for item in data.get("list", []):
                date = item["dt_txt"].split(" ")[0]
                if date not in daily:
                    daily[date] = {
                        "temps": [],
                        "conditions": [],
                        "rain": 0
                    }
                daily[date]["temps"].append(item["main"]["temp"])
                daily[date]["conditions"].append(item["weather"][0]["description"])
                daily[date]["rain"] += item.get("rain", {}).get("3h", 0)
            
            forecast = []
            for date, info in list(daily.items())[:days]:
                forecast.append({
                    "date": date,
                    "max": max(info["temps"]),
                    "min": min(info["temps"]),
                    "condition": max(set(info["conditions"]), key=info["conditions"].count),
                    "rain": info["rain"]
                })
            
            return forecast
            
        except:
            return []
    
    # ===== HAUPT-FUNKTIONEN =====
    
    def get_current(self, city: str = None) -> str:
        """Gibt aktuelles Wetter als Text"""
        if self.owm_api_key:
            weather = self.get_weather_owm(city)
        else:
            weather = self.get_weather_free(city)
        
        if "error" in weather:
            return f"[!] Wetterfehler: {weather['error']}"
        
        icon = self._get_weather_icon(weather.get("condition_id", weather.get("condition", "")))
        
        return f"""
{icon} WETTER IN {weather['city'].upper()}, {weather.get('country', '')}
{'='*40}

Temperatur: {weather['temperature']:.1f} C
Gefuehlt wie: {weather['feels_like']:.1f} C
Luftfeuchtigkeit: {weather['humidity']}%
Zustand: {weather['condition']}
Wind: {weather['wind_speed']:.1f} km/h aus {weather['wind_direction']}
"""
    
    def get_forecast_text(self, city: str = None, days: int = 5) -> str:
        """Gibt Vorhersage als Text"""
        if self.owm_api_key:
            forecast = self.get_forecast_owm(city, days)
        else:
            weather = self.get_weather_free(city)
            forecast = weather.get("forecast", [])
        
        if not forecast:
            return "[!] Keine Vorhersage verfuegbar"
        
        city = city or self.default_city
        
        text = f"""
WETTER-VORHERSAGE FUER {city.upper()}
{'='*40}
"""
        
        weekdays = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]
        
        for day in forecast[:days]:
            date = datetime.strptime(day["date"], "%Y-%m-%d")
            weekday = weekdays[date.weekday()]
            icon = self._get_weather_icon(day.get("condition", ""))
            
            text += f"\n{weekday} {date.strftime('%d.%m')}: {icon} {day['min']:.0f} - {day['max']:.0f} C | {day['condition']}"
        
        return text
    
    def should_take_umbrella(self, city: str = None) -> str:
        """Prueft ob Regenschirm noetig"""
        if self.owm_api_key:
            weather = self.get_weather_owm(city)
        else:
            weather = self.get_weather_free(city)
        
        if "error" in weather:
            return "[?] Kann Wetter nicht abrufen"
        
        condition = weather.get("condition", "").lower()
        rain_keywords = ["regen", "rain", "drizzle", "niesel", "schauer", "shower", "thunderstorm", "gewitter"]
        
        if any(kw in condition for kw in rain_keywords):
            return f"[!] JA! Es gibt {weather['condition']}. Nimm einen Regenschirm mit!"
        elif weather.get("precipitation", 0) > 0:
            return f"[?] Vorsichtshalber ja - {weather.get('precipitation', 0)} mm Niederschlag erwartet"
        else:
            return f"[OK] Nein, kein Regen in Sicht. Es ist {weather['condition']}."
    
    def get_temp(self, city: str = None) -> str:
        """Gibt nur Temperatur zurueck"""
        if self.owm_api_key:
            weather = self.get_weather_owm(city)
        else:
            weather = self.get_weather_free(city)
        
        if "error" in weather:
            return "[?] Temperatur nicht verfuegbar"
        
        return f"In {weather['city']} sind es gerade {weather['temperature']:.1f} C (gefuehlt {weather['feels_like']:.1f} C)"
    
    def compare_weather(self, city1: str, city2: str) -> str:
        """Vergleicht Wetter zweier Staedte"""
        w1 = self.get_weather_free(city1)
        w2 = self.get_weather_free(city2)
        
        if "error" in w1 or "error" in w2:
            return "[!] Konnte Wetter nicht vergleichen"
        
        diff = w1["temperature"] - w2["temperature"]
        warmer = city1 if diff > 0 else city2
        
        return f"""
WETTER-VERGLEICH
{'='*40}

{w1['city']}: {w1['temperature']:.1f} C, {w1['condition']}
{w2['city']}: {w2['temperature']:.1f} C, {w2['condition']}

{warmer} ist {abs(diff):.1f} C waermer
"""


# Globale Instanz
_weather = None

def get_weather_service() -> WeatherService:
    global _weather
    if _weather is None:
        _weather = WeatherService()
    return _weather


# ===== ENGLISH FUNCTION NAMES (Windows compatible) =====

def get_weather(city: str = None) -> str:
    return get_weather_service().get_current(city)

def get_forecast(city: str = None, days: int = 5) -> str:
    return get_weather_service().get_forecast_text(city, days)

def get_temperature(city: str = None) -> str:
    return get_weather_service().get_temp(city)

def need_umbrella(city: str = None) -> str:
    return get_weather_service().should_take_umbrella(city)

def compare_cities(city1: str, city2: str) -> str:
    return get_weather_service().compare_weather(city1, city2)


# ===== GERMAN ALIASES (backwards compatible) =====

wetter = get_weather
vorhersage = get_forecast
temperatur = get_temperature
regenschirm = need_umbrella
wetter_vergleich = compare_cities
