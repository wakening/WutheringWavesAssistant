import logging
import sys
import time

import numpy as np

if sys.platform == "win32":
    import win32con
else:
    win32con = None

from src.core.interface import ControlService, WindowService, PlayerControlService, ExtendedControlService, \
    GameControlService
from src.core.workflow import NodeContext
from src.util import keymouse_util

logger = logging.getLogger(__name__)


class BaseControlService:

    def __init__(self, context: NodeContext, window_service: WindowService):
        logger.debug("Initializing %s", self.__class__.__name__)
        super().__init__()
        self._context: NodeContext = context
        self._window_service: WindowService = window_service

    def _get_mapping_key(self, reset_key: str, src_key: str | int):
        if not isinstance(self._context, NodeContext):
            return src_key
        if not self._context or not self._context.runtime or not self._context.runtime.cfg:
            return src_key
        return self._context.runtime.cfg.controls.get_key(reset_key, src_key)


class Win32GameControlServiceImpl(GameControlService, BaseControlService):
    """使用win32gui实现的后台消息"""

    def up(self, seconds: float = 0.05):
        key = self._get_mapping_key("W", "W")
        keymouse_util.tap_key(self._window_service.window, key, seconds)
        return self

    def down(self, seconds: float = 0.05):
        key = self._get_mapping_key("S", "S")
        keymouse_util.tap_key(self._window_service.window, key, seconds)
        return self

    def left(self, seconds: float = 0.05):
        key = self._get_mapping_key("A", "A")
        keymouse_util.tap_key(self._window_service.window, key, seconds)
        return self

    def right(self, seconds: float = 0.05):
        key = self._get_mapping_key("D", "D")
        keymouse_util.tap_key(self._window_service.window, key, seconds)
        return self

    def attack(self):
        keymouse_util.click(self._window_service.window, seconds=0.05)
        return self

    def click(self, *args):
        if len(args) == 2:
            x, y = args
        else:
            x, y = args[0]
        keymouse_util.click(self._window_service.window, x, y, seconds=0.05)
        return self

    def right_click(self):
        keymouse_util.right_click(self._window_service.window, seconds=0.05)
        return self

    def resonance_skill(self):
        """共鸣技能"""
        key = self._get_mapping_key("E", "E")
        keymouse_util.tap_key(self._window_service.window, key, seconds=0.05)
        return self

    def echo_skill(self):
        """声骸技能"""
        key = self._get_mapping_key("Q", "Q")
        keymouse_util.tap_key(self._window_service.window, key, seconds=0.05)
        return self

    def resonance_liberation(self):
        """共鸣解放"""
        key = self._get_mapping_key("R", "R")
        keymouse_util.tap_key(self._window_service.window, key, seconds=0.05)
        return self

    def dash_dodge(self):
        # key = self._get_mapping_key("LEFT_SHIFT", win32con.VK_LSHIFT)
        # keymouse_util.tap_key(self._window_service.window, key, seconds=0.05)
        keymouse_util.right_click(self._window_service.window, seconds=0.05)
        return self

    def pick_up(self, seconds: float = 0.05):
        key = self._get_mapping_key("F", "F")
        keymouse_util.tap_key(self._window_service.window, key, seconds)
        return self

    def camera_reset(self):
        """重置视角"""
        keymouse_util.middle_click(self._window_service.window, seconds=0.05)
        return self

    def jump(self):
        key = self._get_mapping_key("SPACE", win32con.VK_SPACE)
        keymouse_util.tap_key(self._window_service.window, key, seconds=0.05)
        return self

    def drop(self):
        """落（攀爬时）"""
        key = self._get_mapping_key("X", "X")
        keymouse_util.tap_key(self._window_service.window, key, seconds=0.05)
        return self

    def use_utility(self):
        """使用探索工具"""
        key = self._get_mapping_key("T", "T")
        keymouse_util.tap_key(self._window_service.window, key, seconds=0.05)
        return self

    def map(self):
        """地图"""
        key = self._get_mapping_key("M", "M")
        keymouse_util.tap_key(self._window_service.window, key, seconds=0.05)
        return self

    def events(self):
        """活动"""
        key = self._get_mapping_key("F1", win32con.VK_F1)
        keymouse_util.tap_key(self._window_service.window, key, seconds=0.05)
        return self

    def guidebook(self):
        """索拉指南"""
        key = self._get_mapping_key("F2", win32con.VK_F2)
        keymouse_util.tap_key(self._window_service.window, key, seconds=0.05)
        return self

    def mail(self):
        """邮件"""
        key = self._get_mapping_key("N", "N")
        keymouse_util.tap_key(self._window_service.window, key, seconds=0.05)
        return self

    def resonator(self):
        """共鸣者"""
        key = self._get_mapping_key("C", "C")
        keymouse_util.tap_key(self._window_service.window, key, seconds=0.05)
        return self

    def quests(self):
        """任务"""
        key = self._get_mapping_key("J", "J")
        keymouse_util.tap_key(self._window_service.window, key, seconds=0.05)
        return self

    def esc(self):
        key = self._get_mapping_key("ESC", "ESC")
        keymouse_util.tap_key(self._window_service.window, key, seconds=0.05)
        return self

    def team(self):
        """编队"""
        key = self._get_mapping_key("L", "L")
        keymouse_util.tap_key(self._window_service.window, key, seconds=0.05)
        return self

    def team_member1(self):
        key = self._get_mapping_key("1", "1")
        keymouse_util.tap_key(self._window_service.window, key, seconds=0.05)
        return self

    def team_member2(self):
        key = self._get_mapping_key("2", "2")
        keymouse_util.tap_key(self._window_service.window, key, seconds=0.05)
        return self

    def team_member3(self):
        key = self._get_mapping_key("3", "3")
        keymouse_util.tap_key(self._window_service.window, key, seconds=0.05)
        return self

    def toggle_team_member(self, member: int):
        match member:
            case 1:
                self.team_member1()
            case 2:
                self.team_member2()
            case 3:
                self.team_member3()
            case _:
                logger.warning("Unknown member index")
        return self

    def enter(self):
        key = self._get_mapping_key("ENTER", win32con.VK_RETURN)
        keymouse_util.tap_key(self._window_service.window, key, seconds=0.05)
        return self

    def sleep(self, seconds: float = 0.0):
        if seconds > 0.0:
            time.sleep(seconds)
        return self

    def activate(self):
        keymouse_util.window_activate(self._window_service.window)
        return self


