"""
ULTRON OSINT Module
Soziale Medien Recherche und Personen-Suche
"""

import re
import webbrowser
from typing import List, Optional

try:
    from googlesearch import search as google_search
    GOOGLE_SEARCH_AVAILABLE = True
except ImportError:
    GOOGLE_SEARCH_AVAILABLE = False

import requests
from bs4 import BeautifulSoup


class OSINTModule:
    """Open Source Intelligence für ULTRON"""
    
    # Social Media Plattformen
    PLATFORMS = {
        "instagram": "instagram.com",
        "facebook": "facebook.com",
        "twitter": "twitter.com",
        "x": "x.com",
        "linkedin": "linkedin.com",
        "github": "github.com",
        "tiktok": "tiktok.com",
        "youtube": "youtube.com",
        "reddit": "reddit.com",
        "pinterest": "pinterest.com",
        "twitch": "twitch.tv",
        "discord": "discord.com",
        "telegram": "t.me",
        "xing": "xing.com",
    }
    
    def __init__(self, engine=None):
        self.engine = engine
    
    def _speak(self, text: str):
        """Sprachausgabe falls Engine vorhanden"""
        if self.engine:
            self.engine.talk(text)
        print(f"[OSINT] {text}")
    
    def search_person(self, name: str, open_results: bool = True) -> List[str]:
        """
        Sucht eine Person auf Social Media Plattformen
        
        Args:
            name: Name der Person
            open_results: Wenn True, öffne gefundene Links im Browser
        
        Returns:
            Liste gefundener URLs
        """
        if not GOOGLE_SEARCH_AVAILABLE:
            self._speak("Google-Suche nicht verfügbar. Installiere googlesearch-python.")
            return []
        
        self._speak(f"Suche nach {name} in sozialen Medien...")
        
        found_links = []
        pattern = "|".join(self.PLATFORMS.values())
        regex = re.compile(f"({pattern})", re.IGNORECASE)
        
        try:
            # Google-Suche
            query = f"{name} site:instagram.com OR site:linkedin.com OR site:github.com OR site:twitter.com"
            
            for url in google_search(query, num=15, stop=15, pause=2):
                if regex.search(url):
                    found_links.append(url)
                    platform = self._identify_platform(url)
                    print(f"   ✅ {platform}: {url}")
                    
                    if open_results:
                        webbrowser.open(url)
            
            if found_links:
                self._speak(f"{len(found_links)} Profile gefunden!")
            else:
                self._speak("Keine Social Media Profile gefunden.")
                
        except Exception as e:
            self._speak(f"Fehler bei der Suche: {e}")
        
        return found_links
    
    def _identify_platform(self, url: str) -> str:
        """Identifiziert die Plattform aus einer URL"""
        url_lower = url.lower()
        for name, domain in self.PLATFORMS.items():
            if domain in url_lower:
                return name.capitalize()
        return "Unbekannt"
    
    def search_username(self, username: str) -> dict:
        """
        Sucht einen Username auf verschiedenen Plattformen
        
        Args:
            username: Der zu suchende Username
        
        Returns:
            Dict mit Plattform -> URL Mapping
        """
        self._speak(f"Suche Username '{username}' auf verschiedenen Plattformen...")
        
        results = {}
        
        # Direkte URL-Checks
        url_templates = {
            "GitHub": f"https://github.com/{username}",
            "Twitter": f"https://twitter.com/{username}",
            "Instagram": f"https://instagram.com/{username}",
            "TikTok": f"https://tiktok.com/@{username}",
            "Reddit": f"https://reddit.com/user/{username}",
            "Twitch": f"https://twitch.tv/{username}",
        }
        
        for platform, url in url_templates.items():
            try:
                response = requests.head(url, timeout=5, allow_redirects=True)
                if response.status_code == 200:
                    results[platform] = url
                    print(f"   ✅ {platform}: {url}")
            except:
                pass
        
        if results:
            self._speak(f"Username auf {len(results)} Plattformen gefunden!")
        else:
            self._speak("Username nicht gefunden.")
        
        return results
    
    def reverse_image_search(self, image_path: str) -> Optional[str]:
        """
        Führt eine Rückwärts-Bildersuche durch
        
        Args:
            image_path: Pfad zum Bild
        
        Returns:
            URL der Google Bildersuche
        """
        self._speak("Starte Rückwärts-Bildersuche...")
        
        try:
            # Google Reverse Image Search
            search_url = "http://www.google.com/searchbyimage/upload"
            
            with open(image_path, 'rb') as img:
                files = {'encoded_image': (image_path, img), 'image_content': ''}
                response = requests.post(search_url, files=files, allow_redirects=False)
            
            if 'Location' in response.headers:
                result_url = response.headers['Location']
                webbrowser.open(result_url)
                self._speak("Bildersuche im Browser geöffnet!")
                return result_url
            else:
                self._speak("Keine Ergebnisse gefunden.")
                return None
                
        except Exception as e:
            self._speak(f"Fehler bei Bildersuche: {e}")
            return None
    
    def phone_lookup(self, phone_number: str, country_code: str = "49") -> Optional[dict]:
        """
        Schlägt Informationen zu einer Telefonnummer nach
        
        Args:
            phone_number: Die Telefonnummer (ohne Ländervorwahl)
            country_code: Ländercode (Standard: 49 für Deutschland)
        
        Returns:
            Dict mit verfügbaren Informationen
        """
        self._speak("Recherchiere Telefonnummer...")
        
        # Bereinige Nummer
        clean_number = re.sub(r'\D', '', phone_number)
        full_number = f"{country_code}{clean_number}"
        
        # Hier könntest du eine API einbinden (z.B. NumVerify)
        # Für Demo: Google-Suche
        query = f'"{full_number}" OR "{phone_number}"'
        webbrowser.open(f"https://www.google.com/search?q={query}")
        
        self._speak("Google-Suche geöffnet. Überprüfe manuell die Ergebnisse.")
        
        return {
            "number": full_number,
            "search_url": f"https://www.google.com/search?q={query}"
        }
    
    def email_lookup(self, email: str) -> dict:
        """
        Recherchiert Informationen zu einer E-Mail-Adresse
        
        Args:
            email: Die E-Mail-Adresse
        
        Returns:
            Dict mit verfügbaren Informationen
        """
        self._speak(f"Recherchiere E-Mail: {email}")
        
        results = {
            "email": email,
            "domain": email.split("@")[1] if "@" in email else None,
            "services": []
        }
        
        # Prüfe auf gängige Dienste
        common_services = [
            ("GitHub", f"https://api.github.com/search/users?q={email}+in:email"),
            ("Gravatar", f"https://www.gravatar.com/{email}"),
        ]
        
        # Google-Suche
        query = f'"{email}"'
        webbrowser.open(f"https://www.google.com/search?q={query}")
        
        self._speak("Google-Suche für E-Mail geöffnet.")
        
        return results


