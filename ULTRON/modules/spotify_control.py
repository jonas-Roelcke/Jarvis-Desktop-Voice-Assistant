# -*- coding: utf-8 -*-
"""
ULTRON Spotify Control
======================
Musik-Steuerung via Spotify API
"""

import os
import json
import webbrowser
import requests
from typing import List, Dict, Optional
from urllib.parse import urlencode
import base64
from datetime import datetime, timedelta

class SpotifyController:
    """Spotify Musik-Steuerung"""
    
    def __init__(self, config_path: str = "config.json"):
        self.config = self._load_config(config_path)
        
        # Spotify API Credentials
        self.client_id = os.getenv("SPOTIFY_CLIENT_ID") or self.config.get("spotify", {}).get("client_id", "")
        self.client_secret = os.getenv("SPOTIFY_CLIENT_SECRET") or self.config.get("spotify", {}).get("client_secret", "")
        self.redirect_uri = self.config.get("spotify", {}).get("redirect_uri", "http://localhost:8888/callback")
        
        # Token Storage
        self.token_file = "data/spotify_token.json"
        self.access_token = None
        self.refresh_token = None
        self.token_expires = None
        
        self._load_tokens()
        
        # Scopes fuer API-Zugriff
        self.scopes = [
            "user-read-playback-state",
            "user-modify-playback-state",
            "user-read-currently-playing",
            "playlist-read-private",
            "playlist-read-collaborative",
            "user-library-read",
            "user-top-read",
            "user-read-recently-played"
        ]
    
    def _load_config(self, path: str) -> dict:
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    
    def _load_tokens(self):
        """Laedt gespeicherte Tokens"""
        try:
            with open(self.token_file, 'r') as f:
                data = json.load(f)
                self.access_token = data.get("access_token")
                self.refresh_token = data.get("refresh_token")
                expires = data.get("expires_at")
                if expires:
                    self.token_expires = datetime.fromisoformat(expires)
        except:
            pass
    
    def _save_tokens(self):
        """Speichert Tokens"""
        os.makedirs("data", exist_ok=True)
        with open(self.token_file, 'w') as f:
            json.dump({
                "access_token": self.access_token,
                "refresh_token": self.refresh_token,
                "expires_at": self.token_expires.isoformat() if self.token_expires else None
            }, f)
    
    def _get_auth_header(self) -> dict:
        """Erstellt Authorization Header"""
        if self.access_token:
            return {"Authorization": f"Bearer {self.access_token}"}
        return {}
    
    def _api_request(self, endpoint: str, method: str = "GET", data: dict = None) -> Optional[dict]:
        """Macht API-Anfrage an Spotify"""
        if not self.access_token:
            return None
        
        # Token refresh wenn noetig
        if self.token_expires and datetime.now() >= self.token_expires:
            self._refresh_access_token()
        
        url = f"https://api.spotify.com/v1/{endpoint}"
        headers = self._get_auth_header()
        
        try:
            if method == "GET":
                response = requests.get(url, headers=headers, timeout=10)
            elif method == "PUT":
                response = requests.put(url, headers=headers, json=data, timeout=10)
            elif method == "POST":
                response = requests.post(url, headers=headers, json=data, timeout=10)
            else:
                return None
            
            if response.status_code == 204:  # No content
                return {"success": True}
            
            if response.status_code == 200:
                return response.json()
            
            print(f"[!] Spotify API Error: {response.status_code}")
            return None
            
        except Exception as e:
            print(f"[!] Spotify Fehler: {e}")
            return None
    
    # ===== AUTHENTIFIZIERUNG =====
    
    def get_auth_url(self) -> str:
        """Generiert Auth-URL fuer Benutzer"""
        params = {
            "client_id": self.client_id,
            "response_type": "code",
            "redirect_uri": self.redirect_uri,
            "scope": " ".join(self.scopes),
            "show_dialog": "true"
        }
        return f"https://accounts.spotify.com/authorize?{urlencode(params)}"
    
    def start_auth(self) -> str:
        """Startet Auth-Prozess im Browser"""
        if not self.client_id:
            return "[!] Spotify Client ID nicht konfiguriert"
        
        url = self.get_auth_url()
        webbrowser.open(url)
        return f"Browser geoeffnet. Nach Login den Code aus der URL kopieren."
    
    def complete_auth(self, auth_code: str) -> str:
        """Schliesst Auth mit Code ab"""
        if not self.client_id or not self.client_secret:
            return "[!] Spotify nicht konfiguriert"
        
        # Token holen
        auth_header = base64.b64encode(
            f"{self.client_id}:{self.client_secret}".encode()
        ).decode()
        
        try:
            response = requests.post(
                "https://accounts.spotify.com/api/token",
                headers={
                    "Authorization": f"Basic {auth_header}",
                    "Content-Type": "application/x-www-form-urlencoded"
                },
                data={
                    "grant_type": "authorization_code",
                    "code": auth_code,
                    "redirect_uri": self.redirect_uri
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                self.access_token = data["access_token"]
                self.refresh_token = data.get("refresh_token")
                self.token_expires = datetime.now() + timedelta(seconds=data["expires_in"])
                self._save_tokens()
                return "[OK] Spotify verbunden!"
            else:
                return f"[!] Auth fehlgeschlagen: {response.text}"
                
        except Exception as e:
            return f"[!] Fehler: {e}"
    
    def _refresh_access_token(self) -> bool:
        """Erneuert Access Token"""
        if not self.refresh_token:
            return False
        
        auth_header = base64.b64encode(
            f"{self.client_id}:{self.client_secret}".encode()
        ).decode()
        
        try:
            response = requests.post(
                "https://accounts.spotify.com/api/token",
                headers={
                    "Authorization": f"Basic {auth_header}",
                    "Content-Type": "application/x-www-form-urlencoded"
                },
                data={
                    "grant_type": "refresh_token",
                    "refresh_token": self.refresh_token
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                self.access_token = data["access_token"]
                self.token_expires = datetime.now() + timedelta(seconds=data["expires_in"])
                self._save_tokens()
                return True
                
        except:
            pass
        
        return False
    
    # ===== PLAYBACK KONTROLLE =====
    
    def play(self) -> str:
        """Startet Wiedergabe"""
        result = self._api_request("me/player/play", "PUT")
        if result:
            return "[>] Wiedergabe gestartet"
        return "[!] Konnte nicht starten"
    
    def pause(self) -> str:
        """Pausiert Wiedergabe"""
        result = self._api_request("me/player/pause", "PUT")
        if result:
            return "[||] Pausiert"
        return "[!] Konnte nicht pausieren"
    
    def next_track(self) -> str:
        """Naechster Song"""
        result = self._api_request("me/player/next", "POST")
        if result:
            return "[>>] Naechster Song"
        return "[!] Fehler"
    
    def previous_track(self) -> str:
        """Vorheriger Song"""
        result = self._api_request("me/player/previous", "POST")
        if result:
            return "[<<] Vorheriger Song"
        return "[!] Fehler"
    
    def set_volume(self, volume: int) -> str:
        """Setzt Lautstaerke (0-100)"""
        volume = max(0, min(100, volume))
        result = self._api_request(f"me/player/volume?volume_percent={volume}", "PUT")
        if result:
            return f"[OK] Lautstaerke: {volume}%"
        return "[!] Fehler"
    
    def shuffle(self, state: bool = True) -> str:
        """Shuffle an/aus"""
        result = self._api_request(f"me/player/shuffle?state={str(state).lower()}", "PUT")
        if result:
            return f"[OK] Shuffle {'an' if state else 'aus'}"
        return "[!] Fehler"
    
    def repeat(self, state: str = "track") -> str:
        """Repeat mode: track, context, off"""
        result = self._api_request(f"me/player/repeat?state={state}", "PUT")
        if result:
            modes = {"track": "Song wiederholen", "context": "Playlist wiederholen", "off": "Kein Repeat"}
            return f"[OK] {modes.get(state, '')}"
        return "[!] Fehler"
    
    # ===== SUCHE & ABSPIELEN =====
    
    def search(self, query: str, type: str = "track", limit: int = 10) -> List[dict]:
        """Sucht nach Musik"""
        result = self._api_request(f"search?q={query}&type={type}&limit={limit}")
        if not result:
            return []
        
        items = []
        key = f"{type}s"  # tracks, artists, albums, playlists
        
        if key in result:
            for item in result[key].get("items", []):
                if type == "track":
                    items.append({
                        "name": item["name"],
                        "artist": item["artists"][0]["name"] if item["artists"] else "Unknown",
                        "album": item["album"]["name"] if item.get("album") else "",
                        "uri": item["uri"],
                        "id": item["id"]
                    })
                elif type == "artist":
                    items.append({
                        "name": item["name"],
                        "uri": item["uri"],
                        "id": item["id"],
                        "followers": item.get("followers", {}).get("total", 0)
                    })
                elif type == "playlist":
                    items.append({
                        "name": item["name"],
                        "owner": item["owner"]["display_name"],
                        "uri": item["uri"],
                        "id": item["id"],
                        "tracks": item["tracks"]["total"]
                    })
        
        return items
    
    def play_track(self, query: str) -> str:
        """Sucht und spielt einen Song"""
        tracks = self.search(query, "track", 1)
        if not tracks:
            return f"[!] Nichts gefunden fuer '{query}'"
        
        track = tracks[0]
        result = self._api_request("me/player/play", "PUT", {"uris": [track["uri"]]})
        
        if result:
            return f"[>] Spiele: {track['name']} von {track['artist']}"
        return "[!] Konnte nicht abspielen"
    
    def play_artist(self, query: str) -> str:
        """Spielt Top-Songs eines Kuenstlers"""
        artists = self.search(query, "artist", 1)
        if not artists:
            return f"[!] Kuenstler '{query}' nicht gefunden"
        
        artist = artists[0]
        result = self._api_request("me/player/play", "PUT", {"context_uri": f"spotify:artist:{artist['id']}"})
        
        if result:
            return f"[>] Spiele Musik von: {artist['name']}"
        return "[!] Konnte nicht abspielen"
    
    def play_playlist(self, query: str) -> str:
        """Sucht und spielt eine Playlist"""
        playlists = self.search(query, "playlist", 1)
        if not playlists:
            return f"[!] Playlist '{query}' nicht gefunden"
        
        playlist = playlists[0]
        result = self._api_request("me/player/play", "PUT", {"context_uri": playlist["uri"]})
        
        if result:
            return f"[>] Spiele Playlist: {playlist['name']}"
        return "[!] Konnte nicht abspielen"
    
    # ===== INFO =====
    
    def now_playing(self) -> dict:
        """Aktuell spielender Song"""
        result = self._api_request("me/player/currently-playing")
        if not result or not result.get("item"):
            return {"playing": False}
        
        item = result["item"]
        return {
            "playing": result.get("is_playing", False),
            "name": item.get("name", "Unbekannt"),
            "artist": item["artists"][0]["name"] if item.get("artists") else "Unbekannt",
            "album": item.get("album", {}).get("name", ""),
            "progress_ms": result.get("progress_ms", 0),
            "duration_ms": item.get("duration_ms", 0)
        }
    
    def get_current_info(self) -> str:
        """Formatierte Info ueber aktuellen Song"""
        info = self.now_playing()
        
        if not info.get("playing"):
            return "[||] Nichts wird abgespielt"
        
        progress = info["progress_ms"] // 1000
        duration = info["duration_ms"] // 1000
        
        return f"""
JETZT LAEUFT
{'='*30}
Kuenstler: {info['artist']}
Song: {info['name']}
Album: {info['album']}
Zeit: {progress//60}:{progress%60:02d} / {duration//60}:{duration%60:02d}
"""
    
    def get_my_playlists(self, limit: int = 20) -> List[dict]:
        """Holt eigene Playlists"""
        result = self._api_request(f"me/playlists?limit={limit}")
        if not result:
            return []
        
        return [{
            "name": p["name"],
            "id": p["id"],
            "uri": p["uri"],
            "tracks": p["tracks"]["total"]
        } for p in result.get("items", [])]
    
    def get_top_tracks(self, limit: int = 10, time_range: str = "medium_term") -> List[dict]:
        """Holt Top-Songs des Nutzers"""
        result = self._api_request(f"me/top/tracks?limit={limit}&time_range={time_range}")
        if not result:
            return []
        
        return [{
            "name": t["name"],
            "artist": t["artists"][0]["name"] if t["artists"] else "Unknown",
            "uri": t["uri"]
        } for t in result.get("items", [])]
    
    def get_recently_played(self, limit: int = 10) -> List[dict]:
        """Holt zuletzt gespielte Songs"""
        result = self._api_request(f"me/player/recently-played?limit={limit}")
        if not result:
            return []
        
        return [{
            "name": t["track"]["name"],
            "artist": t["track"]["artists"][0]["name"] if t["track"]["artists"] else "Unknown",
            "played_at": t["played_at"]
        } for t in result.get("items", [])]


# Globale Instanz
_spotify = None

def get_spotify() -> SpotifyController:
    global _spotify
    if _spotify is None:
        _spotify = SpotifyController()
    return _spotify


# ===== ENGLISH FUNCTION NAMES (Windows compatible) =====

def music_play() -> str:
    return get_spotify().play()

def music_pause() -> str:
    return get_spotify().pause()

def music_next() -> str:
    return get_spotify().next_track()

def music_previous() -> str:
    return get_spotify().previous_track()

def music_louder() -> str:
    return get_spotify().set_volume(80)

def music_quieter() -> str:
    return get_spotify().set_volume(30)

def play_song(name: str) -> str:
    return get_spotify().play_track(name)

def play_artist(name: str) -> str:
    return get_spotify().play_artist(name)

def play_playlist(name: str) -> str:
    return get_spotify().play_playlist(name)

def whats_playing() -> str:
    return get_spotify().get_current_info()

def my_playlists() -> str:
    playlists = get_spotify().get_my_playlists(10)
    if not playlists:
        return "Keine Playlists gefunden"
    
    result = "Deine Playlists:\n"
    for p in playlists:
        result += f"  - {p['name']} ({p['tracks']} Songs)\n"
    return result


# ===== GERMAN ALIASES (backwards compatible) =====

musik_play = music_play
musik_pause = music_pause
musik_weiter = music_next
musik_zurueck = music_previous
musik_lauter = music_louder
musik_leiser = music_quieter
spiele_lied = play_song
spiele_kuenstler = play_artist
spiele_playlist = play_playlist
was_laeuft = whats_playing
meine_playlists = my_playlists
