# coding: utf-8
"""原 TreeComboBox / MultiSelectionTreeComboBox 的 Icon 增强版（图标 + 文本段）。

原文件 ``widgets/tree_combo_box.py`` 没有改动。这里只做子类增强：

* 树里的每个节点除了 ``text`` / ``icon``，还可以带一组「段」：
  ``[图标, "主文本", 图标, "附加文本", ...]``；
* 下拉树的行用自定义 delegate 绘制这些段，勾选框、展开箭头、层级缩进、
  搜索过滤、选中高亮仍然沿用原来的实现；
* 收起后的按钮也会画当前节点（单选）或选中节点（多选）的图标 + 文本，
  多选仍然用逗号连接。

用法::

    from src.gui.components.my_tree_combo_box import (
        IconTreeComboBox, IconTreeMultiSelectionComboBox,
    )

    combo = IconTreeComboBox(parent)
    combo.setIconSize(QSize(20, 20))
    root = combo.addItem("根节点")
    combo.addItem([icon1, "主文本", icon2, "附加文本"], parent=root, userData="x")

    multi = IconTreeMultiSelectionComboBox(parent)
    multi.addItem([icon1, "主文本", icon2, "附加文本"], parent=root, userData="y")
"""

from __future__ import annotations

from typing import Sequence

from PySide6.QtCore import QModelIndex, QPersistentModelIndex, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFontMetrics, QIcon, QPainter, QPalette, QStandardItemModel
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
from src.gui.components.widgets.button import SubClip
from src.gui.components.widgets.tree_combo_box import (
    MultiSelectionTreeComboBox as _MultiSelectionTreeComboBox,
    TreeComboBox as _TreeComboBox,
    _SearchTreeDelegate,
)
from src.gui.components.widgets.tree_view import TreeItemDelegate

__all__ = [
    "IconTreeComboBox",
    "IconTreeMultiSelectionComboBox",
    "IconTreeCoalescingMultiSelectionComboBox",
    "PARTS_ROLE",
]

# 存在 QStandardItem 里的 parts，避开 UserRole（userData 在用）
PARTS_ROLE = int(Qt.ItemDataRole.UserRole) + 101

# 收起后按钮上显示的自定义短文本（addItem 的 displayText 参数）
BUTTON_TEXT_ROLE = int(Qt.ItemDataRole.UserRole) + 102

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


def _index_button_parts(index: QModelIndex) -> list[_RowPart]:
    """收起后按钮上的内容：有 displayText 就只显示文本，否则用节点 parts。"""
    display_text = index.data(BUTTON_TEXT_ROLE)
    if display_text:
        return [_RowPart(text=str(display_text))]
    return _index_parts_or_legacy(index)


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

    def row_width(self, index: QModelIndex) -> int:
        parts = _index_parts(index)
        if parts is None:
            return super().row_width(index)

        depth = 0
        parent = index.parent()
        while parent.isValid():
            depth += 1
            parent = parent.parent()

        indent = self.parent().indentation() * (depth + 1)
        has_check = index.data(Qt.ItemDataRole.CheckStateRole) is not None
        offset = _MULTI_TEXT_OFFSET if has_check else _SINGLE_TEXT_OFFSET
        font = index.data(Qt.ItemDataRole.FontRole) or self._combo.font()
        width = _parts_width(parts, self._combo.iconSize(), QFontMetrics(font))
        return indent + offset + width + _TREE_RIGHT_PADDING


