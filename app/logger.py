"""
logger.py
---------
Zentrales Logging. Schreibt in eine Log-Datei UND in eine Queue,
aus der das GUI-Log-Fenster thread-sicher lesen kann.
"""

import logging
import queue
from datetime import datetime
from logging.handlers import RotatingFileHandler

from .config import LOG_DIR

# Thread-sichere Queue, die vom GUI-Thread periodisch geleert wird
log_queue: "queue.Queue[str]" = queue.Queue()


class QueueLogHandler(logging.Handler):
    """Leitet jede Log-Nachricht zusätzlich in die GUI-Queue weiter."""

    def emit(self, record: logging.LogRecord) -> None:
        try:
            msg = self.format(record)
            log_queue.put_nowait(msg)
        except Exception:
            pass  # Logging darf nie selbst einen Fehler werfen


def setup_logger() -> logging.Logger:
    logger = logging.getLogger("AudioDownloader")
    logger.setLevel(logging.DEBUG)

    if logger.handlers:
        return logger  # bereits initialisiert

    # Sicherheitsnetz Nr. 2: Verzeichnis wird zwar schon beim Import von
    # config.py angelegt, aber falls es zwischenzeitlich gelöscht wurde
    # (z.B. durch den Benutzer), stellen wir hier nochmal sicher, dass es
    # existiert, BEVOR der FileHandler versucht, die Logdatei zu öffnen.
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(message)s", datefmt="%H:%M:%S"
    )

    # Datei-Handler mit Rotation (max 2 MB, 3 Backups)
    log_file = LOG_DIR / f"session_{datetime.now():%Y%m%d_%H%M%S}.log"

    try:
        file_handler = RotatingFileHandler(
            log_file, maxBytes=2_000_000, backupCount=3, encoding="utf-8"
        )
        file_handler.setFormatter(formatter)
        file_handler.setLevel(logging.DEBUG)
        logger.addHandler(file_handler)
    except OSError:
        # Selbst wenn die Logdatei aus irgendeinem Grund (z.B. Rechteproblem)
        # nicht angelegt werden kann, darf die App trotzdem starten - dann
        # läuft das Logging eben nur noch in die GUI-Queue.
        pass

    # Queue-Handler für die GUI
    queue_handler = QueueLogHandler()
    queue_handler.setFormatter(formatter)
    queue_handler.setLevel(logging.INFO)
    logger.addHandler(queue_handler)

    return logger
