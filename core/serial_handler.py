import time
import random
from abc import ABC, abstractmethod
from models.data_models import SerialConfig, DeviceInfo
from utils.logger import Logger


class BaseSerialHandler(ABC):
    @abstractmethod
    def open(self, config: SerialConfig) -> bool:
        pass

    @abstractmethod
    def close(self) -> bool:
        pass

    @abstractmethod
    def is_open(self) -> bool:
        pass

    @abstractmethod
    def read_device_info(self) -> DeviceInfo:
        pass

    @abstractmethod
    def write_license(self, data: bytes) -> bool:
        pass


class MockSerialHandler(BaseSerialHandler):
    def __init__(self):
        self._is_open = False
        self._config = None
        self._logger = Logger()

    def open(self, config: SerialConfig) -> bool:
        self._logger.info(f"Mock: 打开串口 {config.port}")
        time.sleep(0.5)
        self._config = config
        self._is_open = True
        self._logger.info(f"Mock: 串口 {config.port} 已打开")
        return True

    def close(self) -> bool:
        self._logger.info("Mock: 关闭串口")
        self._is_open = False
        return True

    def is_open(self) -> bool:
        return self._is_open

    def read_device_info(self) -> DeviceInfo:
        self._logger.info("Mock: 读取设备信息")
        time.sleep(0.2)
        info = DeviceInfo(
            cpu_id="A1B2C3D4",
            device_model="Model-X",
            firmware_ver="V1.0.2",
        )
        self._logger.info(f"Mock: CPUID={info.cpu_id}, 型号={info.device_model}")
        return info

    def write_license(self, data: bytes) -> bool:
        self._logger.info(f"Mock: 下发授权文件 ({len(data)} bytes)")
        time.sleep(0.3)
        return True


class RealSerialHandler(BaseSerialHandler):
    def __init__(self):
        self._serial = None
        self._config = None
        self._logger = Logger()

    def open(self, config: SerialConfig) -> bool:
        try:
            import serial
            parity_map = {
                "None": serial.PARITY_NONE,
                "Odd": serial.PARITY_ODD,
                "Even": serial.PARITY_EVEN,
                "Mark": serial.PARITY_MARK,
                "Space": serial.PARITY_SPACE,
            }
            self._serial = serial.Serial(
                port=config.port,
                baudrate=config.baudrate,
                bytesize=config.data_bits,
                stopbits=config.stop_bits,
                parity=parity_map.get(config.parity, serial.PARITY_NONE),
                timeout=config.timeout,
            )
            self._config = config
            self._logger.info(f"串口 {config.port} 已打开")
            return True
        except Exception as e:
            self._logger.error(f"串口打开失败: {e}")
            return False

    def close(self) -> bool:
        if self._serial and self._serial.is_open:
            self._serial.close()
            self._logger.info("串口已关闭")
            return True
        return False

    def is_open(self) -> bool:
        return self._serial is not None and self._serial.is_open

    def read_device_info(self) -> DeviceInfo:
        if not self.is_open():
            return DeviceInfo()
        try:
            cmd = bytes([0xAA, 0x55, 0x01, 0x00, 0x00])
            self._serial.write(cmd)
            time.sleep(0.1)
            resp = self._serial.read(64)
            if len(resp) > 5:
                return DeviceInfo(
                    cpu_id=resp[5:13].hex().upper(),
                    device_model="Unknown",
                    firmware_ver="V1.0",
                )
        except Exception as e:
            self._logger.error(f"读取设备信息失败: {e}")
        return DeviceInfo()

    def write_license(self, data: bytes) -> bool:
        if not self.is_open():
            return False
        try:
            length = len(data)
            cmd = bytes([0xAA, 0x55, 0x03]) + length.to_bytes(2, 'big') + data
            self._serial.write(cmd)
            time.sleep(0.1)
            resp = self._serial.read(10)
            return len(resp) > 0 and resp[2] == 0x00
        except Exception as e:
            self._logger.error(f"下发授权失败: {e}")
            return False


class SerialHandlerFactory:
    @staticmethod
    def create(mock_mode: bool = True) -> BaseSerialHandler:
        if mock_mode:
            return MockSerialHandler()
        return RealSerialHandler()