class Win32PlayerControlServiceImpl(PlayerControlService, BaseControlService):

    def fight_click(self, x: int | float = 0, y: int | float = 0, seconds: float | None = None):
        if seconds is None:
            while (seconds := np.round(np.random.uniform(0, 0.01), 5)) == 0: pass
        keymouse_util.click(self._window_service.window, x, y, seconds)
        return self

    def fight_right_click(self, x: int | float = 0, y: int | float = 0, seconds: float | None = None):
        if seconds is None:
            while (seconds := np.round(np.random.uniform(0, 0.01), 5)) == 0: pass
        keymouse_util.right_click(self._window_service.window, x, y, seconds)
        return self

    def fight_tap(self, key: str, seconds: float | None = None):
        key = self._get_mapping_key(key, key)
        if seconds is None:
            while (seconds := np.round(np.random.uniform(0, 0.01), 5)) == 0: pass
        keymouse_util.tap_key(self._window_service.window, key, seconds)

    def key_down(self, key: str, seconds: float | None = None):
        key = self._get_mapping_key(key, key)
        keymouse_util.key_down(self._window_service.window, key, seconds)

    def key_up(self, key: str, seconds: float | None = None):
        key = self._get_mapping_key(key, key)
        keymouse_util.key_up(self._window_service.window, key, seconds)


