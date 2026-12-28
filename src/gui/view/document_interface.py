# coding:utf-8
import logging
import re
import sys
from dataclasses import dataclass
from datetime import datetime, date, timedelta
from pathlib import Path

from PySide6.QtCore import Qt, Signal, QTimer, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QHBoxLayout, QStackedWidget, QButtonGroup, QApplication,
                               QFormLayout, QSizePolicy)

from qfluentwidgets import (ScrollArea, ComboBox, TextEdit, Pivot, IndeterminateProgressRing, ToggleToolButton,
                            FluentIcon, CardWidget, InfoBar, InfoBarPosition, SplitToolButton, RoundMenu, Action,
                            PrimarySplitPushButton, SplitPushButton, PushButton, PopupTeachingTip, InfoBarIcon,
                            TeachingTipTailPosition, TeachingTip, TeachingTipView, ToolButton, TransparentToolButton,
                            FlyoutViewBase, BodyLabel, PrimaryPushButton, SubtitleLabel, TitleLabel, LargeTitleLabel,
                            FluentStyleSheet, TransparentPushButton, CheckBox, FlowLayout, HyperlinkButton, toggleTheme,
                            ToolTipFilter, TextBrowser)

from src import __version__
from src.gui.common.config import paramConfig, VERSION, RELEASE_URL, CHANGELOG_URL
from src.gui.common.globals import GlobalSignal, globalSignal
from src.gui.common.signal_bus import signalBus
from src.gui.common.style_sheet import StyleSheet

logger = logging.getLogger(__name__)


class DocumentInterface(ScrollArea):
    """ Document interface """

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        self.mainLayout = QVBoxLayout(self)
        self.container = QWidget(self)

        self.textBrowser = TextBrowser(self.container)
        basePath = Path(__file__).resolve().parent.parent.parent.parent
        self.textBrowser.setSource(QUrl.fromLocalFile(str(basePath / 'docs/CLI.md')))

        # self.setStyleSheet("border: 2px solid red;")

        self.__initWidget()

    def __initWidget(self):
        self.container.setObjectName('view')
        self.setObjectName('documentInterface')
        # StyleSheet.DOCUMENT_INTERFACE.apply(self)
        StyleSheet.HOME_INTERFACE.apply(self)

        self.setWidget(self.container)
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        # initialize layout
        self.__initLayout()
        self.__connectSignalToSlot()

    def __initLayout(self):
        # self.setStyleSheet("border: 2px solid red;")

        # self.topLayout.addWidget(self.banner, 1)
        # # self.topLayout.addStretch()
        # self.topLayout.addWidget(self.toolbarWidget)
        #
        # self.middleLayout.addWidget(self.contentWidget, 16)
        # self.middleLayout.addSpacing(6)
        # self.middleLayout.addWidget(self.basicSettingWidget, 5)
        # self.middleLayout.setContentsMargins(6, 0, 0, 0)
        #
        self.mainLayout.addWidget(self.textBrowser)
        # self.mainLayout.addSpacing(10)
        # self.mainLayout.addLayout(self.middleLayout, 1)
        # self.mainLayout.addWidget(self.bottomWidget)
        # self.mainLayout.setContentsMargins(36, 18, 16, 8)
        self.mainLayout.setSpacing(0)

    def __connectSignalToSlot(self):
        pass
