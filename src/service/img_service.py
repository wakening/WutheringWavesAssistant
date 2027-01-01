import logging
import time
from enum import Enum

import numpy as np

from src.core.exceptions import ForegroundScreenshotError, BackgroundScreenshotError, raise_as
from src.core.interface import ImgService, WindowService
from src.core.regions import Position, DynamicPosition
from src.util import screenshot_util, img_util, file_util, mss_util

logger = logging.getLogger(__name__)


class ImgServiceImpl(ImgService):

    def __init__(self, context, window_service: WindowService):
        logger.debug("Initializing %s", self.__class__.__name__)
        super().__init__()
        self._context = context
        self._window_service: WindowService = window_service
        self._template_img_cache: dict[str, np.ndarray] = {}
        self._mss_camera = mss_util.create_mss()
        # self._dx_camera = dxcam_util.create_camera()
        self._capture_mode: Enum = ImgService.CaptureEnum.BG

    # @timeit(ignore=3)
    def screenshot(self, region: tuple[float, float, float, float] | DynamicPosition | None = None) -> np.ndarray:
        if isinstance(region, DynamicPosition):
            region = region.rate
        focus_rect_on_screen = self._window_service.get_focus_rect_on_screen(region)
        if self._capture_mode == ImgService.CaptureEnum.FG:
            return self._foreground_screenshot(focus_rect_on_screen)
        else:
            return self._background_screenshot(focus_rect_on_screen)

    @raise_as(BackgroundScreenshotError)
    def screenshot_window(self, window) -> np.ndarray:
        return screenshot_util.screenshot(window)

    def set_capture_mode(self, capture_mode: ImgService.CaptureEnum):
        self._capture_mode = capture_mode

    @raise_as(ForegroundScreenshotError)
    def _foreground_screenshot(self, region: tuple[int, int, int, int] | None = None) -> np.ndarray:
        # return dxcam_util.screenshot(self._dx_camera, region)
        # return screenshot_util.screenshot_bitblt(self._window_service.window, region)
        return mss_util.screenshot(self._mss_camera, region)

    @raise_as(BackgroundScreenshotError)
    def _background_screenshot(self, region: tuple[int, int, int, int] | None = None) -> np.ndarray:
        try:
            return screenshot_util.screenshot(self._window_service.window)
        except Exception:
            # 重试一次
            time.sleep(0.05)
            return screenshot_util.screenshot(self._window_service.window)

    def match_template(self,
                       img: np.ndarray | None,
                       template_img: np.ndarray | str,
                       region: tuple[int, int, int, int] | None = None,
                       threshold: float = 0.8
                       ) -> None | Position:
        """
        使用 opencv matchTemplate 方法在指定区域内进行模板匹配并返回匹配结果
        :param img:  大图片
        :param template_img: 小图片，若是字符串，必需是模板目录内的文件名（无路径的含后缀的纯文件名）
        :param region: 搜索区域（x1, y1, x2, y2），默认为 None 表示全图搜索
        :param threshold:  阈值
        :return: Position 或 None
        """
        if img is None:
            img = self.resize(self.screenshot())
        if isinstance(template_img, str):
            if template_img not in self._template_img_cache:
                self._template_img_cache[template_img] = img_util.read_img(file_util.get_assets_template(template_img))
            template_img = self._template_img_cache[template_img]
        # 如果提供了region参数，则裁剪出指定区域，否则使用整幅图像
        if region:
            cropped_img = img[region[1]:region[3], region[0]:region[2]]
        else:
            cropped_img = img
        confidence, position = img_util.match_template(cropped_img, template_img)

        # draw_img = img_util.draw_match_template_result(cropped_img.copy(), img_util.match_template(cropped_img, template_img))
        # img_util.save_img_in_temp(draw_img)

        if confidence < threshold:
            return None
        return Position.build(position[0], position[1], position[2], position[3], confidence=confidence)

    def resize_by_dsize(self, img: np.ndarray, dsize: tuple[int, int]) -> np.ndarray:
        return img_util.resize(img, dsize)

    def resize_by_weight(self, img: np.ndarray, target_weight: int = 1280) -> np.ndarray:
        return img_util.resize_by_weight(img, target_weight)

    def resize_by_ratio(self, img: np.ndarray, ratio: float | None = None) -> np.ndarray:
        if ratio is None:
            ratio = self._window_service.get_ratio()
        return img_util.resize_by_ratio(img, ratio)


class RemoteImgServiceImpl(ImgServiceImpl):
    """Full-client screenshots via window-service; template matching and resizing stay local.

    The handle is obtained through the injected WindowService. No cropping or
    region handling is performed here; callers process the returned full image
    with BBoxes. All added imports are inside methods.
    """

    def __init__(self, context=None, window_service: WindowService | None = None,
                 base_url: str | None = None, timeout: float = 10.0,
                 background_method: str = "printwindow"):
        import os

        if background_method not in ("printwindow", "wgc"):
            raise ValueError("background_method must be printwindow or wgc")
        self._context = context
        self._window_service = window_service
        self._template_img_cache: dict[str, np.ndarray] = {}
        self._capture_mode: Enum = ImgService.CaptureEnum.BG
        self._base_url = (
            base_url or os.environ.get("WWA_WINDOW_SERVICE_URL", "http://127.0.0.1:8765")
        ).rstrip("/")
        self._timeout = float(timeout)
        self._background_method = background_method

    def _capture_remote(self, method: str, handle: int) -> np.ndarray:
        import base64
        import json
        import urllib.error
        import urllib.request

        import cv2
        import numpy as np

        payload = {"method": method, "handle": int(handle)}
        request = urllib.request.Request(
            self._base_url + "/screenshot",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        error_type = "RuntimeError"
        error_message = ""
        try:
            with urllib.request.urlopen(request, timeout=self._timeout) as response:
                body = json.load(response)
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            try:
                error = json.loads(detail).get("error") or {}
                error_type = str(error.get("type") or "HTTPError")
                error_message = str(error.get("message") or detail)
            except Exception:
                error_message = f"HTTP {exc.code}: {detail}"
        except urllib.error.URLError as exc:
            error_message = f"Cannot connect to window-service {self._base_url}: {exc.reason}"
        else:
            if body.get("success"):
                error_message = ""
            else:
                error = body.get("error") or {}
                error_type = str(error.get("type") or "RemoteError")
                error_message = str(error.get("message") or "window-service returned failure")
        if error_message:
            logger.error("window-service screenshot error (%s): %s", error_type, error_message)
            raise RuntimeError(f"{error_type}: {error_message}")
        image = cv2.imdecode(
            np.frombuffer(base64.b64decode(body["result"]["image"]), np.uint8),
            cv2.IMREAD_COLOR,
        )
        if image is None:
            raise RuntimeError("Failed to decode PNG returned by window-service")
        return image

    def _background_capture(self) -> np.ndarray:
        import time

        try:
            return self._capture_remote(self._background_method, self._window_service.window)
        except Exception:
            time.sleep(0.05)
            return self._capture_remote(self._background_method, self._window_service.window)

    def screenshot(self, region: tuple[float, float, float, float] | DynamicPosition | None = None) -> np.ndarray:
        from src.core.exceptions import BackgroundScreenshotError

        try:
            return self._background_capture()
        except Exception as exc:
            raise BackgroundScreenshotError() from exc

    def screenshot_window(self, window) -> np.ndarray:
        from src.core.exceptions import BackgroundScreenshotError

        try:
            return self._capture_remote("printwindow", window)
        except Exception as exc:
            raise BackgroundScreenshotError() from exc
