"""Hierarchical single and multiple selection combo boxes."""
from __future__ import annotations

from typing import Iterable
import re
import time

from PySide6.QtCore import (
    QAbstractAnimation, QAbstractItemModel, QEasingCurve, QEvent, QIdentityProxyModel, QModelIndex,
    QPoint, QPointF, QParallelAnimationGroup, QPersistentModelIndex, QPropertyAnimation, QRect,
    QRectF, Qt, Signal,
)
from PySide6.QtGui import QColor, QFontMetrics, QIcon, QPainter, QPalette, QPen, QStandardItem, QStandardItemModel, QTextLayout, QTextOption
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QFrame,
    QHBoxLayout,
    QVBoxLayout,
    QStyle,
    QStyleOptionViewItem,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QWidget,
)
from qfluentwidgets import (
    # TreeItemDelegate,
    # TreeView,
    FluentStyleSheet,
    setFont,
    getFont,
    SearchLineEdit,
    BodyLabel,
    isDarkTheme,
    FluentIcon as FIF,
)


# from ...common.font import setFont
# from ...common.icon import FluentIcon as FIF, isDarkTheme
# from ...common.style_sheet import FluentStyleSheet
from .button import SubClip
from ...common.style_sheet import StyleSheet


from .tree_view import TreeView, TreeItemDelegate
# from .line_edit import SearchLineEdit
# from .label import BodyLabel


class _SearchTreeDelegate(TreeItemDelegate):
    """Keep the existing tree style; decorate literal matches without HTML."""

    def initStyleOption(self, option, index):
        super().initStyleOption(option, index)
        # 和 qfluentwidgets 的 ComboBox 菜单保持一致（菜单 QSS 是 14px）
        option.font = index.data(Qt.ItemDataRole.FontRole) or getFont(14)
        option.text = ""

    def row_width(self, index) -> int:
        """这一行完整显示所需的宽度（相对树 viewport，含层级缩进）。"""
        depth = 0
        parent = index.parent()
        while parent.isValid():
            depth += 1
            parent = parent.parent()

        indent = self.parent().indentation() * (depth + 1)
        has_check = index.data(Qt.ItemDataRole.CheckStateRole) is not None
        offset = 46 if has_check else 20
        icon = index.data(Qt.ItemDataRole.DecorationRole)
        if isinstance(icon, QIcon) and not icon.isNull():
            offset += 24

        font = index.data(Qt.ItemDataRole.FontRole) or getFont(14)
        metrics = QFontMetrics(font)
        text = str(index.data(Qt.ItemDataRole.DisplayRole) or "")
        return indent + offset + metrics.horizontalAdvance(text) + 8

    def paint(self, painter, option, index):
        query = self.parent().property("treeSearchText") or ""
        super().paint(painter, option, index)
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        # Keep the QSS padding and checkbox spacing, but paint the text ourselves.
        # Avoid re-entering QStyleSheetStyle during a Python paint callback;
        # the native delegate still draws the row, icon and checkbox normally.
        # The checkbox adds about one indicator plus spacing (≈26px), the icon
        # another 24px.  A larger checkbox offset leaves a visible gap between
        # the icon and the label on checkbox rows.
        offset = 46 if index.data(Qt.ItemDataRole.CheckStateRole) is not None else 20
        icon = index.data(Qt.ItemDataRole.DecorationRole)
        if isinstance(icon, QIcon) and not icon.isNull():
            offset += 24
        textRect = QStyle.visualRect(opt.direction, opt.rect, opt.rect.adjusted(offset, 0, -8, 0))
        displayed = QFontMetrics(opt.font).elidedText(str(index.data() or ""), Qt.TextElideMode.ElideRight, textRect.width())
        painter.save()
        painter.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing)
        painter.setPen(opt.palette.color(QPalette.ColorRole.Text))
        if not index.flags() & Qt.ItemFlag.ItemIsEnabled:
            painter.setOpacity(0.36)
        layout = QTextLayout(displayed, opt.font)
        textOption = QTextOption()
        textOption.setTextDirection(opt.direction)
        textOption.setAlignment(Qt.AlignmentFlag.AlignLeading)
        layout.setTextOption(textOption)
        formats = []
        for match in re.finditer(re.escape(query), displayed, re.IGNORECASE) if query else ():
            formatRange = QTextLayout.FormatRange()
            formatRange.start = len(displayed[:match.start()].encode("utf-16-le")) // 2
            formatRange.length = len(match.group().encode("utf-16-le")) // 2
            formatRange.format.setBackground(QColor(255, 207, 64, 100))
            formats.append(formatRange)
        layout.setFormats(formats)
        layout.beginLayout()
        line = layout.createLine()
        if line.isValid():
            line.setLineWidth(textRect.width())
        layout.endLayout()
        if line.isValid():
            layout.draw(painter, QPointF(textRect.x(), textRect.y() + (textRect.height() - line.height()) / 2))
        painter.restore()


def _pathText(index: QModelIndex) -> str:
    parts = []
    while index.isValid():
        parts.append(str(index.data(Qt.ItemDataRole.DisplayRole) or ""))
        index = index.parent()
    return "/".join(reversed(parts))