class Win32ExtendedControlServiceImpl(ExtendedControlService, BaseControlService):

    def forward_run(self, forward_run_seconds: float, key: str | None = None):
        if key:
            key = key.upper()
        else:
            key = "W"
        key = self._get_mapping_key(key, key)
        keymouse_util.key_down(self._window_service.window, key)
        time.sleep(0.1)
        keymouse_util.mouse_right_down(self._window_service.window)
        if forward_run_seconds > 1.3:
            time.sleep(1.3)
            keymouse_util.mouse_right_up(self._window_service.window)
            time.sleep(forward_run_seconds - 1)
        else:
            time.sleep(forward_run_seconds)
        keymouse_util.mouse_right_up(self._window_service.window)
        keymouse_util.key_up(self._window_service.window, key)
        time.sleep(0.2)
        keymouse_util.mouse_right_up(self._window_service.window)
        keymouse_util.key_up(self._window_service.window, key)

    def forward_walk(self, forward_walk_times: int, key: str | None = None, sleep_seconds: float = None):
        if key is None:
            key = "w"
        elif key not in ["w", "a", "s", "d"]:
            raise KeyError("Unknown key {}".format(key))
        key = key.upper()
        key = self._get_mapping_key(key, key)
        for _ in range(forward_walk_times):
            keymouse_util.tap_key(self._window_service.window, key, 0.1)
            time.sleep(0.05 if sleep_seconds is None else sleep_seconds)

    def get_mouse_position(self):
        pos = keymouse_util.get_mouse_position()
        logger.debug("当前鼠标坐标: %s", pos)
        return pos

    def set_mouse_position(self, x: int, y: int):
        keymouse_util.set_mouse_position(x, y)

    def get_alt_key_state(self):
        key_state = keymouse_util.get_key_state(win32con.VK_MENU)
        if key_state:
            logger.debug("ALT正被按下")
        return key_state

    def set_mouse_position_to_bottom_right(self):
        x1, y1, x2, y2 = self._window_service.get_client_rect_on_screen()
        x, y = x2 - 1, y2 // 2
        keymouse_util.set_mouse_position(x, y)
        time.sleep(0.001)
        keymouse_util.set_mouse_position(x, y)
        time.sleep(0.1)

    def mouse_left_down(self, x: int | float = 0, y: int | float = 0, seconds: float = 0.0):
        keymouse_util.mouse_left_down(self._window_service.window, x, y, seconds)

    def mouse_left_up(self, x: int | float = 0, y: int | float = 0, seconds: float = 0.0):
        keymouse_util.mouse_left_up(self._window_service.window, x, y, seconds)

    def mouse_right_down(self, x: int | float = 0, y: int | float = 0, seconds: float = 0.0):
        keymouse_util.mouse_right_down(self._window_service.window, x, y, seconds)

    def mouse_right_up(self, x: int | float = 0, y: int | float = 0, seconds: float = 0.0):
        keymouse_util.mouse_right_up(self._window_service.window, x, y, seconds)

    def scroll_mouse(self, count: int, x: int | float = 0, y: int | float = 0, seconds: float = 0.0):
        keymouse_util.scroll_mouse(self._window_service.window, count, x, y, seconds)

    def click_window(self, window, x: int = 0, y: int = 0):
        keymouse_util.click(window, x, y, seconds=0.05)
        return self

    def input_text(self, text: str, seconds: float = 0.0):
        keymouse_util.input_text(self._window_service.window, text, seconds)

    def activate_window(self, window):
        keymouse_util.window_activate(window)
        return self


class Win32ControlServiceImpl(Win32GameControlServiceImpl,
                              Win32PlayerControlServiceImpl,
                              Win32ExtendedControlServiceImpl,
                              ControlService):

    def game(self) -> ControlService:
        return self

    def player(self) -> PlayerControlService:
        return self

    def extended(self) -> ExtendedControlService:
        return self


