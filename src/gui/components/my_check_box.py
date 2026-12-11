# coding: utf-8
"""可以自由组合「图标 / 文本」段的下拉框。

qfluentwidgets 自带的 ``ComboBox`` 用 ``QAction`` 表示每一项，而 ``QAction``
只能携带一个 ``QIcon``，也不能放自定义控件。这里没有去改它的代码，而是继承它，
只重写「下拉菜单怎么画」和「按钮上怎么画」两处。

每个选项现在可以写成按顺序排列的「段」列表，每一段要么是一个图标，要么是一段文本：

    [图标, "主文本", 图标, "附加文本", 图标, "更多文本"]

* ``str`` 在列表里表示文本；
* 其余 ``QIcon`` / ``FluentIcon`` 表示图标；图片路径请用 ``QIcon("path")`` 包一下，
  因为裸字符串会被当作文本；
* 所有图标使用 ``setIconSize()`` 设置的同一个大小。

用法::

    from src.gui.components.my_check_box import IconListComboBox

    combo = IconListComboBox(parent)
    combo.setIconSize(QSize(20, 20))          # 单个图标的大小（不是总和）
    combo.addItem("不选择", userData=None)

    # 旧写法：图标都在文本前面
    combo.addItem("声骸套装 A", [icon1, icon2], userData="a")

    # 新写法：图标和文本自由穿插
    combo.addItem(
        [icon_main, "主文本", icon2, "附加文本", icon3],
        userData="b",
    )

多选版本（行首复选框保留，点击不关闭菜单）::

    from src.gui.components.my_check_box import IconListMultiSelectionComboBox

    multi = IconListMultiSelectionComboBox(parent)
    multi.addItem([icon1, "主文本", icon2, "附加文本"], userData="a")
    multi.selectionChanged.connect(...)       # 原有信号不变
    multi.setSelectedIndices({0, 2})

``icons`` 参数也接受单个 ``QIcon`` / ``FluentIcon`` / 图片路径字符串，方便兼容旧写法。
``addItem`` 的第一个参数如果传 list/tuple，会直接当作「段」列表处理。

关于 ``currentText()``：parts 里有多个文本段时，它默认取第一个文本段作为“主文本”；
需要自定义时可以用 ``addItem(..., text="...")`` 显式指定。
运行中想整体替换某一行，用 ``setItemParts(index, [...])``。
"""

from __future__ import annotations

from typing import Sequence, Union

from PySide6.QtCore import QEvent, QPoint, QPointF, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QIcon, QPainter, QPen
from PySide6.QtWidgets import QApplication, QPushButton, QWidget

from qfluentwidgets import (
    BodyLabel,
    ComboBox,
    FluentIconBase,
    MenuItemDelegate,
    MenuAnimationType,
    SearchLineEdit,
    isDarkTheme,
    setFont,
    themeColor,
)
from qfluentwidgets.components.widgets.check_box import CheckBoxIcon
from qfluentwidgets.components.widgets.combo_box import ComboBoxMenu, ComboItem

from src.gui.components.widgets.combo_box import MultiSelectionComboBox

__all__ = [
    "IconListComboBox",
    "IconComboItem",
    "IconListMultiSelectionComboBox",
]

# 与 qfluentwidgets 的 ComboBox 样式保持一致：padding: 5px 31px 6px 11px
_LEFT_PADDING = 11
_RIGHT_PADDING = 31
_TOP_PADDING = 5
_BOTTOM_PADDING = 6
_BORDER = 1

_ICON_SPACING = 4          # 图标与图标之间
_TEXT_GAP = 6              # 最后一个图标与文本之间
_ROW_H_MARGIN = 12         # 下拉行左右留白
_ROW_V_MARGIN = 5          # 下拉行上下留白
_MIN_ROW_HEIGHT = 33       # 和 qfluentwidgets 菜单项高度一致
# qfluentwidgets 的 MenuActionListWidget QSS 里 #comboListWidget::item 有 margin-top: 4px
_ITEM_MARGIN_TOP = 4

# qfluentwidgets 菜单窗口自带阴影边距，锚点回退一点让菜单卡片贴住控件
_MENU_DROP_DOWN_GAP = 4
_MENU_PULL_UP_GAP = 10
# qfluentwidgets PullUp 动画 manager 的 y = pos - height + 10
_MENU_PULL_UP_ANCHOR = 10
# MenuActionListWidget::item 的 margin(6+6) + padding(10+10) + 边框
_MENU_ITEM_CONTENT_INSET = 34

# 多选下拉框：行首的复选框
_CHECKBOX_SIZE = 18
_CHECKBOX_LEFT = 2
_CHECKBOX_GAP = 10
_MULTI_ITEM_HEIGHT = 36


def _as_icon(value) -> QIcon:
    """把 QIcon / FluentIcon / 路径 统一转成 QIcon。"""
    if isinstance(value, QIcon):
        return value

    if isinstance(value, FluentIconBase):
        return value.icon()

    if isinstance(value, str):
        return QIcon(value)

    # FluentIcon 之类的枚举虽然不一定继承 FluentIconBase，但都有 .icon()
    icon_method = getattr(value, "icon", None)
    if callable(icon_method):
        result = icon_method()
        return result if isinstance(result, QIcon) else QIcon(result)

    return QIcon(value)


def _normalize_icons(icons) -> list[QIcon]:
    """把单个图标或图标序列统一成 list[QIcon]。"""
    if icons is None:
        return []

    if isinstance(icons, (QIcon, str, FluentIconBase)) or callable(
        getattr(icons, "icon", None)
    ):
        icons = [icons]

    result: list[QIcon] = []
    for icon in icons:
        if icon is None:
            continue
        result.append(_as_icon(icon))

    return result


class _RowPart:
    """行内的一段：要么是一个图标，要么是一段文本。"""

    __slots__ = ("icon", "text")

    def __init__(self, icon: QIcon | None = None, text: str | None = None):
        self.icon = icon
        self.text = text

    @property
    def is_icon(self) -> bool:
        return self.icon is not None


def _normalize_parts(parts) -> list[_RowPart]:
    """把 [QIcon, "文本", FluentIcon, ...] 统一成 _RowPart 列表。"""
    result: list[_RowPart] = []
    for part in parts or []:
        if part is None:
            continue

        if isinstance(part, _RowPart):
            if part.is_icon:
                result.append(_RowPart(icon=_as_icon(part.icon)))
            elif part.text:
                result.append(_RowPart(text=str(part.text)))
        elif isinstance(part, str):
            # 在 parts 里，裸字符串永远是文本；图标路径请用 QIcon(path)
            if part:
                result.append(_RowPart(text=part))
        else:
            result.append(_RowPart(icon=_as_icon(part)))

    return result


