# coding: utf-8
"""常驻展开的滚动区域（不收缩成一条竖线）。

qfluentwidgets 的 ``ScrollBar`` 有两套外观：

* **收缩态**：鼠标不在滚动条上时，handle 只有 3px 宽（看起来就是一条细竖线），
  groove（滚动条背景 + 上下箭头）透明度为 0，也就是完全看不见；
* **展开态**：鼠标移到滚动条上 200ms 后，groove 淡入、handle 变粗到 6px。

收缩 / 展开由 ``ScrollBar.enterEvent`` / ``leaveEvent`` 里的定时器调用
``expand()`` / ``collapse()`` 完成，动画结束后落到
``ScrollBar._onOpacityAniValueChanged()`` 里设置的 handle 宽度 ``int(3 + opacity * 3)``。

本模块不修改、也不复制 qfluentwidgets 的任何代码，只是复用它的
``ScrollArea`` / ``SingleDirectionScrollArea`` / ``SmoothScrollArea``，
把滚动条实例的 ``expand`` / ``collapse`` 换成「永远切到展开态」的实现，
于是滚动条一直保持鼠标悬停时的样子，没有收缩机制。

用法::

    from src.gui.components.my_scroll_area import (
        MyScrollArea, MySingleDirectionScrollArea, MySmoothScrollArea,
        disableScrollBarCollapse, enableScrollBarCollapse,
    )

    # 1) 直接换成这三个类，默认就是常驻展开的
    area = MyScrollArea(parent)
    area = MySingleDirectionScrollArea(parent, Qt.Vertical)
    area = MySmoothScrollArea(parent)

    # 2) 想给已有的 qfluentwidgets 滚动区域关掉收缩（含 QScrollArea 以外的子类）
    disableScrollBarCollapse(area)        # 关闭收缩
    enableScrollBarCollapse(area)         # 恢复 qfluentwidgets 默认的收缩

    # 3) 也可以只作用于单个滚动条
    disableScrollBarCollapse(area.scrollDelagate.vScrollBar)
"""

from __future__ import annotations

from types import MethodType
from typing import List, Optional, Union

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget

from qfluentwidgets.components.widgets.scroll_area import (
    ScrollArea,
    SingleDirectionScrollArea,
    SmoothScrollArea,
)
from qfluentwidgets.components.widgets.scroll_bar import ScrollBar

__all__ = [
    "disableScrollBarCollapse",
    "enableScrollBarCollapse",
    "MyScrollArea",
    "MySingleDirectionScrollArea",
    "MySmoothScrollArea",
]

#: qfluentwidgets 收缩态 / 展开态的 handle 粗细，见 ScrollBar._onOpacityAniValueChanged
_COLLAPSED_HANDLE_THICKNESS = 3
_EXPANDED_HANDLE_THICKNESS = 6


def _setBarExpanded(bar: ScrollBar, expanded: bool) -> None:
    """把滚动条的外观立即切到展开 / 收缩态。

    这里复刻的是 qfluentwidgets 淡入淡出动画跑完后的终态，只是跳过动画。
    """
    bar.groove.opacityAni.stop()

    bar._isExpanded = expanded
    bar.groove.setOpacity(1 if expanded else 0)

    thickness = _EXPANDED_HANDLE_THICKNESS if expanded else _COLLAPSED_HANDLE_THICKNESS
    if bar.orientation() == Qt.Vertical:
        bar.handle.setFixedWidth(thickness)
    else:
        bar.handle.setFixedHeight(thickness)

    bar._adjustHandlePos()


def _keepExpanded(self: ScrollBar, *args, **kwargs) -> None:
    """替换 ``ScrollBar.expand`` / ``ScrollBar.collapse``：调用哪个都保持展开。"""
    _setBarExpanded(self, True)


def _scrollBarsOf(target: Union[ScrollBar, QWidget]) -> List[ScrollBar]:
    """收集 ``target`` 上所有 qfluentwidgets 滚动条（去重，保持顺序）。"""
    if isinstance(target, ScrollBar):
        return [target]

    bars: List[ScrollBar] = []

    # ScrollArea 用 scrollDelagate（qfluentwidgets 原拼写），SmoothScrollArea 用 delegate
    for delegateName in ("scrollDelagate", "delegate"):
        delegate = getattr(target, delegateName, None)
        for barName in ("vScrollBar", "hScrollBar"):
            bar = getattr(delegate, barName, None)
            if isinstance(bar, ScrollBar) and bar not in bars:
                bars.append(bar)

    # SingleDirectionScrollArea 自己持有 vScrollBar / hScrollBar
    for barName in ("vScrollBar", "hScrollBar"):
        bar = getattr(target, barName, None)
        if isinstance(bar, ScrollBar) and bar not in bars:
            bars.append(bar)

    return bars


