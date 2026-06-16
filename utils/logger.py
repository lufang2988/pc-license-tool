import logging
import os
from datetime import datetime
from PySide6.QtCore import QObject, Signal


class LogEmitter(QObject):
    log_record = Signal(str)


class Logger:
    _instance = None
    emitter = LogEmitter()

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._logger = logging.getLogger("PCLicenseTool")
        self._logger.setLevel(logging.DEBUG)
        self._setup_file_handler()
        self._setup_console_handler()

    def _setup_file_handler(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        log_dir = os.path.join(base_dir, "logs")
        os.makedirs(log_dir, exist_ok=True)
        log_file = os.path.join(log_dir, f"app_{datetime.now():%Y%m%d}.log")
        fh = logging.FileHandler(log_file, encoding="utf-8")
        fh.setLevel(logging.DEBUG)
        fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s", datefmt="%H:%M:%S")
        fh.setFormatter(fmt)
        self._logger.addHandler(fh)

    def _setup_console_handler(self):
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s", datefmt="%H:%M:%S")
        ch.setFormatter(fmt)
        self._logger.addHandler(ch)

    def _log(self, level: str, msg: str):
        getattr(self._logger, level)(msg)
        ts = datetime.now().strftime("%H:%M:%S")
        self.emitter.log_record.emit(f"{ts} [{level.upper()}] {msg}")

    def debug(self, msg: str):
        self._log("debug", msg)

    def info(self, msg: str):
        self._log("info", msg)

    def warning(self, msg: str):
        self._log("warning", msg)

    def error(self, msg: str):
        self._log("error", msg)
