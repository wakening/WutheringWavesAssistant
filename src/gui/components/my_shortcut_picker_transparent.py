"""Transparent variant of ``my_shortcut_picker`` (no card background).

A drop-in replacement for :class:`~.my_shortcut_picker.MyShortcutPicker` that is a plain
``QWidget`` instead of a ``CardWidget``: it paints no card / rounded background at all, so
the parent container (or the page behind it) shows through. Signals, shortcut editor,
mouse / keyboard handling and key caps are identical to the original, which is left
untouched.

用法::

    from ..components.my_shortcut_picker_transparent import (
        TransparentShortcutPicker, MyShortcutPicker)

    self.picker = TransparentShortcutPicker('Ctrl+Shift+A', self.tr('Some action'), self)
"""

from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QColor, QKeySequence, QPainter
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QSizePolicy, QWidget
from qfluentwidgets import isDarkTheme, qconfig, themeColor

from .my_shortcut_picker import _KeyCap, _KeyCaps, _sequence, _tokens

# Defaults used by the original picker: 36 px caps with a 15 px font and a 5 px corner
# radius. A cap is as wide as its text plus ``_DEFAULT_CAP_PADDING``, but never narrower
# than ``_DEFAULT_CAP_MIN_WIDTH``.
_DEFAULT_CAP_HEIGHT = 36
_DEFAULT_CAP_FONT_SIZE = 15
_DEFAULT_CAP_PADDING = 20
_DEFAULT_CAP_MIN_WIDTH = 120
_DEFAULT_CAP_RADIUS = 5


class _SizedKeyCap(_KeyCap):
    """``_KeyCap`` whose corner radius can be changed at runtime.

    The base widget hard-codes ``drawRoundedRect(..., 5, 5)`` and paints both the cap and
    its text in one ``paintEvent``, so the whole painter body is repeated here with the
    radius taken from ``self.radius`` instead of a literal. Geometry, font and theming are
    inherited unchanged.
    """

    def __init__(self, text, fontSize, height, parent, radius=_DEFAULT_CAP_RADIUS):
        super().__init__(text, fontSize, height, parent)
        self.radius = float(radius)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        if not self.isEnabled():
            painter.setOpacity(.4)
        painter.setPen(Qt.NoPen)
        painter.setBrush(themeColor())
        # A radius above half the cap height would deform the shape.
        radius = min(self.radius, self.height() / 2)
        painter.drawRoundedRect(QRectF(self.rect()).adjusted(.5, .5, -.5, -.5),
                                radius, radius)
        painter.setPen(QColor('black' if isDarkTheme() else 'white'))
        painter.setFont(self.font())
        painter.drawText(self.rect(), Qt.AlignCenter, self.text)


class _SizedKeyCaps(_KeyCaps):
    """``_KeyCaps`` with caller-controlled cap height, font, padding and minimum width.

    The base class hard-codes 36 px caps (56 px for the dialog preview) and a fixed
    "text + 20 px, at least 120 px" width formula. ``_KeyCap`` fixes its own size when
    constructed, so changing any of these metrics means rebuilding the caps.
    """

    def __init__(self, parent=None, height=_DEFAULT_CAP_HEIGHT,
                 fontSize=_DEFAULT_CAP_FONT_SIZE, padding=_DEFAULT_CAP_PADDING,
                 minWidth=_DEFAULT_CAP_MIN_WIDTH, radius=_DEFAULT_CAP_RADIUS):
        super().__init__(parent, large=False)
        self._capHeight = max(1, int(height))
        self._capFontSize = max(1, int(fontSize))
        self._capPadding = max(0, int(padding))
        self._capMinWidth = max(0, int(minWidth))
        self._capRadius = max(0.0, float(radius))

    def setRadius(self, radius):
        """Apply a new corner radius to the current caps (no rebuild needed)."""
        self._capRadius = max(0.0, float(radius))
        for i in range(self.row.count()):
            cap = self.row.itemAt(i).widget()
            if isinstance(cap, _SizedKeyCap):
                cap.radius = self._capRadius
                cap.update()

    def setSequence(self, sequence):
        while self.row.count():
            widget = self.row.takeAt(0).widget()
            widget.hide()
            widget.deleteLater()
        for text in _tokens(sequence):
            cap = _SizedKeyCap(text, self._capFontSize, self._capHeight, self,
                               self._capRadius)
            # Same elastic rule as the base widget (text + padding, at least the cap
            # height), but with the padding / floor made configurable.
            width = max(self._capHeight, self._capMinWidth,
                        cap.fontMetrics().horizontalAdvance(text) + self._capPadding)
            cap.setFixedWidth(width)
            self.row.addWidget(cap)
        self.row.invalidate()
        self.updateGeometry()
        self.setAccessibleName(sequence.toString(QKeySequence.NativeText) or self.tr('Not set'))


