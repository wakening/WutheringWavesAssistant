import importlib.util
import ipaddress
import os
import sys
from pathlib import Path

# 统一的环境变量管理
ENV_WWA_ROOT_PATH = "WWA_ROOT_PATH"
ENV_WWA_LOG_PATH = "WWA_LOG_PATH"
ENV_WWA_LOG_LEADER = "WWA_LOG_LEADER"
ENV_WWA_PARAM_CONFIG_PATH = "WWA_PARAM_CONFIG_PATH"
ENV_WWA_OCR_USE_GPU = "WWA_OCR_USE_GPU"
ENV_WWA_REMOTE = "WWA_REMOTE"
_ENV_WWA_USE_MICROSERVICES_LEGACY = "WWA_USE_MICROSERVICES"

# 微服务的默认端口；run --host 会按这些端口生成四个服务地址。
SERVICE_PORTS = {
    "WWA_WINDOW_SERVICE_URL": 8765,
    "WWA_CONTROL_SERVICE_URL": 8766,
    "WWA_OCR_SERVICE_URL": 8767,
    "WWA_OD_SERVICE_URL": 8768,
}


def __set_root_path():
    root_path = str(Path(__file__).parent.parent.parent)
    os.environ[ENV_WWA_ROOT_PATH] = root_path


__set_root_path()


def load_env():
    if importlib.util.find_spec("dotenv"):
        try:
            from dotenv import load_dotenv
            root_path = get_root_path()
            dotenv_path = Path(root_path).joinpath(".env")
            if dotenv_path.exists() and dotenv_path.is_file():
                load_dotenv(dotenv_path)
                # print(os.environ)
        except:
            pass


def _format_service_host(host: str) -> str:
    """校验并格式化只包含主机名或 IP 的 host 参数。"""
    value = str(host).strip()
    if not value:
        raise ValueError("host must not be empty")
    if "://" in value or "/" in value or "?" in value or "#" in value:
        raise ValueError("host must be a hostname or IP address without scheme, path, or query")

    if value.startswith("[") and value.endswith("]"):
        value = value[1:-1]
        try:
            ipaddress.IPv6Address(value)
        except ValueError as exc:
            raise ValueError(f"invalid IPv6 host: {host!r}") from exc
        return f"[{value}]"

    if ":" in value:
        try:
            ipaddress.IPv6Address(value)
        except ValueError as exc:
            raise ValueError(
                "host must not include a port; use WWA_*_SERVICE_URL for custom ports"
            ) from exc
        return f"[{value}]"
    return value


def set_service_host(host: str) -> dict[str, str]:
    """把四个微服务地址统一指向指定 host，端口保持 8765-8768。"""
    formatted = _format_service_host(host)
    urls: dict[str, str] = {}
    for env_name, port in SERVICE_PORTS.items():
        url = f"http://{formatted}:{port}"
        os.environ[env_name] = url
        urls[env_name] = url
    return urls


def set_remote_mode(enabled: bool = True) -> None:
    """强制主程序使用 HTTP 微服务实现（也可直接设置 WWA_REMOTE）。"""
    os.environ[ENV_WWA_REMOTE] = "1" if enabled else "0"


def use_remote() -> bool:
    """当前进程（包括任务子进程）是否使用微服务模式。"""
    value = os.environ.get(ENV_WWA_REMOTE)
    if value is None:
        # 兼容之前设置的旧环境变量名。
        value = os.environ.get(_ENV_WWA_USE_MICROSERVICES_LEGACY, "")
    return value.strip().lower() in ("1", "true", "yes", "on")


def local_win() -> bool:
    """是否运行在 Windows 且未启用微服务模式。"""
    return sys.platform == "win32" and not use_remote()


def get_root_path():
    return os.environ.get(ENV_WWA_ROOT_PATH)


def set_log_path(value: str):
    os.environ[ENV_WWA_LOG_PATH] = value


def get_log_path():
    return os.environ.get(ENV_WWA_LOG_PATH)  # x:/xxx/logs/wwa.log


def set_log_leader(value: bool):
    os.environ[ENV_WWA_LOG_LEADER] = str(value)


def get_log_leader():
    return os.environ.get(ENV_WWA_LOG_LEADER)  # "True" / None
