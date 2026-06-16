import json
import os
from models.data_models import SerialConfig

DEFAULT_CONFIG = {
    "mock_mode": True,
    "server_url": "http://192.168.1.100:8080/api/auth/query",
    "server_timeout": 10,
    "serial": {
        "port": "COM3",
        "baudrate": 115200,
        "data_bits": 8,
        "stop_bits": 1.0,
        "parity": "None",
        "timeout": 3,
    },
}


class ConfigManager:
    def __init__(self, config_path: str = None):
        if config_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            config_path = os.path.join(base_dir, "config.json")
        self.config_path = config_path
        self.data = {}
        self.load()

    def load(self):
        if os.path.exists(self.config_path):
            with open(self.config_path, "r", encoding="utf-8") as f:
                self.data = json.load(f)
        else:
            self.data = DEFAULT_CONFIG.copy()
            self.save()

    def save(self):
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=4, ensure_ascii=False)

    def get(self, key: str, default=None):
        return self.data.get(key, default)

    def set(self, key: str, value):
        self.data[key] = value
        self.save()

    @property
    def mock_mode(self) -> bool:
        return self.data.get("mock_mode", True)

    @property
    def server_url(self) -> str:
        return self.data.get("server_url", "")

    @property
    def server_timeout(self) -> int:
        return self.data.get("server_timeout", 10)

    @property
    def serial_config(self) -> SerialConfig:
        s = self.data.get("serial", {})
        return SerialConfig(
            port=s.get("port", "COM3"),
            baudrate=s.get("baudrate", 115200),
            data_bits=s.get("data_bits", 8),
            stop_bits=s.get("stop_bits", 1.0),
            parity=s.get("parity", "None"),
            timeout=s.get("timeout", 3),
        )

    def update_serial_config(self, config: SerialConfig):
        self.data["serial"] = {
            "port": config.port,
            "baudrate": config.baudrate,
            "data_bits": config.data_bits,
            "stop_bits": config.stop_bits,
            "parity": config.parity,
            "timeout": config.timeout,
        }
        self.save()
