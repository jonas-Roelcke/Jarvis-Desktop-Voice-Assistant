# -*- coding: utf-8 -*-
"""
ULTRON Smart Home Integration
=============================
Steuerung von Philips Hue, Smart Plugs, und mehr
"""

import os
import json
import requests
from typing import List, Dict, Optional
from datetime import datetime, timedelta

class SmartHomeHub:
    """Zentrale Smart Home Steuerung"""
    
    def __init__(self, config_path: str = "config.json"):
        self.config = self._load_config(config_path)
        
        # Philips Hue
        self.hue_bridge_ip = os.getenv("HUE_BRIDGE_IP") or self.config.get("smart_home", {}).get("hue_bridge_ip", "")
        self.hue_username = os.getenv("HUE_USERNAME") or self.config.get("smart_home", {}).get("hue_username", "")
        
        # Geraete-Registry
        self.devices_file = "data/smart_devices.json"
        self.devices = self._load_devices()
        
        # Szenen
        self.scenes = {
            "arbeit": {"brightness": 254, "color_temp": 350, "on": True},
            "entspannung": {"brightness": 150, "color_temp": 450, "on": True},
            "film": {"brightness": 50, "color_temp": 500, "on": True},
            "nacht": {"brightness": 20, "color_temp": 500, "on": True},
            "aus": {"on": False},
            "party": {"brightness": 254, "hue": 0, "sat": 254, "on": True},
            "konzentration": {"brightness": 254, "color_temp": 250, "on": True},
            "romantik": {"brightness": 100, "color_temp": 500, "on": True}
        }
        
        # Raeume
        self.rooms = self._load_rooms()
        
    def _load_config(self, path: str) -> dict:
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    
    def _load_devices(self) -> dict:
        try:
            with open(self.devices_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {"lights": {}, "plugs": {}, "sensors": {}}
    
    def _save_devices(self):
        os.makedirs("data", exist_ok=True)
        with open(self.devices_file, 'w', encoding='utf-8') as f:
            json.dump(self.devices, f, indent=2, ensure_ascii=False)
    
    def _load_rooms(self) -> dict:
        """Laedt Raum-Konfiguration"""
        return self.config.get("smart_home", {}).get("rooms", {
            "wohnzimmer": ["lampe1", "lampe2", "stehlampe"],
            "schlafzimmer": ["nachttisch_links", "nachttisch_rechts", "deckenlampe"],
            "kueche": ["kuechenlampe", "unterbau"],
            "buero": ["schreibtischlampe", "decke_buero"],
            "bad": ["badlampe", "spiegel"]
        })
    
    # ===== PHILIPS HUE =====
    
    def hue_api(self, endpoint: str, method: str = "GET", data: dict = None) -> Optional[dict]:
        """Macht API-Aufruf an Hue Bridge"""
        if not self.hue_bridge_ip or not self.hue_username:
            return None
        
        url = f"http://{self.hue_bridge_ip}/api/{self.hue_username}/{endpoint}"
        
        try:
            if method == "GET":
                response = requests.get(url, timeout=5)
            elif method == "PUT":
                response = requests.put(url, json=data, timeout=5)
            elif method == "POST":
                response = requests.post(url, json=data, timeout=5)
            else:
                return None
            
            return response.json()
        except Exception as e:
            print(f"[!] Hue API Fehler: {e}")
            return None
    
    def discover_hue_bridge(self) -> str:
        """Findet Hue Bridge im Netzwerk"""
        try:
            response = requests.get("https://discovery.meethue.com/", timeout=10)
            bridges = response.json()
            if bridges:
                return bridges[0].get("internalipaddress", "")
        except:
            pass
        return ""
    
    def get_all_lights(self) -> dict:
        """Holt alle Lichter von der Hue Bridge"""
        result = self.hue_api("lights")
        return result if isinstance(result, dict) else {}
    
    def get_light_state(self, light_id: str) -> Optional[dict]:
        """Holt Status eines Lichts"""
        result = self.hue_api(f"lights/{light_id}")
        return result if isinstance(result, dict) else None
    
    def set_light_state(self, light_id: str, state: dict) -> bool:
        """Setzt Status eines Lichts"""
        result = self.hue_api(f"lights/{light_id}/state", "PUT", state)
        return result is not None
    
    def light_on(self, target: str = None) -> str:
        """Schaltet Licht an"""
        if not self.hue_bridge_ip:
            return "Hue Bridge nicht konfiguriert. Bitte HUE_BRIDGE_IP setzen."
        
        if target:
            # Spezifisches Licht oder Raum
            if target.lower() in self.rooms:
                # Raum
                for light in self.rooms[target.lower()]:
                    self._set_light_by_name(light, {"on": True})
                return f"Lichter im {target} eingeschaltet."
            else:
                # Einzelnes Licht
                self._set_light_by_name(target, {"on": True})
                return f"{target} eingeschaltet."
        else:
            # Alle Lichter
            lights = self.get_all_lights()
            for light_id in lights:
                self.set_light_state(light_id, {"on": True})
            return "Alle Lichter eingeschaltet."
    
    def light_off(self, target: str = None) -> str:
        """Schaltet Licht aus"""
        if not self.hue_bridge_ip:
            return "Hue Bridge nicht konfiguriert."
        
        if target:
            if target.lower() in self.rooms:
                for light in self.rooms[target.lower()]:
                    self._set_light_by_name(light, {"on": False})
                return f"Lichter im {target} ausgeschaltet."
            else:
                self._set_light_by_name(target, {"on": False})
                return f"{target} ausgeschaltet."
        else:
            lights = self.get_all_lights()
            for light_id in lights:
                self.set_light_state(light_id, {"on": False})
            return "Alle Lichter ausgeschaltet."
    
    def _set_light_by_name(self, name: str, state: dict):
        """Setzt Licht anhand des Namens"""
        lights = self.get_all_lights()
        for light_id, light_data in lights.items():
            if light_data.get("name", "").lower() == name.lower():
                self.set_light_state(light_id, state)
                return
    
    def set_brightness(self, level: int, target: str = None) -> str:
        """Setzt Helligkeit (0-100)"""
        bri = int(level * 2.54)  # 0-100 -> 0-254
        
        if target:
            if target.lower() in self.rooms:
                for light in self.rooms[target.lower()]:
                    self._set_light_by_name(light, {"bri": bri, "on": True})
                return f"Helligkeit im {target} auf {level}% gesetzt."
            else:
                self._set_light_by_name(target, {"bri": bri, "on": True})
                return f"{target} auf {level}% gesetzt."
        else:
            lights = self.get_all_lights()
            for light_id in lights:
                self.set_light_state(light_id, {"bri": bri, "on": True})
            return f"Helligkeit auf {level}% gesetzt."
    
    def set_color(self, color: str, target: str = None) -> str:
        """Setzt Farbe"""
        # Farb-Mapping (Hue-Werte: 0-65535)
        colors = {
            "rot": {"hue": 0, "sat": 254},
            "orange": {"hue": 5000, "sat": 254},
            "gelb": {"hue": 10000, "sat": 254},
            "gruen": {"hue": 25000, "sat": 254},
            "blau": {"hue": 46000, "sat": 254},
            "lila": {"hue": 50000, "sat": 254},
            "pink": {"hue": 56000, "sat": 254},
            "weiss": {"sat": 0}
        }
        
        color_state = colors.get(color.lower(), colors["weiss"])
        color_state["on"] = True
        
        if target:
            if target.lower() in self.rooms:
                for light in self.rooms[target.lower()]:
                    self._set_light_by_name(light, color_state)
                return f"{target} auf {color} gesetzt."
            else:
                self._set_light_by_name(target, color_state)
                return f"{target} auf {color} gesetzt."
        else:
            lights = self.get_all_lights()
            for light_id in lights:
                self.set_light_state(light_id, color_state)
            return f"Farbe auf {color} gesetzt."
    
    def scene(self, scene_name: str, target: str = None) -> str:
        """Aktiviert eine Szene"""
        if scene_name.lower() not in self.scenes:
            available = ", ".join(self.scenes.keys())
            return f"Szene '{scene_name}' nicht gefunden. Verfuegbar: {available}"
        
        scene_state = self.scenes[scene_name.lower()]
        
        if target:
            if target.lower() in self.rooms:
                for light in self.rooms[target.lower()]:
                    self._set_light_by_name(light, scene_state)
                return f"Szene '{scene_name}' im {target} aktiviert."
            else:
                self._set_light_by_name(target, scene_state)
                return f"Szene '{scene_name}' fuer {target} aktiviert."
        else:
            lights = self.get_all_lights()
            for light_id in lights:
                self.set_light_state(light_id, scene_state)
            return f"Szene '{scene_name}' aktiviert."
    
    # ===== ROUTINEN =====
    
    def good_morning(self) -> str:
        """Morgenroutine"""
        actions = []
        
        # Lichter langsam heller
        self.scene("arbeit")
        actions.append("Lichter auf Arbeitsmodus gesetzt")
        
        return f"Guten Morgen! {', '.join(actions)}."
    
    def good_night(self) -> str:
        """Nachtroutine"""
        actions = []
        
        # Alle Lichter aus
        self.light_off()
        actions.append("Alle Lichter ausgeschaltet")
        
        return f"Gute Nacht! {', '.join(actions)}."
    
    def leaving_home(self) -> str:
        """Routine beim Verlassen"""
        self.light_off()
        return "Auf Wiedersehen! Alle Geraete ausgeschaltet."
    
    def coming_home(self) -> str:
        """Routine bei Ankunft"""
        hour = datetime.now().hour
        if 6 <= hour < 18:
            self.scene("arbeit")
        else:
            self.scene("entspannung")
        return "Willkommen zurueck! Lichter eingeschaltet."
    
    # ===== STATUS =====
    
    def get_status(self) -> str:
        """Gibt Smart Home Status zurueck"""
        lines = ["=== Smart Home Status ==="]
        
        lights = self.get_all_lights()
        on_count = sum(1 for l in lights.values() if l.get("state", {}).get("on", False))
        lines.append(f"Lichter: {on_count}/{len(lights)} an")
        
        for name, light_data in lights.items():
            state = light_data.get("state", {})
            status = "AN" if state.get("on") else "AUS"
            brightness = state.get("bri", 0)
            lines.append(f"  - {light_data.get('name', name)}: {status} ({int(brightness/2.54)}%)")
        
        return "\n".join(lines)


# ===== SINGLETON & HELPER =====

_smart_home_instance = None

def get_smart_home() -> SmartHomeHub:
    """Holt SmartHome-Instanz (Singleton)"""
    global _smart_home_instance
    if _smart_home_instance is None:
        _smart_home_instance = SmartHomeHub()
    return _smart_home_instance

# English function names (for Windows compatibility)
def light_on(target: str = None) -> str:
    return get_smart_home().light_on(target)

def light_off(target: str = None) -> str:
    return get_smart_home().light_off(target)

def scene(scene_name: str, target: str = None) -> str:
    return get_smart_home().scene(scene_name, target)

def good_morning() -> str:
    return get_smart_home().good_morning()

def good_night() -> str:
    return get_smart_home().good_night()

# German aliases (for backwards compatibility)
licht_an = light_on
licht_aus = light_off
szene = scene
guten_morgen = good_morning
gute_nacht = good_night
