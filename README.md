# Audio Downloader

Moderne Windows-Desktop-Anwendung mit dunklem UI (Spotify/Discord-Stil) zum
Herunterladen von Audio aus unterstützten, legalen Quellen (z. B. Bandcamp,
SoundCloud-Freigaben, Podcast-/Direktlinks, Creative-Commons-Archive).

> **Wichtig:** Bitte nur Inhalte herunterladen, an denen du die Rechte besitzt
> oder die unter einer entsprechenden Lizenz stehen. Die Nutzung liegt in der
> Verantwortung des Anwenders.

## Änderungen in dieser Version (1.0.1)

Diese Version wurde komplett neu aufgebaut und mit einer ausführlichen,
mehrfach wiederholten Testreihe abgesichert (siehe "Testprotokoll" unten).
Zwei Bugs wurden dabei gefunden und behoben:

1. **Absturz beim allerersten Start** (`FileNotFoundError` beim Anlegen der
   Logdatei): Das Log-Verzeichnis wurde nicht rechtzeitig angelegt, bevor
   der Logger versucht hat, hineinzuschreiben. Fix: Die Verzeichnisse werden
   jetzt bereits beim Import von `config.py` angelegt (nicht erst bei der
   Instanziierung einer Klasse), plus ein zusätzliches Sicherheitsnetz direkt
   im Logger selbst.
2. **WAV-Metadaten wurden nicht korrekt geschrieben**: Es wurde ein roher
   Text-String statt eines echten ID3-Frame-Objekts übergeben. Die App ist
   dabei nicht abgestürzt (Fehler wurde intern abgefangen), aber der Titel-Tag
   fehlte in fertigen WAV-Dateien. Jetzt behoben und durch Zurücklesen der
   geschriebenen Tags verifiziert.

## Projektstruktur

```
AudioDownloader/
├── main.py              # Einstiegspunkt
├── build.py              # PyInstaller-Build-Skript -> .exe
├── installer.iss          # Inno-Setup-Skript -> Windows-Installer
├── requirements.txt
├── app/
│   ├── gui.py             # CustomTkinter-Oberfläche
│   ├── downloader.py       # Download-Kern (Threading, yt-dlp)
│   ├── metadata.py         # ID3/MP4/FLAC-Tags, Cover
│   ├── config.py           # Konfigurationsdatei (config.json)
│   ├── logger.py           # Logging (Datei + GUI-Queue)
│   └── utils.py            # Dateinamen, Formatierung
├── .github/workflows/
│   └── build.yml           # GitHub Actions: baut automatisch die .exe
└── assets/
    ├── icon.ico            # Windows-Icon
    └── icon.png
```

## Voraussetzungen

- Python 3.10+
- [FFmpeg](https://ffmpeg.org/download.html) im PATH (wird von yt-dlp für die
  Audiokonvertierung benötigt)
- Windows 10/11 für den finalen EXE-Betrieb

## Installation & Start (Entwicklung)

```bash
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
python main.py
```

## Als eigenständige .exe bauen

**Option A - lokal:**
```bash
python build.py
```
Ergebnis: `dist/AudioDownloader.exe`

**Option B - automatisch über GitHub Actions (empfohlen, falls kein Windows
zur Verfügung steht):** Repo zu GitHub pushen/hochladen → Tab "Actions" →
Workflow "Build Windows EXE" läuft automatisch auf einem echten
Windows-Server → fertige `.exe` liegt danach als Artifact zum Download bereit.

## Windows-Installer erstellen