def disableScrollBarCollapse(target: Union[ScrollBar, QWidget]) -> int:
    """关闭滚动条的自动收缩，让它一直保持展开（鼠标悬停时）的外观。

    Parameters
    ----------
    target: ScrollBar | QWidget
        可以是一个 ``ScrollBar``，也可以是 ``ScrollArea`` /
        ``SingleDirectionScrollArea`` / ``SmoothScrollArea`` 这类挂着
        qfluentwidgets 滚动条的滚动区域实例。

    Returns
    -------
    int
        本次实际处理的滚动条数量；重复调用是安全的。

    Notes
    -----
    只改 ``target`` 上滚动条**实例**的方法，不影响 qfluentwidgets 的类本身，
    其他没用到的滚动区域仍然是默认的收缩行为。
    """
    count = 0

    for bar in _scrollBarsOf(target):
        if getattr(bar, "_collapseDisabled", False):
            _setBarExpanded(bar, True)
            continue

        bar._collapseDisabled = True
        # 实例属性会遮蔽类方法，事件里的 self.expand / self.collapse 自然就会走到这里
        bar.expand = MethodType(_keepExpanded, bar)
        bar.collapse = MethodType(_keepExpanded, bar)
        _setBarExpanded(bar, True)
        count += 1

    return count


def enableScrollBarCollapse(target: Union[ScrollBar, QWidget]) -> int:
    """恢复 qfluentwidgets 默认的自动收缩行为（``disableScrollBarCollapse`` 的反操作）。

    Parameters
    ----------
    target: ScrollBar | QWidget
        同 :func:`disableScrollBarCollapse`。

    Returns
    -------
    int
        本次实际恢复的滚动条数量。
    """
    count = 0

    for bar in _scrollBarsOf(target):
        if not getattr(bar, "_collapseDisabled", False):
            continue

        bar._collapseDisabled = False
        # 删掉实例上的覆盖，重新走 ScrollBar.expand / collapse
        for name in ("expand", "collapse"):
            if name in bar.__dict__:
                del bar.__dict__[name]

        # 鼠标正停在滚动条上时就保持展开，否则回到收缩态
        _setBarExpanded(bar, bool(getattr(bar, "isEnter", False)))
        count += 1

    return count


class MyScrollArea(ScrollArea):
    """``ScrollArea``，但滚动条常驻展开态，不会收缩成一条竖线。"""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        disableScrollBarCollapse(self)

    def setScrollBarCollapseEnabled(self, enabled: bool = True) -> None:
        """``True``（默认）恢复鼠标离开即收缩；``False`` 关闭收缩、常驻展开。"""
        (enableScrollBarCollapse if enabled else disableScrollBarCollapse)(self)


class MySingleDirectionScrollArea(SingleDirectionScrollArea):
    """``SingleDirectionScrollArea``，但滚动条常驻展开态。"""

    def __init__(self, parent: Optional[QWidget] = None, orient: Qt.Orientation = Qt.Vertical) -> None:
        super().__init__(parent, orient)
        disableScrollBarCollapse(self)

    def setScrollBarCollapseEnabled(self, enabled: bool = True) -> None:
        """``True``（默认）恢复鼠标离开即收缩；``False`` 关闭收缩、常驻展开。"""
        (enableScrollBarCollapse if enabled else disableScrollBarCollapse)(self)


class MySmoothScrollArea(SmoothScrollArea):
    """``SmoothScrollArea``，但滚动条常驻展开态。"""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        disableScrollBarCollapse(self)

    def setScrollBarCollapseEnabled(self, enabled: bool = True) -> None:
        """``True``（默认）恢复鼠标离开即收缩；``False`` 关闭收缩、常驻展开。"""
        (enableScrollBarCollapse if enabled else disableScrollBarCollapse)(self)
