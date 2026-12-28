# coding:utf-8
import logging
import re
import sys
from dataclasses import dataclass
from datetime import datetime, date, timedelta

from PySide6.QtCore import Qt, Signal, QTimer, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QHBoxLayout, QStackedWidget, QButtonGroup, QApplication,
                               QFormLayout, QSizePolicy)
from packaging.version import Version

from qfluentwidgets import (ScrollArea, ComboBox, TextEdit, Pivot, IndeterminateProgressRing, ToggleToolButton,
                            FluentIcon, CardWidget, InfoBar, InfoBarPosition, SplitToolButton, RoundMenu, Action,
                            PrimarySplitPushButton, SplitPushButton, PushButton, PopupTeachingTip, InfoBarIcon,
                            TeachingTipTailPosition, TeachingTip, TeachingTipView, ToolButton, TransparentToolButton,
                            FlyoutViewBase, BodyLabel, PrimaryPushButton, SubtitleLabel, TitleLabel, LargeTitleLabel,
                            FluentStyleSheet, TransparentPushButton, CheckBox, FlowLayout, HyperlinkButton, toggleTheme,
                            ToolTipFilter)

from src import __version__
from src.core.i18n import Language
from src.gui.common.config import paramConfig, VERSION, RELEASE_URL, CHANGELOG_URL
from src.gui.common.globals import GlobalSignal, globalSignal
from src.gui.common.signal_bus import signalBus
from src.gui.view.home.daily import DailyWidget
from src.gui.common.style_sheet import StyleSheet
from src.gui.view.home.echo import EchoWidget
from src.gui.view.home.events import EventsWidget
from src.gui.view.home.explore import ExploreWidget

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class TimeRange:
    start: datetime
    end: datetime

    def contains(self, now: datetime | None = None) -> bool:
        now = now or datetime.now()
        return self.start <= now < self.end

    @classmethod
    def from_str(cls, start: str, end: str, fmt="%Y-%m-%d %H:%M"):
        return cls(
            datetime.strptime(start, fmt),
            datetime.strptime(end, fmt)
        )


class BannerWidget(QWidget):
    """ Banner widget """

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.setFixedHeight(76)

        self.mainLayout = QHBoxLayout(self)

        self.galleryLabel = QLabel(f'鸣潮\nWuthering Waves Assistant', self)
        self.galleryLabel.setObjectName('galleryLabel')
        self.galleryLabel.setWordWrap(True)

        self.mainLayout.setSpacing(0)
        self.mainLayout.addWidget(self.galleryLabel)
        self.mainLayout.setContentsMargins(0, 0, 0, 0)
        self.mainLayout.setAlignment(Qt.AlignTop)


