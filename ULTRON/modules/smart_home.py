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
        
        # Geräte-Registry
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
        
        # Räume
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
        """Lädt Raum-Konfiguration"""
        return self.config.get("smart_home", {}).get("rooms", {
            "wohnzimmer": ["lampe1", "lampe2", "stehlampe"],
            "schlafzimmer": ["nachttisch_links", "nachttisch_rechts", "deckenlampe"],
            "küche": ["küchenlampe", "unterbau"],
            "büro": ["schreibtischlampe", "decke_büro"],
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
            print(f"❌ Hue API Fehler: {e}")
            return None
    
    def discover_hue_bridge(self) -> str:
        """Findet Hue Bridge im Netzwerk"""
        try:
            response = requests.get("https://discovery.meethue.com/", timeout=10)
            bridges = response.json()
            
            if bridges:
                self.hue_bridge_ip = bridges[0]["internalipaddress"]
                return f"✅ Hue Bridge gefunden: {self.hue_bridge_ip}"
            else:
                return "❌ Keine Hue Bridge gefunden"
        except:
            return "❌ Suche fehlgeschlagen"
    
    def register_hue(self) -> str:
        """Registriert ULTRON bei Hue Bridge (Button muss gedrückt sein!)"""
        if not self.hue_bridge_ip:
            return "❌ Keine Bridge IP. Führe erst discover_hue_bridge() aus."
        
        try:
            response = requests.post(
                f"http://{self.hue_bridge_ip}/api",
                json={"devicetype": "ultron#assistant"},
                timeout=10
            )
            result = response.json()[0]
            
            if "success" in result:
                self.hue_username = result["success"]["username"]
                return f"✅ Registriert! Username: {self.hue_username}"
            else:
                return "❌ Drücke den Button auf der Bridge und versuche es nochmal"
        except Exception as e:
            return f"❌ Fehler: {e}"
    
    def get_all_lights(self) -> Dict[str, dict]:
        """Holt alle Lampen von Hue Bridge"""
        result = self.hue_api("lights")
        if result:
            # Speichere in lokaler Registry
            for light_id, light_data in result.items():
                self.devices["lights"][light_id] = {
                    "name": light_data.get("name", f"Lampe {light_id}"),
                    "type": light_data.get("type", "unknown"),
                    "state": light_data.get("state", {})
                }
            self._save_devices()
        return result or {}
    
    def light_on(self, light_id: str = None, name: str = None) -> str:
        """Schaltet Lampe ein"""
        lid = self._resolve_light_id(light_id, name)
        if not lid:
            return "❌ Lampe nicht gefunden"
        
        result = self.hue_api(f"lights/{lid}/state", "PUT", {"on": True})
        if result:
            return f"✅ Lampe {lid} eingeschaltet"
        return "❌ Fehler beim Einschalten"
    
    def light_off(self, light_id: str = None, name: str = None) -> str:
        """Schaltet Lampe aus"""
        lid = self._resolve_light_id(light_id, name)
        if not lid:
            return "❌ Lampe nicht gefunden"
        
        result = self.hue_api(f"lights/{lid}/state", "PUT", {"on": False})
        if result:
            return f"✅ Lampe {lid} ausgeschaltet"
        return "❌ Fehler beim Ausschalten"
    
    def set_brightness(self, brightness: int, light_id: str = None, name: str = None) -> str:
        """Setzt Helligkeit (0-100)"""
        lid = self._resolve_light_id(light_id, name)
        if not lid:
            return "❌ Lampe nicht gefunden"
        
        # Konvertiere 0-100 zu 1-254
        bri = max(1, min(254, int(brightness * 2.54)))
        
        result = self.hue_api(f"lights/{lid}/state", "PUT", {"bri": bri, "on": True})
        if result:
            return f"✅ Helligkeit auf {brightness}% gesetzt"
        return "❌ Fehler"
    
    def set_color(self, color: str, light_id: str = None, name: str = None) -> str:
        """Setzt Farbe (Name oder Hex)"""
        lid = self._resolve_light_id(light_id, name)
        if not lid:
            return "❌ Lampe nicht gefunden"
        
        # Farb-Mapping
        colors = {
            "rot": {"hue": 0, "sat": 254},
            "orange": {"hue": 5000, "sat": 254},
            "gelb": {"hue": 10000, "sat": 254},
            "grün": {"hue": 25000, "sat": 254},
            "blau": {"hue": 46000, "sat": 254},
            "lila": {"hue": 50000, "sat": 254},
            "pink": {"hue": 56000, "sat": 254},
            "weiß": {"sat": 0, "ct": 350},
            "warmweiß": {"sat": 0, "ct": 450},
            "kaltweiß": {"sat": 0, "ct": 200}
        }
        
        color_data = colors.get(color.lower())
        if not color_data:
            return f"❌ Farbe '{color}' nicht bekannt. Verfügbar: {', '.join(colors.keys())}"
        
        color_data["on"] = True
        result = self.hue_api(f"lights/{lid}/state", "PUT", color_data)
        if result:
            return f"✅ Farbe auf {color} gesetzt"
        return "❌ Fehler"
    
    def _resolve_light_id(self, light_id: str = None, name: str = None) -> Optional[str]:
        """Findet Lampen-ID nach Name oder ID"""
        if light_id:
            return light_id
        
        if name:
            # Suche in lokaler Registry
            for lid, light in self.devices.get("lights", {}).items():
                if name.lower() in light.get("name", "").lower():
                    return lid
            
            # Suche auf Bridge
            lights = self.get_all_lights()
            for lid, light in lights.items():
                if name.lower() in light.get("name", "").lower():
                    return lid
        
        return None
    
    # ===== RÄUME & SZENEN =====
    
    def room_on(self, room: str) -> str:
        """Schaltet alle Lampen in einem Raum ein"""
        if room.lower() not in self.rooms:
            return f"❌ Raum '{room}' nicht gefunden. Verfügbar: {', '.join(self.rooms.keys())}"
        
        lights = self.rooms[room.lower()]
        for light_name in lights:
            self.light_on(name=light_name)
        
        return f"✅ {room} eingeschaltet"
    
    def room_off(self, room: str) -> str:
        """Schaltet alle Lampen in einem Raum aus"""
        if room.lower() not in self.rooms:
            return f"❌ Raum '{room}' nicht gefunden"
        
        lights = self.rooms[room.lower()]
        for light_name in lights:
            self.light_off(name=light_name)
        
        return f"✅ {room} ausgeschaltet"
    
    def all_lights_off(self) -> str:
        """Schaltet ALLE Lampen aus"""
        lights = self.get_all_lights()
        for lid in lights.keys():
            self.light_off(light_id=lid)
        return "✅ Alle Lampen ausgeschaltet"
    
    def all_lights_on(self) -> str:
        """Schaltet ALLE Lampen ein"""
        lights = self.get_all_lights()
        for lid in lights.keys():
            self.light_on(light_id=lid)
        return "✅ Alle Lampen eingeschaltet"
    
    def set_scene(self, scene_name: str, room: str = None) -> str:
        """Aktiviert eine Szene"""
        if scene_name.lower() not in self.scenes:
            return f"❌ Szene '{scene_name}' nicht gefunden. Verfügbar: {', '.join(self.scenes.keys())}"
        
        scene = self.scenes[scene_name.lower()]
        
        if room:
            # Nur für einen Raum
            if room.lower() not in self.rooms:
                return f"❌ Raum '{room}' nicht gefunden"
            
            lights = self.rooms[room.lower()]
            for light_name in lights:
                lid = self._resolve_light_id(name=light_name)
                if lid:
                    self.hue_api(f"lights/{lid}/state", "PUT", scene)
            
            return f"✅ Szene '{scene_name}' in {room} aktiviert"
        else:
            # Für alle Lampen
            all_lights = self.get_all_lights()
            for lid in all_lights.keys():
                self.hue_api(f"lights/{lid}/state", "PUT", scene)
            
            return f"✅ Szene '{scene_name}' aktiviert"
    
    def add_scene(self, name: str, settings: dict) -> str:
        """Fügt neue Szene hinzu"""
        self.scenes[name.lower()] = settings
        
        # Speichere in Config
        if "smart_home" not in self.config:
            self.config["smart_home"] = {}
        if "custom_scenes" not in self.config["smart_home"]:
            self.config["smart_home"]["custom_scenes"] = {}
        
        self.config["smart_home"]["custom_scenes"][name] = settings
        
        with open("config.json", 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
        
        return f"✅ Szene '{name}' gespeichert"
    
    # ===== ROUTINEN =====
    
    def good_morning(self) -> str:
        """Morgen-Routine"""
        results = []
        
        # Licht an im Schlafzimmer (sanft)
        self.set_scene("arbeit", "schlafzimmer")
        results.append("💡 Schlafzimmer: Arbeitslicht")
        
        # Küche an
        self.room_on("küche")
        results.append("💡 Küche eingeschaltet")
        
        return "🌅 Guten Morgen Routine:\n" + "\n".join(results)
    
    def good_night(self) -> str:
        """Nacht-Routine"""
        # Alles aus außer Schlafzimmer Nachtlicht
        self.all_lights_off()
        self.set_scene("nacht", "schlafzimmer")
        
        return "🌙 Gute Nacht! Alle Lichter aus, Nachtlicht im Schlafzimmer."
    
    def leaving_home(self) -> str:
        """Verlassen-Routine"""
        self.all_lights_off()
        return "👋 Alles ausgeschaltet. Bis später!"
    
    def coming_home(self) -> str:
        """Heimkommen-Routine"""
        hour = datetime.now().hour
        
        if hour < 18:
            # Tagsüber
            self.set_scene("arbeit", "wohnzimmer")
        else:
            # Abends
            self.set_scene("entspannung", "wohnzimmer")
        
        return "🏠 Willkommen zuhause! Wohnzimmer ist bereit."
    
    # ===== STATUS =====
    
    def get_status(self) -> str:
        """Gibt Smart Home Status zurück"""
        lights = self.get_all_lights()
        
        on_count = sum(1 for l in lights.values() if l.get("state", {}).get("on", False))
        off_count = len(lights) - on_count
        
        status = f"""
🏠 SMART HOME STATUS
{'='*40}

💡 Lampen: {len(lights)} total
   ✅ An: {on_count}
   ⚫ Aus: {off_count}

🏠 Räume: {', '.join(self.rooms.keys())}
🎨 Szenen: {', '.join(self.scenes.keys())}
"""
        
        if lights:
            status += "\n📋 LAMPEN DETAILS:\n"
            for lid, light in lights.items():
                state = "✅" if light.get("state", {}).get("on") else "⚫"
                name = light.get("name", f"Lampe {lid}")
                status += f"   {state} {name}\n"
        
        return status


# Globale Instanz
_smart_home = None

def get_smart_home() -> SmartHomeHub:
    global _smart_home
    if _smart_home is None:
        _smart_home = SmartHomeHub()
    return _smart_home


# Convenience Funktionen für ULTRON
def licht_an(name: str = None) -> str:
    if name:
        return get_smart_home().light_on(name=name)
    return get_smart_home().all_lights_on()

def licht_aus(name: str = None) -> str:
    if name:
        return get_smart_home().light_off(name=name)
    return get_smart_home().all_lights_off()

def helligkeit(prozent: int, name: str = None) -> str:
    return get_smart_home().set_brightness(prozent, name=name)

def farbe(farbe: str, name: str = None) -> str:
    return get_smart_home().set_color(farbe, name=name)

def szene(name: str, raum: str = None) -> str:
    return get_smart_home().set_scene(name, raum)

def raum_an(raum: str) -> str:
    return get_smart_home().room_on(raum)

def raum_aus(raum: str) -> str:
    return get_smart_home().room_off(raum)

def guten_morgen() -> str:
    return get_smart_home().good_morning()

def gute_nacht() -> str:
    return get_smart_home().good_night()

def status() -> str:
    return get_smart_home().get_status()
