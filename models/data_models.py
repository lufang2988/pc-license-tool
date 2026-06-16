from dataclasses import dataclass, field


@dataclass
class SerialConfig:
    port: str = "COM3"
    baudrate: int = 115200
    data_bits: int = 8
    stop_bits: float = 1.0
    parity: str = "None"
    timeout: int = 3


@dataclass
class DeviceInfo:
    cpu_id: str = ""
    device_model: str = ""
    firmware_ver: str = ""


@dataclass
class AuthRequest:
    key: str = ""
    cpu_id: str = ""
    device_model: str = ""


@dataclass
class AuthResponse:
    code: int = -1
    message: str = ""
    available_count: int = 0
    total_count: int = 0
    license_data: bytes = b""


@dataclass
class AuthRecord:
    cpu_id: str = ""
    device_model: str = ""
    auth_status: str = ""
    auth_time: str = ""
    key: str = ""
    available_count: int = 0