class UpdateFlyoutView(FlyoutViewBase):

    closed = Signal()

    def __init__(self, version, new_version, parent=None):
        super().__init__(parent)

        self.version = version
        self.new_version = new_version

        self.mainLayout = QVBoxLayout(self)

        self.titleLayout = QHBoxLayout()
        if self.new_version:
            title = self.tr(r"{update} {version} -> <span style=\"color: red;\">{new_version}</span>").format(
                update=self.tr('New version available:'), version=self.version, new_version=self.new_version)
        else:
            title = self.tr(r"{update} {version}").format(update=self.tr('Up to date'), version=self.version)
        self.titleDownload = TransparentToolButton(FluentIcon.DOWNLOAD, self)
        self.titleDownload.installEventFilter(ToolTipFilter(self.titleDownload))
        self.titleDownload.setToolTip(self.tr('View Downloads'))
        self.titleLabel = QLabel(self.tr(title), self)

        # 更新日志
        self.changelogScrollArea = ScrollArea()
        self.changelogContainer = QWidget(self.changelogScrollArea)
        self.changelogLayout = QVBoxLayout(self.changelogContainer)
        self.changelogTitleLabel = QLabel(self.tr("Changelog:"), self.changelogContainer)
        # self.changelog = QLabel("略", self.changelogContainer)
        self.changelog = HyperlinkButton(CHANGELOG_URL, self.tr("View online"), self.changelogContainer)

        # git渠道
        self.channelLayout = QVBoxLayout()
        self.channelLabel = QLabel(self.tr("Select update channel: "), self)
        self.channelFlowlayout = FlowLayout()
        self.githubCheckBox = CheckBox(self.tr("GitHub"), self)
        self.githubCheckBox.installEventFilter(ToolTipFilter(self.githubCheckBox))
        self.githubCheckBox.setToolTip(self.tr("Primary Repository"))
        self.tencentCheckBox = CheckBox(self.tr("CN-Tencent"), self)
        self.tencentCheckBox.installEventFilter(ToolTipFilter(self.tencentCheckBox))
        self.tencentCheckBox.setToolTip(self.tr("China mirror"))
        self.atomGitCheckBox = CheckBox(self.tr("CN-AtomGit"), self)
        self.atomGitCheckBox.installEventFilter(ToolTipFilter(self.atomGitCheckBox))
        self.atomGitCheckBox.setToolTip(self.tr("China mirror"))

        self.buttonGroup = QButtonGroup(self)
        self.buttonGroup.addButton(self.githubCheckBox)
        self.buttonGroup.addButton(self.tencentCheckBox)
        self.buttonGroup.addButton(self.atomGitCheckBox)
        self.buttonGroup.setExclusive(True)

        self.channelTipLabel = QLabel(self.tr('For users in China, select the CN source for updates. Please report any issues you encounter.'), self, wordWrap=True)

        self.buttonLayout = QHBoxLayout()
        self.confirmButton = PrimaryPushButton(self.tr('Restart to update'), self)
        self.confirmButton.installEventFilter(ToolTipFilter(self.confirmButton))
        self.confirmButton.setToolTip(self.tr('Script restart required'))
        self.cancelButton = PushButton(self.tr('Cancel'), self)

        self.__initWidgets()

    def __initWidgets(self):
        self.setFixedWidth(350)
        self.titleLabel.setObjectName('titleLabel')
        # self.contentLabel.setObjectName('contentLabel')
        FluentStyleSheet.TEACHING_TIP.apply(self)

        self.__initLayout()
        self.__connectSignalToSlot()
        self.__loadConfig()

    def __initLayout(self):
        # self.setStyleSheet("border: 2px solid red;")

        self.titleLayout.addStretch()
        self.titleLayout.addWidget(self.titleDownload)
        self.titleLayout.addWidget(self.titleLabel)
        self.titleLayout.addStretch()
        self.titleLayout.setSpacing(2)
        self.titleLayout.setContentsMargins(0, 0, 0, 0)

        self.channelFlowlayout.addWidget(self.tencentCheckBox)
        self.channelFlowlayout.addWidget(self.atomGitCheckBox)
        self.channelLayout.addWidget(self.channelLabel)
        self.channelLayout.addWidget(self.githubCheckBox)
        self.channelLayout.addLayout(self.channelFlowlayout)

        self.changelogLayout.addWidget(self.changelogTitleLabel)
        self.changelogLayout.addWidget(self.changelog)
        # self.changelogLayout.setContentsMargins(5, 5, 5, 5)
        # self.changelogScrollArea.setMinimumHeight(0)
        self.changelogScrollArea.setMaximumHeight(66)
        self.changelogScrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        self.changelogScrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOn)

        self.confirmButton.setFixedWidth(140)
        self.cancelButton.setFixedWidth(140)
        self.buttonLayout.addWidget(self.confirmButton)
        self.buttonLayout.addWidget(self.cancelButton)

        self.mainLayout.setSpacing(12)
        self.mainLayout.setContentsMargins(20, 16, 20, 16)
        self.mainLayout.addLayout(self.titleLayout)
        self.mainLayout.addWidget(self.changelogScrollArea)
        self.mainLayout.addLayout(self.channelLayout)
        self.mainLayout.addWidget(self.channelTipLabel)
        self.mainLayout.addSpacing(10)
        self.mainLayout.addLayout(self.buttonLayout)

    def __connectSignalToSlot(self):
        self.titleDownload.clicked.connect(
            lambda: QDesktopServices.openUrl(QUrl(RELEASE_URL)))

        self.confirmButton.clicked.connect(self.__onConfirmButtonClicked)
        self.cancelButton.clicked.connect(self.closed)

        self.githubCheckBox.toggled.connect(
            lambda checked: self.__onRepoClicked(checked, "GitHub"))
        self.tencentCheckBox.toggled.connect(
            lambda checked: self.__onRepoClicked(checked, "Tencent"))
        self.atomGitCheckBox.toggled.connect(
            lambda checked: self.__onRepoClicked(checked, "AtomGit"))

        # 有新的信号来，旧的全部自己关闭，防止多个弹窗
        signalBus.newVersionSignal.connect(self.closed)
        globalSignal.closeMainWindowSignal.connect(self.closed)

    def __loadConfig(self):
        repo = paramConfig.get(paramConfig.repo)
        if repo == "GitHub":
            self.githubCheckBox.setChecked(True)
        elif repo == "Tencent":
            self.tencentCheckBox.setChecked(True)
        elif repo == "AtomGit":
            self.atomGitCheckBox.setChecked(True)
        else:
            self.tencentCheckBox.setChecked(True)

    def __onRepoClicked(self, checked: bool, repo: str):
        if not checked:
            return
        paramConfig.set(paramConfig.repo, repo)

    def __onConfirmButtonClicked(self):
        code = 0
        if self.githubCheckBox.isChecked():
            code = 101
        elif self.tencentCheckBox.isChecked():
            code = 102
        elif self.atomGitCheckBox.isChecked():
            code = 103
        logger.debug(f"exit code: {code}")
        self.closed.emit()
        # sys.exit(code)
        # QApplication.instance().exit(code)
        # QApplication.instance().exit(0)
        globalSignal.sysExitSignal.emit(code)

    def paintEvent(self, e):
        # 不绘制边框和背景
        pass