def _parts_from_icons_text(text, icons) -> list[_RowPart]:
    """旧写法：图标全部在前，文本在最后。"""
    parts = [_RowPart(icon=icon) for icon in _normalize_icons(icons)]
    if text:
        parts.append(_RowPart(text=str(text)))
    return parts


def _main_text(parts: Sequence[_RowPart]) -> str:
    """取第一个文本段作为 currentText / itemText。"""
    for part in parts:
        if not part.is_icon and part.text:
            return part.text
    return ""


def _is_part_sequence(value) -> bool:
    """addItem 的第一个参数是 list/tuple 时，表示直接传 parts。"""
    return isinstance(value, (list, tuple))


def _item_parts(item) -> list[_RowPart]:
    """兼容不是 IconComboItem 的普通 ComboItem（例如 insertItems 创建的）。"""
    parts = getattr(item, "parts", None)
    if parts is not None:
        return list(parts)

    result: list[_RowPart] = []
    icon = getattr(item, "icon", None)
    if isinstance(icon, QIcon) and not icon.isNull():
        result.append(_RowPart(icon=icon))

    text = getattr(item, "text", "")
    if text:
        result.append(_RowPart(text=str(text)))

    return result


def _item_button_parts(item) -> list[_RowPart]:
    """收起后按钮上的内容：有 displayText 就只显示文本，否则用正常 parts。"""
    display_text = getattr(item, "displayText", None)
    if display_text:
        return [_RowPart(text=str(display_text))]
    return _item_parts(item)


def _part_gap(previous: _RowPart | None, part: _RowPart) -> int:
    if previous is None:
        return 0
    if previous.is_icon and part.is_icon:
        return _ICON_SPACING
    return _TEXT_GAP


def _parts_width(parts: Sequence[_RowPart], icon_size: QSize, metrics) -> int:
    width = 0
    previous = None
    for part in parts:
        width += _part_gap(previous, part)
        if part.is_icon:
            width += icon_size.width()
        else:
            width += metrics.horizontalAdvance(part.text or "")
        previous = part
    return width


class IconComboItem(ComboItem):
    """一个选项：``parts`` 是按顺序排列的图标/文本段。

    ``text`` 是 ``currentText()`` / ``itemText()`` 用的“主文本”。不显式传时，
    取 parts 里第一个文本段；``icons`` 则收集 parts 里所有的图标。
    """

    def __init__(
        self,
        text: str | None = None,
        icons: Union[QIcon, Sequence[QIcon], None] = None,
        userData=None,
        isEnabled: bool = True,
        *,
        parts: Sequence | None = None,
        displayText: str | None = None,
    ):
        if parts is None:
            parts = _parts_from_icons_text(text, icons)

        self.parts = _normalize_parts(parts)
        self.icons = [part.icon for part in self.parts if part.is_icon]
        # 收起后按钮上显示的自定义文本；None / 空串表示沿用 parts
        self.displayText = displayText

        if text is None:
            text = _main_text(self.parts)

        super().__init__(
            text,
            self.icons[0] if self.icons else None,
            userData,
            isEnabled,
        )


def _paint_icon(
    painter: QPainter,
    icon: QIcon,
    x: float,
    rect: QRectF,
    icon_size: QSize,
):
    """在 rect 里垂直居中画一个图标，左上角 x 由调用方给。"""
    pixmap = icon.pixmap(icon_size)
    if pixmap.isNull():
        return

    dpr = pixmap.devicePixelRatio() or 1.0
    width = round(pixmap.width() / dpr)
    height = round(pixmap.height() / dpr)
    target = QRectF(
        x + (icon_size.width() - width) / 2.0,
        rect.top() + (rect.height() - height) / 2.0,
        width,
        height,
    )
    painter.drawPixmap(target, pixmap, QRectF(pixmap.rect()))


def _paint_text(painter: QPainter, rect: QRectF, text: str, color: QColor):
    """在 rect 里垂直居中画一行文本。

    使用和 Qt ``AlignVCenter`` 相同的基线算法（ascent/descent），这样和
    qfluentwidgets 原生 ComboBox 的文字位置一致；按 capHeight 对齐会偏高。
    """
    if not text or rect.width() <= 0:
        return

    metrics = painter.fontMetrics()
    if metrics.horizontalAdvance(text) > rect.width():
        text = metrics.elidedText(
            text, Qt.TextElideMode.ElideRight, int(rect.width())
        )
    if not text:
        return

    baseline = rect.center().y() + (metrics.ascent() - metrics.descent()) / 2.0
    painter.setPen(color)
    painter.drawText(QPointF(rect.left(), baseline), text)


def _paint_checkbox(painter: QPainter, rect: QRectF, checked: bool):
    """画一个和 qfluentwidgets CheckBox 风格一致的复选框。"""
    dark = isDarkTheme()

    if checked:
        border_color = themeColor()
        background = themeColor()
    else:
        border_color = (
            QColor(255, 255, 255, 141) if dark else QColor(0, 0, 0, 122)
        )
        background = QColor(0, 0, 0, 26) if dark else QColor(0, 0, 0, 6)

    painter.setPen(QPen(border_color, 1.5))
    painter.setBrush(background)
    painter.drawRoundedRect(rect, 4.5, 4.5)

    if checked:
        CheckBoxIcon.ACCEPT.render(painter, rect)


def _paint_parts(
    painter: QPainter,
    parts: Sequence[_RowPart],
    rect: QRectF,
    icon_size: QSize,
    color: QColor,
):
    """按顺序画 [图标 / 文本 / 图标 / ...]，放不下时从右往左省略。"""
    x = rect.left()
    right = rect.left() + rect.width()
    previous = None

    for part in parts:
        gap = _part_gap(previous, part)
        if x + gap > right:
            break

        x += gap

        if part.is_icon:
            if x + icon_size.width() > right:
                break
            _paint_icon(painter, part.icon, x, rect, icon_size)
            x += icon_size.width()
        else:
            text = part.text or ""
            text_width = painter.fontMetrics().horizontalAdvance(text)
            available = right - x
            if available <= 0:
                break

            if text_width <= available:
                _paint_text(
                    painter,
                    QRectF(x, rect.top(), text_width, rect.height()),
                    text,
                    color,
                )
                x += text_width
            else:
                # 这段文本放不下，画省略号后结束（后面的段不再显示）
                _paint_text(
                    painter,
                    QRectF(x, rect.top(), available, rect.height()),
                    text,
                    color,
                )
                break

        previous = part