class _PartsTreeMixin:
    """IconTreeComboBox / IconTreeMultiSelectionComboBox 共用的 parts 支持。"""

    def __init__(self, *args, **kwargs):
        self._display_text = ""
        self._parts_icon_size = QSize(20, 20)
        self._buttonTextAlignment = Qt.AlignmentFlag.AlignLeft
        super().__init__(*args, **kwargs)
        QPushButton.setIconSize(self, self._parts_icon_size)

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
        return self._buttonTextAlignment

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
        displayText: str | None = None,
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
        if normalized is not None or displayText is not None:
            item = self._model.itemFromIndex(index)
            if normalized is not None:
                item.setData(normalized, PARTS_ROLE)
            if displayText is not None:
                item.setData(str(displayText), BUTTON_TEXT_ROLE)
        return index

    def setItemEnabled(self, index, enabled: bool = True):
        """启用/禁用节点。

        ``index`` 可以是 ``addItem`` 返回的 ``QModelIndex``，也可以是顶层行号
        （``int``，和 qfluentwidgets 的 ``setItemEnabled`` 用法一致）。禁用后该行
        点击不会选中，多选的父节点全选/合并显示也会跳过被禁用的叶子。
        """
        if isinstance(index, int):
            index = self._model.index(index, 0)
        elif isinstance(index, QPersistentModelIndex):
            index = QModelIndex(index)
        if not index.isValid():
            raise ValueError("index must be valid")
        if index.model() is not self._model:
            raise ValueError("index must belong to this combo box's model")
        if not isinstance(self._model, QStandardItemModel):
            raise TypeError("setItemEnabled requires a QStandardItemModel")

        item = self._model.itemFromIndex(index.siblingAtColumn(0))
        if item is None:
            raise ValueError("index does not point to an item")
        item.setEnabled(bool(enabled))

        tree = getattr(self, "_tree", None)
        if tree is not None:
            tree.viewport().update()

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
            content_width = _parts_width(parts, self.iconSize(), painter.fontMetrics())
            _paint_parts(
                painter,
                parts,
                self._alignedButtonRect(content_rect, content_width),
                self.iconSize(),
                color,
            )
        elif getattr(self, "_display_text", ""):
            text_width = painter.fontMetrics().horizontalAdvance(self._display_text)
            _paint_text(
                painter,
                self._alignedButtonRect(content_rect, text_width),
                self._display_text,
                color,
            )

    def _alignedButtonRect(self, rect: QRectF, content_width: float) -> QRectF:
        width = max(0.0, min(content_width, rect.width()))
        if self._buttonTextAlignment == Qt.AlignmentFlag.AlignHCenter:
            left = rect.left() + (rect.width() - width) / 2
        elif self._buttonTextAlignment == Qt.AlignmentFlag.AlignRight:
            left = rect.right() - width
        else:
            left = rect.left()
        return QRectF(left, rect.top(), width, rect.height())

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
            metrics.height() + _TOP_PADDING + _BOTTOM_PADDING + 2 * _BORDER,
        )
        return QSize(max(base.width(), width), max(1, height))

    def minimumSizeHint(self) -> QSize:
        hint = super().minimumSizeHint()
        return QSize(
            max(hint.width(), 80),
            max(hint.height(), self.sizeHint().height()),
        )


class IconTreeComboBox(_PartsTreeMixin, _TreeComboBox):
    """带图标/文本段支持的单选树形下拉框（TreeComboBox 的增强版）。

    默认收起后显示「父节点/当前节点」的完整路径；``setShowParentPath(False)``
    可以只显示当前节点自己的名字（图标 + 文本段）。
    """

    _showParentPath = True

    def setShowParentPath(self, enabled: bool = True):
        """收起后是否显示“父节点/当前节点”的路径。"""
        enabled = bool(enabled)
        if self._showParentPath == enabled:
            return
        self._showParentPath = enabled
        self._refreshDisplay()
        self.update()

    def isShowParentPath(self) -> bool:
        return self._showParentPath

    def _button_parts(self) -> list[_RowPart]:
        index = self.currentModelIndex()
        if not index.isValid():
            return []

        display_text = index.data(BUTTON_TEXT_ROLE)
        if display_text:
            return [_RowPart(text=str(display_text))]

        if not self._showParentPath:
            return _index_parts_or_legacy(index)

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


class IconTreeMultiSelectionComboBox(_PartsTreeMixin, _MultiSelectionTreeComboBox):
    """带图标/文本段支持的多选树形下拉框（MultiSelectionTreeComboBox 的增强版）。

    勾选逻辑、父节点全选/半选、chips 模式都沿用原类。
    """

    def _button_parts(self) -> list[_RowPart]:
        if getattr(self, "_chipsMode", False):
            return []

        indexes = self.selectedIndexes()
        if not indexes:
            return []

        return _join_part_groups(
            [_index_button_parts(index) for index in indexes]
        )