class ToolbarWidget(QWidget):
    """ Toolbar widget """

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        self.mainLayout = QHBoxLayout(self)

        self.themeButton = TransparentToolButton(FluentIcon.CONSTRACT, self)
        self.themeButton.installEventFilter(ToolTipFilter(self.themeButton))
        self.themeButton.setToolTip(self.tr('Toggle theme'))

        self.updateToolButton = TransparentToolButton(FluentIcon.RINGER, self)
        self.updateToolButton.installEventFilter(ToolTipFilter(self.updateToolButton))
        self.updateToolButton.setToolTip(self.tr('Version update'))
        self.newVersion = ""
        self.updateView = None

        self.__initWidget()

    def __initWidget(self):
        # initialize layout
        self.__initLayout()
        self.__connectSignalToSlot()

    def __initLayout(self):
        self.setObjectName('toolbar')
        self.mainLayout.addWidget(self.themeButton)
        self.mainLayout.addWidget(self.updateToolButton)
        self.mainLayout.setContentsMargins(0, 0, 0, 0)
        self.mainLayout.setAlignment(Qt.AlignTop)

    def __connectSignalToSlot(self):
        self.themeButton.clicked.connect(lambda: toggleTheme(True, True))
        self.updateToolButton.clicked.connect(self.showUpdateTeachingTip)
        signalBus.newVersionSignal.connect(self.__onNewVersion)

    def __onNewVersion(self, new_version: str):
        logger.debug(f"new_version: {new_version}")
        self.newVersion = new_version
        self.updateToolButton.click()

    def showUpdateTeachingTip(self):
        view = UpdateFlyoutView(VERSION, self.newVersion)

        w = PopupTeachingTip.make(
            target=self.updateToolButton,
            view=view,
            duration=-1,
            tailPosition=TeachingTipTailPosition.RIGHT_TOP,
            parent=self
        )

        view.closed.connect(w.close)


