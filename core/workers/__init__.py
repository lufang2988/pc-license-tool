from PySide6.QtCore import QThread, Signal
from models.data_models import SerialConfig, DeviceInfo, AuthResponse
from core.license_manager import LicenseManager


class ConnectWorker(QThread):
    finished = Signal(bool, str)

    def __init__(self, manager: LicenseManager, config: SerialConfig):
        super().__init__()
        self._manager = manager
        self._config = config

    def run(self):
        success = self._manager.connect(self._config)
        if success:
            info = self._manager.device_info
            self.finished.emit(True, f"CPUID={info.cpu_id}, 型号={info.device_model}")
        else:
            self.finished.emit(False, "串口打开失败")


class DisconnectWorker(QThread):
    finished = Signal(bool, str)

    def __init__(self, manager: LicenseManager):
        super().__init__()
        self._manager = manager

    def run(self):
        success = self._manager.disconnect()
        self.finished.emit(success, "已断开" if success else "断开失败")


class AuthQueryWorker(QThread):
    finished = Signal(object)

    def __init__(self, manager: LicenseManager):
        super().__init__()
        self._manager = manager

    def run(self):
        response = self._manager.query_auth()
        self.finished.emit(response)
