"""
main.py
-------
Startpunkt der Anwendung. Initialisiert Logging und startet das GUI.

Ausführen im Quellcode-Modus:
    python main.py

Als eigenständige EXE bauen:
    python build.py
"""

import sys
import traceback


def main():
    # Import bewusst INNERHALB von main(), nicht auf Modulebene:
    # so landet auch ein Fehler beim allerersten Import (z.B. fehlende
    # Abhängigkeit) garantiert im try/except unten und crasht die App
    # nicht kommentarlos.
    try:
        from app.logger import setup_logger
        logger = setup_logger()
        logger.info("Anwendung wird gestartet ...")

        from app.gui import AudioDownloaderApp

        app = AudioDownloaderApp()
        app.mainloop()
    except Exception:
        # Absolutes Sicherheitsnetz: Die Anwendung darf niemals
        # kommentarlos abstürzen. Der vollständige Traceback wird
        # sowohl ausgegeben als auch - falls möglich - geloggt.
        tb = traceback.format_exc()
        print(tb, file=sys.stderr)
        try:
            import logging
            logging.getLogger("AudioDownloader").critical(
                "Unbehandelter Fehler beim Start der Anwendung:\n%s", tb
            )
        except Exception:
            pass
        sys.exit(1)


if __name__ == "__main__":
    main()
