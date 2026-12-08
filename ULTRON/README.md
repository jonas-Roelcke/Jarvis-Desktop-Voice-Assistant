# 🤖 ULTRON AI Assistant

```
██╗   ██╗██╗  ████████╗██████╗  ██████╗ ███╗   ██╗
██║   ██║██║  ╚══██╔══╝██╔══██╗██╔═══██╗████╗  ██║
██║   ██║██║     ██║   ██████╔╝██║   ██║██╔██╗ ██║
██║   ██║██║     ██║   ██╔══██╗██║   ██║██║╚██╗██║
╚██████╔╝███████╗██║   ██║  ██║╚██████╔╝██║ ╚████║
 ╚═════╝ ╚══════╝╚═╝   ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝
```

Ein fortschrittlicher Desktop Voice Assistant basierend auf GENESIS von Gamkers, optimiert für Deutsch/Englisch mit modularer Architektur.

## ✨ Features

### 🎙️ Sprachsteuerung
- Deutsche und englische Spracherkennung
- Natürliche Text-to-Speech Ausgabe
- Optionales Wake-Word Aktivierung

### 📊 System
- Akku-Status
- Bildschirmhelligkeit
- Programm-Steuerung

### 🌐 Web & Suche
- Google Suche
- Wikipedia Integration
- YouTube Wiedergabe
- Website-Öffnung

### 📰 Information
- Nachrichten (Tagesschau)
- Wetter (via Google)
- Zeit & Datum

### 🎮 Entertainment
- Witze erzählen
- Münze werfen
- Würfeln

### 🧮 Produktivität
- Taschenrechner
- Erinnerungen
- Chrome Browser-Steuerung
- YouTube Mediensteuerung

## 🚀 Installation

### 1. Repository klonen
```bash
git clone https://github.com/jonas-Roelcke/Jarvis-Desktop-Voice-Assistant.git
cd Jarvis-Desktop-Voice-Assistant
git checkout ultron
cd ULTRON
```

### 2. Virtuelle Umgebung erstellen (empfohlen)
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

### 3. Dependencies installieren
```bash
pip install -r requirements.txt
```

### 4. ULTRON starten
```bash
python ultron.py
```

## ⚙️ Konfiguration

Öffne `ultron.py` und passe die `UltronConfig` Klasse an:

```python
class UltronConfig:
    ASSISTANT_NAME = "ULTRON"           # Name des Assistenten
    RECOGNITION_LANGUAGE = "de-DE"      # Sprache (de-DE oder en-US)
    VOICE_RATE = 171                    # Sprechgeschwindigkeit
    VOICE_VOLUME = 1.0                  # Lautstärke (0.0 - 1.0)
    USE_WAKE_WORD = False               # Wake-Word aktivieren?
    WAKE_WORD = "ultron"                # Aktivierungswort
```

## 🗣️ Sprachbefehle

### Basis
| Befehl | Funktion |
|--------|----------|
| "Wie spät ist es?" | Zeigt Uhrzeit |
| "Welches Datum?" | Zeigt Datum |
| "Wie ist der Akku?" | Batteriestatus |
| "Helligkeit 50" | Bildschirmhelligkeit |

### Web
| Befehl | Funktion |
|--------|----------|
| "Suche nach Python" | Google Suche |
| "Wikipedia Einstein" | Wikipedia Suche |
| "Spiel Musik auf YouTube" | YouTube Video |
| "Öffne Instagram" | Website öffnen |

### Medien
| Befehl | Funktion |
|--------|----------|
| "Pause" | Video pausieren |
| "Vollbild" | Vollbildmodus |
| "Vorspulen" | 10 Sek. vor |
| "Nächstes Video" | Nächstes Video |

### Sonstiges
| Befehl | Funktion |
|--------|----------|
| "Erzähl einen Witz" | Zufälliger Witz |
| "Wirf eine Münze" | Kopf/Zahl |
| "Rechne 5 plus 3" | Berechnung |
| "Erinner mich an..." | Erinnerung setzen |
| "Beenden" | ULTRON schließen |

## 🔧 Troubleshooting

### Mikrofon funktioniert nicht
- Überprüfe Mikrofon-Berechtigungen
- Teste mit: `python -c "import speech_recognition as sr; print(sr.Microphone.list_microphone_names())"`

### Keine Sprachausgabe
- Windows: SAPI5 Stimmen installieren
- Linux: `sudo apt install espeak`

### Dependencies fehlen
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## 📁 Projektstruktur

```
ULTRON/
├── ultron.py          # Hauptprogramm
├── requirements.txt   # Dependencies
├── README.md          # Diese Datei
├── config.json        # (optional) Konfiguration
└── sounds/            # Sound-Dateien
    ├── intro.mp3
    └── notification.mp3
```

## 🛠️ Erweiterungen

### Eigene Befehle hinzufügen
In der `process_command()` Methode:

```python
elif 'mein befehl' in command:
    self.engine.talk("Meine Antwort")
    # Deine Logik hier
```

### Neue Features als Modul
Erstelle eine neue Methode in `UltronFeatures`:

```python
def meine_funktion(self, parameter):
    """Beschreibung"""
    # Implementierung
    self.engine.talk("Ergebnis")
```

## 📜 Credits

- **Basis**: [GENESIS AI](https://github.com/gamkers/GENESIS-Advance-AI-Assistant) by Gamkers
- **Modifikation**: Jonas Roelcke
- **Inspiriert von**: Iron Man's J.A.R.V.I.S. & Ultron

## 📄 Lizenz

MIT License - Frei zur Nutzung und Modifikation

---

**Hinweis**: Für volle Funktionalität benötigt ULTRON:
- Funktionierendes Mikrofon
- Internetverbindung
- Windows/Linux/Mac mit Python 3.8+
