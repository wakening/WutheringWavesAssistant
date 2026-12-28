# coding: utf-8
import logging
import re
import sys
import time
from pathlib import Path
from typing import List
from PySide6.QtCore import Qt, Signal, QEasingCurve, QUrl, QSize, QTimer, QObject
from PySide6.QtGui import QIcon, QDesktopServices, QAction
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply
from PySide6.QtWidgets import QApplication, QHBoxLayout, QFrame, QWidget, QSystemTrayIcon

from qfluentwidgets import (NavigationAvatarWidget, NavigationItemPosition, MessageBox, FluentWindow,
                            SplashScreen, SystemThemeListener, isDarkTheme, InfoBarPosition, InfoBar,
                            FluentIcon as FIF, SystemTrayMenu, Action)

from src.gui.view.document_interface import DocumentInterface
from src.gui.view.notice_interface import NoticeInterface
from src.gui.view.gallery_interface import GalleryInterface
from src.gui.view.home_interface import HomeV2Interface
from src.gui.view.param_interface import ParamInterface
from src.gui.view.setting_interface import SettingInterface
from src.gui.view.terminal_interface import TerminalInterface
from src.gui.common.config import ZH_SUPPORT_URL, EN_SUPPORT_URL, cfg, VERSION, VERSION_URLS
from src.gui.common.globals import globalSignal
from src.gui.common.icon import Icon
from src.gui.common.signal_bus import signalBus
from src.gui.common.translator import Translator
from src.gui.common import resource  # noqa: F401
from src.gui.common.version_control import RemoteVersion

logger = logging.getLogger(__name__)