class CompanyResearch:
    """Unternehmensrecherche"""
    
    def __init__(self, engine=None):
        self.engine = engine
    
    def _speak(self, text: str):
        if self.engine:
            self.engine.talk(text)
        print(f"[Company] {text}")
    
    def search_company(self, company_name: str) -> dict:
        """
        Recherchiert ein Unternehmen
        
        Args:
            company_name: Name des Unternehmens
        
        Returns:
            Dict mit Unternehmensinformationen
        """
        self._speak(f"Recherchiere {company_name}...")
        
        results = {
            "name": company_name,
            "links": []
        }
        
        # Verschiedene Quellen
        sources = [
            ("LinkedIn", f"https://www.linkedin.com/company/{company_name.lower().replace(' ', '-')}"),
            ("GitHub", f"https://github.com/{company_name.lower().replace(' ', '-')}"),
            ("Wikipedia", f"https://de.wikipedia.org/wiki/{company_name.replace(' ', '_')}"),
        ]
        
        for name, url in sources:
            try:
                response = requests.head(url, timeout=5)
                if response.status_code == 200:
                    results["links"].append({name: url})
                    print(f"   ✅ {name}: {url}")
            except:
                pass
        
        # Google-Suche für allgemeine Infos
        webbrowser.open(f"https://www.google.com/search?q={company_name}+Impressum")
        
        return results


# Standalone Test
if __name__ == "__main__":
    print("🔍 ULTRON OSINT Module Test")
    print("=" * 40)
    
    osint = OSINTModule()
    
    # Test: Username-Suche
    print("\nTest: Username-Suche für 'torvalds'")
    osint.search_username("torvalds")
