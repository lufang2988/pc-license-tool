import time
import random
from abc import ABC, abstractmethod
from models.data_models import AuthRequest, AuthResponse
from utils.logger import Logger


class BaseServerClient(ABC):
    @abstractmethod
    def query_auth(self, request: AuthRequest) -> AuthResponse:
        pass


class MockServerClient(BaseServerClient):
    def __init__(self):
        self._logger = Logger()

    def query_auth(self, request: AuthRequest) -> AuthResponse:
        self._logger.info(f"Mock: 请求授权 KEY={request.key}, CPUID={request.cpu_id}")
        time.sleep(1.0)

        if not request.key:
            return AuthResponse(
                code=1,
                message="KEY不能为空",
                available_count=0,
                total_count=0,
            )

        if request.key.startswith("INVALID"):
            return AuthResponse(
                code=1,
                message="KEY无效",
                available_count=0,
                total_count=0,
            )

        if request.key.startswith("EXPIRED"):
            return AuthResponse(
                code=2,
                message="授权已过期",
                available_count=0,
                total_count=100,
            )

        total = random.randint(50, 200)
        used = random.randint(0, total)
        available = total - used

        self._logger.info(f"Mock: 授权通过, 可用={available}, 总计={total}")
        return AuthResponse(
            code=0,
            message="success",
            available_count=available,
            total_count=total,
            license_data=b"mock_license_data",
        )


class RealServerClient(BaseServerClient):
    def __init__(self, url: str, timeout: int = 10):
        self._url = url
        self._timeout = timeout
        self._logger = Logger()

    def query_auth(self, request: AuthRequest) -> AuthResponse:
        import requests as req
        try:
            payload = {
                "key": request.key,
                "cpu_id": request.cpu_id,
                "device_model": request.device_model,
            }
            self._logger.info(f"请求授权服务器: {self._url}")
            resp = req.post(self._url, json=payload, timeout=self._timeout)
            resp.raise_for_status()
            data = resp.json()
            return AuthResponse(
                code=data.get("code", -1),
                message=data.get("message", ""),
                available_count=data.get("available_count", 0),
                total_count=data.get("total_count", 0),
                license_data=data.get("license_data", "").encode() if data.get("license_data") else b"",
            )
        except req.exceptions.ConnectionError:
            self._logger.error("服务器连接失败")
            return AuthResponse(code=-1, message="服务器连接失败")
        except req.exceptions.Timeout:
            self._logger.error("服务器请求超时")
            return AuthResponse(code=-1, message="请求超时")
        except Exception as e:
            self._logger.error(f"请求异常: {e}")
            return AuthResponse(code=-1, message=str(e))


class ServerClientFactory:
    @staticmethod
    def create(mock_mode: bool = True, url: str = "", timeout: int = 10) -> BaseServerClient:
        if mock_mode:
            return MockServerClient()
        return RealServerClient(url, timeout)
