# -*- coding: utf-8 -*-
"""
ULTRON Translator Module
========================
Uebersetzungen via Google Translate & DeepL
"""

import os
import json
import requests
from typing import Dict, Optional, List
import re

class Translator:
    """Uebersetzer fuer ULTRON"""
    
    def __init__(self, config_path: str = "config.json"):
        self.config = self._load_config(config_path)
        
        # DeepL API (optional, fuer bessere Qualitaet)
        self.deepl_api_key = os.getenv("DEEPL_API_KEY") or self.config.get("translator", {}).get("deepl_key", "")
        
        # Sprach-Codes
        self.languages = {
            "deutsch": "de", "german": "de", "de": "de",
            "englisch": "en", "english": "en", "en": "en",
            "franzoesisch": "fr", "french": "fr", "fr": "fr",
            "spanisch": "es", "spanish": "es", "es": "es",
            "italienisch": "it", "italian": "it", "it": "it",
            "portugiesisch": "pt", "portuguese": "pt", "pt": "pt",
            "niederlaendisch": "nl", "dutch": "nl", "nl": "nl",
            "polnisch": "pl", "polish": "pl", "pl": "pl",
            "russisch": "ru", "russian": "ru", "ru": "ru",
            "japanisch": "ja", "japanese": "ja", "ja": "ja",
            "chinesisch": "zh", "chinese": "zh", "zh": "zh",
            "koreanisch": "ko", "korean": "ko", "ko": "ko",
            "arabisch": "ar", "arabic": "ar", "ar": "ar",
            "tuerkisch": "tr", "turkish": "tr", "tr": "tr",
            "schwedisch": "sv", "swedish": "sv", "sv": "sv",
            "daenisch": "da", "danish": "da", "da": "da",
            "norwegisch": "no", "norwegian": "no", "no": "no",
            "finnisch": "fi", "finnish": "fi", "fi": "fi",
            "griechisch": "el", "greek": "el", "el": "el",
            "tschechisch": "cs", "czech": "cs", "cs": "cs",
            "ungarisch": "hu", "hungarian": "hu", "hu": "hu",
            "rumaenisch": "ro", "romanian": "ro", "ro": "ro",
            "bulgarisch": "bg", "bulgarian": "bg", "bg": "bg",
            "ukrainisch": "uk", "ukrainian": "uk", "uk": "uk",
            "hebraeisch": "he", "hebrew": "he", "he": "he",
            "hindi": "hi", "hi": "hi",
            "thai": "th", "th": "th",
            "vietnamesisch": "vi", "vietnamese": "vi", "vi": "vi",
            "indonesisch": "id", "indonesian": "id", "id": "id",
        }
        
        # Sprach-Namen fuer Ausgabe
        self.language_names = {
            "de": "Deutsch", "en": "Englisch", "fr": "Franzoesisch",
            "es": "Spanisch", "it": "Italienisch", "pt": "Portugiesisch",
            "nl": "Niederlaendisch", "pl": "Polnisch", "ru": "Russisch",
            "ja": "Japanisch", "zh": "Chinesisch", "ko": "Koreanisch",
            "ar": "Arabisch", "tr": "Tuerkisch", "sv": "Schwedisch",
            "da": "Daenisch", "no": "Norwegisch", "fi": "Finnisch",
            "el": "Griechisch", "cs": "Tschechisch", "hu": "Ungarisch",
            "ro": "Rumaenisch", "bg": "Bulgarisch", "uk": "Ukrainisch",
            "he": "Hebraeisch", "hi": "Hindi", "th": "Thai",
            "vi": "Vietnamesisch", "id": "Indonesisch",
        }
        
        # Cache fuer Uebersetzungen
        self.cache = {}
        self.cache_file = "data/translation_cache.json"
        self._load_cache()
    
    def _load_config(self, path: str) -> dict:
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    
    def _load_cache(self):
        """Laedt Uebersetzungs-Cache"""
        try:
            with open(self.cache_file, 'r', encoding='utf-8') as f:
                self.cache = json.load(f)
        except:
            self.cache = {}
    
    def _save_cache(self):
        """Speichert Cache"""
        os.makedirs("data", exist_ok=True)
        # Begrenze Cache-Groesse
        if len(self.cache) > 1000:
            # Behalte nur die letzten 500
            keys = list(self.cache.keys())[-500:]
            self.cache = {k: self.cache[k] for k in keys}
        
        with open(self.cache_file, 'w', encoding='utf-8') as f:
            json.dump(self.cache, f, ensure_ascii=False, indent=2)
    
    def _get_language_code(self, language: str) -> Optional[str]:
        """Konvertiert Sprache zu Code"""
        return self.languages.get(language.lower())
    
    def _cache_key(self, text: str, source: str, target: str) -> str:
        """Generiert Cache-Key"""
        return f"{source}:{target}:{text[:100]}"
    
    # ===== DEEPL API =====
    
    def translate_deepl(self, text: str, target_lang: str, source_lang: str = None) -> Optional[str]:
        """Uebersetzt via DeepL API"""
        if not self.deepl_api_key:
            return None
        
        try:
            # DeepL verwendet Grossbuchstaben und teilweise andere Codes
            deepl_codes = {
                "en": "EN-GB", "de": "DE", "fr": "FR", "es": "ES",
                "it": "IT", "pt": "PT-PT", "nl": "NL", "pl": "PL",
                "ru": "RU", "ja": "JA", "zh": "ZH"
            }
            
            target = deepl_codes.get(target_lang, target_lang.upper())
            
            url = "https://api-free.deepl.com/v2/translate"
            headers = {"Authorization": f"DeepL-Auth-Key {self.deepl_api_key}"}
            data = {
                "text": [text],
                "target_lang": target
            }
            if source_lang:
                data["source_lang"] = source_lang.upper()
            
            response = requests.post(url, headers=headers, data=data, timeout=10)
            result = response.json()
            
            if "translations" in result:
                return result["translations"][0]["text"]
                
        except Exception as e:
            print(f"DeepL Fehler: {e}")
        
        return None
    
    # ===== GOOGLE TRANSLATE (KOSTENLOS) =====
    
    def translate_google(self, text: str, target_lang: str, source_lang: str = "auto") -> Optional[str]:
        """Uebersetzt via Google Translate (inoffiziell)"""
        try:
            # Verwende inoffizielle API
            url = "https://translate.googleapis.com/translate_a/single"
            params = {
                "client": "gtx",
                "sl": source_lang,
                "tl": target_lang,
                "dt": "t",
                "q": text
            }
            
            response = requests.get(url, params=params, timeout=10)
            result = response.json()
            
            # Ergebnis ist verschachtelte Liste
            if result and result[0]:
                translated = "".join(part[0] for part in result[0] if part[0])
                return translated
                
        except Exception as e:
            print(f"Google Translate Fehler: {e}")
        
        return None
    
    # ===== HAUPT-FUNKTION =====
    
    def translate_text(self, text: str, target: str, source: str = None) -> dict:
        """
        Uebersetzt Text
        
        Args:
            text: Zu uebersetzender Text
            target: Zielsprache (Name oder Code)
            source: Quellsprache (optional, wird automatisch erkannt)
        
        Returns:
            dict mit translation, source_lang, target_lang
        """
        # Sprach-Codes normalisieren
        target_code = self._get_language_code(target) or target.lower()
        source_code = self._get_language_code(source) if source else "auto"
        
        # Cache pruefen
        cache_key = self._cache_key(text, source_code, target_code)
        if cache_key in self.cache:
            cached = self.cache[cache_key]
            cached["from_cache"] = True
            return cached
        
        # Versuche DeepL zuerst
        translation = None
        service = "unknown"
        
        if self.deepl_api_key:
            translation = self.translate_deepl(text, target_code, source_code if source_code != "auto" else None)
            if translation:
                service = "DeepL"
        
        # Fallback: Google Translate
        if not translation:
            translation = self.translate_google(text, target_code, source_code)
            if translation:
                service = "Google"
        
        if not translation:
            return {
                "error": "Uebersetzung fehlgeschlagen",
                "original": text
            }
        
        result = {
            "original": text,
            "translation": translation,
            "source_lang": self.language_names.get(source_code, source_code),
            "target_lang": self.language_names.get(target_code, target_code),
            "service": service,
            "from_cache": False
        }
        
        # Cache speichern
        self.cache[cache_key] = result
        self._save_cache()
        
        return result
    
    def translate_simple(self, text: str, target: str) -> str:
        """Einfache Uebersetzung, gibt nur Text zurueck"""
        result = self.translate_text(text, target)
        
        if "error" in result:
            return f"[!] {result['error']}"
        
        return result["translation"]
    
    def translate_formatted(self, text: str, target: str) -> str:
        """Formatierte Uebersetzung mit Details"""
        result = self.translate_text(text, target)
        
        if "error" in result:
            return f"[!] {result['error']}"
        
        return f"""
UEBERSETZUNG
{'='*40}

Original ({result['source_lang']}):
   {result['original']}

Uebersetzt ({result['target_lang']}):
   {result['translation']}

via {result['service']} {'(Cache)' if result.get('from_cache') else ''}
"""
    
    def detect_language(self, text: str) -> str:
        """Erkennt Sprache eines Textes"""
        try:
            url = "https://translate.googleapis.com/translate_a/single"
            params = {
                "client": "gtx",
                "sl": "auto",
                "tl": "en",
                "dt": "t",
                "q": text
            }
            
            response = requests.get(url, params=params, timeout=10)
            result = response.json()
            
            if result and len(result) > 2:
                detected = result[2]
                lang_name = self.language_names.get(detected, detected)
                return f"Erkannte Sprache: {lang_name} ({detected})"
                
        except:
            pass
        
        return "Sprache konnte nicht erkannt werden"
    
    def list_languages(self) -> str:
        """Listet verfuegbare Sprachen"""
        # Gruppiere nach Anfangsbuchstabe
        by_letter = {}
        for name in sorted(set(self.language_names.values())):
            letter = name[0]
            if letter not in by_letter:
                by_letter[letter] = []
            by_letter[letter].append(name)
        
        text = """
VERFUEGBARE SPRACHEN
{'='*40}

"""
        for letter in sorted(by_letter.keys()):
            text += f"{letter}: {', '.join(by_letter[letter])}\n"
        
        return text
    
    def quick_translations(self, text: str) -> str:
        """Schnell-Uebersetzung in mehrere Sprachen"""
        targets = ["en", "fr", "es", "it"]
        
        result = f"""
SCHNELL-UEBERSETZUNG
{'='*40}

Original: {text}

"""
        for lang in targets:
            translation = self.translate_simple(text, lang)
            lang_name = self.language_names.get(lang, lang)
            result += f"-> {lang_name}: {translation}\n"
        
        return result