class TransparentShortcutPicker(QWidget):
    """Display and capture one Qt key combination, including modifier-only keys.

    Clicking anywhere on the widget opens a masked editor. Only Save commits its draft;
    Reset restores ``defaultKeySequence`` in the draft, and Cancel discards it.
    Escape cancels by default; disable ``escapeCancelsCapture`` to record Escape.
    This widget neither registers a shortcut nor captures OS-reserved combinations.

    Unlike the CardWidget-based picker it has no background, border radius or press
    animation: it stays fully transparent and only its label / key caps are visible.
    """

    clicked = Signal()
    keySequenceChanged = Signal(QKeySequence)
    keySequenceSelected = Signal(QKeySequence)
    editingFinished = Signal()
    editingCanceled = Signal()

    def __init__(self, keySequence='Ctrl+Shift+A', text='', parent=None):
        if isinstance(keySequence, QWidget) and parent is None:
            parent, keySequence = keySequence, 'Ctrl+Shift+A'
        super().__init__(parent)
        # A plain QWidget paints nothing by itself; make sure a stylesheet cannot
        # paint a background either, so the widget stays transparent.
        self.setAttribute(Qt.WA_StyledBackground, False)
        self.setAutoFillBackground(False)
        self._mouseClickPending = False
        self._clickEnabled = True
        self._borderRadius = 0
        self.isPressed = False
        # self.setFixedHeight(60)
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.StrongFocus)
        self.clicked.connect(self.showEditor)

        self._sequence = _sequence(keySequence)
        self._defaultSequence = QKeySequence(self._sequence)

        self._dialog = None
        self._dialogTitle = self.tr('Activate shortcut')
        self._dialogDescription = self.tr('Press a key combination to change this shortcut')
        self._escapeCancelsCapture = True
        self._keyCapHeight = _DEFAULT_CAP_HEIGHT
        self._keyCapFontSize = _DEFAULT_CAP_FONT_SIZE
        self._keyCapPadding = _DEFAULT_CAP_PADDING
        self._keyCapMinWidth = _DEFAULT_CAP_MIN_WIDTH
        self._capRadius = float(_DEFAULT_CAP_RADIUS)

        self.keyCaps = _SizedKeyCaps(self, self._keyCapHeight, self._keyCapFontSize,
                                     self._keyCapPadding, self._keyCapMinWidth,
                                     self._capRadius)
        self.keyCaps.setAttribute(Qt.WA_TransparentForMouseEvents)

        self.textLabel = QLabel(text, self)

        row = QHBoxLayout(self)
        row.setContentsMargins(12, 8, 12, 8)
        row.setSpacing(6)
        row.addWidget(self.textLabel)
        row.addWidget(self.keyCaps)

        self.keyCaps.setSequence(self._sequence)
        self._updateAccessibleName()
        qconfig.themeChangedFinished.connect(self.update)

    def keySequence(self):
        return QKeySequence(self._sequence)

    def setKeySequence(self, keySequence):
        sequence = _sequence(keySequence)
        if sequence == self._sequence:
            return
        self._sequence = sequence
        self.keyCaps.setSequence(sequence)
        self._updateAccessibleName()
        self.updateGeometry()
        self.keySequenceChanged.emit(QKeySequence(sequence))

    def defaultKeySequence(self):
        return QKeySequence(self._defaultSequence)

    def setDefaultKeySequence(self, keySequence):
        self._defaultSequence = _sequence(keySequence)

    def reset(self):
        self.setKeySequence(self._defaultSequence)

    def clear(self):
        self.setKeySequence(QKeySequence())

    def setDialogTitle(self, title):
        self._dialogTitle = str(title)

    def dialogTitle(self):
        return self._dialogTitle

    def setDialogDescription(self, description):
        self._dialogDescription = str(description)

    def dialogDescription(self):
        return self._dialogDescription

    def setEscapeCancelsCapture(self, enabled):
        self._escapeCancelsCapture = bool(enabled)

    def isEscapeCancelsCapture(self):
        return self._escapeCancelsCapture

    def isEditing(self):
        return self._dialog is not None

    # ---- CardWidget-compatible surface (kept so subclasses/callers keep working) ----

    def setClickEnabled(self, enabled):
        self._clickEnabled = bool(enabled)

    def isClickEnabled(self):
        return self._clickEnabled

    def setBorderRadius(self, radius):
        # No background is drawn, so the radius is only remembered for compatibility.
        self._borderRadius = max(0, int(radius))

    def borderRadius(self):
        return self._borderRadius

    # -------------------------------------------------------------------------------

    def setKeyCapHeight(self, height, fontSize=None):
        """Set the drawn key-cap height (and optionally the font size).

        Only the caps are rebuilt: the picker layout, signals and behavior are untouched.
        ``fontSize`` defaults to the original 36 px -> 15 px proportion.
        """
        height = max(8, int(height))
        if fontSize is None:
            fontSize = max(9, round(height * _DEFAULT_CAP_FONT_SIZE / _DEFAULT_CAP_HEIGHT))
        fontSize = max(1, int(fontSize))
        if (height, fontSize) == (self._keyCapHeight, self._keyCapFontSize):
            return
        self._keyCapHeight = height
        self._keyCapFontSize = fontSize
        self._rebuildKeyCaps()

    def keyCapHeight(self):
        return self._keyCapHeight

    def keyCapFontSize(self):
        return self._keyCapFontSize

    def setKeyCapPadding(self, padding):
        """Set the horizontal padding added to each cap's text width (default 20)."""
        padding = max(0, int(padding))
        if padding == self._keyCapPadding:
            return
        self._keyCapPadding = padding
        self._rebuildKeyCaps()

    def keyCapPadding(self):
        return self._keyCapPadding

    def setKeyCapMinWidth(self, width):
        """Set the minimum cap width; caps stay elastic above it (default 120)."""
        width = max(0, int(width))
        if width == self._keyCapMinWidth:
            return
        self._keyCapMinWidth = width
        self._rebuildKeyCaps()

    def keyCapMinWidth(self):
        return self._keyCapMinWidth

    def setKeyCapRadius(self, radius):
        """Set the corner radius of the drawn key caps (default 5, ``0`` = square).

        Only paint is affected: the caps are not rebuilt, so geometry and layout stay as
        they are.
        """
        radius = max(0.0, float(radius))
        if radius == self._capRadius:
            return
        self._capRadius = radius
        self.keyCaps.setRadius(radius)

    def keyCapRadius(self):
        return self._capRadius

    def _rebuildKeyCaps(self):
        old = self.keyCaps
        keyCaps = _SizedKeyCaps(self, self._keyCapHeight, self._keyCapFontSize,
                                self._keyCapPadding, self._keyCapMinWidth,
                                self._capRadius)
        keyCaps.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.layout().replaceWidget(old, keyCaps)
        old.hide()
        old.deleteLater()
        self.keyCaps = keyCaps
        keyCaps.setSequence(self._sequence)
        self.updateGeometry()

    def showEditor(self):
        if not self.isEnabled() or not self.isVisible():
            return
        if self._dialog is not None:
            self._dialog.raise_()
            self._dialog.activateWindow()
            return
        # Lazy import avoids the dialog_box -> widgets -> dialog_box import cycle.
        from .widgets._shortcut_picker_dialog import _ShortcutPickerDialog
        dialog = _ShortcutPickerDialog(self, self.window())
        self._dialog = dialog
        dialog.finished.connect(self._finishEditing)
        dialog.finished.connect(dialog.deleteLater)
        self.destroyed.connect(dialog.reject)
        dialog.open()

    def cancelEditing(self):
        if self._dialog is not None:
            self._dialog.reject()

    def _finishEditing(self, result):
        dialog = self._dialog
        if dialog is None:
            return
        self._dialog = None
        selected = QKeySequence(dialog.sequence)
        if result == QDialog.Accepted:
            self.setKeySequence(selected)
            self.keySequenceSelected.emit(QKeySequence(selected))
            self.editingFinished.emit()
        else:
            self.editingCanceled.emit()
        if self.isVisible() and self.isEnabled():
            self.setFocus(Qt.OtherFocusReason)

    def _updateAccessibleName(self):
        self.setAccessibleName(self.tr('Shortcut') + ': ' +
                               (self._sequence.toString(QKeySequence.NativeText) or self.tr('Not set')))

    def hideEvent(self, event):
        self._mouseClickPending = False
        self.cancelEditing()
        super().hideEvent(event)

    def changeEvent(self, event):
        if not self.isEnabled():
            self._mouseClickPending = False
            self.cancelEditing()
        super().changeEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self.isEnabled() and self.isClickEnabled():
            self._mouseClickPending = True
            self.isPressed = True
            self.setFocus(Qt.MouseFocusReason)
            event.accept()
        else:
            event.ignore()

    def mouseReleaseEvent(self, event):
        if event.button() != Qt.LeftButton:
            event.ignore()
            return
        activate = (self._mouseClickPending and self.isEnabled() and self.isClickEnabled()
                    and self.rect().contains(event.position().toPoint()))
        self._mouseClickPending = False
        self.isPressed = False
        if activate:
            self.clicked.emit()
        event.accept()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space):
            if not event.isAutoRepeat() and self.isEnabled() and self.isClickEnabled():
                self.showEditor()
            event.accept()
        else:
            super().keyPressEvent(event)


# Drop-in alias, so existing imports only need to change the module name.
MyShortcutPicker = TransparentShortcutPicker