class _IconTextRow(QWidget):
    """下拉菜单里的一行：由若干「图标 / 文本」段拼成。

    背景保持透明，hover / 选中高亮仍然由 qfluentwidgets 的菜单 delegate 画。
    """

    def __init__(self, parts: Sequence[_RowPart], icon_size: QSize, parent=None):
        super().__init__(parent)

        # 让 ListWidget 能收到鼠标事件（hover / click 都交给菜单处理）
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)

        self._parts = _normalize_parts(parts)
        self._icon_size = QSize(icon_size)

        setFont(self, 14)

    def sizeHint(self) -> QSize:
        metrics = self.fontMetrics()
        content_width = _parts_width(self._parts, self._icon_size, metrics)

        width = 2 * _ROW_H_MARGIN + content_width
        height = max(
            self._icon_size.height(),
            metrics.height(),
        ) + 2 * _ROW_V_MARGIN

        return QSize(max(1, width), max(_MIN_ROW_HEIGHT, height))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHints(
            QPainter.RenderHint.Antialiasing
            | QPainter.RenderHint.TextAntialiasing
            | QPainter.RenderHint.SmoothPixmapTransform
        )

        if not self.isEnabled():
            painter.setOpacity(0.36)

        rect = QRectF(
            _ROW_H_MARGIN,
            0,
            max(0, self.width() - 2 * _ROW_H_MARGIN),
            self.height(),
        )
        _paint_parts(
            painter,
            self._parts,
            rect,
            self._icon_size,
            Qt.GlobalColor.white if isDarkTheme() else Qt.GlobalColor.black,
        )


class _CheckableIconTextRow(_IconTextRow):
    """多选下拉框的一行：前面复选框，后面是图标/文本段。"""

    def __init__(
        self,
        parts: Sequence[_RowPart],
        icon_size: QSize,
        checked: bool = False,
        parent=None,
    ):
        super().__init__(parts, icon_size, parent)
        self._checked = bool(checked)
        self._parts_left = _CHECKBOX_LEFT + _CHECKBOX_SIZE + _CHECKBOX_GAP

    def isChecked(self) -> bool:
        return self._checked

    def setChecked(self, checked: bool):
        checked = bool(checked)
        if checked != self._checked:
            self._checked = checked
            self.update()

    def sizeHint(self) -> QSize:
        hint = super().sizeHint()
        # 父类宽度是 左右各 12，多选行左边改成复选框
        width = hint.width() - _ROW_H_MARGIN + self._parts_left
        return QSize(max(1, width), hint.height())

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHints(
            QPainter.RenderHint.Antialiasing
            | QPainter.RenderHint.TextAntialiasing
            | QPainter.RenderHint.SmoothPixmapTransform
        )

        if not self.isEnabled():
            painter.setOpacity(0.36)

        checkbox_rect = QRectF(
            _CHECKBOX_LEFT,
            (self.height() - _CHECKBOX_SIZE) / 2.0,
            _CHECKBOX_SIZE,
            _CHECKBOX_SIZE,
        )
        _paint_checkbox(painter, checkbox_rect, self._checked)

        rect = QRectF(
            self._parts_left,
            0,
            max(0, self.width() - self._parts_left - _ROW_H_MARGIN),
            self.height(),
        )
        _paint_parts(
            painter,
            self._parts,
            rect,
            self._icon_size,
            Qt.GlobalColor.white if isDarkTheme() else Qt.GlobalColor.black,
        )


