# coding: utf-8
"""TreeComboBox / MultiSelectionTreeComboBox 的增强版。

原文件 ``widgets/tree_combo_box.py`` 没有改动。这里只做子类增强：

* 树里的每个节点除了 ``text`` / ``icon``，还可以带一组「段」：
  ``[图标, "主文本", 图标, "附加文本", ...]``；
* 下拉树的行用自定义 delegate 绘制这些段，勾选框、展开箭头、层级缩进、
  搜索过滤、选中高亮仍然沿用原来的实现；
* 收起后的按钮也会画当前节点（单选）或选中节点（多选）的图标 + 文本，
  多选仍然用逗号连接。

用法::

    from src.gui.components.my_tree_combo_box import (
        TreeComboBox, MultiSelectionTreeComboBox,
    )

    combo = TreeComboBox(parent)
    combo.setIconSize(QSize(20, 20))
    root = combo.addItem("根节点")
    combo.addItem([icon1, "主文本", icon2, "附加文本"], parent=root, userData="x")

    multi = MultiSelectionTreeComboBox(parent)
    multi.addItem([icon1, "主文本", icon2, "附加文本"], parent=root, userData="y")
"""

from __future__ import annotations

from typing import Sequence

from PySide6.QtCore import QModelIndex, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPalette
from PySide6.QtWidgets import QPushButton, QStyle, QStyleOptionViewItem

from qfluentwidgets import isDarkTheme

from src.gui.components.my_check_box import (
    _BORDER,
    _BOTTOM_PADDING,
    _LEFT_PADDING,
    _RIGHT_PADDING,
    _TOP_PADDING,
    _RowPart,
    _is_part_sequence,
    _main_text,
    _normalize_icons,
    _normalize_parts,
    _paint_parts,
    _paint_text,
    _parts_width,
)
from src.gui.components.widgets.tree_combo_box import (
    MultiSelectionTreeComboBox as _MultiSelectionTreeComboBox,
    TreeComboBox as _TreeComboBox,
    _SearchTreeDelegate,
)
from src.gui.components.widgets.tree_view import TreeItemDelegate

__all__ = ["TreeComboBox", "MultiSelectionTreeComboBox", "PARTS_ROLE"]

# 存在 QStandardItem 里的 parts，避开 UserRole（userData 在用）
PARTS_ROLE = int(Qt.ItemDataRole.UserRole) + 101

# 树行的内容起点：option.rect.x() 已经包含层级缩进。
# 20 / 46 分别对应原 _SearchTreeDelegate 在“无勾选框 / 有勾选框”时的文本起点，
# 这样 parts 行和旧节点的文本左边缘能对齐。
_SINGLE_TEXT_OFFSET = 20
_MULTI_TEXT_OFFSET = 46
_TREE_RIGHT_PADDING = 8


def _index_parts(index: QModelIndex) -> list[_RowPart] | None:
    """只返回显式保存在 PARTS_ROLE 里的段；旧节点返回 None。"""
    parts = index.data(PARTS_ROLE)
    return list(parts) if parts else None


def _legacy_index_parts(index: QModelIndex) -> list[_RowPart]:
    """旧节点：单个 DecorationRole 图标 + DisplayRole 文本。"""
    parts: list[_RowPart] = []
    icon = index.data(Qt.ItemDataRole.DecorationRole)
    if isinstance(icon, QIcon) and not icon.isNull():
        parts.append(_RowPart(icon=icon))

    text = index.data(Qt.ItemDataRole.DisplayRole)
    if text:
        parts.append(_RowPart(text=str(text)))

    return parts


def _index_parts_or_legacy(index: QModelIndex) -> list[_RowPart]:
    parts = _index_parts(index)
    return parts if parts is not None else _legacy_index_parts(index)


def _join_part_groups(groups: Sequence[Sequence[_RowPart]]) -> list[_RowPart]:
    """多选按钮：把每个选中节点的段用逗号连接起来。"""
    parts: list[_RowPart] = []
    first = True
    for group in groups:
        if not group:
            continue
        if not first:
            if parts and not parts[-1].is_icon:
                parts[-1] = _RowPart(text=f"{parts[-1].text or ''}, ")
            else:
                parts.append(_RowPart(text=", "))
        parts.extend(group)
        first = False
    return parts