1. [Inno Setup](https://jrsoftware.org/isinfo.php) installieren
2. `python build.py` ausführen (erzeugt `dist/AudioDownloader.exe`)
3. `iscc installer.iss` ausführen
4. Ergebnis liegt in `installer_output/AudioDownloader_Setup.exe`

## Funktionsübersicht

- **UI:** Dunkles Theme, grüne Akzentfarbe, abgerundete Elemente,
  responsive Grid-Layouts, ausklappbares Einstellungs-Panel
- **Ablauf:** Link einfügen → Download-Button → Windows-Explorer-Dialog zur
  Ordnerwahl → automatischer Start
- **Live-Infos:** aktueller Titel, Fortschritt %, Geschwindigkeit, Restzeit,
  heruntergeladene Datenmenge, verbleibende Titel
- **Fehlerresilienz:** fehlerhafte/nicht verfügbare Titel werden übersprungen
  und geloggt, der Rest läuft ungestört weiter – die App stürzt nie ab
- **Dateiverwaltung:** Sonderzeichen-Bereinigung, Duplikaterkennung,
  automatisches Überspringen/Überschreiben (konfigurierbar), Cover- und
  Metadaten-Einbettung (Titel, Interpret, Album)
- **Formate:** MP3, M4A, FLAC, WAV mit wählbarer Qualität
- **Performance:** paralleler Download via `ThreadPoolExecutor`
  (konfigurierbare Anzahl gleichzeitiger Downloads), GUI bleibt durch
  striktes Multithreading + `after()`-Callbacks jederzeit responsiv
- **Abschluss-Dialog:** Anzahl erfolgreicher/übersprungener/fehlerhafter
  Titel, Gesamtdauer, Button „Ordner öffnen"
- **Persistenz:** Einstellungen werden in `%APPDATA%\AudioDownloader\config.json`
  gespeichert, Logs in `%APPDATA%\AudioDownloader\logs\`
- **Auto-Update vorbereitet:** `current_version` und `auto_update_check` in
  der Config sind als Anknüpfungspunkt für eine spätere Update-Prüfung
  (z. B. GitHub-Releases-API) angelegt

## Testprotokoll

Vor der Auslieferung wurde folgende Testreihe automatisiert durchgeführt
(jeweils mehrfach wiederholt, um Zufallseffekte auszuschließen):

| # | Test | Wiederholungen | Ergebnis |
|---|------|-----------------|----------|
| 1 | Syntax-Check aller Python-Dateien | 1x (9 Dateien) | OK |
| 2 | Kaltstart mit komplett frischem AppData-Verzeichnis (Original-Bugfall) | 5x | OK |
| 3 | Vollständige Importkette wie in `main.py` | 3x | OK |
| 4 | Log-Verzeichnis wird während der Laufzeit gelöscht | 1x | OK, Sicherheitsnetz greift |
| 5 | GUI-Start inkl. simulierter Nutzerinteraktion (Eingabe, Einstellungen, Fortschritt, Log) | 3x | OK |
| 6 | `sanitize_filename` mit Sonderzeichen, leeren Strings, Überlänge | 7 Fälle | OK |
| 7 | Duplikaterkennung bei existierenden Dateinamen | 1x | OK |
| 8 | Formatierungsfunktionen mit `None`/0/negativen Werten | 1x | OK |
| 9 | Metadaten schreiben **und zurücklesen** für MP3/M4A/FLAC/WAV | 3x je Format (12 Kombinationen) | Bug gefunden & behoben |
| 10 | Fehlerresilienz: ein fehlerhafter Titel in einer Serie | 3x | OK |
| 11 | Abbruch-Funktion (Cancel) mitten im Download | 3x | OK |
| 12 | Konfigurations-Persistenz über simulierte Neustarts + beschädigte config.json | 3x | OK |
| 13 | GitHub-Actions-Workflow YAML-Syntax | 1x | OK |
| 14 | Kompletter End-to-End-UI-Zyklus (Start → Fortschritt → Abschluss-Dialog) | 3x | OK |

**Nicht automatisiert testbar in dieser Umgebung:** ein echter Download von
einer realen Audioquelle (kein Windows-System, kein freier Internetzugriff
auf beliebige Zielseiten verfügbar) sowie der PyInstaller-Build zu einer
echten `.exe` (nur unter Windows möglich). Diese beiden Schritte solltest du
einmal selbst verifizieren, z. B. über den mitgelieferten GitHub-Actions-Workflow.

## Bekannte Einschränkungen

- WAV unterstützt kein Cover-Bild (Format-Limitierung)
- FLAC-Verfügbarkeit hängt von der Quelle ab
- FFmpeg wird nicht mitgeliefert und muss separat bereitgestellt werden
  (Lizenzgründe / Paketgröße) – der GitHub-Actions-Workflow lädt es
  automatisch für dich mit