class _CoalescingDisplayMixin:
    """把“整棵子树都选中”显示成它最上层的完全选中节点。

    只覆盖显示相关逻辑：选中、勾选、信号、搜索仍然由原类负责。默认开启，
    可通过 ``setCoalesceSelectedParents(False)`` 恢复逐叶子的显示。
    """

    _coalesceSelectedParents = True

    # ------------------------------------------------------------------ toggle
    def setCoalesceSelectedParents(self, enabled: bool = True):
        enabled = bool(enabled)
        if self._coalesceSelectedParents == enabled:
            return
        self._coalesceSelectedParents = enabled
        self._refreshDisplay()

    def isCoalesceSelectedParents(self) -> bool:
        return self._coalesceSelectedParents

    # ------------------------------------------------------------------ display
    def selectedDisplayIndexes(self) -> list[QModelIndex]:
        selected = self.selectedIndexes()
        if not self._coalesceSelectedParents or not selected:
            return selected

        selectedSet = set(selected)
        fullySelected = self._fullySelectedIndexes(selectedSet)
        collapsed: set[QModelIndex] = set()
        for leaf in selected:
            best = leaf
            parent = leaf.parent()
            while parent.isValid() and parent in fullySelected:
                best = parent
                parent = parent.parent()
            collapsed.add(best)

        def orderKey(index: QModelIndex):
            rows = []
            while index.isValid():
                rows.append(index.row())
                index = index.parent()
            return tuple(reversed(rows))

        return sorted(collapsed, key=orderKey)

    def selectedDisplayTexts(self) -> list[str]:
        return [
            self._display_text_for(index)
            for index in self.selectedDisplayIndexes()
        ]

    def _display_text_for(self, index: QModelIndex) -> str:
        """收起后按钮上显示的文本，子类可以换成自定义短文本。"""
        return str(index.data(Qt.ItemDataRole.DisplayRole) or "")

    def _fullySelectedIndexes(self, selected: set[QModelIndex]) -> set[QModelIndex]:
        """返回“其下所有可用叶子都已选中”的节点。"""
        fullySelected: set[QModelIndex] = set()

        def walk(parent: QModelIndex = QModelIndex()) -> tuple[int, int]:
            total = 0
            picked = 0
            for row in range(self._model.rowCount(parent)):
                index = self._model.index(row, 0, parent)
                if self._model.hasChildren(index):
                    childTotal, childPicked = walk(index)
                    total += childTotal
                    picked += childPicked
                    if childTotal and childPicked == childTotal:
                        fullySelected.add(index)
                elif self._model.flags(index) & Qt.ItemFlag.ItemIsEnabled:
                    total += 1
                    if index in selected:
                        picked += 1
            return total, picked

        walk()
        return fullySelected

    # ------------------------------------------------------------------ refresh
    def _refreshDisplay(self, *_):
        self._applySearch()
        self._selected = [
            index for index in self._selected
            if index.isValid() and not self._model.hasChildren(QModelIndex(index))
        ]
        texts = self.selectedTexts()
        self._lastSelectedTexts = texts
        displayIndexes = self.selectedDisplayIndexes()
        displayTexts = [
            self._display_text_for(index)
            for index in displayIndexes
        ]
        hasSelection = bool(displayIndexes)
        self.setText(
            ""
            if hasSelection and self._chipsMode
            else ", ".join(displayTexts) if hasSelection else self._placeholderText
        )
        if self.property("isPlaceholderText") != (not hasSelection):
            self.setProperty("isPlaceholderText", not hasSelection)
            self.style().unpolish(self)
            self.style().polish(self)

        if not self._chipsMode or not hasSelection:
            if self._chipsScrollArea is not None:
                self._chipsScrollArea.hide()
            return

        if self._chipsScrollArea is None:
            self._createChipsContainer()
        while self._chipsLayout.count():
            item = self._chipsLayout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for index, label in zip(displayIndexes, displayTexts):
            chip = SubClip(label, self._chipsContainer)
            chip.setFixedHeight(26)
            persistent = QPersistentModelIndex(index)
            chip.closed.connect(lambda _text, key=persistent: self._removeChip(key))
            self._chipsLayout.addWidget(chip)
        self._chipsLayout.addStretch()
        self._chipsContainer.updateGeometry()
        self._chipsScrollArea.show()

    def _removeChip(self, index: QPersistentModelIndex):
        index = QModelIndex(index)
        if not index.isValid():
            return
        if self._model.hasChildren(index):
            # 这个 chip 代表一棵完全选中的子树，删除时去掉整棵子树。
            leaves = set(self._leafDescendants(index))
            self.setSelectedIndexes([i for i in self.selectedIndexes() if i not in leaves])
        else:
            self.setSelectedIndexes([i for i in self.selectedIndexes() if i != index])