class _TreePartsDelegate(_SearchTreeDelegate):
    """有 PARTS_ROLE 的行画段；没有的话完全退回原来的搜索高亮 delegate。"""

    def __init__(self, parent, combo):
        super().__init__(parent)
        self._combo = combo

    def _parts(self, index: QModelIndex) -> list[_RowPart] | None:
        return _index_parts(index)

    def initStyleOption(self, option: QStyleOptionViewItem, index: QModelIndex):
        super().initStyleOption(option, index)
        if self._parts(index) is not None:
            # 由 delegate 自己画图标，避免和模型的 DecorationRole 重复
            option.icon = QIcon()
            option.features &= ~QStyleOptionViewItem.ViewItemFeature.HasDecoration

    def paint(self, painter: QPainter, option, index: QModelIndex):
        parts = self._parts(index)
        if parts is None:
            return super().paint(painter, option, index)

        # 先把原来的背景、hover/选中、左侧指示条、勾选框画出来
        TreeItemDelegate.paint(self, painter, option, index)

        # 用和原 delegate 一样的字体 / 前景色（含模型 ForegroundRole）
        style_option = QStyleOptionViewItem(option)
        self.initStyleOption(style_option, index)

        painter.save()
        painter.setRenderHints(
            QPainter.RenderHint.Antialiasing
            | QPainter.RenderHint.TextAntialiasing
            | QPainter.RenderHint.SmoothPixmapTransform
        )
        painter.setFont(style_option.font)

        if not (option.state & QStyle.State_Enabled):
            painter.setOpacity(0.36)

        has_check = index.data(Qt.ItemDataRole.CheckStateRole) is not None
        offset = _MULTI_TEXT_OFFSET if has_check else _SINGLE_TEXT_OFFSET

        rect = QRectF(
            option.rect.x() + offset,
            option.rect.y(),
            max(0, option.rect.width() - offset - _TREE_RIGHT_PADDING),
            option.rect.height(),
        )
        _paint_parts(
            painter,
            parts,
            rect,
            self._combo.iconSize(),
            style_option.palette.color(QPalette.ColorRole.Text),
        )
        painter.restore()

    def sizeHint(self, option, index: QModelIndex) -> QSize:
        hint = super().sizeHint(option, index)
        # 让树里所有行都能容纳当前图标大小，避免上下行高度参差
        hint.setHeight(max(hint.height(), self._combo.iconSize().height() + 8))
        return hint