class BasicSettingWidget(QWidget):
    def __init__(self, /, parent=None):
        super().__init__(parent)

        self.mainLayout = QVBoxLayout(self)

        self.titleLabel = QLabel(self.tr("General Settings"), self)

        # self.langList = [
        #     ("简体中文", Language.ZH, True),
        #     ("English", Language.EN, True),
        #     ("繁體中文", Language.ZH_TW, False),
        #     ("日本語", Language.JA, False),
        #     ("한국어", Language.KO, False),
        #     ("Español", Language.ES, False),
        #     ("Français", Language.FR, False),
        #     ("Deutsch", Language.DE, False),
        #     ("ภาษาไทย", Language.TH, False),
        # ]
        # self.langComboBox = ComboBox(self)
        # for text, data, enable in self.langList:
        #     self.langComboBox.addItem(text, userData=data.value)
        #     self.langComboBox.setItemEnabled(self.langComboBox.count() - 1, enable)
        # self.langComboBox.setCurrentIndex(0)

        # self.resourceQualityComboBox = ComboBox(self)
        # self.resourceQualityComboBox.addItem(self.tr("UHD"), userData="UHD")
        # self.resourceQualityComboBox.addItem(self.tr("HD (Default)"), userData="HD")
        # self.resourceQualityComboBox.addItem(self.tr("SD"), userData="SD")
        # self.resourceQualityComboBox.setCurrentIndex(1)

        # self.deviceComboBox = ComboBox(self)
        # self.deviceComboBox.addItem(self.tr("Auto"), userData="Auto")
        # self.deviceComboBox.addItem("GPU", userData="Auto")
        # self.deviceComboBox.setItemEnabled(self.deviceComboBox.count() - 1, False)
        # self.deviceComboBox.addItem("CPU", userData="CPU")
        # self.deviceComboBox.setCurrentIndex(0)

        self.formLayout = QFormLayout()
        # self.formLayout.addRow(self.tr("In-Game Text:"), self.langComboBox)
        # self.formLayout.addRow(self.tr("Resource Quality:"), self.resourceQualityComboBox)
        # self.formLayout.addRow(self.tr("Device:"), self.deviceComboBox)

        # 订阅消息总线，实时写入当前任务消息
        self.messageEdit = TextEdit(self)
        self.messageEdit.setReadOnly(True)

        # self.noticeEdit = TextEdit(self)
        # self.noticeEdit.setReadOnly(True)
        # self.noticeEdit.setVisible(False)
        self.__updateNotice()

        self.__initWidget()

        self.titleLabel.setText('')

    def __initWidget(self):
        self.setObjectName('view')

        # initialize layout
        self.__initLayout()
        self.__connectSignalToSlot()
        self.__loadConfig()

    def __initLayout(self):
        # self.formLayout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
        self.formLayout.setContentsMargins(0, 0, 0, 0)

        # self.noticeEdit.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)

        self.mainLayout.addWidget(self.titleLabel)
        self.mainLayout.addLayout(self.formLayout)
        self.mainLayout.addWidget(self.messageEdit, 1)
        # self.mainLayout.addWidget(self.noticeEdit)
        self.mainLayout.setContentsMargins(0, 0, 0, 0)
        # self.mainLayout.setAlignment(Qt.AlignLeft | Qt.AlignTop)

    def __connectSignalToSlot(self):
        # self.langComboBox.currentIndexChanged.connect(self.__onLangComboBoxChanged)
        # self.resourceQualityComboBox.currentIndexChanged.connect(self.__onResourceQualityChanged)
        # self.deviceComboBox.currentIndexChanged.connect(self.__onDeviceComboBoxChanged)
        signalBus.homeMessageSignal.connect(self.__onMessageChanged)

    # def __onLangComboBoxChanged(self, index):
    #     paramConfig.set(paramConfig.gameLanguage, self.langComboBox.currentData())

    # def __onResourceQualityChanged(self, index):
    #     paramConfig.set(paramConfig.resourceQuality, self.resourceQualityComboBox.currentData())

    # def __onDeviceComboBoxChanged(self, index):
    #     paramConfig.set(paramConfig.device, self.deviceComboBox.currentData())

    def __onMessageChanged(self, msg):
        scrollbar = self.messageEdit.verticalScrollBar()
        is_at_bottom = scrollbar.value() == scrollbar.maximum()
        self.messageEdit.append(f"{datetime.now().strftime("%H:%M")}: {msg}")
        if is_at_bottom:
            scrollbar.setValue(scrollbar.maximum())

    def __updateNotice(self):

        self.messageEdit.append(f"过完开头剧情就可以开隧铠解锁所有副本")
        for _ in range(3):
            self.messageEdit.append(f"有封号风险，请谨慎使用！")

        # for _ in range(3):
        #     self.messageEdit.append(f"更新到4.0.6版本后，请务必点击右上角的关闭，再重新打开脚本")

        deadline = date(2026, 12, 11) + timedelta(days=4)
        today = date.today()
        if today > deadline:
            return
        redeemCode = [
            "⬇️⬇️⬇️⬇️⬇️⬇️⬇️⬇️",
            self.tr("Livestream Redeem Codes:"),
            "NEWFEDERATION",
            "CHAPTEROFTHEYEAR",
            "MECHREADY",
            "⬆️⬆️⬆️⬆️⬆️⬆️⬆️⬆️",
            "--------------------",
        ]
        # self.noticeEdit.clear()
        for code in redeemCode:
            self.messageEdit.append(code)
        # fm = self.noticeEdit.fontMetrics()
        # self.noticeEdit.setFixedHeight(fm.lineSpacing() * len(redeemCode) + 14)
        # self.noticeEdit.setVisible(True)

    def __loadConfig(self):
        # if gameLanguage := paramConfig.get(paramConfig.gameLanguage):
        #     index = self.langComboBox.findData(gameLanguage)
        #     if index >= 0:
        #         self.langComboBox.setCurrentIndex(index)

        # if resourceQuality := paramConfig.get(paramConfig.resourceQuality):
        #     index = self.resourceQualityComboBox.findData(resourceQuality)
        #     if index >= 0:
        #         self.resourceQualityComboBox.setCurrentIndex(index)

        # device = paramConfig.get(paramConfig.device)
        # index = 0
        # if device and device == "CPU":
        #     index = self.deviceComboBox.findData(paramConfig.get(paramConfig.device))
        # self.deviceComboBox.setCurrentIndex(index)
        pass


