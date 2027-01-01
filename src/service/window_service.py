import logging
from threading import RLock

from src.core.exceptions import HwndError, raise_as
from src.core.geometry import Scaler, BBox
from src.core.i18n import I18nTr, Language
from src.core.interface import WindowService
from src.util import hwnd_util

logger = logging.getLogger(__name__)


class HwndServiceImpl(WindowService):
    """"Windows Handle to a Window"（窗口句柄）"""

    def __init__(self, context):
        hwnd_util.enable_dpi_awareness()
        super().__init__()
        self._context = context
        if context.spec and context.spec.game_launch.executable:
            # 从gui提交的任务game_path必不为空（task monitor会为其赋值），选择强制模式用于兼容多游戏，
            # 当指定的那个游戏异常退出后，因为运行中优先原则，将会误选另一个，强制必须是这个路径的
            self.game_path = context.spec.game_launch.executable
            self._handle = hwnd_util.get_hwnd(self.game_path, bool(self.game_path))
        else:
            # 其他情况
            # pytest时，ctx参数不完整，场景也简单，直接取当前运行中的游戏
            hwnds = hwnd_util.get_hwnds()
            if hwnds and len(hwnds) == 1:
                self._handle = hwnds[0]
            else:
                # 要是没有或者有多个，从注册表拿一个
                from src.util import winreg_util
                self.game_path = winreg_util.get_install_path()
                self._handle = hwnd_util.get_hwnd(self.game_path, bool(self.game_path))
        logger.debug(f"WindowService hwnd: {self._handle}")
        self._game_lang = context.runtime.cfg.game.gameLanguage
        self._rlock: RLock = RLock()

        # runtime
        self._client_wh = None
        self._dpt = None

    @property
    def window(self):
        return self.handle

    @property
    def handle(self):
        with self._rlock:
            if not self._handle:
                raise HwndError("handle is None")
            return self._handle

    @property
    def scaler(self) -> Scaler:
        return Scaler(self.get_client_wh())

    @property
    def tr(self) -> I18nTr:
        return I18nTr(self.get_lang())

    @raise_as(HwndError)
    def get_client_wh(self) -> tuple[int, int]:
        if self._client_wh is None:
            self._client_wh = hwnd_util.get_client_wh(self.handle)
        return self._client_wh

    @raise_as(HwndError)
    def window_bbox(self) -> BBox:
        if self._client_wh is None:
            self._client_wh = hwnd_util.get_client_wh(self.handle)
        return BBox(0, 0, *self.get_client_wh())

    def refresh(self) -> bool:
        with self._rlock:
            try:
                handle = None
                if self._context.spec and self._context.spec.game_launch.executable:
                    handle = hwnd_util.get_hwnd(self.game_path, bool(self.game_path))
                else:
                    # 其他情况
                    # pytest时，ctx参数不完整，场景也简单，直接取当前运行中的游戏
                    hwnds = hwnd_util.get_hwnds()
                    if hwnds and len(hwnds) == 1:
                        handle = hwnds[0]
                    else:
                        # 要是没有或者有多个，从注册表拿一个
                        from src.util import winreg_util
                        self.game_path = winreg_util.get_install_path()
                        handle = hwnd_util.get_hwnd(self.game_path, bool(self.game_path))
                if handle:
                    self._handle = handle
                    return True
                return False
            except Exception:
                logger.exception("Get hwnd error!")
                return False

    @raise_as(HwndError)
    def get_lang(self) -> Language:
        return self._game_lang

    def set_lang(self, lang: Language):
        self._lang = lang

    @raise_as(HwndError)
    def get_ratio(self):
        """窗口大小与1280px的比例"""
        return 1280 / self.get_client_wh()[0]

    @raise_as(HwndError)
    def get_client_rect_on_screen(self) -> tuple[int, int, int, int]:
        return hwnd_util.get_client_rect_on_screen(self.handle)

    @raise_as(HwndError)
    def get_window_rect(self) -> tuple[int, int, int, int]:
        return hwnd_util.get_window_rect(self.handle)

    @raise_as(HwndError)
    def get_focus_rect_on_screen(self, region: tuple[float, float, float, float] | None = None) -> tuple[
        int, int, int, int]:
        return hwnd_util.get_focus_rect_on_screen(self.handle, region)

    @raise_as(HwndError)
    def is_foreground_window(self) -> bool:
        return hwnd_util.is_foreground_window(self.handle)

    @raise_as(HwndError)
    def close_window(self):
        hwnd_util.force_close_process(self.handle)

# class NSWindowServiceImpl(WindowService):
#     pass