class RemoteControlServiceImpl(ControlService, BaseControlService):
    """通过 control-service 微服务执行键鼠动作；所有新增 import 均写在方法内部。"""

    def __init__(self, context=None, window_service: WindowService | None = None,
                 base_url: str | None = None, timeout: float = 15.0):
        import os

        BaseControlService.__init__(self, context, window_service)
        self._base_url = (
            base_url or os.environ.get("WWA_CONTROL_SERVICE_URL", "http://127.0.0.1:8766")
        ).rstrip("/")
        self._timeout = float(timeout)

    def _action(self, action: str, **params):
        import json
        import urllib.error
        import urllib.request

        from src.core.exceptions import RemoteControlError

        def _json_default(value):
            if isinstance(value, np.integer):
                return int(value)
            if isinstance(value, np.floating):
                return float(value)
            if isinstance(value, np.bool_):
                return bool(value)
            raise TypeError(
                f"Object of type {type(value).__name__} is not JSON serializable"
            )

        payload = {"action": action, **params}
        request = urllib.request.Request(
            self._base_url + "/action",
            data=json.dumps(payload, default=_json_default).encode("utf-8"),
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
            error_message = f"Cannot connect to control-service {self._base_url}: {exc.reason}"
        else:
            if body.get("success"):
                return body.get("result")
            error = body.get("error") or {}
            error_type = str(error.get("type") or "RemoteError")
            error_message = str(error.get("message") or "control-service returned failure")
        logger.error("control-service action %s error (%s): %s", action, error_type, error_message)
        raise RemoteControlError(f"{error_type}: {error_message}")

    @staticmethod
    def _random_fight_seconds() -> float:
        import numpy as np

        while (seconds := np.round(np.random.uniform(0, 0.01), 5)) == 0:
            pass
        return float(seconds)

    def up(self, seconds: float = 0.05):
        key = self._get_mapping_key("W", "W")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=seconds)
        return self

    def down(self, seconds: float = 0.05):
        key = self._get_mapping_key("S", "S")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=seconds)
        return self

    def left(self, seconds: float = 0.05):
        key = self._get_mapping_key("A", "A")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=seconds)
        return self

    def right(self, seconds: float = 0.05):
        key = self._get_mapping_key("D", "D")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=seconds)
        return self

    def attack(self):
        self._action("click", handle=self._window_service.window, seconds=0.05)
        return self

    def click(self, *args):
        if len(args) == 2:
            x, y = args
        else:
            x, y = args[0]
        self._action("click", handle=self._window_service.window, x=x, y=y, seconds=0.05)
        return self

    def right_click(self):
        self._action("right_click", handle=self._window_service.window, seconds=0.05)
        return self

    def resonance_skill(self):
        key = self._get_mapping_key("E", "E")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=0.05)
        return self

    def echo_skill(self):
        key = self._get_mapping_key("Q", "Q")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=0.05)
        return self

    def resonance_liberation(self):
        key = self._get_mapping_key("R", "R")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=0.05)
        return self

    def dash_dodge(self):
        self._action("right_click", handle=self._window_service.window, seconds=0.05)
        return self

    def pick_up(self, seconds: float = 0.05):
        key = self._get_mapping_key("F", "F")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=seconds)
        return self

    def camera_reset(self):
        self._action("middle_click", handle=self._window_service.window, seconds=0.05)
        return self

    def jump(self):
        key = self._get_mapping_key("SPACE", "SPACE")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=0.05)
        return self

    def drop(self):
        key = self._get_mapping_key("X", "X")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=0.05)
        return self

    def use_utility(self):
        key = self._get_mapping_key("T", "T")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=0.05)
        return self

    def map(self):
        key = self._get_mapping_key("M", "M")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=0.05)
        return self

    def events(self):
        key = self._get_mapping_key("F1", "F1")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=0.05)
        return self

    def guidebook(self):
        key = self._get_mapping_key("F2", "F2")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=0.05)
        return self

    def mail(self):
        key = self._get_mapping_key("N", "N")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=0.05)
        return self

    def resonator(self):
        key = self._get_mapping_key("C", "C")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=0.05)
        return self

    def quests(self):
        key = self._get_mapping_key("J", "J")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=0.05)
        return self

    def esc(self):
        key = self._get_mapping_key("ESC", "ESC")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=0.05)
        return self

    def team(self):
        key = self._get_mapping_key("L", "L")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=0.05)
        return self

    def team_member1(self):
        key = self._get_mapping_key("1", "1")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=0.05)
        return self

    def team_member2(self):
        key = self._get_mapping_key("2", "2")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=0.05)
        return self

    def team_member3(self):
        key = self._get_mapping_key("3", "3")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=0.05)
        return self

    def toggle_team_member(self, member: int):
        match member:
            case 1:
                self.team_member1()
            case 2:
                self.team_member2()
            case 3:
                self.team_member3()
            case _:
                logger.warning("Unknown member index")
        return self

    def enter(self):
        key = self._get_mapping_key("ENTER", "ENTER")
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=0.05)
        return self

    def sleep(self, seconds: float = 0.0):
        import time

        if seconds > 0.0:
            time.sleep(seconds)
        return self

    def activate(self):
        self._action("window_activate", handle=self._window_service.window)
        return self

    def fight_click(self, x: int | float = 0, y: int | float = 0, seconds: float | None = None):
        if seconds is None:
            seconds = self._random_fight_seconds()
        self._action("click", handle=self._window_service.window, x=x, y=y, seconds=seconds)
        return self

    def fight_right_click(self, x: int | float = 0, y: int | float = 0, seconds: float | None = None):
        if seconds is None:
            seconds = self._random_fight_seconds()
        self._action("right_click", handle=self._window_service.window, x=x, y=y, seconds=seconds)
        return self

    def fight_tap(self, key: str, seconds: float | None = None):
        key = self._get_mapping_key(key, key)
        if seconds is None:
            seconds = self._random_fight_seconds()
        self._action("tap_key", handle=self._window_service.window, key=key, seconds=seconds)

    def key_down(self, key: str, seconds: float | None = None):
        key = self._get_mapping_key(key, key)
        self._action(
            "key_down", handle=self._window_service.window, key=key,
            seconds=0.0 if seconds is None else seconds,
        )

    def key_up(self, key: str, seconds: float | None = None):
        key = self._get_mapping_key(key, key)
        self._action(
            "key_up", handle=self._window_service.window, key=key,
            seconds=0.0 if seconds is None else seconds,
        )

    def forward_run(self, forward_run_seconds: float, key: str | None = None):
        import time

        if key:
            key = key.upper()
        else:
            key = "W"
        key = self._get_mapping_key(key, key)
        handle = self._window_service.window
        self._action("key_down", handle=handle, key=key)
        time.sleep(0.1)
        self._action("mouse_right_down", handle=handle)
        if forward_run_seconds > 1.3:
            time.sleep(1.3)
            self._action("mouse_right_up", handle=handle)
            time.sleep(forward_run_seconds - 1)
        else:
            time.sleep(forward_run_seconds)
        self._action("mouse_right_up", handle=handle)
        self._action("key_up", handle=handle, key=key)
        time.sleep(0.2)
        self._action("mouse_right_up", handle=handle)
        self._action("key_up", handle=handle, key=key)

    def forward_walk(self, forward_walk_times: int, key: str | None = None, sleep_seconds: float = None):
        import time

        if key is None:
            key = "w"
        elif key not in ["w", "a", "s", "d"]:
            raise KeyError("Unknown key {}".format(key))
        key = key.upper()
        key = self._get_mapping_key(key, key)
        for _ in range(forward_walk_times):
            self._action("tap_key", handle=self._window_service.window, key=key, seconds=0.1)
            time.sleep(0.05 if sleep_seconds is None else sleep_seconds)

    def get_mouse_position(self):
        return tuple(self._action("get_mouse_position"))

    def set_mouse_position(self, x: int, y: int):
        self._action("set_mouse_position", x=x, y=y)

    def get_alt_key_state(self):
        return bool(self._action("get_key_state", vk_code=18))

    def set_mouse_position_to_bottom_right(self):
        import time

        x1, y1, x2, y2 = self._window_service.get_client_rect_on_screen()
        x, y = x2 - 1, y2 // 2
        self._action("set_mouse_position", x=x, y=y)
        time.sleep(0.001)
        self._action("set_mouse_position", x=x, y=y)
        time.sleep(0.1)

    def mouse_left_down(self, x: int | float = 0, y: int | float = 0, seconds: float = 0.0):
        self._action("mouse_left_down", handle=self._window_service.window, x=x, y=y, seconds=seconds)

    def mouse_left_up(self, x: int | float = 0, y: int | float = 0, seconds: float = 0.0):
        self._action("mouse_left_up", handle=self._window_service.window, x=x, y=y, seconds=seconds)

    def mouse_right_down(self, x: int | float = 0, y: int | float = 0, seconds: float = 0.0):
        self._action("mouse_right_down", handle=self._window_service.window, x=x, y=y, seconds=seconds)

    def mouse_right_up(self, x: int | float = 0, y: int | float = 0, seconds: float = 0.0):
        self._action("mouse_right_up", handle=self._window_service.window, x=x, y=y, seconds=seconds)

    def scroll_mouse(self, count: int, x: int | float = 0, y: int | float = 0, seconds: float = 0.0):
        self._action(
            "scroll_mouse", handle=self._window_service.window, count=count, x=x, y=y, seconds=seconds
        )

    def click_window(self, window, x: int = 0, y: int = 0):
        self._action("click", handle=window, x=x, y=y, seconds=0.05)
        return self

    def input_text(self, text: str, seconds: float = 0.0):
        self._action("input_text", handle=self._window_service.window, text=text, seconds=seconds)

    def activate_window(self, window):
        self._action("window_activate", handle=window)
        return self

    def game(self) -> GameControlService:
        return self

    def player(self) -> PlayerControlService:
        return self

    def extended(self) -> ExtendedControlService:
        return self