class ContentWidget(QWidget):

    def __init__(self, /, parent=None):
        super().__init__(parent=parent)

        self.mainLayout = QVBoxLayout(self)

        self.pivot = Pivot(self)
        # self.pivot = SegmentedWidget(self)
        self.stackedWidget = QStackedWidget(self)

        self.daily = DailyWidget(self)
        self.echo = EchoWidget(self)
        self.explore = ExploreWidget(self)
        self.events = EventsWidget(self)
        # self.gameSettings = GameSettingsWidget(self)
        # self.help = QLabel(self.tr("施工中..."), self)
        # self.help.setAlignment(Qt.AlignVCenter| Qt.AlignHCenter)

        # add items to pivot
        self.addSubInterface(self.daily, 'daily', self.tr("Daily"))
        self.addSubInterface(self.echo, 'echo', self.tr("Echo"))
        self.addSubInterface(self.explore, 'explore', self.tr("Explore"))
        self.addSubInterface(self.events, 'events', self.tr("Events"))
        # self.addSubInterface(self.gameSettings, 'gameSettings', self.tr("Settings"))
        # self.addSubInterface(self.help, 'help', self.tr("帮助"))

        self.currentTask = self.daily
        self.stackedWidget.setCurrentWidget(self.daily)
        self.pivot.setCurrentItem(self.daily.objectName())

        self.__initWidget()

    def addSubInterface(self, widget: QWidget, objectName, text):
        widget.setObjectName(objectName)
        self.stackedWidget.addWidget(widget)
        self.pivot.addItem(routeKey=objectName, text=text)

    def __initWidget(self):
        self.setObjectName('view')

        # initialize layout
        self.__initLayout()
        self.__connectSignalToSlot()

    def __initLayout(self):
        self.mainLayout.addWidget(self.pivot, 0, Qt.AlignHCenter)
        self.mainLayout.addWidget(self.stackedWidget)
        self.mainLayout.setContentsMargins(0, 0, 0, 0)

    def __connectSignalToSlot(self):
        self.pivot.currentItemChanged.connect(self.__onCurrentItemChanged)

    def __onCurrentItemChanged(self, k):
        currentWidget = self.findChild(QWidget, k)
        self.stackedWidget.setCurrentWidget(currentWidget)
        globalSignal.taskChangedSignal.emit(currentWidget.currentTask)
        # logger.debug(f"Current task: {currentWidget.currentTask}")

    def refreshDefaultTask(self):
        globalSignal.taskChangedSignal.emit(self.daily.currentTask)