class RemoteWindowServiceImpl(WindowService):
    """Windows-service backed WindowService.

    Caches only the handle and client width/height. The handle is acquired on
    first use via /window/refresh and is never refreshed automatically. Client
    width/height are synced every 5 seconds; other geometry is always live.
    All added imports are inside methods.
    """

    def __init__(self, context=None, base_url: str | None = None, timeout: float = 10.0):
        import os
        import threading

        self._context = context
        self._base_url = (
            base_url or os.environ.get("WWA_WINDOW_SERVICE_URL", "http://127.0.0.1:8765")
        ).rstrip("/")
        self._timeout = float(timeout)
        self._cache_lock = threading.RLock()
        self._handle: int | None = None
        self._client_width: int | None = None
        self._client_height: int | None = None
        self._sync_generation = 0
        self._sync_started = False
        try:
            self._lang = context.runtime.cfg.game.gameLanguage
        except Exception:
            self._lang = Language.ZH

    def _request(self, method: str, path: str, payload: dict | None = None):
        import json
        import urllib.error
        import urllib.request

        data = None if payload is None else json.dumps(payload).encode("utf-8")
        headers = {"Content-Type": "application/json"} if data is not None else {}
        request = urllib.request.Request(
            self._base_url + path, data=data, headers=headers, method=method
        )
        error_type = "RuntimeError"
        error_message = ""
        try:
            with urllib.request.urlopen(request, timeout=self._timeout) as response:
                body = json.load(response)
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8", errors="replace")
            try:
                parsed = json.loads(raw)
                error = parsed.get("error") or {}
                error_type = str(error.get("type") or "HTTPError")
                error_message = str(error.get("message") or raw)
            except Exception:
                error_message = raw
        except urllib.error.URLError as exc:
            error_type = type(exc.reason).__name__ if isinstance(exc.reason, BaseException) else "URLError"
            error_message = f"Cannot connect to window-service {self._base_url}: {exc.reason}"
        else:
            if body.get("success"):
                return body.get("result")
            error = body.get("error") or {}
            error_type = str(error.get("type") or "RemoteError")
            error_message = str(error.get("message") or "window-service returned failure")
        logger.error("window-service error (%s): %s", error_type, error_message)
        raise RuntimeError(f"{error_type}: {error_message}")

    def _sync_loop(self) -> None:
        import time

        while True:
            time.sleep(5.0)
            with self._cache_lock:
                if self._handle is None:
                    continue
                generation = self._sync_generation
            try:
                result = self._request("GET", "/window/client-size")
                width = int(result["client_width"])
                height = int(result["client_height"])
            except Exception:
                continue
            with self._cache_lock:
                if self._sync_generation == generation and self._handle is not None:
                    self._client_width = width
                    self._client_height = height

    def _ensure_sync_thread(self) -> None:
        import threading

        with self._cache_lock:
            if self._sync_started:
                return
            self._sync_started = True
        threading.Thread(
            target=self._sync_loop, name="RemoteWindowSync", daemon=True
        ).start()

    def _ensure_cache(self) -> None:
        with self._cache_lock:
            if self._handle is not None and self._client_width is not None and self._client_height is not None:
                return
        if not self.refresh():
            raise HwndError("Unable to acquire a window handle from window-service")

    def refresh(self) -> bool:
        with self._cache_lock:
            self._sync_generation += 1
        try:
            result = self._request("POST", "/window/refresh", {})
            handle = int(result["handle"])
            width = int(result["client_width"])
            height = int(result["client_height"])
        except Exception:
            return False
        with self._cache_lock:
            self._handle = handle
            self._client_width = width
            self._client_height = height
        self._ensure_sync_thread()
        return True

    @property
    def window(self):
        return self.handle

    @property
    def handle(self):
        self._ensure_cache()
        with self._cache_lock:
            if self._handle is None:
                raise HwndError("handle is None")
            return self._handle

    @property
    def scaler(self) -> Scaler:
        return Scaler(self.get_client_wh())

    @property
    def tr(self) -> I18nTr:
        return I18nTr(self.get_lang())

    def get_client_wh(self) -> tuple[int, int]:
        self._ensure_cache()
        with self._cache_lock:
            return self._client_width, self._client_height

    def window_bbox(self) -> BBox:
        width, height = self.get_client_wh()
        return BBox(0, 0, width, height)

    def get_ratio(self):
        return 1280 / self.get_client_wh()[0]

    def get_client_rect_on_screen(self) -> tuple[int, int, int, int]:
        self._ensure_cache()
        try:
            result = self._request("GET", "/window/client-rect")
            rect = result["client_rect"]
            return tuple(int(value) for value in rect)
        except Exception as exc:
            raise HwndError() from exc

    def get_window_rect(self) -> tuple[int, int, int, int]:
        self._ensure_cache()
        try:
            result = self._request("GET", "/window/window-rect")
            rect = result["window_rect"]
            return tuple(int(value) for value in rect)
        except Exception as exc:
            raise HwndError() from exc

    def get_focus_rect_on_screen(self, region: tuple[float, float, float, float] | None = None):
        raise NotImplementedError("get_focus_rect_on_screen is obsolete; use full screenshots and bboxes")

    def is_foreground_window(self) -> bool:
        self._ensure_cache()
        try:
            result = self._request("GET", "/window/foreground")
            return bool(result["foreground"])
        except Exception as exc:
            raise HwndError() from exc

    def close_window(self):
        self._ensure_cache()
        try:
            self._request("POST", "/window/close", {})
        except Exception as exc:
            raise HwndError() from exc

    def get_lang(self) -> Language:
        return self._lang

    def set_lang(self, lang: Language):
        self._lang = lang