class _SearchableMenuMixin:
    """给下拉菜单加搜索行，IconListComboBox / IconListMultiSelectionComboBox 共用。

    子类需要实现 ``_rebuildMenuRows(menu, query)`` 和 ``_activate_search_result()``。
    """

    # 搜索框和第一个选项之间的留白
    _searchRowGap = 8

    def _initSearchState(self):
        # 默认关闭，需要搜索的控件调用 setSearchEnabled(True) 开启
        self._searchEnabled = False
        self._searchPlaceholderText = None
        self._buttonTextAlignment = Qt.AlignmentFlag.AlignLeft
        self._resetMenuState()

    def setButtonTextAlignment(self, alignment: Qt.AlignmentFlag):
        """设置收起后按钮内容（图标 + 文本）的水平对齐，默认左对齐。"""
        horizontal = alignment & Qt.AlignmentFlag.AlignHorizontal_Mask
        if horizontal == Qt.AlignmentFlag.AlignLeading:
            horizontal = Qt.AlignmentFlag.AlignLeft
        elif horizontal == Qt.AlignmentFlag.AlignTrailing:
            horizontal = Qt.AlignmentFlag.AlignRight
        if horizontal not in (
            Qt.AlignmentFlag.AlignLeft,
            Qt.AlignmentFlag.AlignHCenter,
            Qt.AlignmentFlag.AlignRight,
        ):
            raise ValueError("alignment must be AlignLeft/AlignHCenter/AlignRight")
        self._buttonTextAlignment = horizontal
        self.update()

    def buttonTextAlignment(self) -> Qt.AlignmentFlag:
        return getattr(
            self, "_buttonTextAlignment", Qt.AlignmentFlag.AlignLeft
        )

    def _alignedButtonRect(self, rect: QRectF, content_width: float) -> QRectF:
        width = max(0.0, min(content_width, rect.width()))
        alignment = self.buttonTextAlignment()
        if alignment == Qt.AlignmentFlag.AlignHCenter:
            left = rect.left() + (rect.width() - width) / 2
        elif alignment == Qt.AlignmentFlag.AlignRight:
            left = rect.right() - width
        else:
            left = rect.left()
        return QRectF(left, rect.top(), width, rect.height())

    def setSearchPlaceholderText(self, text: str):
        """设置搜索框的占位文本（不是 ComboBox 按钮的 placeholder）。"""
        self._searchPlaceholderText = text
        search = getattr(self, "_menuSearch", None)
        if search is not None:
            search.setPlaceholderText(text)
            search.setAccessibleName(text)

    def searchPlaceholderText(self) -> str:
        value = getattr(self, "_searchPlaceholderText", None)
        return value if value is not None else self.tr("Search items")

    def _resetMenuState(self):
        self._menuSearch = None
        self._menuItemHeight = 0
        self._menuRowHeight = 0
        self._menuOpensAbove = False
        self._menuPos = QPoint()
        self._menuAniType = MenuAnimationType.DROP_DOWN
        self._menuVisibleIndices = []
        self._menuRowByIndex = {}

    def setSearchEnabled(self, enabled: bool):
        self._searchEnabled = bool(enabled)

    def isSearchEnabled(self) -> bool:
        return getattr(self, "_searchEnabled", False)

    def _item_search_text(self, item) -> str:
        return " ".join(
            part.text or "" for part in _item_parts(item) if not part.is_icon
        ).casefold()

    def _create_search_row(self, menu):
        if not getattr(self, "_searchEnabled", False):
            return None

        search = SearchLineEdit(menu)
        placeholder = self.searchPlaceholderText()
        search.setPlaceholderText(placeholder)
        search.setAccessibleName(placeholder)
        search.setFixedHeight(30)
        setFont(search, 14)
        search.installEventFilter(self)
        search.textChanged.connect(lambda text, m=menu: self._filterMenu(m, text))
        # Qt.Popup 窗口在 Windows 下不会主动分配 IME 上下文，导致只能输入字母。
        # 输入 / 光标变化时把顶层窗口重新激活一次，可以刷新输入法上下文。
        search.textChanged.connect(lambda _text: self._activate_search_window())
        search.cursorPositionChanged.connect(lambda *_: self._activate_search_window())
        menu.addWidget(search, selectable=False)

        # 搜索框自身 30px，额外留一点底部空白，避免和第一个选项贴在一起
        list_item = menu.view.item(menu.view.count() - 1)
        if list_item is not None:
            list_item.setSizeHint(
                QSize(list_item.sizeHint().width(), 30 + self._searchRowGap)
            )

        self._menuSearch = search
        return search

    def _menu_content_width(self, menu) -> int:
        """菜单完整显示最长一行所需的 view 宽度。

        qfluentwidgets 的 item 内容区比 item sizeHint 窄一个 QSS inset，
        只按 widget.sizeHint 算会让最后一段文字正好被省略。
        """
        view = menu.view
        search = getattr(self, "_menuSearch", None)
        width = 0
        for i in range(view.count()):
            widget = view.itemWidget(view.item(i))
            if widget is None or widget is search:
                continue
            width = max(width, widget.sizeHint().width())
        return width + _MENU_ITEM_CONTENT_INSET

    def _filterMenu(self, menu, text: str):
        try:
            if menu is not self.dropMenu or not menu.isVisible():
                return
        except RuntimeError:
            return
        self._rebuildMenuRows(menu, text.strip().casefold())

    def _clear_menu_rows(self, menu, keep: int):
        view = menu.view
        while view.count() > keep:
            item = view.item(keep)
            widget = view.itemWidget(item)
            view.removeItemWidget(item)
            view.takeItem(keep)
            if widget is not None:
                # 立即隐藏，避免 deleteLater 生效前还残留在菜单上
                widget.hide()
                widget.setParent(None)
                widget.deleteLater()

    def _finish_menu_resize(self, menu):
        menu.view.setUpdatesEnabled(True)
        menu.view.setMinimumWidth(max(self.width(), self._menu_content_width(menu)))
        menu.view.adjustSize(self._menuPos, self._menuAniType)
        menu.adjustSize()
        if self._menuOpensAbove:
            menu.move(
                menu.x(),
                self.mapToGlobal(QPoint(0, 0)).y()
                + _MENU_PULL_UP_GAP
                + _MENU_PULL_UP_ANCHOR
                - menu.height(),
            )

    def _focusSearch(self):
        search = getattr(self, "_menuSearch", None)
        if search is None:
            return
        try:
            search.setFocus()
            search.activateWindow()
        except RuntimeError:
            pass

    def _activate_search_window(self):
        search = getattr(self, "_menuSearch", None)
        if search is None:
            return
        try:
            # 强制刷新 IME 上下文（Qt.Popup 在 Windows 上默认拿不到输入法）
            search.activateWindow()
            if not search.hasFocus():
                search.setFocus()
            QApplication.inputMethod().update(Qt.InputMethodQuery.ImQueryAll)
        except RuntimeError:
            pass

    def _onDropMenuClosed(self):
        super()._onDropMenuClosed()
        self._menuSearch = None

    def eventFilter(self, obj, event):
        search = getattr(self, "_menuSearch", None)
        if search is not None and obj is search and event.type() == QEvent.Type.KeyPress:
            if event.key() == Qt.Key.Key_Escape:
                self._closeComboMenu()
                return True
            if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                self._activate_search_result()
                return True
            if event.key() in (Qt.Key.Key_Down, Qt.Key.Key_Up) and getattr(self, "dropMenu", None):
                self.dropMenu.view.setFocus()
                return True
        return super().eventFilter(obj, event)

    def _menu_should_open_above(self, menu) -> bool:
        """和 TreeComboBox 一致：优先向下，下方放不下且上方更宽裕时才向上。"""
        margins = menu.layout().contentsMargins()
        desired = menu.view.itemsHeight() + margins.top() + margins.bottom()
        screen = QApplication.screenAt(self.mapToGlobal(QPoint(0, 0))) or QApplication.primaryScreen()
        available = screen.availableGeometry()
        top = self.mapToGlobal(QPoint(0, 0)).y()
        bottom = self.mapToGlobal(QPoint(0, self.height())).y()
        spaceAbove = max(0, top - (available.top() + 8))
        spaceBelow = max(0, (available.bottom() - 8) - bottom + 1)
        return desired > spaceBelow and spaceAbove > spaceBelow

    def _activate_search_result(self):
        raise NotImplementedError


