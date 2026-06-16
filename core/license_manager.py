from models.data_models import DeviceInfo, AuthResponse, AuthRecord
from core.serial_handler import BaseSerialHandler, SerialHandlerFactory
from core.server_client import BaseServerClient, ServerClientFactory
from utils.logger import Logger
from datetime import datetime


class LicenseManager:
    def __init__(self, mock_mode: bool = True, server_url: str = "", server_timeout: int = 10):
        self._logger = Logger()
        self._serial: BaseSerialHandler = SerialHandlerFactory.create(mock_mode)
        self._server: BaseServerClient = ServerClientFactory.create(mock_mode, server_url, server_timeout)
        self._device_info: DeviceInfo = DeviceInfo()
        self._auth_response: AuthResponse = AuthResponse()
        self._current_key: str = ""
        self._records: list[AuthRecord] = []

    @property
    def device_info(self) -> DeviceInfo:
        return self._device_info

    @property
    def auth_response(self) -> AuthResponse:
        return self._auth_response

    @property
    def current_key(self) -> str:
        return self._current_key

    @property
    def records(self) -> list[AuthRecord]:
        return self._records

    @property
    def is_connected(self) -> bool:
        return self._serial.is_open()

    def set_key(self, key: str):
        self._current_key = key

    def connect(self, config) -> bool:
        success = self._serial.open(config)
        if success:
            self._device_info = self._serial.read_device_info()
        return success

    def disconnect(self) -> bool:
        return self._serial.close()

    def query_auth(self) -> AuthResponse:
        if not self._serial.is_open():
            self._logger.warning("设备未连接，无法查询授权")
            return AuthResponse(code=-1, message="设备未连接")

        request = AuthRequest(
            key=self._current_key,
            cpu_id=self._device_info.cpu_id,
            device_model=self._device_info.device_model,
        )
        self._auth_response = self._server.query_auth(request)

        if self._auth_response.code == 0:
            self._add_record("通过")
        else:
            self._add_record("不通过")

        return self._auth_response

    def write_license(self) -> bool:
        if not self._serial.is_open():
            self._logger.warning("设备未连接，无法下发授权")
            return False

        if not self._auth_response.license_data:
            self._logger.warning("无授权数据可下发")
            return False

        return self._serial.write_license(self._auth_response.license_data)

    def _add_record(self, status: str):
        record = AuthRecord(
            cpu_id=self._device_info.cpu_id,
            device_model=self._device_info.device_model,
            auth_status=status,
            auth_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            key=self._current_key,
            available_count=self._auth_response.available_count,
        )
        self._records.append(record)