# Globale Instanz
_translator = None

def get_translator() -> Translator:
    global _translator
    if _translator is None:
        _translator = Translator()
    return _translator


# ===== ENGLISH FUNCTION NAMES (Windows compatible) =====

def translate(text: str, language: str) -> str:
    return get_translator().translate_formatted(text, language)

def translate_short(text: str, language: str) -> str:
    return get_translator().translate_simple(text, language)

def detect_lang(text: str) -> str:
    return get_translator().detect_language(text)

def quick_translate(text: str) -> str:
    return get_translator().quick_translations(text)

def list_all_languages() -> str:
    return get_translator().list_languages()

def to_english(text: str) -> str:
    return get_translator().translate_simple(text, "en")

def to_german(text: str) -> str:
    return get_translator().translate_simple(text, "de")

def to_french(text: str) -> str:
    return get_translator().translate_simple(text, "fr")

def to_spanish(text: str) -> str:
    return get_translator().translate_simple(text, "es")


# ===== GERMAN ALIASES (backwards compatible) =====

uebersetze = translate
uebersetze_kurz = translate_short
welche_sprache = detect_lang
schnell_uebersetzen = quick_translate
sprachen_liste = list_all_languages
auf_englisch = to_english
auf_deutsch = to_german
auf_franzoesisch = to_french
auf_spanisch = to_spanish