class BottomWidget(CardWidget):

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        # self.setFixedSize(570, 70)
        self.setFixedHeight(70)
        self.setMaximumWidth(570)

        self.mainLayout = QHBoxLayout(self)

        self.titleLabel = QLabel(self.tr("Run"), self)
        self.titleLabel.setObjectName('titleLabel')

        # 双倍提醒
        self.tipsLabel = QLabel(self.__tipsText(), self)
        self.tipsLabel.setWordWrap(True)
        self.tipsLabel.setAlignment(Qt.AlignCenter)

        self.spinner = IndeterminateProgressRing(self, start=False)
        self.spinner.setStrokeWidth(3)
        self.spinner.setFixedSize(30, 30)

        self.button = ToggleToolButton(FluentIcon.PLAY_SOLID, self)
        self.button.setChecked(False)
        self.button.setFixedSize(100, 50)

        self.mainLayout.addWidget(self.titleLabel)
        self.mainLayout.addWidget(self.tipsLabel, 1)
        self.mainLayout.addWidget(self.spinner)
        self.mainLayout.addSpacing(28)
        self.mainLayout.addWidget(self.button)
        self.mainLayout.setContentsMargins(36, 0, 20, 0)

        self.currentTask = None
        self._submittedTask = None

        # self.setStyleSheet("border: 2px solid red;")

        self.__connectSignalToSlot()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.__updateTipsText)
        self.timer.start(5000)

    def __connectSignalToSlot(self):
        self.button.clicked.connect(self.__onButtonClicked)
        globalSignal.taskChangedSignal.connect(self.__onTaskChanged)
        globalSignal.taskFinishedSignal.connect(self.__on_task_finished)

    def __onButtonClicked(self):
        # 根据是否有已提交的任务来判断按钮状态
        if self._submittedTask:
            try:
                self._submittedTask.submitTask(False)
            except Exception as e:
                logger.exception(f"submit task error", e)
                return
            self._submittedTask = None
            self.__refreshButton(False)
            return

        if not self.currentTask:
            self.__refreshButton(False)
            return

        self.__refreshButton(True)
        try:
            result = self.currentTask.submitTask(True)
        except Exception as e:
            logger.exception(f"submit task error", e)
            self.__refreshButton(False)
            return

        logger.debug(f"submit task result: {result}")
        if result.success:
            self._submittedTask = self.currentTask
        else:
            # self.button.setChecked(False)
            self.__refreshButton(False)
            self.createTopRightInfoWarningBar(self.tr('Validate: '), result.message, 5000)

    def __refreshButton(self, start: bool):
        if start:
            self.spinner.start()
            self.button.setIcon(FluentIcon.PAUSE_BOLD)
            # self.button.setChecked(True)
        else:
            self.spinner.stop()
            self.spinner.reset()
            self.button.setIcon(FluentIcon.PLAY_SOLID)
            # self.button.setChecked(False)

    def __onTaskChanged(self, currentTask):
        self.currentTask = currentTask
        logger.debug(f"Current task: {self.currentTask}")

        self.__updateTipsText()

    def __on_task_finished(self, task_name):
        logger.debug(f"task_finished: {task_name}")

        if self._submittedTask is not None:
            elapsed = ""
            if self._submittedTask.start_time:
                elapsed_seconds = (datetime.now() - self._submittedTask.start_time).total_seconds()
                hours, remainder = divmod(elapsed_seconds, 3600)
                minutes, seconds = divmod(remainder, 60)
                if int(hours) > 0:
                    elapsed = f", {int(hours)}h {int(minutes)}m {seconds:.2f}s"
                elif int(minutes) > 0:
                    elapsed = f", {int(minutes)}m {seconds:.2f}s"
                else:
                    elapsed = f", {seconds:.2f}s"
            signalBus.homeMessageSignal.emit(f"{self.tr("Stop")} {self._submittedTask.name}{elapsed}")
            self._submittedTask = None

        self.spinner.stop()
        self.spinner.reset()
        self.button.setIcon(FluentIcon.PLAY_SOLID)

        self.button.blockSignals(True)
        self.button.setChecked(False)
        self.button.blockSignals(False)

    def __updateTipsText(self):
        self.tipsLabel.setText(self.__tipsText())

    def __tipsText(self) -> str:
        # 双倍提醒
        tipsText = ''
        try:
            v = Version(re.search(r"\d+(?:\.\d+){0,2}", __version__).group())
        except Exception as e:
            logger.exception(e)
            return tipsText

        # 回音盈域
        skillMaterials = self.tr(r'<b><font color="red">{msg}</font></b>').format(
            msg=self.tr("Today: Skill Materials Double Drop"))
        # 声弦涤荡
        echoMaterials = self.tr(r'<b><font color="red">{msg}</font></b>').format(
            msg=self.tr("Today: Echo Materials Double Drop"))

        if v.major > 4 or v.major == 4 and v.minor >= 0:
            if TimeRange.from_str("2027-01-07 04:00", "2027-01-14 04:00").contains():
                tipsText = skillMaterials
                globalSignal.doubleDropSignal.emit(True)
            elif TimeRange.from_str("2027-01-25 04:00", "2027-02-01 04:00").contains():
                tipsText = echoMaterials
                globalSignal.doubleDropSignal.emit(False)
            if tipsText:
                return tipsText
        if v.major > 3 or v.major == 3 and v.minor >= 8:
            if TimeRange.from_str("2026-11-26 04:00", "2026-12-03 04:00").contains():
                tipsText = skillMaterials
                globalSignal.doubleDropSignal.emit(True)
            elif TimeRange.from_str("2026-12-14 04:00", "2026-12-21 04:00").contains():
                tipsText = echoMaterials
                globalSignal.doubleDropSignal.emit(False)
            if tipsText:
                return tipsText
        return tipsText

    def createTopRightInfoBar(self, title: str, content: str, duration: int):
        InfoBar.success(
            title=title,
            content=content,
            orient=Qt.Horizontal,
            isClosable=True,
            position=InfoBarPosition.TOP_RIGHT,
            duration=duration,
            parent=self.parent()
        )

    def createTopRightInfoWarningBar(self, title: str, content: str, duration: int):
        InfoBar.warning(
            title=title,
            content=content,
            orient=Qt.Horizontal,
            isClosable=True,
            position=InfoBarPosition.TOP_RIGHT,
            duration=duration,
            parent=self.parent()
        )