class _PartsTreeMixin:
    """TreeComboBox / MultiSelectionTreeComboBox 共用的 parts 支持。"""

    def __init__(self, *args, **kwargs):
        self._display_text = ""
        self._parts_icon_size = QSize(20, 20)
        super().__init__(*args, **kwargs)
        QPushButton.setIconSize(self, self._parts_icon_size)

    # ------------------------------------------------------------------ items
    def addItem(
        self,
        text=None,
        parent: QModelIndex = QModelIndex(),
        userData=None,
        icon=None,
        *,
        parts: Sequence | None = None,
        icons=None,
    ) -> QModelIndex:
        """添加节点；``text`` 传 list/tuple 时会当作 parts 列表。"""
        # 兼容 icon 直接传列表
        if isinstance(icon, (list, tuple)):
            if icons is None:
                icons = icon
            icon = None

        if parts is None and icons is not None:
            icon_list = _normalize_icons(icons)
            parts = [_RowPart(icon=item) for item in icon_list]
            if text and not _is_part_sequence(text):
                parts.append(_RowPart(text=str(text)))

        if _is_part_sequence(text):
            if parts is None:
                parts = list(text)
            text = None

        normalized = _normalize_parts(parts) if parts is not None else None
        if text is None and normalized is not None:
            text = _main_text(normalized)
        display_text = "" if text is None else str(text)

        first_icon = icon
        if normalized:
            for part in normalized:
                if part.is_icon:
                    first_icon = part.icon
                    break

        index = super().addItem(display_text, parent, userData, first_icon)
        if normalized:
            item = self._model.itemFromIndex(index)
            item.setData(normalized, PARTS_ROLE)
        return index

    def itemParts(self, index: QModelIndex) -> list:
        """返回节点当前的段列表（QIcon 或 str）。"""
        if not index.isValid():
            return []
        return [
            part.icon if part.is_icon else part.text
            for part in _index_parts_or_legacy(index)
        ]

    def itemIcons(self, index: QModelIndex) -> list[QIcon]:
        if not index.isValid():
            return []
        return [
            part.icon
            for part in _index_parts_or_legacy(index)
            if part.is_icon
        ]

    def setItemParts(self, index: QModelIndex, parts: Sequence):
        """替换节点的完整段列表。"""
        if not index.isValid() or index.model() is not self._model:
            return
        if not hasattr(self._model, "itemFromIndex"):
            return

        normalized = _normalize_parts(parts)
        item = self._model.itemFromIndex(index)
        if item is None:
            return

        item.setData(normalized, PARTS_ROLE)
        item.setText(_main_text(normalized))

        first_icon = next(
            (part.icon for part in normalized if part.is_icon), QIcon()
        )
        item.setIcon(first_icon)
        self._refreshDisplay()
        if getattr(self, "_tree", None) is not None:
            self._tree.viewport().update()

    def setItemIcons(self, index: QModelIndex, icons):
        """替换图标；图标会放到所有文本段前面。"""
        if not index.isValid():
            return
        text_parts = [
            part for part in _index_parts_or_legacy(index) if not part.is_icon
        ]
        normalized = _normalize_icons(icons)
        self.setItemParts(
            index,
            [_RowPart(icon=icon) for icon in normalized] + text_parts,
        )

    # ------------------------------------------------------------------ popup
    def _createPopup(self):
        super()._createPopup()
        tree = getattr(self, "_tree", None)
        if tree is not None:
            tree.setItemDelegate(_TreePartsDelegate(tree, self))
            tree.setIconSize(self.iconSize())

    def setIconSize(self, size: QSize):
        self._parts_icon_size = QSize(size)
        super().setIconSize(self._parts_icon_size)
        tree = getattr(self, "_tree", None)
        if tree is not None:
            tree.setIconSize(self._parts_icon_size)
            tree.doItemsLayout()
            popup = getattr(self, "_popup", None)
            if popup is not None and popup.isVisible():
                self._repositionPopup()

    # ------------------------------------------------------------------ button
    def setText(self, text: str):
        """QPushButton 自己不再画文本，收起状态由 paintEvent 画 parts。"""
        self._display_text = text or ""
        QPushButton.setText(self, "")
        self.updateGeometry()
        self.update()

    def text(self) -> str:
        return getattr(self, "_display_text", "")

    def _button_parts(self) -> list[_RowPart]:
        return []

    def paintEvent(self, event):
        # 背景、边框、右侧箭头沿用原来的 TreeComboBox
        super().paintEvent(event)

        if getattr(self, "_chipsMode", False) and getattr(self, "_selected", None):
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
        elif self.isDown():
            color.setAlpha(161)

        parts = self._button_parts()
        if parts:
            _paint_parts(painter, parts, content_rect, self.iconSize(), color)
        elif getattr(self, "_display_text", ""):
            _paint_text(painter, content_rect, self._display_text, color)

    def sizeHint(self) -> QSize:
        base = super().sizeHint()
        metrics = self.fontMetrics()
        parts = self._button_parts()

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
            self.iconSize().height()
            + _TOP_PADDING
            + _BOTTOM_PADDING
            + 2 * _BORDER,
            metrics.height() + _TOP_PADDING + _BOTTOM_PADDING + 2 * _BORDER,
        )
        return QSize(max(base.width(), width), max(1, height))

    def minimumSizeHint(self) -> QSize:
        hint = super().minimumSizeHint()
        return QSize(
            max(hint.width(), 80),
            max(hint.height(), self.sizeHint().height()),
        )


class TreeComboBox(_PartsTreeMixin, _TreeComboBox):
    """原来的 TreeComboBox + parts 支持。"""

    def _button_parts(self) -> list[_RowPart]:
        index = self.currentModelIndex()
        if not index.isValid():
            return []

        parts = _index_parts(index)
        if parts is None:
            return []

        # 保留原来按钮显示“父节点/子节点”的路径，只是把当前节点的段画出来
        parents: list[str] = []
        parent = index.parent()
        while parent.isValid():
            parents.append(str(parent.data(Qt.ItemDataRole.DisplayRole) or ""))
            parent = parent.parent()

        result: list[_RowPart] = []
        prefix = "/".join(reversed(parents))
        if prefix:
            result.append(_RowPart(text=prefix + "/"))
        result.extend(parts)
        return result


class MultiSelectionTreeComboBox(_PartsTreeMixin, _MultiSelectionTreeComboBox):
    """原来的 MultiSelectionTreeComboBox + parts 支持。

    勾选逻辑、父节点全选/半选、chips 模式都沿用原类。
    """

    def _button_parts(self) -> list[_RowPart]:
        if getattr(self, "_chipsMode", False):
            return []

        indexes = self.selectedIndexes()
        if not indexes:
            return []

        return _join_part_groups(
            [_index_parts_or_legacy(index) for index in indexes]
        )