class IconListComboBox(_SearchableMenuMixin, ComboBox):
    """ComboBox 的替代品：每一项由若干「图标 / 文本」段组成。

    除了 ``addItem`` 支持图标列表 / parts 列表以外，其余 API
    （``currentData`` / ``currentText`` / ``findText`` / ``setItemEnabled`` 等）
    都保持和 qfluentwidgets 的 ComboBox 一致。

    下拉菜单顶部可以带搜索框（默认关闭，``setSearchEnabled(True)`` 后开启），
    输入时实时过滤选项。
    """

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        # 每个图标的显示大小，默认 20x20；可以在添加选项前 / 后修改
        QPushButton.setIconSize(self, QSize(20, 20))

        # QPushButton 自己的文本不参与绘制，由 paintEvent 统一画图标 + 文本
        self._display_text = ""
        self._qt_text = ""

        # 下拉菜单里的搜索行
        self._initSearchState()

    # ------------------------------------------------------------------ items
    def addItem(
        self,
        text: str | Sequence | None = None,
        icons: Union[QIcon, Sequence[QIcon], None] = None,
        userData=None,
        isEnabled: bool = True,
        *,
        icon: Union[QIcon, Sequence[QIcon], None] = None,
        parts: Sequence | None = None,
        displayText: str | None = None,
    ):
        """添加选项。

        Parameters
        ----------
        text: str | Sequence
            选项文本；如果传 list/tuple，则直接作为「段」列表处理
        icons: QIcon | Sequence[QIcon] | FluentIcon | str
            旧写法：文本前面要显示的图标，可以是一个，也可以是列表
        userData: Any
            和 ``currentData()`` 对应的数据
        isEnabled: bool
            是否可选
        icon:
            兼容 ``ComboBox.addItem(text, icon=...)`` 的旧写法
        parts: Sequence
            新写法：``[图标, "文本", 图标, "文本", ...]`` 自由组合

        说明：``parts`` 和 ``icons`` 同时传时，以 ``parts`` 为准。
        """
        if icon is not None and icons is None:
            icons = icon

        if _is_part_sequence(text):
            if parts is None:
                parts = text
            text = None

        item = IconComboItem(
            text=text,
            icons=icons,
            userData=userData,
            isEnabled=isEnabled,
            parts=parts,
            displayText=displayText,
        )
        self.items.append(item)

        if len(self.items) == 1:
            self.setCurrentIndex(0)

    def insertItem(
        self,
        index: int,
        text: str | Sequence | None = None,
        icons: Union[QIcon, Sequence[QIcon], None] = None,
        userData=None,
        isEnabled: bool = True,
        *,
        icon: Union[QIcon, Sequence[QIcon], None] = None,
        parts: Sequence | None = None,
        displayText: str | None = None,
    ):
        if icon is not None and icons is None:
            icons = icon

        if _is_part_sequence(text):
            if parts is None:
                parts = text
            text = None

        item = IconComboItem(
            text=text,
            icons=icons,
            userData=userData,
            isEnabled=isEnabled,
            parts=parts,
            displayText=displayText,
        )
        self.items.insert(index, item)

        if index <= self.currentIndex():
            self.setCurrentIndex(self.currentIndex() + 1)

    def itemParts(self, index: int) -> list:
        """返回某个选项的「段」列表（QIcon 或 str）。"""
        if not 0 <= index < len(self.items):
            return []

        return [
            part.icon if part.is_icon else part.text
            for part in _item_parts(self.items[index])
        ]

    def setItemParts(self, index: int, parts: Sequence):
        """替换某个选项的完整「段」列表。"""
        if not 0 <= index < len(self.items):
            return

        item = self.items[index]
        normalized = _normalize_parts(parts)
        item.parts = normalized
        item.icons = [part.icon for part in normalized if part.is_icon]
        item.icon = item.icons[0] if item.icons else None
        item.text = _main_text(normalized)

        if index == self.currentIndex():
            self._apply_text()
            self.update()

    def itemIcons(self, index: int) -> list[QIcon]:
        """返回某个选项里的所有图标（按出现顺序）。"""
        if not 0 <= index < len(self.items):
            return []

        icons = getattr(self.items[index], "icons", None)
        if icons is not None:
            return list(icons)

        # 普通 ComboItem 只有单个 icon
        icon = getattr(self.items[index], "icon", QIcon())
        if isinstance(icon, QIcon) and not icon.isNull():
            return [icon]
        return []

    def setItemIcons(self, index: int, icons: Union[QIcon, Sequence[QIcon], None]):
        """替换某个选项的图标列表。

        为了兼容旧行为，图标会被放到所有文本段前面；如果要保留自定义穿插顺序，
        请用 ``setItemParts()``。
        """
        if not 0 <= index < len(self.items):
            return

        item = self.items[index]
        text_parts = [part for part in _item_parts(item) if not part.is_icon]
        normalized = _normalize_icons(icons)
        new_parts = [_RowPart(icon=icon) for icon in normalized] + text_parts

        item.parts = new_parts
        item.icons = normalized
        item.icon = normalized[0] if normalized else None

        if index == self.currentIndex():
            self._apply_text()
            self.update()

    def setItemIcon(self, index: int, icon: Union[str, QIcon, FluentIconBase]):
        """兼容旧 API：设置单个图标（会替换整个图标列表）。"""
        self.setItemIcons(index, icon)

    # ------------------------------------------------------------------ state
    def setCurrentIndex(self, index: int):
        super().setCurrentIndex(index)
        self._apply_text()
        self.update()

    def setPlaceholderText(self, text: str):
        super().setPlaceholderText(text)
        self._apply_text()
        self.update()

    def clear(self):
        super().clear()
        self._display_text = ""
        self._apply_text()
        self.update()

    def removeItem(self, index: int):
        super().removeItem(index)
        self._apply_text()
        self.update()

    def setIconSize(self, size: QSize):
        QPushButton.setIconSize(self, QSize(size))
        self._apply_text()
        self.update()

    def text(self) -> str:
        """QPushButton 的文本被清空了，这里返回实际显示的文本。"""
        return getattr(self, "_display_text", "")

    # ------------------------------------------------------------------ paint
    def paintEvent(self, event):
        # 先让 QPushButton 画背景 / 边框，让 ComboBox 画右侧箭头
        super().paintEvent(event)

        painter = QPainter(self)
        painter.setRenderHints(
            QPainter.RenderHint.Antialiasing
            | QPainter.RenderHint.TextAntialiasing
            | QPainter.RenderHint.SmoothPixmapTransform
        )

        if not self.isEnabled():
            painter.setOpacity(0.36)

        icon_size = self.iconSize()
        parts = self._current_parts()
        text = self._display_text

        left = _BORDER + _LEFT_PADDING
        top = _BORDER + _TOP_PADDING
        content_height = max(0, self.height() - top - _BOTTOM_PADDING - _BORDER)
        content_right = self.width() - _RIGHT_PADDING - _BORDER

        color = QColor(255, 255, 255) if isDarkTheme() else QColor(0, 0, 0)
        if self.property("isPlaceholderText"):
            color.setAlpha(155)
        elif self.isPressed:
            color.setAlpha(161)

        content_rect = QRectF(
            left,
            top,
            max(0, content_right - left),
            content_height,
        )

        if parts:
            content_width = _parts_width(parts, icon_size, painter.fontMetrics())
            _paint_parts(
                painter,
                parts,
                self._alignedButtonRect(content_rect, content_width),
                icon_size,
                color,
            )
        elif text:
            content_width = painter.fontMetrics().horizontalAdvance(text)
            _paint_text(
                painter,
                self._alignedButtonRect(content_rect, content_width),
                text,
                color,
            )

    # ------------------------------------------------------------------ menu
    def _createComboMenu(self):
        return ComboBoxMenu(self)

    def _showComboMenu(self):
        if not self.items:
            return

        menu = self._createComboMenu()
        self._resetMenuState()

        icon_size = self.iconSize()
        item_height = max(
            _MIN_ROW_HEIGHT,
            icon_size.height() + 2 * _ROW_V_MARGIN,
            self.fontMetrics().height() + 2 * _ROW_V_MARGIN,
        )
        # item 的 margin-top 会把控件往下推 4px，但不会减少控件高度；
        # 控件高度要按 item 的“背景区域”来算，否则内容会明显偏低。
        row_height = max(1, item_height - _ITEM_MARGIN_TOP)
        menu.setItemHeight(item_height)
        self._menuItemHeight = item_height
        self._menuRowHeight = row_height

        self._create_search_row(menu)
        self._rebuildMenuRows(menu, "")

        menu.view.setMinimumWidth(max(self.width(), self._menu_content_width(menu)))
        menu.view.adjustSize(self._menuPos, self._menuAniType)
        menu.adjustSize()

        menu.setMaxVisibleItems(self.maxVisibleItems())
        menu.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        menu.closedSignal.connect(self._onDropMenuClosed)
        self.dropMenu = menu

        # 和 ComboBoxBase._showComboMenu() 相同的弹出位置 / 动画判断
        x = (
            -menu.width() // 2
            + menu.layout().contentsMargins().left()
            + self.width() // 2
        )
        pos_down = self.mapToGlobal(QPoint(x, self.height() - _MENU_DROP_DOWN_GAP))
        pos_up = self.mapToGlobal(QPoint(x, _MENU_PULL_UP_GAP))

        if self._menu_should_open_above(menu):
            self._menuOpensAbove = True
            self._menuPos = pos_up
            self._menuAniType = MenuAnimationType.PULL_UP
            menu.view.adjustSize(pos_up, MenuAnimationType.PULL_UP)
            if self._menuSearch is not None:
                QTimer.singleShot(0, self._focusSearch)
            menu.exec(pos_up, aniType=MenuAnimationType.PULL_UP)
        else:
            self._menuPos = pos_down
            self._menuAniType = MenuAnimationType.DROP_DOWN
            menu.view.adjustSize(pos_down, MenuAnimationType.DROP_DOWN)
            if self._menuSearch is not None:
                QTimer.singleShot(0, self._focusSearch)
            menu.exec(pos_down, aniType=MenuAnimationType.DROP_DOWN)

    def _rebuildMenuRows(self, menu, query: str):
        """按搜索词重建下拉行；只保留匹配项。"""
        view = menu.view
        keep = 1 if self._menuSearch is not None else 0

        view.setUpdatesEnabled(False)
        self._clear_menu_rows(menu, keep)

        self._menuVisibleIndices = []
        current_action = None
        for index, item in enumerate(self.items):
            if query and query not in self._item_search_text(item):
                continue

            row = _IconTextRow(_item_parts(item), self.iconSize())
            row.setFixedHeight(self._menuRowHeight)
            row.setEnabled(item.isEnabled)
            row.resize(row.sizeHint())

            menu.addWidget(
                row,
                selectable=item.isEnabled,
                onClick=lambda _checked=False, i=index: self._onMenuRowClicked(i),
            )

            # addWidget() 用 widget.size() 当 item 高度，会把 margin 也算进内容；
            # 这里把 item 的总高度还原成 item_height，widget 自身仍然只占背景区域。
            list_item = view.item(view.count() - 1)
            if list_item is not None:
                list_item.setSizeHint(
                    QSize(list_item.sizeHint().width(), self._menuItemHeight)
                )

            if index == self.currentIndex():
                actions = menu.actions()
                if actions:
                    current_action = actions[-1]
            self._menuVisibleIndices.append(index)

        if not self._menuVisibleIndices:
            label = BodyLabel(self.tr("No matching items"), menu)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setFixedHeight(34)
            menu.addWidget(label, selectable=False)

        if current_action is not None:
            menu.setDefaultAction(current_action)

        self._finish_menu_resize(menu)

    def _activate_search_result(self):
        for index in self._menuVisibleIndices:
            if not self.items[index].isEnabled:
                continue
            self._onMenuRowClicked(index)
            self._closeComboMenu()
            return

    def _onMenuRowClicked(self, index: int):
        if 0 <= index < len(self.items) and self.items[index].isEnabled:
            self._onItemClicked(index)

    # ------------------------------------------------------------------ helper
    def _current_parts(self) -> list[_RowPart]:
        if not hasattr(self, "items"):
            return []

        if self.property("isPlaceholderText"):
            return []

        index = self.currentIndex()
        if 0 <= index < len(self.items):
            return _item_button_parts(self.items[index])

        return []

    def _apply_text(self):
        """把要显示的文本同步到按钮上，但让 QPushButton 自己不画文本。

        ``ComboBoxBase.setText()`` 里用的是 ``super().setText()``，会绕过本类的
        ``setText``。不过它紧接着会调用 ``self.adjustSize()``，所以在这里把
        文本「截获」下来再清空 QPushButton 的文本即可。
        """
        if not hasattr(self, "_display_text"):
            return

        qt_text = QPushButton.text(self)
        if qt_text != self._qt_text:
            self._display_text = qt_text
            self._qt_text = ""
            if qt_text:
                QPushButton.setText(self, "")

        if self.property("isPlaceholderText"):
            self._display_text = getattr(self, "_placeholderText", "")
        else:
            index = self.currentIndex()
            if 0 <= index < len(self.items):
                self._display_text = self.items[index].text

        self.setAccessibleName(self._display_text)
        self.updateGeometry()
        super().adjustSize()

    def adjustSize(self):
        # ComboBoxBase.setText() 会在 setText 后调用这里
        self._apply_text()

    def sizeHint(self) -> QSize:
        metrics = self.fontMetrics()
        icon_size = self.iconSize()
        parts = self._current_parts()

        if parts:
            content_width = _parts_width(parts, icon_size, metrics)
        else:
            content_width = metrics.horizontalAdvance(
                getattr(self, "_display_text", "")
            )

        width = (
            _LEFT_PADDING
            + _RIGHT_PADDING
            + 2 * _BORDER
            + content_width
        )

        base_height = super().sizeHint().height()
        height = max(
            base_height,
            metrics.height() + _TOP_PADDING + _BOTTOM_PADDING + 2 * _BORDER,
        )

        return QSize(max(1, width), max(1, height))

    def minimumSizeHint(self) -> QSize:
        hint = super().minimumSizeHint()
        icon_size = self.iconSize()
        parts = self._current_parts()
        content_width = (
            _parts_width(parts, icon_size, self.fontMetrics()) if parts else 0
        )
        return QSize(
            max(hint.width(), 80 + _LEFT_PADDING + _RIGHT_PADDING + content_width),
            max(hint.height(), self.sizeHint().height()),
        )