class IconTreeCoalescingMultiSelectionComboBox(
    _CoalescingDisplayMixin, IconTreeMultiSelectionComboBox
):
    """全选时显示父节点名字的多选树形下拉框。

    完全选中的子树显示为它最上层的完全选中节点（可一直递归到根节点）；
    只选中部分叶子时，仍然显示叶子自己的名字。显示之间用 ", " 连接，
    chips 模式下则每个显示项一个 chip。

    ``addItem(..., displayText="短文本")`` 指定收起后整行显示的文本（不再显示图标）。
    """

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
        displayText: str | None = None,
    ) -> QModelIndex:
        index = super().addItem(
            text, parent, userData, icon, parts=parts, icons=icons
        )
        if displayText is not None and index.isValid():
            item = self._model.itemFromIndex(index)
            if item is not None:
                item.setData(str(displayText), BUTTON_TEXT_ROLE)
        return index

    def setSelectedData(self, values, role: int = Qt.ItemDataRole.UserRole):
        """按 userData（或指定 role 的值）恢复选中状态。

        - 传单个值或列表都可以；``None`` / 空列表表示清空；
        - 值匹配到叶子就选中该叶子，匹配到父节点就选中它下面的所有叶子；
        - 兼容旧配置里的单个字符串（如 ``"All"``）；
        - 空值（``None`` / ``""``）和匹配不到任何节点的值直接跳过。
        """
        if values is None:
            values = []
        elif isinstance(values, (str, bytes)) or not hasattr(values, "__iter__"):
            values = [values]

        wanted = set()
        for value in values:
            if value is None or value == "":
                continue
            try:
                wanted.add(value)
            except TypeError:
                # 不可哈希的值（错误数据）直接忽略
                continue

        selected: list[QModelIndex] = []
        if wanted:
            model = self._model

            def walk(parent: QModelIndex = QModelIndex()):
                for row in range(model.rowCount(parent)):
                    index = model.index(row, 0, parent)
                    if index.data(role) in wanted:
                        if model.hasChildren(index):
                            selected.extend(self._leafDescendants(index))
                        else:
                            selected.append(QModelIndex(index))
                    else:
                        walk(index)

            walk()

        self.setSelectedIndexes(selected)

    # ------------------------------------------------------------------ display
    def _display_text_for(self, index: QModelIndex) -> str:
        text = index.data(BUTTON_TEXT_ROLE)
        if text is not None and str(text) != "":
            return str(text)
        return super()._display_text_for(index)

    def _button_parts(self) -> list[_RowPart]:
        if getattr(self, "_chipsMode", False):
            return []

        indexes = self.selectedDisplayIndexes()
        if not indexes:
            return []

        return _join_part_groups([self._button_parts_of(index) for index in indexes])

    def _button_parts_of(self, index: QModelIndex) -> list[_RowPart]:
        """收起后的单项显示：有 displayText 就用它，否则沿用原来的图标 + 文本。"""
        text = index.data(BUTTON_TEXT_ROLE)
        if text is not None and str(text) != "":
            return [_RowPart(text=str(text))]
        return _index_parts_or_legacy(index)