class SystemTrayIcon(QSystemTrayIcon):

    def __init__(self, parent):
        super().__init__(parent=parent)
        self.parent = parent
        self.setIcon(parent.windowIcon())
        self.setToolTip(f'WWA {VERSION}')

        self.menu = SystemTrayMenu(parent=parent)
        self.menu.addActions([
            Action(self.tr('  Show Window  '), triggered=self.showNormal),
            Action(self.tr('  Open Folder  '), triggered=self.openExplorer),
            Action(self.tr('  Exit  '), triggered=self.onTrayQuit),
        ])
        self.setContextMenu(self.menu)
        # 点击显示主窗口
        self.activated.connect(self.onTrayActivated)

    def showNormal(self):
        self.parent.showNormal()
        self.parent.activateWindow()

    def openExplorer(self):
        path = Path(__file__).resolve().parent.parent.parent.parent
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))

    def onTrayActivated(self, reason: QSystemTrayIcon.ActivationReason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.showNormal()

    def onTrayQuit(self):
        self.parent.systemTrayQuit = True
        self.parent.close()
        QApplication.instance().quit()


class MainWindow(FluentWindow):

    remoteVersionFinishedSignal = Signal()

    def __init__(self):
        super().__init__()
        self.initWindow()

        # create system theme listener
        self.themeListener = SystemThemeListener(self)

        # self.setStyleSheet("border: 2px solid red;")

        # create sub interface
        self.homeInterface = HomeV2Interface(self)
        self.paramInterface = ParamInterface(self)
        # self.documentInterface = DocumentInterface(self)
        self.noticeInterface = NoticeInterface(self)
        self.terminalInterface = TerminalInterface(self)

        self.settingInterface = SettingInterface(self)

        # enable acrylic effect
        self.navigationInterface.setAcrylicEnabled(True)
        self.navigationInterface.setExpandWidth(180)  # 展开宽度

        self.connectSignalToSlot()

        # add items to navigation interface
        self.initNavigation()
        self.splashScreen.finish()
        # self.navigationInterface.expand(useAni=False)  # 启动即展开，无动画

        # start theme listener
        self.themeListener.start()

        self.remoteVersion = RemoteVersion(VERSION_URLS, self.remoteVersionFinishedSignal.emit, self)
        if cfg.checkUpdateAtStartUpV2.value is True:
            self.remoteVersion.request()

    def connectSignalToSlot(self):
        signalBus.micaEnableChanged.connect(self.setMicaEffectEnabled)
        signalBus.switchToSampleCard.connect(self.switchToSample)
        signalBus.supportSignal.connect(self.onSupport)
        signalBus.windowSizeChanged.connect(self.windowResize)
        self.remoteVersionFinishedSignal.connect(self.showUpdateVersion)
        globalSignal.taskInfoBarSignal.connect(self.showTaskInfoBar)
        globalSignal.sysExitSignal.connect(self.__onCloseEvent)

    def initNavigation(self):
        # add navigation items
        self.addSubInterface(self.homeInterface, FIF.HOME, self.tr('Home'))
        self.addSubInterface(self.paramInterface, Icon.PARAM, self.tr('Param'))
        self.navigationInterface.addSeparator()
        # self.addSubInterface(self.documentInterface, FIF.DOCUMENT, self.tr('Document'))
        self.addSubInterface(self.noticeInterface, FIF.MEGAPHONE, self.tr('Notice'))
        self.addSubInterface(self.terminalInterface, Icon.TERMINAL, self.tr('Terminal'))

        self.addSubInterface(
            self.settingInterface, FIF.SETTING, self.tr('Settings'), NavigationItemPosition.BOTTOM)

    def initWindow(self):
        self.windowResize()
        # self.resize(1280, 800)
        # self.resize(720, 720)
        # self.resize(960, 780)
        self.setMinimumWidth(700)
        # self.setWindowIcon(QIcon(':/gallery/images/logo.ico'))  # 不将图标编译进resource.py减小体积
        self.setWindowIcon(QIcon(str(Path(__file__).resolve().parent.parent / 'resource/images/logo.ico')))
        self.setWindowTitle(f'Wuthering Waves Assistant {VERSION}')

        self.quit = False  # 退出
        self.systemTrayQuit = False  # 从托盘菜单退出
        self.systemTrayIcon = SystemTrayIcon(self)
        self.systemTrayIcon.show()
        self.showHideMessageTime = None

        self.setMicaEffectEnabled(cfg.get(cfg.micaEnabled))

        # create splash screen
        self.splashScreen = SplashScreen(self.windowIcon(), self)
        self.splashScreen.setIconSize(QSize(106, 106))
        self.splashScreen.raise_()

        self.alignWindowToCenter()
        self.show()
        QApplication.processEvents()

    def alignWindowToCenter(self):
        desktop = QApplication.screens()[0].availableGeometry()
        w, h = desktop.width(), desktop.height()
        self.move(w // 2 - self.width() // 2, h // 2 - self.height() // 2)

    def onSupport(self):
        language = cfg.get(cfg.language).value
        if language.name() == "zh_CN":
            QDesktopServices.openUrl(QUrl(ZH_SUPPORT_URL))
        else:
            QDesktopServices.openUrl(QUrl(EN_SUPPORT_URL))

    def windowResize(self):
        windowSize = (1280, 800)
        # windowSize = cfg.get(cfg.windowSize)
        # if windowSize == "Default":
        #     windowSize = (1280, 800)
        #     # windowSize = (1080, 760)
        # else:
        #     window_wh = windowSize.split("x")
        #     windowSize = (int(window_wh[0]), int(window_wh[1]))
        self.resize(*windowSize)
        self.alignWindowToCenter()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        if hasattr(self, 'splashScreen'):
            self.splashScreen.resize(self.size())

    def closeEvent(self, e):
        if not self.quit and not self.systemTrayQuit and cfg.get(cfg.closeBehavior) == "Tray":
            e.ignore()
            self.hide()
            cur_time = time.monotonic()
            if self.showHideMessageTime is None or cur_time - self.showHideMessageTime > 1 * 60 * 60:
                self.showHideMessageTime = cur_time
                self.systemTrayIcon.showMessage(
                    "WWA",
                    self.tr("The application has been minimized to the system tray"),
                    self.windowIcon(),
                    3000
                )
            return

        globalSignal.closeMainWindowSignal.emit()
        self.themeListener.terminate()
        self.themeListener.deleteLater()
        self.systemTrayIcon.hide()  # 窗口关闭时隐藏托盘图标
        super().closeEvent(e)

    def __onCloseEvent(self, exit_code: int):
        self.quit = True
        self.close()
        sys.exit(exit_code)

    def _onThemeChangedFinished(self):
        super()._onThemeChangedFinished()

        # retry
        if self.isMicaEffectEnabled():
            QTimer.singleShot(100, lambda: self.windowEffect.setMicaEffect(self.winId(), isDarkTheme()))

    def switchToSample(self, routeKey, index):
        """ switch to sample """
        interfaces = self.findChildren(GalleryInterface)
        for w in interfaces:
            if w.objectName() == routeKey:
                self.stackedWidget.setCurrentWidget(w, False)
                w.scrollToCard(index)

    def showUpdateVersion(self):
        result = self.remoteVersion.checkVersion()
        if result is None:
            msg = self.tr(" * Failed to check for updates")
            signalBus.homeMessageSignal.emit(msg)
            self.setWindowTitle(self.windowTitle() + msg)
            return
        if result is False:
            logger.debug("无新版本需要更新")
            return
        if result is True:
            msg = self.tr(" * New version available {version}. Click Update in the top-right corner.").format(version=self.remoteVersion.version)
            signalBus.homeMessageSignal.emit(msg)
            msg = self.tr(" * New version available {version}").format(version=self.remoteVersion.version)
            self.setWindowTitle(self.windowTitle() + msg)
            # self.remoteVersion.showInfoBar(msg, 5000, self.homeInterface)
            signalBus.newVersionSignal.emit(self.remoteVersion.version)

    def showEvent(self, event):
        super().showEvent(event)
        # 以回调的方式获取窗口id，保证已初始化完成
        globalSignal.guiWinId.emit(self.winId())

    def showTaskInfoBar(self, title, content, duration):
        logger.debug(f"showTaskInfoBar title:{title}, content:{content}, duration:{duration}")
        if title in ["DailyTask", "EchoMergeProcessTask"]:
            name = {
                "DailyTask": self.tr("Daily Task"),
                "EchoMergeProcessTask": self.tr("Data Merge Task"),
            }
            status = {
                "finished": self.tr("Finished"),
                "failed": self.tr("Failed"),
            }
            self.systemTrayIcon.showMessage(
                "WWA",
                self.tr("{name} {status}").format(name=name.get(title, ""), status=status.get(content, "")),
                self.windowIcon(),
                duration
            )
        else:
            InfoBar.success(
                title=title,
                content=content,
                orient=Qt.Horizontal,
                isClosable=True,
                position=InfoBarPosition.BOTTOM_RIGHT,
                duration=duration,
                parent=InfoBar.desktopView()
            )