class IconListMultiSelectionComboBox(_SearchableMenuMixin, MultiSelectionComboBox):
    """MultiSelectionComboBox 的增强版：行首复选框保留，后面支持 parts。

    - 复选框仍然由本组件自己绘制，点击整行切换选中状态，菜单不会关闭；
    - 复选框后面的内容支持 ``[图标, "文本", 图标, "文本", ...]`` 自由组合；
    - ``selectionChanged`` / ``selectedTextChanged`` / ``selectedIndices()`` /
      ``setSelectedIndices()`` 等原有接口保持不变；
    - 收起后的按钮也会按选中项画图标 + 文本，多个选中项之间仍然用逗号连接；
    - 下拉菜单顶部可以带搜索框（默认关闭，``setSearchEnabled(True)`` 后开启）。
    """

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self._display_text = ""
        QPushButton.setIconSize(self, QSize(20, 20))
        self._initSearchState()

    # ------------------------------------------------------------------ paint
    def setText(self, text: str):
        """让 QPushButton 自己不画文本，收起状态由 paintEvent 统一画 parts。"""
        self._display_text = text or ""
        QPushButton.setText(self, "")
        self.updateGeometry()
        self.update()

    def text(self) -> str:
        return getattr(self, "_display_text", "")

    def _display_parts(self) -> list[_RowPart]:
        if not hasattr(self, "_selectedIndices"):
            return []
        if getattr(self, "_chipsMode", False):
            return []
        if self.property("isPlaceholderText") or not self._selectedIndices:
            return []

        parts: list[_RowPart] = []
        first = True
        for index in self._selectedIndices:
            if not 0 <= index < len(self.items):
                continue
            if not first:
                # 尽量贴着上一个文本段放逗号，效果接近原来的 ", ".join()
                if parts and not parts[-1].is_icon:
                    parts[-1] = _RowPart(text=f"{parts[-1].text or ''}, ")
                else:
                    parts.append(_RowPart(text=", "))
            parts.extend(_item_button_parts(self.items[index]))
            first = False

        return parts

    def paintEvent(self, event):
        # 背景、边框、右侧箭头仍然交给原 MultiSelectionComboBox
        super().paintEvent(event)

        if getattr(self, "_chipsMode", False):
            return

        painter = QPainter(self)
        painter.setRenderHints(
            QPainter.RenderHint.Antialiasing
            | QPainter.RenderHint.TextAntialiasing
            | QPainter.RenderHint.SmoothPixmapTransform
        )

        if not self.isEnabled():
            painter.setOpacity(0.36)

        left = _BORDER + _LEFT_PADDING
        top = _BORDER + _TOP_PADDING
        content_height = max(0, self.height() - top - _BOTTOM_PADDING - _BORDER)
        content_right = self.width() - _RIGHT_PADDING - _BORDER
        content_rect = QRectF(
            left,
            top,
            max(0, content_right - left),
            content_height,
        )

        color = QColor(255, 255, 255) if isDarkTheme() else QColor(0, 0, 0)
        if self.property("isPlaceholderText"):
            color.setAlpha(155)
        elif self.isPressed:
            color.setAlpha(161)

        parts = self._display_parts()
        if parts:
            content_width = _parts_width(parts, self.iconSize(), painter.fontMetrics())
            _paint_parts(
                painter,
                parts,
                self._alignedButtonRect(content_rect, content_width),
                self.iconSize(),
                color,
            )
        elif getattr(self, "_display_text", ""):
            content_width = painter.fontMetrics().horizontalAdvance(self._display_text)
            _paint_text(
                painter,
                self._alignedButtonRect(content_rect, content_width),
                self._display_text,
                color,
            )

    def sizeHint(self) -> QSize:
        base = super().sizeHint()
        if not hasattr(self, "_selectedIndices"):
            return base

        metrics = self.fontMetrics()
        parts = self._display_parts()
        if parts:
            content_width = _parts_width(parts, self.iconSize(), metrics)
        else:
            content_width = metrics.horizontalAdvance(
                getattr(self, "_display_text", "")
            )

        width = (
            _LEFT_PADDING
            + _RIGHT_PADDING
            + 2 * _BORDER
            + content_width
        )
        height = max(
            base.height(),
            metrics.height() + _TOP_PADDING + _BOTTOM_PADDING + 2 * _BORDER,
        )

        return QSize(max(base.width(), width), max(1, height))

    def minimumSizeHint(self) -> QSize:
        hint = super().minimumSizeHint()
        return QSize(
            max(hint.width(), 80),
            max(hint.height(), self.sizeHint().height()),
        )

    # ------------------------------------------------------------------ items
    def addItem(
        self,
        text: str | Sequence | None = None,
        icons: Union[QIcon, Sequence[QIcon], None] = None,
        userData=None,
        isEnabled: bool = True,
        *,
        icon: Union[QIcon, Sequence[QIcon], None] = None,
        parts: Sequence | None = None,
        displayText: str | None = None,
    ):
        if icon is not None and icons is None:
            icons = icon

        if _is_part_sequence(text):
            if parts is None:
                parts = text
            text = None

        self.items.append(
            IconComboItem(
                text=text,
                icons=icons,
                userData=userData,
                isEnabled=isEnabled,
                parts=parts,
                displayText=displayText,
            )
        )

    def insertItem(
        self,
        index: int,
        text: str | Sequence | None = None,
        icons: Union[QIcon, Sequence[QIcon], None] = None,
        userData=None,
        isEnabled: bool = True,
        *,
        icon: Union[QIcon, Sequence[QIcon], None] = None,
        parts: Sequence | None = None,
        displayText: str | None = None,
    ):
        if icon is not None and icons is None:
            icons = icon

        if _is_part_sequence(text):
            if parts is None:
                parts = text
            text = None

        self.items.insert(
            index,
            IconComboItem(
                text=text,
                icons=icons,
                userData=userData,
                isEnabled=isEnabled,
                parts=parts,
                displayText=displayText,
            ),
        )
        self._selectedIndices = {
            i + 1 if i >= index else i for i in self._selectedIndices
        }
        self._updateDisplay()

        if self.dropMenu is not None:
            self._closeComboMenu()

    def itemParts(self, index: int) -> list:
        """返回某个选项的「段」列表（QIcon 或 str）。"""
        if not 0 <= index < len(self.items):
            return []

        return [
            part.icon if part.is_icon else part.text
            for part in _item_parts(self.items[index])
        ]

    def setItemParts(self, index: int, parts: Sequence):
        """替换某个选项的完整「段」列表。"""
        if not 0 <= index < len(self.items):
            return

        item = self.items[index]
        normalized = _normalize_parts(parts)
        item.parts = normalized
        item.icons = [part.icon for part in normalized if part.is_icon]
        item.icon = item.icons[0] if item.icons else None
        item.text = _main_text(normalized)
        self._updateDisplay()

        if self.dropMenu is not None:
            self._closeComboMenu()

    def itemIcons(self, index: int) -> list[QIcon]:
        """返回某个选项里的所有图标（按出现顺序）。"""
        if not 0 <= index < len(self.items):
            return []

        icons = getattr(self.items[index], "icons", None)
        if icons is not None:
            return list(icons)

        icon = getattr(self.items[index], "icon", QIcon())
        if isinstance(icon, QIcon) and not icon.isNull():
            return [icon]
        return []

    def setItemIcons(self, index: int, icons: Union[QIcon, Sequence[QIcon], None]):
        """替换图标；图标会被放到所有文本段前面。"""
        if not 0 <= index < len(self.items):
            return

        item = self.items[index]
        text_parts = [part for part in _item_parts(item) if not part.is_icon]
        normalized = _normalize_icons(icons)
        item.parts = [_RowPart(icon=icon) for icon in normalized] + text_parts
        item.icons = normalized
        item.icon = normalized[0] if normalized else None
        self._updateDisplay()

        if self.dropMenu is not None:
            self._closeComboMenu()

    def setItemEnabled(self, index: int, isEnabled: bool):
        if not 0 <= index < len(self.items):
            return
        self.items[index].isEnabled = bool(isEnabled)
        if self.dropMenu is not None:
            self._closeComboMenu()

    def setSelectedIndices(self, indices: set[int]):
        super().setSelectedIndices(indices)
        self._sync_menu_rows()

    # ------------------------------------------------------------------ menu
    def _createComboMenu(self):
        menu = super()._createComboMenu()
        # 复选框由 _CheckableIconTextRow 自己画，菜单 delegate 只负责
        # hover / 选中背景，避免和原来的 CheckBoxMenuItemDelegate 画两遍。
        menu.view.setItemDelegate(MenuItemDelegate())
        return menu

    def _showComboMenu(self):
        if not self.items:
            return

        menu = self._createComboMenu()
        self._resetMenuState()

        icon_size = self.iconSize()
        item_height = max(
            _MULTI_ITEM_HEIGHT,
            icon_size.height() + 2 * _ROW_V_MARGIN,
            self.fontMetrics().height() + 2 * _ROW_V_MARGIN,
            _CHECKBOX_SIZE + 2 * _ROW_V_MARGIN,
        )
        # 多选菜单的 objectName 是 multiSelectComboListWidget，没有单选框那边的
        # #comboListWidget::item { margin-top: 4px }，所以控件直接占满 item 高度。
        row_height = max(1, item_height)
        menu.setItemHeight(item_height)
        self._menuItemHeight = item_height
        self._menuRowHeight = row_height

        self._create_search_row(menu)
        self._rebuildMenuRows(menu, "")

        menu.view.setMinimumWidth(max(self.width(), self._menu_content_width(menu)))
        menu.view.adjustSize(self._menuPos, self._menuAniType)
        menu.adjustSize()

        menu.setMaxVisibleItems(self.maxVisibleItems())
        menu.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        menu.closedSignal.connect(self._onDropMenuClosed)
        self.dropMenu = menu

        x = (
            -menu.width() // 2
            + menu.layout().contentsMargins().left()
            + self.width() // 2
        )
        pos_down = self.mapToGlobal(QPoint(x, self.height() - _MENU_DROP_DOWN_GAP))
        pos_up = self.mapToGlobal(QPoint(x, _MENU_PULL_UP_GAP))

        if self._menu_should_open_above(menu):
            self._menuOpensAbove = True
            self._menuPos = pos_up
            self._menuAniType = MenuAnimationType.PULL_UP
            menu.view.adjustSize(pos_up, MenuAnimationType.PULL_UP)
            if self._menuSearch is not None:
                QTimer.singleShot(0, self._focusSearch)
            menu.exec(pos_up, aniType=MenuAnimationType.PULL_UP)
        else:
            self._menuPos = pos_down
            self._menuAniType = MenuAnimationType.DROP_DOWN
            menu.view.adjustSize(pos_down, MenuAnimationType.DROP_DOWN)
            if self._menuSearch is not None:
                QTimer.singleShot(0, self._focusSearch)
            menu.exec(pos_down, aniType=MenuAnimationType.DROP_DOWN)

    def _rebuildMenuRows(self, menu, query: str):
        """按搜索词重建下拉行；只保留匹配项，选中状态保持不变。"""
        view = menu.view
        keep = 1 if self._menuSearch is not None else 0

        view.setUpdatesEnabled(False)
        self._clear_menu_rows(menu, keep)

        self._menuVisibleIndices = []
        self._menuRowByIndex = {}
        for index, item in enumerate(self.items):
            if query and query not in self._item_search_text(item):
                continue

            row = _CheckableIconTextRow(
                _item_parts(item),
                self.iconSize(),
                checked=index in self._selectedIndices,
            )
            row.setFixedHeight(self._menuRowHeight)
            row.setEnabled(item.isEnabled)
            row.resize(row.sizeHint())

            menu.addWidget(
                row,
                selectable=item.isEnabled,
                onClick=lambda _checked=False, i=index: self._toggle_index(i),
            )

            list_item = view.item(view.count() - 1)
            if list_item is not None:
                list_item.setSizeHint(
                    QSize(list_item.sizeHint().width(), self._menuItemHeight)
                )
                if not item.isEnabled:
                    list_item.setFlags(Qt.NoItemFlags)

            self._menuVisibleIndices.append(index)
            self._menuRowByIndex[index] = view.count() - 1

        if not self._menuVisibleIndices:
            label = BodyLabel(self.tr("No matching items"), menu)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setFixedHeight(34)
            menu.addWidget(label, selectable=False)

        self._finish_menu_resize(menu)

    def _activate_search_result(self):
        for index in self._menuVisibleIndices:
            if self.items[index].isEnabled:
                self._toggle_index(index)
                self._focusSearch()
                return

    def _toggle_index(self, index: int):
        if not 0 <= index < len(self.items) or not self.items[index].isEnabled:
            return

        if index in self._selectedIndices:
            self._selectedIndices.discard(index)
        else:
            self._selectedIndices.add(index)

        self._updateDisplay()
        self._sync_menu_rows()
        self.selectionChanged.emit(self._selectedIndices)
        self.selectedTextChanged.emit(self.selectedTexts())

    def _sync_menu_rows(self):
        if self.dropMenu is None:
            return

        try:
            view = self.dropMenu.view
        except RuntimeError:
            # 菜单已经因为 WA_DeleteOnClose 被销毁
            self.dropMenu = None
            return

        for index, row_index in self._menuRowByIndex.items():
            if not 0 <= index < len(self.items):
                continue
            item = view.item(row_index)
            if item is None:
                continue
            row = view.itemWidget(item)
            if isinstance(row, _CheckableIconTextRow):
                row.setChecked(index in self._selectedIndices)