class _LeafOnlyModel(QIdentityProxyModel):
    """Keep parent nodes expandable, but never selectable or checkable."""

    def flags(self, index: QModelIndex):
        flags = super().flags(index)
        if index.isValid() and self.hasChildren(index):
            flags &= ~Qt.ItemFlag.ItemIsSelectable
            flags &= ~Qt.ItemFlag.ItemIsUserCheckable
        return flags

    def data(self, index: QModelIndex, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.CheckStateRole and index.isValid() and self.hasChildren(index):
            return None
        return super().data(index, role)

    def setData(self, index: QModelIndex, value, role=Qt.ItemDataRole.EditRole):
        if role == Qt.ItemDataRole.CheckStateRole and index.isValid() and self.hasChildren(index):
            return False
        return super().setData(index, value, role)


class _MultiLeafModel(_LeafOnlyModel):
    """Expose parent checkboxes as bulk actions without selecting parents."""

    def flags(self, index: QModelIndex):
        flags = super().flags(index)
        if index.isValid() and self.hasChildren(index):
            flags |= Qt.ItemFlag.ItemIsUserCheckable
        return flags

    def data(self, index: QModelIndex, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.CheckStateRole and index.isValid() and self.hasChildren(index):
            leaves = self.parent()._leafDescendants(self.mapToSource(index))
            selected = set(self.parent().selectedIndexes())
            checkedCount = sum(leaf in selected for leaf in leaves)
            if checkedCount == 0:
                return Qt.CheckState.Unchecked
            if checkedCount == len(leaves):
                return Qt.CheckState.Checked
            return Qt.CheckState.PartiallyChecked
        return super().data(index, role)

    def setData(self, index: QModelIndex, value, role=Qt.ItemDataRole.EditRole):
        if role == Qt.ItemDataRole.CheckStateRole and index.isValid() and self.hasChildren(index):
            return False  # Parent checkboxes are handled by the view's click/keyboard events.
        return super().setData(index, value, role)


class _TreeComboPopup(QFrame):
    """Frameless, translucent popup that draws its own rounded background.

    A plain Qt.Popup window erases itself with the palette window colour, which
    leaves a square layer behind the rounded stylesheet background. The window is
    therefore translucent and painted here, because QFrame's stylesheet background
    is not painted for translucent windows. The colours mirror
    ``qss/{light,dark}/combo_box.qss``.
    """

    def __init__(self, parent=None):
        super().__init__(parent, Qt.WindowType.Popup)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlags(
            Qt.WindowType.Popup
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.NoDropShadowWindowHint
        )

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        if isDarkTheme():
            background = QColor(43, 43, 43)
            border = QColor(255, 255, 255, 26)
        else:
            # 和 qfluentwidgets 的 ComboBox 下拉菜单保持一致（浅灰底）
            background = QColor(249, 249, 249)
            border = QColor(0, 0, 0, 26)
        painter.setPen(QPen(border, 1))
        painter.setBrush(background)
        painter.drawRoundedRect(rect, 9, 9)


class TreeComboBox(QPushButton):
    """A combo box backed by a hierarchical QAbstractItemModel.

    The default model is a QStandardItemModel. ``addItem`` accepts a parent
    QModelIndex to create nested entries. Existing models can be supplied with
    ``setModel``; the first column's DisplayRole is shown in the button.
    """

    currentModelIndexChanged = Signal(QModelIndex)
    currentTextChanged = Signal(str)
    activated = Signal(QModelIndex)
    searchTextChanged = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._model: QAbstractItemModel | None = None
        self._viewModel = self._createViewModel()
        self._current = QPersistentModelIndex()
        self._hadCurrent = False
        self._lastText = ""
        self._placeholderText = ""
        self._maxVisibleItems = -1
        self._popup: QFrame | None = None
        self._popupAnimation: QParallelAnimationGroup | None = None
        self._tree: TreeView | None = None
        self._treeContainer: QWidget | None = None
        self._branchPress = False
        self._popupClosedAt = 0.0
        self._searchEnabled = True
        self._searchText = ""
        self._searchPlaceholderText: str | None = None
        self._childIndentation: int | None = None
        self._autoWidth = False
        self._search = None
        self._emptySearch = None
        self._filtering = False
        self._expandedBeforeSearch = []
        self._currentBeforeSearch = QPersistentModelIndex()

        # FluentStyleSheet.COMBO_BOX.apply(self)
        StyleSheet.COMBO_BOX.apply(self)
        setFont(self)
        # self.setMinimumWidth(220)
        self.setModel(QStandardItemModel(self))
        self.clicked.connect(self._togglePopup)

    def _createViewModel(self):
        return _LeafOnlyModel(self)

    def setModel(self, model: QAbstractItemModel):
        if model is None:
            raise ValueError("model must be a QAbstractItemModel")
        if model is self._model:
            return

        if self._model is not None:
            for signal, slot in (
                (self._model.dataChanged, self._onModelDataChanged),
                (self._model.rowsRemoved, self._onRowsRemoved),
                (self._model.rowsInserted, self._onRowsInserted),
                (self._model.rowsMoved, self._refreshDisplay),
                (self._model.modelReset, self._onModelReset),
                (self._model.layoutChanged, self._refreshDisplay),
            ):
                signal.disconnect(slot)

        self.hidePopup()
        self._filtering = False
        self._expandedBeforeSearch = []
        self._currentBeforeSearch = QPersistentModelIndex()
        self._model = model
        self._viewModel.setSourceModel(model)
        self._current = QPersistentModelIndex()
        self._hadCurrent = False
        model.dataChanged.connect(self._onModelDataChanged)
        model.rowsRemoved.connect(self._onRowsRemoved)
        model.rowsInserted.connect(self._onRowsInserted)
        model.rowsMoved.connect(self._refreshDisplay)
        model.modelReset.connect(self._onModelReset)
        model.layoutChanged.connect(self._refreshDisplay)
        if self._tree is not None:
            self._tree.setModel(self._viewModel)
        self._refreshDisplay()

    def model(self) -> QAbstractItemModel:
        return self._model

    def addItem(self, text: str, parent: QModelIndex = QModelIndex(), userData=None,
                icon: QIcon | None = None) -> QModelIndex:
        """Append an item to the default model, optionally below ``parent``."""
        if not isinstance(self._model, QStandardItemModel):
            raise TypeError("addItem requires a QStandardItemModel")
        if parent.isValid() and (parent.model() is not self._model or parent.column() != 0):
            raise ValueError("parent index must be in column 0 of this model")

        item = QStandardItem(text)
        item.setEditable(False)
        if userData is not None:
            item.setData(userData, Qt.ItemDataRole.UserRole)
        if icon is not None:
            item.setIcon(icon)
        parentItem = self._model.itemFromIndex(parent) if parent.isValid() else self._model.invisibleRootItem()
        parentItem.appendRow(item)
        return item.index()

    def addItems(self, texts: Iterable[str], parent: QModelIndex = QModelIndex()):
        return [self.addItem(text, parent) for text in texts]

    def clear(self):
        if not isinstance(self._model, QStandardItemModel):
            raise TypeError("clear requires a QStandardItemModel")
        self._model.clear()

    def setPlaceholderText(self, text: str):
        self._placeholderText = text
        self._refreshDisplay()

    def placeholderText(self) -> str:
        return self._placeholderText

    def setMaxVisibleItems(self, count: int):
        self._maxVisibleItems = max(1, count) if count >= 0 else -1

    def maxVisibleItems(self) -> int:
        return self._maxVisibleItems

    def setChildIndentation(self, indentation: int):
        """设置子节点相对父节点的缩进（14~20px）。

        默认 20px，和 QTreeView 默认一致。QTreeView 的 ``indentation`` 同时也是
        第一层节点的偏移，所以这里用容器左边距把它补回来，保证父节点/首层
        位置不变，只改变子节点的缩进。

        下限 14px 是 QTreeView 分支箭头能完整显示的最小值。
        """
        indentation = int(indentation)
        if not 14 <= indentation <= 20:
            raise ValueError("child indentation must be between 14 and 20")
        self._childIndentation = indentation
        self._applyChildIndentation()

    def _applyChildIndentation(self):
        if self._tree is None or self._treeContainer is None:
            return
        step = self._childIndentation if self._childIndentation is not None else 20
        self._tree.setIndentation(step)
        # QTreeView 的 indentation 也是首层偏移，用容器左边距把首层补回原来的 20px
        self._treeContainer.layout().setContentsMargins(20 - step, 0, 0, 0)
        self._tree.viewport().update()

    def childIndentation(self) -> int:
        return self._childIndentation if self._childIndentation is not None else 20

    def setAutoWidth(self, enabled: bool = True):
        """展开时是否按最长的一项自动加宽。

        默认 False，保持原来的 ``max(控件宽度, 240)``；设为 True 后弹窗宽度会
        扩展到能完整显示当前可见项（仍受屏幕宽度限制）。
        """
        self._autoWidth = bool(enabled)
        if self._popup is not None and self._popup.isVisible():
            self._repositionPopup()

    def isAutoWidth(self) -> bool:
        return self._autoWidth

    def _autoContentWidth(self) -> int:
        if self._tree is None or self._treeContainer is None:
            return 0

        row_width = getattr(self._tree.itemDelegate(), "row_width", None)
        if row_width is None:
            return 0

        max_width = 0

        def visit(parent=QModelIndex()):
            nonlocal max_width
            for row in range(self._viewModel.rowCount(parent)):
                if self._tree.isRowHidden(row, parent):
                    continue
                index = self._viewModel.index(row, 0, parent)
                max_width = max(max_width, row_width(index))
                visit(index)

        visit()
        if max_width <= 0:
            return 0

        margins = self._popup.layout().contentsMargins()
        return (
            max_width
            + margins.left()
            + margins.right()
            + self._treeContainer.layout().contentsMargins().left()
            + self._tree.verticalScrollBar().sizeHint().width()
        )

    def setSearchEnabled(self, enabled: bool):
        if self._searchEnabled == bool(enabled):
            return
        self.hidePopup()
        self._searchEnabled = bool(enabled)
        if not enabled:
            self.setSearchText("")
        if self._search is not None:
            self._search.setVisible(bool(enabled))
        self._applySearch()

    def isSearchEnabled(self) -> bool:
        return self._searchEnabled

    def setSearchText(self, text: str):
        if self._searchText == text:
            return
        self._searchText = text
        if self._search is not None and self._search.text() != text:
            self._search.setText(text)
        self._applySearch()
        self.searchTextChanged.emit(text)

    def searchText(self) -> str:
        return self._searchText

    def setSearchPlaceholderText(self, text: str):
        """设置展开树里搜索框的占位文本（不是 ComboBox 按钮的 placeholder）。"""
        self._searchPlaceholderText = text
        if self._search is not None:
            self._search.setPlaceholderText(text)
            self._search.setAccessibleName(text)

    def searchPlaceholderText(self) -> str:
        if self._searchPlaceholderText is not None:
            return self._searchPlaceholderText
        return self.tr("Search items")

    def _clearSearchState(self):
        """清空搜索词；弹窗关闭后不保留上次的过滤条件。"""
        if not self._searchText:
            return
        self._searchText = ""
        search = self._search
        if search is not None:
            search.blockSignals(True)
            search.setText("")
            search.blockSignals(False)
        self._applySearch()
        self.searchTextChanged.emit("")

    def searchLineEdit(self):
        return self._search

    def _applySearch(self):
        if self._tree is None or self._emptySearch is None:
            return
        query = self._searchText.strip() if self._searchEnabled else ""
        wasFiltering = self._filtering
        if not wasFiltering and query:
            self._currentBeforeSearch = QPersistentModelIndex(self._tree.currentIndex())
            self._expandedBeforeSearch = []
            def save(parent=QModelIndex()):
                for row in range(self._viewModel.rowCount(parent)):
                    index = self._viewModel.index(row, 0, parent)
                    if self._tree.isExpanded(index):
                        self._expandedBeforeSearch.append(QPersistentModelIndex(index))
                    save(index)
            save()
        self._filtering = bool(query)
        self._tree.setProperty("treeSearchText", query)
        def filterRows(parent=QModelIndex(), ancestorMatches=False):
            anyVisible = False
            for row in range(self._viewModel.rowCount(parent)):
                index = self._viewModel.index(row, 0, parent)
                matches = ancestorMatches or not query or query.casefold() in str(index.data() or "").casefold()
                childMatches = filterRows(index, matches)
                visible = matches or childMatches
                self._tree.setRowHidden(row, parent, not visible)
                if query and visible and self._viewModel.hasChildren(index):
                    self._tree.expand(index)
                anyVisible |= visible
            return anyVisible
        anyVisible = filterRows()
        if wasFiltering and not query:
            if self.currentModelIndex().isValid():
                self._tree.setCurrentIndex(self._viewModel.mapFromSource(self.currentModelIndex()))
            elif self._currentBeforeSearch.isValid():
                self._tree.setCurrentIndex(QModelIndex(self._currentBeforeSearch))
            self._currentBeforeSearch = QPersistentModelIndex()
            self._tree.collapseAll()
            for index in self._expandedBeforeSearch:
                if index.isValid():
                    self._tree.expand(QModelIndex(index))
            self._expandedBeforeSearch = []
            # collapseAll 会把滚动位置带回顶部，恢复完展开状态后滚回当前项，
            # 这样重新展开的可见区域和默认展开一致
            current = self._tree.currentIndex()
            if current.isValid():
                self._tree.scrollTo(current)
        self._emptySearch.setVisible(not anyVisible)
        self._tree.setVisible(anyVisible)
        index = self._tree.currentIndex()
        visible = index.isValid()
        while index.isValid():
            visible &= not self._tree.isRowHidden(index.row(), index.parent())
            index = index.parent()
        if not visible:
            first = QModelIndex()
            for row in range(self._viewModel.rowCount()):
                if not self._tree.isRowHidden(row, QModelIndex()):
                    first = self._viewModel.index(row, 0)
                    break
            self._tree.setCurrentIndex(first)
        self._tree.viewport().update()
        # The visible row count changed, so an already open popup must be resized too.
        self._repositionPopup()

    def currentModelIndex(self) -> QModelIndex:
        return QModelIndex(self._current) if self._current.isValid() else QModelIndex()

    def setCurrentModelIndex(self, index: QModelIndex):
        if index.isValid() and (index.model() is not self._model or index.column() != 0):
            raise ValueError("index must be in column 0 of this combo box's model")
        if index.isValid() and self._model.hasChildren(index):
            raise ValueError("only leaf nodes can be selected")
        if index == self.currentModelIndex():
            return
        oldText = self.currentText()
        self._current = QPersistentModelIndex(index)
        self._hadCurrent = index.isValid()
        self._refreshDisplay()
        self.currentModelIndexChanged.emit(self.currentModelIndex())
        if oldText != self.currentText():
            self.currentTextChanged.emit(self.currentText())

    def currentText(self) -> str:
        return _pathText(self.currentModelIndex())

    def currentData(self, role: int = Qt.ItemDataRole.UserRole):
        return self.currentModelIndex().data(role)

    def _onModelReset(self):
        hadCurrent = self._hadCurrent
        self._current = QPersistentModelIndex()
        self._hadCurrent = False
        self._refreshDisplay()
        if hadCurrent:
            self.currentModelIndexChanged.emit(QModelIndex())
            self.currentTextChanged.emit("")

    def _onRowsRemoved(self, *_):
        if self._hadCurrent and not self._current.isValid():
            self._hadCurrent = False
            self.currentModelIndexChanged.emit(QModelIndex())
            self.currentTextChanged.emit("")
        self._refreshDisplay()

    def _onRowsInserted(self, *_):
        index = self.currentModelIndex()
        if index.isValid() and self._model.hasChildren(index):
            self.setCurrentModelIndex(QModelIndex())
        self._applySearch()

    def _onModelDataChanged(self, *_):
        oldText = self._lastText
        self._refreshDisplay()
        if oldText != self._lastText:
            self.currentTextChanged.emit(self._lastText)

    def _refreshDisplay(self, *_):
        self._applySearch()
        hasSelection = self.currentModelIndex().isValid()
        self._lastText = self.currentText()
        self.setText(self._lastText if hasSelection else self._placeholderText)
        if self.property("isPlaceholderText") != (not hasSelection):
            self.setProperty("isPlaceholderText", not hasSelection)
            self.style().unpolish(self)
            self.style().polish(self)

    def _createPopup(self):
        self._popup = _TreeComboPopup(self)
        self._popup.setObjectName("treeComboPopup")
        # FluentStyleSheet.COMBO_BOX.apply(self._popup)
        StyleSheet.COMBO_BOX.apply(self._popup)
        self._popup.installEventFilter(self)
        self._popupAnimation = QParallelAnimationGroup(self._popup)
        self._slideAnimation = QPropertyAnimation(self._popup, b"pos", self._popupAnimation)
        self._opacityAnimation = QPropertyAnimation(self._popup, b"windowOpacity", self._popupAnimation)
        for animation in (self._slideAnimation, self._opacityAnimation):
            animation.setDuration(160)
            animation.setEasingCurve(QEasingCurve.Type.OutQuad)
            self._popupAnimation.addAnimation(animation)
        layout = QVBoxLayout(self._popup)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(8)
        self._search = SearchLineEdit(self._popup)
        self._search.setObjectName("treeComboSearch")
        placeholder = self.searchPlaceholderText()
        self._search.setPlaceholderText(placeholder)
        self._search.setAccessibleName(placeholder)
        self._search.setFixedHeight(30)
        setFont(self._search, 14)
        self._search.setText(self._searchText)
        self._search.setVisible(self._searchEnabled)
        self._search.installEventFilter(self)
        self._search.textChanged.connect(self.setSearchText)
        self._search.textChanged.connect(self._refreshSearchIme)
        self._search.cursorPositionChanged.connect(self._refreshSearchIme)
        layout.addWidget(self._search)
        self._tree = TreeView(self._popup)
        StyleSheet.TREE_VIEW.apply(self._tree)
        self._tree.setItemDelegate(_SearchTreeDelegate(self._tree))
        self._tree.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Ignored)
        self._tree.setModel(self._viewModel)
        self._tree.setHeaderHidden(True)
        self._tree.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._tree.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._tree.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self._tree.viewport().installEventFilter(self)
        self._tree.clicked.connect(self._onTreeClicked)
        self._tree.activated.connect(self._onTreeClicked)
        self._treeContainer = QWidget(self._popup)
        tree_layout = QHBoxLayout(self._treeContainer)
        tree_layout.setContentsMargins(0, 0, 0, 0)
        tree_layout.setSpacing(0)
        tree_layout.addWidget(self._tree)
        layout.addWidget(self._treeContainer)
        if self._childIndentation is not None:
            self._applyChildIndentation()
        self._emptySearch = BodyLabel(self.tr("No matching items"), self._popup)
        self._emptySearch.setObjectName("treeComboEmptySearch")
        self._emptySearch.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._emptySearch.setMinimumHeight(34)
        self._emptySearch.hide()
        layout.addWidget(self._emptySearch)

    def showPopup(self):
        if self._popup is None:
            self._createPopup()
        if self._model.rowCount() == 0:
            return
        if self._popup.isVisible():
            return

        # 不保留上一次的搜索条件，每次展开都按无搜索显示
        self._clearSearchState()

        self._popup.ensurePolished()
        self._tree.setModel(self._viewModel)
        self._tree.expandAll()
        self._tree.setLayoutDirection(self.layoutDirection())
        self._search.setLayoutDirection(self.layoutDirection())
        current = self.currentModelIndex()
        if current.isValid():
            self._tree.setCurrentIndex(self._viewModel.mapFromSource(current))
        self._applySearch()

        rect, opensAbove = self._popupGeometry()
        endPos = rect.topLeft()
        startPos = endPos + QPoint(0, 8 if opensAbove else -8)
        self._popupAnimation.stop()
        self._popup.setGeometry(rect)
        self._popup.move(startPos)
        self._popup.setWindowOpacity(0)
        self._popup.show()
        # 重新展开时把滚动位置按默认展开逻辑重置：先回顶部，再滚到当前项
        current = self._tree.currentIndex()
        if current.isValid():
            self._tree.verticalScrollBar().setValue(0)
            self._tree.scrollTo(current)
        # Give the native popup window focus so the owner becomes inactive.
        self._popup.activateWindow()
        self._slideAnimation.setStartValue(startPos)
        self._slideAnimation.setEndValue(endPos)
        self._opacityAnimation.setStartValue(0)
        self._opacityAnimation.setEndValue(1)
        self._popupAnimation.start()
        (self._search if self._searchEnabled else self._tree).setFocus()
        self._refreshSearchIme()

    def _popupGeometry(self) -> tuple[QRect, bool]:
        """Geometry of the popup for the currently filtered rows, and its direction."""
        margins = self._popup.layout().contentsMargins()
        chromeHeight = margins.top() + margins.bottom() + 2 * self._popup.frameWidth()
        searchHeight = self._search.height() + self._popup.layout().spacing() if self._searchEnabled else 0
        desiredHeight = max(34, self._visibleRowsHeight()) + chromeHeight + searchHeight
        popupWidth = max(self.width(), 240)
        if self._autoWidth:
            popupWidth = max(popupWidth, self._autoContentWidth())
        screen = QApplication.screenAt(self.mapToGlobal(QPoint(0, 0))) or QApplication.primaryScreen()
        available = screen.availableGeometry()
        popupWidth = min(popupWidth, available.width())
        below = self.mapToGlobal(QPoint(0, self.height()))
        above = self.mapToGlobal(QPoint(0, 0))
        screenTop = available.top() + 8
        screenBottom = available.bottom() - 8
        spaceBelow = max(0, screenBottom - below.y() + 1)
        spaceAbove = max(0, above.y() - screenTop)
        opensAbove = desiredHeight > spaceBelow and spaceAbove > spaceBelow
        popupHeight = min(desiredHeight, max(1, spaceAbove if opensAbove else spaceBelow))
        y = above.y() - popupHeight if opensAbove else below.y()
        y = max(screenTop, min(y, screenBottom - popupHeight + 1))
        x = max(available.left(), min(below.x(), available.right() - popupWidth + 1))
        return QRect(x, y, popupWidth, popupHeight), opensAbove

    def _repositionPopup(self):
        """Keep the open popup sized to the currently filtered rows.

        ``showPopup`` is not called again when the search text changes, so without this
        the popup keeps the height computed for the previous filter state (e.g. the
        single-row "no matching items" height after the search is cleared).
        """
        if self._popup is None or not self._popup.isVisible():
            return
        # A running open animation would fight over the popup position.
        if (self._popupAnimation is not None
                and self._popupAnimation.state() == QAbstractAnimation.State.Running):
            self._popupAnimation.stop()
            self._popup.setWindowOpacity(1)
        # Settle the now-hidden/shown children before measuring, otherwise the old
        # layout minimum can clamp the new height.
        self._popup.layout().activate()
        rect, _ = self._popupGeometry()
        if self._popup.geometry() != rect:
            self._popup.setGeometry(rect)

    def _visibleRowsHeight(self) -> int:
        count = 0

        def measure(parent: QModelIndex = QModelIndex()) -> int:
            nonlocal count
            height = 0
            for row in range(self._viewModel.rowCount(parent)):
                if self._tree.isRowHidden(row, parent):
                    continue
                if 0 <= self._maxVisibleItems <= count:
                    break
                index = self._viewModel.index(row, 0, parent)
                height += max(1, self._tree.sizeHintForIndex(index).height())
                count += 1
                if self._tree.isExpanded(index):
                    height += measure(index)
            return height

        return measure()

    def hidePopup(self):
        if self._popup is not None:
            self._popup.hide()
        self._clearSearchState()

    def _togglePopup(self):
        if self._popup is not None and self._popup.isVisible():
            self.hidePopup()
            return
        # 点击按钮本身时，Qt.Popup 可能先因“点击外部”自动关闭，然后 clicked
        # 才到达按钮；这时不要再展开一次，否则会表现为“点一下关不上”。
        if time.monotonic() - self._popupClosedAt < 0.25:
            self._popupClosedAt = 0.0
            return
        self.showPopup()

    def _onTreeClicked(self, index: QModelIndex):
        if self._consumeBranchClick():
            return
        if not index.isValid() or self._viewModel.hasChildren(index) or not (self._viewModel.flags(index) & Qt.ItemFlag.ItemIsEnabled):
            return
        sourceIndex = self._viewModel.mapToSource(index.siblingAtColumn(0))
        self.setCurrentModelIndex(sourceIndex)
        self.activated.emit(sourceIndex)
        self.hidePopup()

    def _consumeBranchClick(self) -> bool:
        wasBranch = self._branchPress
        self._branchPress = False
        return wasBranch

    def eventFilter(self, obj, event):
        if obj is self._search and event.type() == QEvent.Type.KeyPress:
            if event.key() == Qt.Key.Key_Escape:
                self.hidePopup()
                self.setFocus()
                return True
            if event.key() in (Qt.Key.Key_Down, Qt.Key.Key_Up, Qt.Key.Key_Return, Qt.Key.Key_Enter):
                if self._tree.isVisible():
                    self._tree.setFocus()
                return True
        if obj is self._popup and event.type() == QEvent.Type.Hide:
            self._popupAnimation.stop()
            self._popup.setWindowOpacity(1)
            self._popupClosedAt = time.monotonic()
            # 包括点击外部导致的自动隐藏
            self._clearSearchState()
        if self._tree is not None and obj is self._tree.viewport() and event.type() == QEvent.Type.MouseButtonPress:
            self._branchPress = False
            index = self._tree.indexAt(event.pos())
            if index.isValid() and self._viewModel.hasChildren(index):
                depth = 0
                parent = index.parent()
                while parent.isValid():
                    depth += 1
                    parent = parent.parent()
                arrowLeft = depth * self._tree.indentation() + 20
                self._branchPress = arrowLeft < event.pos().x() < arrowLeft + 10
        return super().eventFilter(obj, event)

    def _refreshSearchIme(self, *_):
        """Windows 下 Qt.Popup 不会主动分配 IME 上下文，重新激活一次窗口来刷新。"""
        search = getattr(self, "_search", None)
        if search is None:
            return
        try:
            search.activateWindow()
            QApplication.inputMethod().update(Qt.InputMethodQuery.ImQueryAll)
        except RuntimeError:
            pass

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() == QEvent.Type.LanguageChange and self._search is not None:
            self._search.setPlaceholderText(self.tr("Search items"))
            self._search.setAccessibleName(self.tr("Search items"))
            self._emptySearch.setText(self.tr("No matching items"))

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(self.width() - 22, self.height() / 2 - 5, 10, 10)
        if isDarkTheme():
            FIF.ARROW_DOWN.render(painter, rect)
        else:
            FIF.ARROW_DOWN.render(painter, rect, fill="#646464")


class MultiSelectionTreeComboBox(TreeComboBox):
    """Hierarchical multi-select combo box with removable selection chips.

    Only leaf nodes are returned as selections. Parent checkboxes select or
    clear all descendant leaves without selecting the parent itself. Displayed
    labels use leaf names; model indexes keep duplicate names distinct.
    """

    selectionChanged = Signal(list)
    selectedTextChanged = Signal(list)

    def __init__(self, parent=None):
        self._selected: list[QPersistentModelIndex] = []
        self._lastSelectedTexts: list[str] = []
        self._updatingChecks = False
        self._chipsMode = True
        self._chipsScrollArea: QScrollArea | None = None
        self._parentCheckPress = False
        super().__init__(parent)
        self.setMinimumWidth(260)
        # chips 模式才需要 36px 的高度；关闭 chips 后交给内容决定，避免比普通 ComboBox 高
        self.setMinimumHeight(36 if self._chipsMode else 0)

    def _createViewModel(self):
        return _MultiLeafModel(self)

    def setModel(self, model: QAbstractItemModel):
        self._selected.clear()
        super().setModel(model)

    def addItem(self, text: str, parent: QModelIndex = QModelIndex(), userData=None,
                icon: QIcon | None = None) -> QModelIndex:
        index = super().addItem(text, parent, userData, icon)
        if parent.isValid():
            parentItem = self._model.itemFromIndex(parent)
            parentItem.setCheckable(False)
            parentItem.setData(None, Qt.ItemDataRole.CheckStateRole)
        self._model.itemFromIndex(index).setCheckable(True)
        return index

    def _onModelReset(self):
        self._selected.clear()
        self._refreshDisplay()
        self.selectionChanged.emit([])
        self.selectedTextChanged.emit([])

    def _onRowsRemoved(self, parent, *_):
        before = len(self._selected)
        self._selected = [index for index in self._selected if index.isValid() and not self._model.hasChildren(QModelIndex(index))]
        self._refreshDisplay()
        if len(self._selected) != before:
            self._emitSelectionChanged()
        self._notifyParentChecks(parent)

    def _onRowsInserted(self, parent, *args):
        super()._onRowsInserted(parent, *args)
        selected = self.selectedIndexes()
        if len(selected) != len(self._selected):
            self.setSelectedIndexes(selected)
        self._notifyParentChecks(parent)

    def _onModelDataChanged(self, *_):
        if self._updatingChecks:
            return
        oldTexts = self._lastSelectedTexts
        self._refreshDisplay()
        if oldTexts != self._lastSelectedTexts:
            self.selectedTextChanged.emit(self._lastSelectedTexts)

    def selectedIndexes(self) -> list[QModelIndex]:
        return [QModelIndex(index) for index in self._selected if index.isValid() and not self._model.hasChildren(QModelIndex(index))]

    def selectedTexts(self) -> list[str]:
        return [str(index.data(Qt.ItemDataRole.DisplayRole) or "") for index in self.selectedIndexes()]

    def selectedData(self, role: int = Qt.ItemDataRole.UserRole) -> list:
        return [index.data(role) for index in self._selected if index.isValid()]

    def setSelectedIndexes(self, indexes: Iterable[QModelIndex]):
        oldSelected = self.selectedIndexes()
        selected = []
        for index in indexes:
            if index.isValid() and (index.model() is not self._model or index.column() != 0):
                raise ValueError("all indexes must be in column 0 of this combo box's model")
            if index.isValid() and self._model.hasChildren(index):
                raise ValueError("only leaf nodes can be selected")
            if index.isValid():
                persistent = QPersistentModelIndex(index)
                if persistent not in selected:
                    selected.append(persistent)
        if selected == self._selected:
            return
        self._selected = selected
        self._syncCheckStates()
        self._refreshDisplay()
        for index in set(oldSelected + self.selectedIndexes()):
            self._notifyParentChecks(index.parent())
        self._emitSelectionChanged()

    def _leafDescendants(self, parent: QModelIndex) -> list[QModelIndex]:
        leaves = []
        for row in range(self._model.rowCount(parent)):
            index = self._model.index(row, 0, parent)
            if self._model.hasChildren(index):
                leaves.extend(self._leafDescendants(index))
            elif self._model.flags(index) & Qt.ItemFlag.ItemIsEnabled:
                leaves.append(index)
        return leaves

    def _setDescendantsSelected(self, parent: QModelIndex, checked: bool):
        leaves = self._leafDescendants(parent)
        selected = self.selectedIndexes()
        if checked:
            selected.extend(index for index in leaves if index not in selected)
        else:
            selected = [index for index in selected if index not in leaves]
        self.setSelectedIndexes(selected)

    def _notifyParentChecks(self, parent: QModelIndex):
        while parent.isValid():
            index = self._viewModel.mapFromSource(parent)
            self._viewModel.dataChanged.emit(index, index, [Qt.ItemDataRole.CheckStateRole])
            parent = parent.parent()

    def clearSelection(self):
        self.setSelectedIndexes([])

    def setChipsMode(self, enabled: bool = True):
        self._chipsMode = enabled
        self.setMinimumHeight(36 if enabled else 0)
        self._refreshDisplay()

    def isChipsMode(self) -> bool:
        return self._chipsMode

    def _createPopup(self):
        super()._createPopup()
        self._tree.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self._tree.setExpandsOnDoubleClick(False)
        self._tree.installEventFilter(self)

    def _syncCheckStates(self):
        if not isinstance(self._model, QStandardItemModel):
            return

        selected = self.selectedIndexes()
        def update(parent: QModelIndex = QModelIndex()):
            for row in range(self._model.rowCount(parent)):
                index = self._model.index(row, 0, parent)
                item = self._model.itemFromIndex(index)
                if item.isCheckable():
                    state = Qt.CheckState.Checked if index in selected else Qt.CheckState.Unchecked
                    if item.checkState() != state:
                        item.setCheckState(state)
                update(index)
        self._updatingChecks = True
        try:
            update()
        finally:
            self._updatingChecks = False

    def _onTreeClicked(self, index: QModelIndex):
        if self._consumeBranchClick():
            self._parentCheckPress = False
            return
        if not index.isValid() or not (self._viewModel.flags(index) & Qt.ItemFlag.ItemIsEnabled):
            self._parentCheckPress = False
            return
        if self._viewModel.hasChildren(index):
            if self._parentCheckPress:
                checked = self._viewModel.data(index, Qt.ItemDataRole.CheckStateRole) == Qt.CheckState.Checked
                self._setDescendantsSelected(self._viewModel.mapToSource(index), not checked)
            self._parentCheckPress = False
            return
        index = self._viewModel.mapToSource(index.siblingAtColumn(0))
        selected = self.selectedIndexes()
        if index in selected:
            selected.remove(index)
        else:
            selected.append(index)
        self.setSelectedIndexes(selected)

    def _emitSelectionChanged(self):
        self.selectionChanged.emit(self.selectedIndexes())
        self.selectedTextChanged.emit(self.selectedTexts())

    def _refreshDisplay(self, *_):
        self._applySearch()
        self._selected = [index for index in self._selected if index.isValid() and not self._model.hasChildren(QModelIndex(index))]
        texts = self.selectedTexts()
        self._lastSelectedTexts = texts
        hasSelection = bool(texts)
        self.setText("" if hasSelection and self._chipsMode else ", ".join(texts) if hasSelection else self._placeholderText)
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
        for index in self.selectedIndexes():
            chip = SubClip(str(index.data(Qt.ItemDataRole.DisplayRole) or ""), self._chipsContainer)
            chip.setFixedHeight(26)
            persistent = QPersistentModelIndex(index)
            chip.closed.connect(lambda _text, key=persistent: self._removeChip(key))
            self._chipsLayout.addWidget(chip)
        self._chipsLayout.addStretch()
        self._chipsContainer.updateGeometry()
        self._chipsScrollArea.show()

    def _createChipsContainer(self):
        self._chipsScrollArea = QScrollArea(self)
        self._chipsScrollArea.setFrameShape(QFrame.Shape.NoFrame)
        self._chipsScrollArea.setWidgetResizable(True)
        self._chipsScrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._chipsScrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._chipsScrollArea.setStyleSheet("background: transparent; border: none;")
        self._chipsScrollArea.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self._chipsContainer = QWidget()
        self._chipsContainer.setStyleSheet("background: transparent;")
        self._chipsLayout = QHBoxLayout(self._chipsContainer)
        self._chipsLayout.setContentsMargins(2, 0, 2, 0)
        self._chipsLayout.setSpacing(4)
        self._chipsScrollArea.setWidget(self._chipsContainer)
        self._chipsScrollArea.viewport().installEventFilter(self)
        self._chipsContainer.installEventFilter(self)
        self._positionChips()

    def _positionChips(self):
        if self._chipsScrollArea is not None:
            self._chipsScrollArea.setGeometry(8, 0, max(0, self.width() - 37), self.height())

    def _removeChip(self, index: QPersistentModelIndex):
        self.setSelectedIndexes([i for i in self.selectedIndexes() if i != QModelIndex(index)])

    def eventFilter(self, obj, event):
        if self._tree is not None and obj is self._tree.viewport() and event.type() == QEvent.Type.MouseButtonPress:
            index = self._tree.indexAt(event.pos())
            self._parentCheckPress = False
            if index.isValid() and self._viewModel.hasChildren(index):
                rowRect = self._tree.visualRect(index)
                checkRect = QRect(rowRect.x() + 23, rowRect.center().y() - 9, 19, 19)
                self._parentCheckPress = checkRect.contains(event.pos())
        if self._tree is not None and obj is self._tree and event.type() == QEvent.Type.KeyPress and event.key() == Qt.Key.Key_Space:
            index = self._tree.currentIndex()
            if index.isValid() and self._viewModel.hasChildren(index):
                checked = self._viewModel.data(index, Qt.ItemDataRole.CheckStateRole) == Qt.CheckState.Checked
                self._setDescendantsSelected(self._viewModel.mapToSource(index), not checked)
                return True
        if obj in (getattr(self, "_chipsContainer", None), getattr(self._chipsScrollArea, "viewport", lambda: None)()):
            if event.type() == QEvent.Type.MouseButtonRelease:
                self._togglePopup()
                return True
        return super().eventFilter(obj, event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._positionChips()