class HomeV2Interface(ScrollArea):
    """ Home interface """

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        StyleSheet.HOME_INTERFACE.apply(self)

        self.mainLayout = QVBoxLayout(self)
        self.container = QWidget(self)

        self.banner = BannerWidget(self)
        self.toolbarWidget = ToolbarWidget(self)
        self.topLayout = QHBoxLayout()
        self.middleLayout = QHBoxLayout()

        self.contentWidget = ContentWidget(self.container)
        self.basicSettingWidget = BasicSettingWidget(self.container)

        self.bottomWidget = BottomWidget(self.container)

        # self.setStyleSheet("border: 2px solid red;")

        self.__initWidget()

        self.contentWidget.refreshDefaultTask()

    def __initWidget(self):
        self.container.setObjectName('view')
        self.setObjectName('homeInterface')
        # StyleSheet.HOME_INTERFACE.apply(self)

        self.setWidget(self.container)
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        # initialize layout
        self.__initLayout()
        self.__connectSignalToSlot()

    def __initLayout(self):
        # self.setStyleSheet("border: 2px solid red;")

        self.topLayout.addWidget(self.banner, 1)
        # self.topLayout.addStretch()
        self.topLayout.addWidget(self.toolbarWidget)

        self.middleLayout.addWidget(self.contentWidget, 16)
        self.middleLayout.addSpacing(6)
        self.middleLayout.addWidget(self.basicSettingWidget, 5)
        self.middleLayout.setContentsMargins(6, 0, 0, 0)

        self.mainLayout.addLayout(self.topLayout)
        self.mainLayout.addSpacing(10)
        self.mainLayout.addLayout(self.middleLayout, 1)
        self.mainLayout.addWidget(self.bottomWidget)
        self.mainLayout.setContentsMargins(36, 18, 16, 8)
        self.mainLayout.setSpacing(0)

    def __connectSignalToSlot(self):
        pass

    def resizeEvent(self, event):
        super().resizeEvent(event)

        # w = self.width()
        # logger.warning(f"self.width(): {w}")
        #
        # if w < 800:
        #     self.mainLayout.setContentsMargins(36, 12, 16, 8)
        # else:
        #     self.mainLayout.setContentsMargins(36, 12, 16, 8)
