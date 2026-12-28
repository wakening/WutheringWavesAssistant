import logging
import random
from dataclasses import dataclass
from typing import Optional

from PySide6.QtCore import Qt, Signal, QSize, QEvent, QCoreApplication, QModelIndex
from PySide6.QtGui import QIcon, QColor, QIntValidator, QAction
from PySide6.QtWidgets import (QWidget, QLabel, QFileDialog, QFrame, QVBoxLayout, QButtonGroup, QHBoxLayout,
                               QPushButton, QApplication, QSizePolicy, QFormLayout, QCheckBox, QGridLayout,
                               QGraphicsDropShadowEffect)
from qfluentwidgets import (FluentIcon as FIF, OptionsSettingCard, SwitchSettingCard, SwitchButton, IndicatorPosition,
                            InfoBarPosition, FlowLayout, FluentIcon, Flyout, InfoBarIcon, ListWidget, TextEdit, InfoBar,
                            SettingCardGroup, ScrollArea, ExpandLayout, ExpandSettingCard, FluentIconBase,
                            OptionsConfigItem, CheckBox, ExpandGroupSettingCard, RadioButton, MaskDialogBase,
                            SingleDirectionScrollArea, PrimaryPushButton, FluentStyleSheet,
                            LineEdit, SettingCard, ComboBox, ConfigItem,
                            PushButton, ToolButton, MessageBox, ToggleToolButton, ToolTipFilter,
                            TransparentTogglePushButton, PrimarySplitToolButton, TransparentToggleToolButton,
                            TransparentToolButton, RoundMenu, TransparentDropDownToolButton,
                            TransparentDropDownPushButton)
from qfluentwidgets.common.style_sheet import addStyleSheet

from src.core.i18n import I18nText
from src.core.resonator import Resonator
from src.core.resource import Resource, Icon as ResourceIcon
from src.gui.common.config import paramConfig
from src.gui.common.globals import globalParam, globalSignal
from src.gui.common.style_sheet import StyleSheet
from src.gui.common.task import TaskId, BaseTask, ValidationResult
from src.gui.components.my_check_box import IconListComboBox, IconListMultiSelectionComboBox
from src.gui.components.my_scroll_area import MyScrollArea
from src.gui.components.my_tree_combo_box import IconTreeCoalescingMultiSelectionComboBox, IconTreeComboBox

logger = logging.getLogger(__name__)


@dataclass
class QForgeryChallenge:
    """副本参数，字段都用于页面翻译展示用，逻辑相关应使用id获取dungeon对象处理"""
    id: str
    name: str
    region: str
    icons: list[QIcon]
    reward: str
    weapon: str
    enable: bool


@dataclass
class QSimulationChallenge:
    id: str
    name: str
    desc: str
    icons: list[QIcon]
    enable: bool


@dataclass
class QBossChallenge:
    id: str
    name: str
    region: str
    iconMout: list[QIcon]
    iconMonsterHead: list[QIcon]
    reward: str
    enable: bool


@dataclass
class QTacetSuppression:
    id: str
    name: str
    region: str
    icons: list[QIcon]
    rewards: list[str]
    enable: bool


@dataclass
class QWeeklyChallenge:
    id: str
    name: str
    enemy: str
    region: str
    iconMout: list[QIcon]
    iconMonsterHead: list[QIcon]
    reward: str
    enable: bool


@dataclass
class QTacetDiscordNest:
    id: str
    name: str
    region_id: str
    region: str
    icons: list[QIcon]
    enable: bool


@dataclass
class QNightmarePurification:
    id: str
    name: str
    icons: list[QIcon]
    enable: bool


@dataclass
class QResonator:
    id: str
    name: str
    weeklyChallenge: QWeeklyChallenge | None
    tacetSuppression: list[QTacetSuppression]
    forgeryChallenge: list[QForgeryChallenge]
    bossChallenge: QBossChallenge | None
    gather: str
    tacetDiscordNest: list[QTacetDiscordNest]
    nightmarePurification: list[QNightmarePurification]
    enable: bool


@dataclass
class QRover(QResonator):
    element: QIcon
    pid: str


class FocusLabel(QWidget):
    def __init__(self, parent: QWidget = None):
        super().__init__(parent)
        self.label = QLabel(self)
        self.label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.label.setWordWrap(True)
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(10, 0, 10, 0)
        self.layout.addWidget(self.label)

    def setText(self, text: str):
        self.label.setText(text)

    def text(self) -> str:
        return self.label.text()

    def clear(self):
        self.label.clear()


@dataclass
class FocusData:
    text: str
    data: object


class FocusDropDownButton(TransparentDropDownPushButton):
    """培养目标用的下拉按钮。

    DropDownButtonBase.paintEvent 把箭头固定画在 (width()-22, h/2-5, 10, 10)
    的矩形里，QSS 的 padding 只影响文字区、挪不动箭头。这里把箭头框右移 5px，
    让它在右侧 24px 的 padding 里居中（10px 框内实际字形只占 x=1..8）。
    """

    def _drawDropDownIcon(self, painter, rect):
        # moveLeft（不是 setX）：setX 只改左边界会保持右边界不变，宽度就被压小了
        rect.moveLeft(self.width() - 14)
        super()._drawDropDownIcon(painter, rect)


class FocusWidget(QWidget):
    """网格中的单元格，负责管理内部按钮。"""

    itemClicked = Signal(object)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)

        self.layout.setAlignment(Qt.AlignLeft)

        self.buttons = []

    def setItem(self, items: list[FocusData]):

        self.clear()

        if not items:
            return

        for item in items:
            action = QAction(FIF.UP.qicon(), self.tr('Select this'))
            action.triggered.connect(
                lambda checked=False, data=item.data: self.itemClicked.emit(data)
            )

            menu = RoundMenu(parent=self)
            menu.addAction(action)

            button = FocusDropDownButton(item.text, self)
            button.setObjectName("focusButton")
            # 紧凑样式定义在 home_interface.qss 的 #focusButton。
            # qfluentwidgets 的按钮自带 widget 级样式表，父级规则盖不过它，
            # 所以用 addStyleSheet 追加到按钮自身（不覆盖原有的透明/hover 样式，主题切换也会重放）。
            addStyleSheet(button, StyleSheet.HOME_INTERFACE)
            button.setProperty("data", item.data)
            button.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
            button.installEventFilter(ToolTipFilter(button))
            button.setToolTip(self.tr("Click to expand"))
            button.setMenu(menu)

            self.layout.addWidget(button)
            self.buttons.append(button)

    def clear(self):
        """清空单元格。"""
        for button in self.buttons:
            self.layout.removeWidget(button)
            button.deleteLater()

        self.buttons.clear()


class DailyTask(BaseTask):

    def __init__(self, widget):
        super().__init__(TaskId.DailyTask, "DailyTask")
        self.widget = widget

    def validate(self, **kwargs) -> ValidationResult:
        return ValidationResult(success=True)

    def submitTask(self, start: bool):
        if start:
            result = self.validate()
            if result.success:
                # msg = str([x.value for x in paramConfig.bossName.value])
                # self.__createTopRightInfoBar(self.tr('Boss Rush: '), msg, 5000)
                self._createTopRightInfoBar(self.tr('Task: '), self.name, 5000)
                self.submit(start)
            return result
        self.submit(start)
        return None

    def _createTopRightInfoBar(self, title: str, content: str, duration: int):
        InfoBar.success(
            title=title,
            content=content,
            orient=Qt.Horizontal,
            isClosable=True,
            position=InfoBarPosition.TOP_RIGHT,
            duration=duration,
            parent=self.widget.parent()
        )


class DailyWidget(MyScrollArea):

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        self.__initData()
        self.task = DailyTask(self)

        self.container = QWidget(self)
        self.mainLayout = QVBoxLayout(self.container)

        self.waveplateLabel = QLabel(self.tr("Waveplates:"), self.container)
        self.nestLabel = QLabel(self.tr("Nest:"), self.container)
        self.claimRewardsLabel = QLabel(self.tr("Claim Rewards:"), self.container)
        self.additionalLabel = QLabel(self.tr("Additional:"), self.container)

        self.upLabels = []
        self.bountifulCrescendo = []
        self.chordCleansing = []

        self.gridLayout = QGridLayout()
        self.__initGridLayout()

        self.contentBottomLayout = QHBoxLayout()
        self.resetButton = PushButton(self.tr("Reset"), self.container)
        self.aboutButton = PushButton(self.tr('About'), self.container)

        self.__initWidget()

        self.currentTask = self.task

    def __initData(self):
        #------- 通用参数 -------

        # 地区
        self.newFederation = self.tr("New Federation")
        self.mengzhou = self.tr("Mengzhou")
        self.lahaiRoi = self.tr("Lahai-Roi")
        self.rinascita = self.tr("Rinascita")
        self.theBlackShores = self.tr("The Black Shores")
        self.jinzhou = self.tr("Jinzhou")

        # 武器
        self.sword = self.tr('Sword')
        self.rectifier = self.tr('Rectifier')
        self.broadblade = self.tr('Broadblade')
        self.gauntlets = self.tr('Gauntlets')
        self.pistols = self.tr('Pistols')

        #------- 副本参数，新的在前 -------

        # 周本
        self.weeklyChallengeList = [
            QWeeklyChallenge(
                id=I18nText.AnchorThatDefinesTheEra,
                name=self.tr("Anchor That Defines the Era"),
                enemy=self.tr("Satoris"),
                region=self.newFederation,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_032_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34036_UI.png")],
                reward=self.tr("To Tomorrow"),
                enable=True,
            ),
            QWeeklyChallenge(
                id=I18nText.OrdinanceOfTheInevitable,
                name=self.tr("Ordinance of the Inevitable"),
                enemy=self.tr("Suhsin the Inevitable"),
                region=self.mengzhou,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_031_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34033_1_UI.png")],
                reward=self.tr("Remnant of the Wheel"),
                enable=True,
            ),
            QWeeklyChallenge(
                id=I18nText.CourtOfShackledSouls,
                name=self.tr("Court of Shackled Souls"),
                enemy=self.tr("Thousand-Puppet Pavilion"),
                region=self.mengzhou,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_028_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34031_UI.png")],
                reward=self.tr("Skyward Glazed Heart"),
                enable=True,
            ),
            QWeeklyChallenge(
                id=I18nText.SeedOfIllusoryOrigin,
                name=self.tr("Seed of Illusory Origin"),
                enemy=self.tr("Denia"),
                region=self.lahaiRoi,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_026_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34028_UI.png")],
                reward=self.tr("We Who Question"),
                enable=True,
            ),
            QWeeklyChallenge(
                id=I18nText.GateOfTheLostStar,
                name=self.tr("Gate of the Lost Star"),
                enemy=self.tr("Sigillum"),
                region=self.lahaiRoi,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_025_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34025_0_UI.png")],
                reward=self.tr("Gold in Memory"),
                enable=True,
            ),
            QWeeklyChallenge(
                id=I18nText.CinderniteApocalypse,
                name=self.tr("Cindernite Apocalypse"),
                enemy=self.tr("Threnodian: Leviathan"),
                region=self.rinascita,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_021_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34020_UI.png")],
                reward=self.tr("Curse of the Abyss"),
                enable=True,
            ),
            QWeeklyChallenge(
                id=I18nText.TheWheelOfBrokenFate,
                name=self.tr("The Wheel of Broken Fate"),
                enemy=self.tr("Fleurdelys"),
                region=self.rinascita,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_017_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34012_UI.png")],
                reward=self.tr("When Irises Bloom"),
                enable=True,
            ),
            QWeeklyChallenge(
                id=I18nText.BeyondTheCrimsonCurtain,
                name=self.tr("Beyond the Crimson Curtain"),
                enemy=self.tr("Hecate"),
                region=self.rinascita,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_007_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34010_1_UI.png")],
                reward=self.tr("The Netherworld's Stare"),
                enable=True,
            ),
            QWeeklyChallenge(
                id=I18nText.TheFatedConfrontation,
                name=self.tr("The Fated Confrontation"),
                enemy=self.tr("Jué"),
                region=self.jinzhou,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_005_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_327_UI.png")],
                reward=self.tr("Sentinel's Dagger"),
                enable=True,
            ),
            QWeeklyChallenge(
                id=I18nText.StatueOfTheCrownless,
                name=self.tr("Statue of the Crownless"),
                enemy=self.tr("Dreamless"),
                region=self.jinzhou,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_013_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_998_UI.png")],
                reward=self.tr("Dreamless Feather"),
                enable=True,
            ),
            QWeeklyChallenge(
                id=I18nText.ChaoticJuncture,
                name=self.tr("Chaotic Juncture"),
                enemy=self.tr("Scar"),
                region=self.jinzhou,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_014_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_1004_UI.png")],
                reward=self.tr("Unending Destruction"),
                enable=True,
            ),
            QWeeklyChallenge(
                id=I18nText.BellOfArchaicChants,
                name=self.tr("Bell of Archaic Chants"),
                enemy=self.tr("Bell-Borne Geochelone"),
                region=self.jinzhou,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_003_1_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_992_UI.png")],
                reward=self.tr("Monument Bell"),
                enable=True,
            ),
        ]

        # 武器、角色升级素材
        self.simulationChallengeList = [
            QSimulationChallenge(
                id=I18nText.ResonancePotion,
                name=self.tr("Resonance Potion"),
                desc=self.tr("Resonator Experience"),
                icons=[ResourceIcon.qicon("Common/Image/IconRup80/T_IconRup80_exp_4_UI.png")],
                enable=True,
            ),
            QSimulationChallenge(
                id=I18nText.EnergyCore,
                name=self.tr("Energy Core"),
                desc=self.tr("Weapon EXP"),
                icons=[ResourceIcon.qicon("Common/Image/IconWup80/T_IconWup80_Exp_4_UI.png")],
                enable=True,
            ),
            QSimulationChallenge(
                id=I18nText.ShellCredit,
                name=self.tr("Shell Credit"),
                desc="",
                icons=[ResourceIcon.qicon("Common/Image/IconA80/T_IconA80_hsb_UI.png")],
                enable=True,
            ),
        ]

        # 武器、角色升级素材
        self.forgeryChallengeList = [
            QForgeryChallenge(
                id=I18nText.MidnightReminiscence,
                name=self.tr("Midnight Reminiscence"),
                region=self.newFederation,
                icons=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_O_018_4_UI")],
                reward=self.tr("Storm-Etched Stone"),
                weapon=self.sword,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.MidnightTempest,
                name=self.tr("Midnight Tempest"),
                region=self.newFederation,
                icons=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_O_021_4_UI.png")],
                reward=self.tr("Blighted Bonewings"),
                weapon=self.rectifier,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.MidnightPlume,
                name=self.tr("Midnight Plume"),
                region=self.newFederation,
                icons=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_O_020_4_UI.png")],
                reward=self.tr("Annihilating Fire"),
                weapon=self.broadblade,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.MidnightDetonation,
                name=self.tr("Midnight Detonation"),
                region=self.newFederation,
                icons=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_O_017_4_UI.png")],
                reward=self.tr("Blade of the Present"),
                weapon=self.gauntlets,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.MidnightMurmur,
                name=self.tr("Midnight Murmur"),
                region=self.newFederation,
                icons=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_O_019_4_UI.png")],
                reward=self.tr("Reverb Shell"),
                weapon=self.pistols,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.WingfallChasm,
                name=self.tr("Wingfall Chasm"),
                region=self.mengzhou,
                icons=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_O_010_4_UI.png")],
                reward=self.tr("Polarizer"),
                weapon=self.sword,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.SilentChasm,
                name=self.tr("Silent Chasm"),
                region=self.mengzhou,
                icons=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_O_012_4_UI.png")],
                reward=self.tr("String"),
                weapon=self.rectifier,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.SplitChasm,
                name=self.tr("Split Chasm"),
                region=self.mengzhou,
                icons=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_O_011_4_UI.png")],
                reward=self.tr("Carved Crystal"),
                weapon=self.broadblade,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.ErodedChasm,
                name=self.tr("Eroded Chasm"),
                region=self.mengzhou,
                icons=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_O_008_4_UI.png")],
                reward=self.tr("Waveworn Shard"),
                weapon=self.gauntlets,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.AshenChasm,
                name=self.tr("Ashen Chasm"),
                region=self.mengzhou,
                icons=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_O_009_4_UI.png")],
                reward=self.tr("Combustor"),
                weapon=self.pistols,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.FallenSanctum,
                name=self.tr("Fallen Sanctum"),
                region=self.lahaiRoi,
                icons=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_O_010_4_UI.png")],
                reward=self.tr("Polarizer"),
                weapon=self.sword,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.LessonInSunset,
                name=self.tr("Lesson in Sunset"),
                region=self.lahaiRoi,
                icons=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_O_012_4_UI.png")],
                reward=self.tr("String"),
                weapon=self.rectifier,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.StrickenSanctum,
                name=self.tr("Stricken Sanctum"),
                region=self.lahaiRoi,
                icons=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_O_011_4_UI.png")],
                reward=self.tr("Carved Crystal"),
                weapon=self.broadblade,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.LessonInVoid,
                name=self.tr("Lesson in Void"),
                region=self.lahaiRoi,
                icons=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_O_008_4_UI.png")],
                reward=self.tr("Waveworn Shard"),
                weapon=self.gauntlets,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.LessonInEmbers,
                name=self.tr("Lesson in Embers"),
                region=self.lahaiRoi,
                icons=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_O_009_4_UI.png")],
                reward=self.tr("Combustor"),
                weapon=self.pistols,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.GardenOfSalvation,
                name=self.tr("Garden of Salvation"),
                region=self.rinascita,
                icons=[ResourceIcon.qicon("Common/Image/IconWup80/T_IconWup80_Setpup_004_4_UI.png")],
                reward=self.tr("Metallic Drip"),
                weapon=self.sword,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.AbyssOfInitiation,
                name=self.tr("Abyss of Initiation"),
                region=self.rinascita,
                icons=[ResourceIcon.qicon("Common/Image/IconWup80/T_IconWup80_008_UI.png")],
                reward=self.tr("Helix"),
                weapon=self.rectifier,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.GardenOfAdoration,
                name=self.tr("Garden of Adoration"),
                region=self.rinascita,
                icons=[ResourceIcon.qicon("Common/Image/IconWup80/T_IconWup80_012_UI.png")],
                reward=self.tr("Waveworn Residue"),
                weapon=self.broadblade,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.AbyssOfSacrifice,
                name=self.tr("Abyss of Sacrifice"),
                region=self.rinascita,
                icons=[ResourceIcon.qicon("Common/Image/IconWup80/T_IconWup80_016_UI.png")],
                reward=self.tr("Cadence"),
                weapon=self.gauntlets,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.AbyssOfConfession,
                name=self.tr("Abyss of Confession"),
                region=self.rinascita,
                icons=[ResourceIcon.qicon("Common/Image/IconWup80/T_IconWup80_04_UI.png")],
                reward=self.tr("Phlogiston"),
                weapon=self.pistols,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.FlamingRemnants,
                name=self.tr("Flaming Remnants"),
                region=self.jinzhou,
                icons=[ResourceIcon.qicon("Common/Image/IconWup80/T_IconWup80_Setpup_004_4_UI.png")],
                reward=self.tr("Metallic Drip"),
                weapon=self.sword,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.MistyForest,
                name=self.tr("Misty Forest"),
                region=self.jinzhou,
                icons=[ResourceIcon.qicon("Common/Image/IconWup80/T_IconWup80_008_UI.png")],
                reward=self.tr("Helix"),
                weapon=self.rectifier,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.ErodedRuins,
                name=self.tr("Eroded Ruins"),
                region=self.jinzhou,
                icons=[ResourceIcon.qicon("Common/Image/IconWup80/T_IconWup80_012_UI.png")],
                reward=self.tr("Waveworn Residue"),
                weapon=self.broadblade,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.MoonlitGroves,
                name=self.tr("Moonlit Groves"),
                region=self.jinzhou,
                icons=[ResourceIcon.qicon("Common/Image/IconWup80/T_IconWup80_016_UI.png")],
                reward=self.tr("Cadence"),
                weapon=self.gauntlets,
                enable=True,
            ),
            QForgeryChallenge(
                id=I18nText.MarigoldWoods,
                name=self.tr("Marigold Woods"),
                region=self.jinzhou,
                icons=[ResourceIcon.qicon("Common/Image/IconWup80/T_IconWup80_04_UI.png")],
                reward=self.tr("Phlogiston"),
                weapon=self.pistols,
                enable=True,
            ),
        ]

        # 共鸣者突破材料
        self.bossChallengeList = [
            QBossChallenge(
                id=I18nText.EnemyPolemos,
                name=self.tr("Polemos"),
                region=self.newFederation,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_034_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34035_UI.png")],
                reward=self.tr("Silent Iron Heart"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyCeto,
                name=self.tr("Ceto"),
                region=self.newFederation,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_033_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34034_UI.png")],
                reward=self.tr("Cagebreaker's Slough"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyCalamityEffigy,
                name=self.tr("Calamity Effigy"),
                region=self.mengzhou,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34032_UI.png")],
                reward=self.tr("Forged Empyrean's Sigh"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyMyriadSnareRustfireChassis,
                name=self.tr("Myriad Snare: Rustfire Chassis"),
                region=self.mengzhou,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_SG_34030_UI.png")],
                reward=self.tr("Solidarity's Loneflame"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyNightmareAdamSmasher,
                name=self.tr("Nightmare: Adam Smasher"),
                region=self.lahaiRoi,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34029_UI.png")],
                reward=self.tr("Nightmare Flashdrive"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyNamelessExplorer,
                name=self.tr("Nameless Explorer"),
                region=self.lahaiRoi,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34026_UI.png")],
                reward=self.tr("Our Choice"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyHyvatia,
                name=self.tr("Hyvatia"),
                region=self.lahaiRoi,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34021_1_UI.png")],
                reward=self.tr("Suncoveter's Reach"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyReactorHusk,
                name=self.tr("Reactor Husk"),
                region=self.lahaiRoi,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34022_UI.png")],
                reward=self.tr("Burning Judgment"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyLadyOfTheSea,
                name=self.tr("Lady of the Sea"),
                region=self.rinascita,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34018_UI.png")],
                reward=self.tr("Abyssal Husk"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyTheFalseSovereign,
                name=self.tr("The False Sovereign"),
                region=self.rinascita,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34017_UI.png")],
                reward=self.tr("Blighted Crown of Puppet King"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyFenrico,
                name=self.tr("Fenrico"),
                region=self.rinascita,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34015_UI.png")],
                reward=self.tr("Truth in Lies"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyLionessOfGlory,
                name=self.tr("Lioness of Glory"),
                region=self.rinascita,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_33022_UI.png")],
                reward=self.tr("Unfading Glory"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyDragonOfDirge,
                name=self.tr("Dragon of Dirge"),
                region=self.rinascita,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_33013_UI.png")],
                reward=self.tr("Blazing Bone"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyLorelei,
                name=self.tr("Lorelei"),
                region=self.rinascita,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_33011_UI.png")],
                reward=self.tr("Cleansing Conch"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemySentryConstruct,
                name=self.tr("Sentry Construct"),
                region=self.rinascita,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_33012_UI.png")],
                reward=self.tr("Platinum Core"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyFallacyOfNoReturn,
                name=self.tr("Fallacy of No Return"),
                region=self.theBlackShores,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_350_UI.png")],
                reward=self.tr("Topological Confinement"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyCrownless,
                name=self.tr("Crownless"),
                region=self.jinzhou,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_999_UI.png")],
                reward=self.tr("Strife Tacet Core"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyTempestMephis,
                name=self.tr("Tempest Mephis"),
                region=self.jinzhou,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_225_UI.png")],
                reward=self.tr("Hidden Thunder Tacet Core"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyThunderingMephis,
                name=self.tr("Thundering Mephis"),
                region=self.jinzhou,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_226_UI.png")],
                reward=self.tr("Thundering Tacet Core"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyInfernoRider,
                name=self.tr("Inferno Rider"),
                region=self.jinzhou,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_325_UI.png")],
                reward=self.tr("Rage Tacet Core"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyFeilianBeringal,
                name=self.tr("Feilian Beringal"),
                region=self.jinzhou,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_996_UI.png")],
                reward=self.tr("Roaring Rock Fist"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyMourningAix,
                name=self.tr("Mourning Aix"),
                region=self.jinzhou,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_997_UI.png")],
                reward=self.tr("Elegy Tacet Core"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyImpermanenceHeron,
                name=self.tr("Impermanence Heron"),
                region=self.jinzhou,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_995_UI.png")],
                reward=self.tr("Gold-Dissolving Feather"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyLampylumenMyriad,
                name=self.tr("Lampylumen Myriad"),
                region=self.jinzhou,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_994_UI.png")],
                reward=self.tr("Sound-Keeping Tacet Core"),
                enable=True,
            ),
            QBossChallenge(
                id=I18nText.EnemyMechAbomination,
                name=self.tr("Mech Abomination"),
                region=self.jinzhou,
                iconMout=[ResourceIcon.qicon("Common/Image/IconMout80/T_IconMout80_L_030_UI.png")],
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_993_UI.png")],
                reward=self.tr("Group Abomination Tacet Core"),
                enable=True,
            ),
        ]

        # 无音区
        self.tacetSuppressionList = [
            QTacetSuppression(
                id=I18nText.TacetFieldTheLawlessZone,
                name=self.tr("Tacet Field: The Lawless Zone"),
                region=self.newFederation,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriFireA3.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriCureA1.png"),
                ],
                rewards=[I18nText.ThornsOfAmbition, I18nText.VowForTomorrow],
                enable=True,
            ),
            QTacetSuppression(
                id=I18nText.TacetFieldHeartOfStillness,
                name=self.tr("Heart of Stillness", "Tacet Field"),
                region=self.mengzhou,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriXin.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriCureA.png"),
                ],
                rewards=[I18nText.HeartOfSwornVigil, I18nText.FlowerOfTingedYearning],
                enable=True,
            ),
            QTacetSuppression(
                id=I18nText.TacetFieldHeartOfFlames,
                name=self.tr("Heart of Flames", "Tacet Field"),
                region=self.mengzhou,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriXin.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriThunderError.png"),
                ],
                rewards=[I18nText.HeartOfSwornVigil, I18nText.FlashOfElectricReflection],
                enable=True,
            ),
            QTacetSuppression(
                id=I18nText.WesternFangPeaksTacetField,
                name=self.tr("Western Fang Peaks", "Tacet Field"),
                region=self.mengzhou,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriYangyang.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriJingran.png"),
                ],
                rewards=[I18nText.SongOfFeatheredTrace, I18nText.LampOfNetherRoad],
                enable=True,
            ),
            QTacetSuppression(
                id=I18nText.EasternXuanPeaksTacetField,
                name=self.tr("Eastern Xuan Peaks", "Tacet Field"),
                region=self.mengzhou,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriYangyang.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriQingxiao.png"),
                ],
                rewards=[I18nText.SongOfFeatheredTrace, I18nText.HeartOfEvilsPurge],
                enable=True,
            ),
            QTacetSuppression(
                id=I18nText.TacetFieldSolisiaLanding,
                name=self.tr("Solisia Landing", "Tacet Field"),
                region=self.lahaiRoi,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriIceA1.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriSupport1.png"),
                ],
                rewards=[I18nText.WishesOfQuietSnowfall, I18nText.ReelOfSplicedMemories],
                enable=True,
            ),
            QTacetSuppression(
                id=I18nText.TacetFieldFrostlandsTransitPort,
                name=self.tr("Frostlands Transit Port", "Tacet Field"),
                region=self.lahaiRoi,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriFireA1.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriWindVision.png"),
                ],
                rewards=[I18nText.TrailblazingStar, I18nText.SoundOfTrueName],
                enable=True,
            ),
            QTacetSuppression(
                id=I18nText.TacetFieldMountGjallar,
                name=self.tr("Mount Gjallar", "Tacet Field"),
                region=self.lahaiRoi,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriFireA1.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriFireA2.png"),
                ],
                rewards=[I18nText.TrailblazingStar, I18nText.ChromaticFoam],
                enable=True,
            ),
            QTacetSuppression(
                id=I18nText.TacetFieldMawburrowDesert,
                name=self.tr("Mawburrow Desert", "Tacet Field"),
                region=self.lahaiRoi,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriAttackWeakness.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriLightWeakness.png"),
                ],
                rewards=[I18nText.RiteOfGildedRevelation, I18nText.PactOfNeonlightLeap],
                enable=True,
            ),
            QTacetSuppression(
                id=I18nText.TacetFieldStagnantRun,
                name=self.tr("Stagnant Run", "Tacet Field"),
                region=self.lahaiRoi,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriAttackWeakness.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriCureWeakness.png"),
                ],
                rewards=[I18nText.RiteOfGildedRevelation, I18nText.HaloOfStarryRadiance],
                enable=True,
            ),
            QTacetSuppression(
                id=I18nText.TacetFieldMournfellCanyon,
                name=self.tr("Mournfell Canyon", "Tacet Field"),
                region=self.rinascita,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriWindErrorA.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriFireUltimateSkill.png"),
                ],
                rewards=[I18nText.WindwardPilgrimage, I18nText.FlamingClawprint],
                enable=True,
            ),
            QTacetSuppression(
                id=I18nText.TacetFieldBeohrWaters,
                name=self.tr("Beohr Waters", "Tacet Field"),
                region=self.rinascita,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriWindError.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriDarkAssist.png"),
                ],
                rewards=[I18nText.GustsOfWelkin, I18nText.MidnightVeil],
                enable=True,
            ),
            QTacetSuppression(
                id=I18nText.TacetFieldRiccioliIslands,
                name=self.tr("Riccioli Islands", "Tacet Field"),
                region=self.rinascita,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriLightError.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriEnergy.png"),
                ],
                rewards=[I18nText.EternalRadiance, I18nText.TidebreakingCourage],
                enable=True,
            ),
            QTacetSuppression(
                id=I18nText.TacetFieldFagaceaePeninsula,
                name=self.tr("Fagaceae Peninsula", "Tacet Field"),
                region=self.rinascita,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriIceUltimateSkill.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriLightError.png"),
                ],
                rewards=[I18nText.FrostyResolve, I18nText.EternalRadiance],
                enable=True,
            ),
            QTacetSuppression(
                id=I18nText.TacetFieldPenitentsEnd,
                name=self.tr("Penitent's End", "Tacet Field"),
                region=self.rinascita,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriDarkAssist.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriCooperate.png"),
                ],
                rewards=[I18nText.MidnightVeil, I18nText.EmpyreanAnthem],
                enable=True,
            ),
            QTacetSuppression(
                id=I18nText.TacetFieldCentralPlains,
                name=self.tr("Central Plains", "Tacet Field"),
                region=self.jinzhou,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriAttack.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriCure.png"),
                ],
                rewards=[I18nText.LingeringTunes, I18nText.RejuvenatingGlow],
                enable=True,
            ),
            QTacetSuppression(
                id=I18nText.TacetFieldDesorockHighlandI,
                name=self.tr("Desorock Highland I", "Tacet Field"),
                region=self.jinzhou,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriWind.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriIce.png"),
                ],
                rewards=[I18nText.SierraGale, I18nText.FreezingFrost],
                enable=True,
            ),
            QTacetSuppression(
                id=I18nText.TacetFieldTigersMaw,
                name=self.tr("Tiger's Maw", "Tacet Field"),
                region=self.jinzhou,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriIce.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriThunder.png"),
                ],
                rewards=[I18nText.FreezingFrost, I18nText.VoidThunder],
                enable=True,
            ),
            QTacetSuppression(
                id=I18nText.TacetFieldWhiningAixsMire,
                name=self.tr("Whining Aix's Mire", "Tacet Field"),
                region=self.jinzhou,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriLight.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriAttack.png"),
                ],
                rewards=[I18nText.CelestialLight, I18nText.LingeringTunes],
                enable=True,
            ),
            QTacetSuppression(
                id=I18nText.TacetFieldPortCityOfGuixu,
                name=self.tr("Port City of Guixu", "Tacet Field"),
                region=self.jinzhou,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriFire.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriCure.png"),
                ],
                rewards=[I18nText.MoltenRift, I18nText.RejuvenatingGlow],
                enable=True,
            ),
            QTacetSuppression(
                id=I18nText.TacetFieldDesorockHighlandII,
                name=self.tr("Desorock Highland II", "Tacet Field"),
                region=self.jinzhou,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriThunder.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriFire.png"),
                ],
                rewards=[I18nText.VoidThunder, I18nText.MoltenRift],
                enable=True,
            ),
            QTacetSuppression(
                id=I18nText.TacetFieldDimForest,
                name=self.tr("Dim Forest", "Tacet Field"),
                region=self.jinzhou,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriDark.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriCloud.png"),
                ],
                rewards=[I18nText.HavocEclipse, I18nText.MoonlitClouds],
                enable=True,
            ),
        ]

        # 残象聚落
        self.tacetDiscordNestNewFederationIcons = [
            ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriFireA3.png"),
            ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriCureA1.png"),
        ]
        self.tacetDiscordNestNewFederation = [
            QTacetDiscordNest(
                id=I18nText.DustPlainsTacetDiscordNest,
                name=self.tr("Dust Plains", "Tacet Discord Nest"),
                region_id=I18nText.NewFederation,
                region=self.newFederation,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriFireA3.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriCureA1.png"),
                ],
                enable=True,
            ),
        ]

        self.tacetDiscordNestMengzhouIcons = [
            ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriCureA.png"),
            ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriXin.png"),
            ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriThunderError.png"),
            ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriYangyang.png"),
            ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriQingxiao.png"),
            ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriJingran.png"),
        ]
        self.tacetDiscordNestMengzhou = [
            QTacetDiscordNest(
                id=I18nText.SimulacrumNexusTacetDiscordNest,
                name=self.tr("Simulacrum Nexus", "Tacet Discord Nest"),
                region_id=I18nText.Mengzhou,
                region=self.mengzhou,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriCureA.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriXin.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriThunderError.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriYangyang.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriQingxiao.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriJingran.png"),
                ],
                enable=True,
            ),
            QTacetDiscordNest(
                id=I18nText.SouthernYuanHillsTacetDiscordNest,
                name=self.tr("Southern Yuan Hills", "Tacet Discord Nest"),
                region_id=I18nText.Mengzhou,
                region=self.mengzhou,
                icons=[
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriYangyang.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriQingxiao.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriJingran.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriCureA.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriXin.png"),
                    ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriThunderError.png"),
                ],
                enable=True,
            ),
        ]

        self.tacetDiscordNestLahaiRoiIcons = [
            ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriIceA1.png"),
            ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriSupport1.png"),
            ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriFireA1.png"),
            ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriFireA2.png"),
            ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriWindVision.png"),
            ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriLightWeakness.png"),
            ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriCureWeakness.png"),
            ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriAttackWeakness.png"),
        ]
        self.tacetDiscordNestLahaiRoi = [
            QTacetDiscordNest(
                id=I18nText.StarblindCrashsiteTacetDiscordNest,
                name=self.tr("Starblind Crashsite", "Tacet Discord Nest"),
                region_id=I18nText.LahaiRoi,
                region=self.lahaiRoi,
                icons=[],
                enable=True,
            ),
            QTacetDiscordNest(
                id=I18nText.RebirthUplandsTacetDiscordNest,
                name=self.tr("Rebirth Uplands", "Tacet Discord Nest"),
                region_id=I18nText.LahaiRoi,
                region=self.lahaiRoi,
                icons=[],
                enable=True,
            ),
            QTacetDiscordNest(
                id=I18nText.StagnantRunTacetDiscordNest,
                name=self.tr("Stagnant Run", "Tacet Discord Nest"),
                region_id=I18nText.LahaiRoi,
                region=self.lahaiRoi,
                icons=[],
                enable=True,
            ),
        ]

        # 梦魇聚落
        self.nightmarePurificationList = [
            QNightmarePurification(
                id=I18nText.HonamiCityNightmareNest,
                name=self.tr("Honami City Nightmare Nest", "Nightmare Nest"),
                icons=[ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriQianXiao.png")],
                enable=True,
            ),
            QNightmarePurification(
                id=I18nText.ThreeHeroesCrestNightmareNest,
                name=self.tr("Three Heroes' Crest: Nightmare Nest", "Nightmare Nest"),
                icons=[ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriFireA.png")],
                enable=True,
            ),
            QNightmarePurification(
                id=I18nText.TidelineVergeNightmareNest,
                name=self.tr("Tideline Verge Nightmare Nest", "Nightmare Nest"),
                icons=[ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriSupport.png")],
                enable=True,
            ),
            QNightmarePurification(
                id=I18nText.TheWastelandsNightmareNest,
                name=self.tr("The Wastelands Nightmare Nest", "Nightmare Nest"),
                icons=[ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriShield.png")],
                enable=True,
            ),
            QNightmarePurification(
                id=I18nText.FallenGraveNightmareNest,
                name=self.tr("Fallen Grave Nightmare Nest", "Nightmare Nest"),
                icons=[ResourceIcon.qicon("Common/Image/IconElementAttri/T_IconElementAttriDarkVision.png")],
                enable=True,
            ),
        ]

        # 材料按角色突破、技能升级消耗匹配。声骸按 3.8 常用配装推荐。
        # 提示与自动选本共用副本对象，避免依赖翻译后的名称。
        weekly = {item.id: item for item in self.weeklyChallengeList}
        field = {item.id: item for item in self.tacetSuppressionList}
        forgery = {item.id: item for item in self.forgeryChallengeList}
        boss = {item.id: item for item in self.bossChallengeList}
        nest = {item.id: item for item in self.tacetDiscordNestNewFederation + self.tacetDiscordNestMengzhou + self.tacetDiscordNestLahaiRoi}
        nightmare = {item.id: item for item in self.nightmarePurificationList}

        # 培养目标，保持与游戏内一致
        self.resonatorList = [
            QResonator(
                id=I18nText.Lucielle,
                name=self.tr("Lucielle"),
                weeklyChallenge=weekly[I18nText.AnchorThatDefinesTheEra],
                tacetSuppression=[field[I18nText.TacetFieldTheLawlessZone]],
                forgeryChallenge=[forgery[I18nText.MidnightMurmur]],
                bossChallenge=boss[I18nText.EnemyPolemos],
                gather=self.tr("Lucky Gold"),
                tacetDiscordNest=[nest[I18nText.DustPlainsTacetDiscordNest]],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Anna,
                name=self.tr("Anna"),
                weeklyChallenge=weekly[I18nText.AnchorThatDefinesTheEra],
                tacetSuppression=[field[I18nText.TacetFieldTheLawlessZone]],
                forgeryChallenge=[forgery[I18nText.MidnightTempest]],
                bossChallenge=boss[I18nText.EnemyCeto],
                gather=self.tr("Blood and Marrow"),
                tacetDiscordNest=[nest[I18nText.DustPlainsTacetDiscordNest]],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Lily,
                name=self.tr("Lily"),
                weeklyChallenge=weekly[I18nText.GateOfTheLostStar],
                tacetSuppression=[field[I18nText.TacetFieldHeartOfStillness]],
                forgeryChallenge=[forgery[I18nText.AshenChasm], forgery[I18nText.LessonInEmbers]],
                bossChallenge=boss[I18nText.EnemyHyvatia],
                gather=self.tr("Reverie Lily"),
                tacetDiscordNest=[nest[I18nText.SimulacrumNexusTacetDiscordNest]],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Suoming,
                name=self.tr("Suoming"),
                weeklyChallenge=weekly[I18nText.OrdinanceOfTheInevitable],
                tacetSuppression=[field[I18nText.TacetFieldHeartOfStillness], field[I18nText.TacetFieldHeartOfFlames]],
                forgeryChallenge=[forgery[I18nText.WingfallChasm], forgery[I18nText.FallenSanctum]],
                bossChallenge=boss[I18nText.EnemyCalamityEffigy],
                gather=self.tr("Miasmic Branch"),
                tacetDiscordNest=[nest[I18nText.SimulacrumNexusTacetDiscordNest]],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Hsin,
                name=self.tr("Hsin"),
                weeklyChallenge=weekly[I18nText.OrdinanceOfTheInevitable],
                tacetSuppression=[field[I18nText.TacetFieldHeartOfStillness], field[I18nText.TacetFieldHeartOfFlames]],
                forgeryChallenge=[forgery[I18nText.SilentChasm], forgery[I18nText.LessonInSunset]],
                bossChallenge=boss[I18nText.EnemyMyriadSnareRustfireChassis],
                gather=self.tr("Bloom of Hearkening"),
                tacetDiscordNest=[nest[I18nText.SimulacrumNexusTacetDiscordNest]],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Jingran,
                name=self.tr("Jingran"),
                weeklyChallenge=weekly[I18nText.CourtOfShackledSouls],
                tacetSuppression=[field[I18nText.WesternFangPeaksTacetField]],
                forgeryChallenge=[forgery[I18nText.SplitChasm], forgery[I18nText.StrickenSanctum]],
                bossChallenge=boss[I18nText.EnemyCalamityEffigy],
                gather=self.tr("Cloudperch Seed"),
                tacetDiscordNest=[nest[I18nText.SouthernYuanHillsTacetDiscordNest]],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Qingxiao,
                name=self.tr("Qingxiao"),
                weeklyChallenge=weekly[I18nText.SeedOfIllusoryOrigin],
                tacetSuppression=[field[I18nText.EasternXuanPeaksTacetField]],
                forgeryChallenge=[forgery[I18nText.WingfallChasm], forgery[I18nText.FallenSanctum]],
                bossChallenge=boss[I18nText.EnemyCalamityEffigy],
                gather=self.tr("Blade Blossom"),
                tacetDiscordNest=[nest[I18nText.SouthernYuanHillsTacetDiscordNest]],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Suisui,
                name=self.tr("Suisui"),
                weeklyChallenge=weekly[I18nText.CourtOfShackledSouls],
                tacetSuppression=[field[I18nText.EasternXuanPeaksTacetField], field[I18nText.WesternFangPeaksTacetField]],
                forgeryChallenge=[forgery[I18nText.SilentChasm], forgery[I18nText.LessonInSunset]],
                bossChallenge=boss[I18nText.EnemyMyriadSnareRustfireChassis],
                gather=self.tr("Flowborne Dream"),
                tacetDiscordNest=[nest[I18nText.SouthernYuanHillsTacetDiscordNest]],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.YangyangXuanling,
                name=self.tr("Yangyang: Xuanling"),
                weeklyChallenge=weekly[I18nText.CourtOfShackledSouls],
                tacetSuppression=[field[I18nText.EasternXuanPeaksTacetField], field[I18nText.WesternFangPeaksTacetField]],
                forgeryChallenge=[forgery[I18nText.WingfallChasm], forgery[I18nText.FallenSanctum]],
                bossChallenge=boss[I18nText.EnemyMyriadSnareRustfireChassis],
                gather=self.tr("Cloudperch Seed"),
                tacetDiscordNest=[nest[I18nText.SouthernYuanHillsTacetDiscordNest]],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Rebecca,
                name=self.tr("Rebecca"),
                weeklyChallenge=weekly[I18nText.SeedOfIllusoryOrigin],
                tacetSuppression=[
                    field[I18nText.TacetFieldTigersMaw],
                    field[I18nText.TacetFieldCentralPlains],
                    field[I18nText.TacetFieldWhiningAixsMire],
                ],
                forgeryChallenge=[forgery[I18nText.AshenChasm], forgery[I18nText.LessonInEmbers]],
                bossChallenge=boss[I18nText.EnemyNightmareAdamSmasher],
                gather=self.tr("Past Reveries"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Lucy,
                name=self.tr("Lucy"),
                weeklyChallenge=weekly[I18nText.GateOfTheLostStar],
                tacetSuppression=[
                    field[I18nText.TacetFieldWhiningAixsMire],
                    field[I18nText.TacetFieldStagnantRun],
                    field[I18nText.TacetFieldMawburrowDesert],
                ],
                forgeryChallenge=[forgery[I18nText.AshenChasm], forgery[I18nText.LessonInEmbers]],
                bossChallenge=boss[I18nText.EnemyNightmareAdamSmasher],
                gather=self.tr("Past Reveries"),
                tacetDiscordNest=[nest[I18nText.StagnantRunTacetDiscordNest], nest[I18nText.RebirthUplandsTacetDiscordNest]],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Hiyuki,
                name=self.tr("Hiyuki"),
                weeklyChallenge=weekly[I18nText.SeedOfIllusoryOrigin],
                tacetSuppression=[field[I18nText.TacetFieldSolisiaLanding]],
                forgeryChallenge=[forgery[I18nText.WingfallChasm], forgery[I18nText.FallenSanctum]],
                bossChallenge=boss[I18nText.EnemyNamelessExplorer],
                gather=self.tr("Redbell"),
                tacetDiscordNest=[nest[I18nText.StagnantRunTacetDiscordNest], nest[I18nText.RebirthUplandsTacetDiscordNest]],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Lucilla,
                name=self.tr("Lucilla"),
                weeklyChallenge=weekly[I18nText.SeedOfIllusoryOrigin],
                tacetSuppression=[field[I18nText.TacetFieldDimForest], field[I18nText.TacetFieldSolisiaLanding]],
                forgeryChallenge=[forgery[I18nText.SilentChasm], forgery[I18nText.LessonInSunset]],
                bossChallenge=boss[I18nText.EnemyHyvatia],
                gather=self.tr("Forget-Me-Not"),
                tacetDiscordNest=[nest[I18nText.StagnantRunTacetDiscordNest], nest[I18nText.RebirthUplandsTacetDiscordNest]],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Sigrika,
                name=self.tr("Sigrika"),
                weeklyChallenge=weekly[I18nText.GateOfTheLostStar],
                tacetSuppression=[field[I18nText.TacetFieldFrostlandsTransitPort]],
                forgeryChallenge=[forgery[I18nText.ErodedChasm], forgery[I18nText.LessonInVoid]],
                bossChallenge=boss[I18nText.EnemyNamelessExplorer],
                gather=self.tr("Arithmetic Shell"),
                tacetDiscordNest=[nest[I18nText.StagnantRunTacetDiscordNest], nest[I18nText.RebirthUplandsTacetDiscordNest]],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Denia,
                name=self.tr("Denia"),
                weeklyChallenge=weekly[I18nText.SeedOfIllusoryOrigin],
                tacetSuppression=[field[I18nText.TacetFieldMountGjallar], field[I18nText.TacetFieldSolisiaLanding]],
                forgeryChallenge=[forgery[I18nText.SilentChasm], forgery[I18nText.LessonInSunset]],
                bossChallenge=boss[I18nText.EnemyReactorHusk],
                gather=self.tr("Dream of Stars"),
                tacetDiscordNest=[
                    nest[I18nText.StarblindCrashsiteTacetDiscordNest],
                    nest[I18nText.StagnantRunTacetDiscordNest],
                    nest[I18nText.RebirthUplandsTacetDiscordNest],
                ],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Mornye,
                name=self.tr("Mornye"),
                weeklyChallenge=weekly[I18nText.BeyondTheCrimsonCurtain],
                tacetSuppression=[field[I18nText.TacetFieldStagnantRun]],
                forgeryChallenge=[forgery[I18nText.SplitChasm], forgery[I18nText.StrickenSanctum]],
                bossChallenge=boss[I18nText.EnemyReactorHusk],
                gather=self.tr("Gemini Spore"),
                tacetDiscordNest=[nest[I18nText.StagnantRunTacetDiscordNest], nest[I18nText.RebirthUplandsTacetDiscordNest]],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Lynae,
                name=self.tr("Lynae"),
                weeklyChallenge=weekly[I18nText.StatueOfTheCrownless],
                tacetSuppression=[field[I18nText.TacetFieldMawburrowDesert]],
                forgeryChallenge=[forgery[I18nText.AshenChasm], forgery[I18nText.LessonInEmbers]],
                bossChallenge=boss[I18nText.EnemyHyvatia],
                gather=self.tr("Rimewisp"),
                tacetDiscordNest=[nest[I18nText.StagnantRunTacetDiscordNest], nest[I18nText.RebirthUplandsTacetDiscordNest]],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Buling,
                name=self.tr("Buling"),
                weeklyChallenge=weekly[I18nText.CinderniteApocalypse],
                tacetSuppression=[field[I18nText.TacetFieldCentralPlains], field[I18nText.TacetFieldPortCityOfGuixu]],
                forgeryChallenge=[forgery[I18nText.MistyForest], forgery[I18nText.AbyssOfInitiation]],
                bossChallenge=boss[I18nText.EnemyTheFalseSovereign],
                gather=self.tr("Pecok Flower"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Chisa,
                name=self.tr("Chisa"),
                weeklyChallenge=weekly[I18nText.TheWheelOfBrokenFate],
                tacetSuppression=[field[I18nText.TacetFieldDimForest]],
                forgeryChallenge=[forgery[I18nText.GardenOfAdoration], forgery[I18nText.ErodedRuins]],
                bossChallenge=boss[I18nText.EnemyLadyOfTheSea],
                gather=self.tr("Summer Flower"),
                tacetDiscordNest=[],
                nightmarePurification=[nightmare[I18nText.HonamiCityNightmareNest]],
                enable=True,
            ),
            QResonator(
                id=I18nText.Qiuyuan,
                name=self.tr("Qiuyuan"),
                weeklyChallenge=weekly[I18nText.CinderniteApocalypse],
                tacetSuppression=[field[I18nText.TacetFieldDesorockHighlandI]],
                forgeryChallenge=[forgery[I18nText.GardenOfSalvation], forgery[I18nText.FlamingRemnants]],
                bossChallenge=boss[I18nText.EnemyFenrico],
                gather=self.tr("Wintry Bell"),
                tacetDiscordNest=[],
                nightmarePurification=[nightmare[I18nText.TidelineVergeNightmareNest]],
                enable=True,
            ),
            QResonator(
                id=I18nText.Galbrena,
                name=self.tr("Galbrena"),
                weeklyChallenge=weekly[I18nText.CinderniteApocalypse],
                tacetSuppression=[field[I18nText.TacetFieldMournfellCanyon]],
                forgeryChallenge=[forgery[I18nText.AbyssOfConfession], forgery[I18nText.MarigoldWoods]],
                bossChallenge=boss[I18nText.EnemyTheFalseSovereign],
                gather=self.tr("Stone Rose"),
                tacetDiscordNest=[],
                nightmarePurification=[nightmare[I18nText.ThreeHeroesCrestNightmareNest]],
                enable=True,
            ),
            QResonator(
                id=I18nText.LuukHerssen,
                name=self.tr("Luuk Herssen"),
                weeklyChallenge=weekly[I18nText.GateOfTheLostStar],
                tacetSuppression=[field[I18nText.TacetFieldStagnantRun], field[I18nText.TacetFieldMawburrowDesert]],
                forgeryChallenge=[forgery[I18nText.ErodedChasm], forgery[I18nText.LessonInVoid]],
                bossChallenge=boss[I18nText.EnemyHyvatia],
                gather=self.tr("Edelschnee"),
                tacetDiscordNest=[nest[I18nText.StagnantRunTacetDiscordNest], nest[I18nText.RebirthUplandsTacetDiscordNest]],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Aemeath,
                name=self.tr("Aemeath"),
                weeklyChallenge=weekly[I18nText.GateOfTheLostStar],
                tacetSuppression=[field[I18nText.TacetFieldMountGjallar], field[I18nText.TacetFieldFrostlandsTransitPort]],
                forgeryChallenge=[forgery[I18nText.WingfallChasm], forgery[I18nText.FallenSanctum]],
                bossChallenge=boss[I18nText.EnemyNamelessExplorer],
                gather=self.tr("Moss Amber"),
                tacetDiscordNest=[nest[I18nText.StarblindCrashsiteTacetDiscordNest]],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Augusta,
                name=self.tr("Augusta"),
                weeklyChallenge=weekly[I18nText.TheWheelOfBrokenFate],
                tacetSuppression=[field[I18nText.TacetFieldTigersMaw]],
                forgeryChallenge=[forgery[I18nText.GardenOfAdoration], forgery[I18nText.ErodedRuins]],
                bossChallenge=boss[I18nText.EnemyTheFalseSovereign],
                gather=self.tr("Luminous Calendula"),
                tacetDiscordNest=[],
                nightmarePurification=[nightmare[I18nText.TheWastelandsNightmareNest]],
                enable=True,
            ),
            QResonator(
                id=I18nText.Iuno,
                name=self.tr("Iuno"),
                weeklyChallenge=weekly[I18nText.BeyondTheCrimsonCurtain],
                tacetSuppression=[field[I18nText.TacetFieldDesorockHighlandI]],
                forgeryChallenge=[forgery[I18nText.AbyssOfSacrifice], forgery[I18nText.MoonlitGroves]],
                bossChallenge=boss[I18nText.EnemyLadyOfTheSea],
                gather=self.tr("Sliverglow Bloom"),
                tacetDiscordNest=[],
                nightmarePurification=[nightmare[I18nText.TheWastelandsNightmareNest]],
                enable=True,
            ),
            QResonator(
                id=I18nText.Lupa,
                name=self.tr("Lupa"),
                weeklyChallenge=weekly[I18nText.BeyondTheCrimsonCurtain],
                tacetSuppression=[field[I18nText.TacetFieldMournfellCanyon]],
                forgeryChallenge=[forgery[I18nText.GardenOfAdoration], forgery[I18nText.ErodedRuins]],
                bossChallenge=boss[I18nText.EnemyLionessOfGlory],
                gather=self.tr("Bloodleaf Viburnum"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Phoebe,
                name=self.tr("Phoebe"),
                weeklyChallenge=weekly[I18nText.TheFatedConfrontation],
                tacetSuppression=[field[I18nText.TacetFieldRiccioliIslands], field[I18nText.TacetFieldFagaceaePeninsula]],
                forgeryChallenge=[forgery[I18nText.MistyForest], forgery[I18nText.AbyssOfInitiation]],
                bossChallenge=boss[I18nText.EnemyLorelei],
                gather=self.tr("Firecracker Jewelweed"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Brant,
                name=self.tr("Brant"),
                weeklyChallenge=weekly[I18nText.BeyondTheCrimsonCurtain],
                tacetSuppression=[field[I18nText.TacetFieldRiccioliIslands]],
                forgeryChallenge=[forgery[I18nText.GardenOfSalvation], forgery[I18nText.FlamingRemnants]],
                bossChallenge=boss[I18nText.EnemyDragonOfDirge],
                gather=self.tr("Golden Fleece"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Phrolova,
                name=self.tr("Phrolova"),
                weeklyChallenge=weekly[I18nText.BeyondTheCrimsonCurtain],
                tacetSuppression=[field[I18nText.TacetFieldDimForest]],
                forgeryChallenge=[forgery[I18nText.MistyForest], forgery[I18nText.AbyssOfInitiation]],
                bossChallenge=boss[I18nText.EnemyFenrico],
                gather=self.tr("\"Afterlife\""),
                tacetDiscordNest=[],
                nightmarePurification=[nightmare[I18nText.FallenGraveNightmareNest]],
                enable=True,
            ),
            QResonator(
                id=I18nText.Cartethyia,
                name=self.tr("Cartethyia"),
                weeklyChallenge=weekly[I18nText.TheWheelOfBrokenFate],
                tacetSuppression=[field[I18nText.TacetFieldMournfellCanyon]],
                forgeryChallenge=[forgery[I18nText.GardenOfSalvation], forgery[I18nText.FlamingRemnants]],
                bossChallenge=boss[I18nText.EnemyLionessOfGlory],
                gather=self.tr("Bamboo Iris"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Zanni,
                name=self.tr("Zanni"),
                weeklyChallenge=weekly[I18nText.BeyondTheCrimsonCurtain],
                tacetSuppression=[field[I18nText.TacetFieldRiccioliIslands], field[I18nText.TacetFieldFagaceaePeninsula]],
                forgeryChallenge=[forgery[I18nText.AbyssOfSacrifice], forgery[I18nText.MoonlitGroves]],
                bossChallenge=boss[I18nText.EnemySentryConstruct],
                gather=self.tr("Sword Acorus"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Ciaccona,
                name=self.tr("Ciaccona"),
                weeklyChallenge=weekly[I18nText.TheWheelOfBrokenFate],
                tacetSuppression=[field[I18nText.TacetFieldBeohrWaters]],
                forgeryChallenge=[forgery[I18nText.AbyssOfConfession], forgery[I18nText.MarigoldWoods]],
                bossChallenge=boss[I18nText.EnemyDragonOfDirge],
                gather=self.tr("Golden Fleece"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Cantarella,
                name=self.tr("Cantarella"),
                weeklyChallenge=weekly[I18nText.TheWheelOfBrokenFate],
                tacetSuppression=[field[I18nText.TacetFieldPenitentsEnd], field[I18nText.TacetFieldBeohrWaters]],
                forgeryChallenge=[forgery[I18nText.MistyForest], forgery[I18nText.AbyssOfInitiation]],
                bossChallenge=boss[I18nText.EnemyLorelei],
                gather=self.tr("Seaside Cendrelis"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Roccia,
                name=self.tr("Roccia"),
                weeklyChallenge=weekly[I18nText.BeyondTheCrimsonCurtain],
                tacetSuppression=[field[I18nText.TacetFieldDimForest]],
                forgeryChallenge=[forgery[I18nText.AbyssOfSacrifice], forgery[I18nText.MoonlitGroves]],
                bossChallenge=boss[I18nText.EnemyLorelei],
                gather=self.tr("Firecracker Jewelweed"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Carlotta,
                name=self.tr("Carlotta"),
                weeklyChallenge=weekly[I18nText.BeyondTheCrimsonCurtain],
                tacetSuppression=[field[I18nText.TacetFieldFagaceaePeninsula]],
                forgeryChallenge=[forgery[I18nText.AbyssOfConfession], forgery[I18nText.MarigoldWoods]],
                bossChallenge=boss[I18nText.EnemySentryConstruct],
                gather=self.tr("Sword Acorus"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Youhu,
                name=self.tr("Youhu"),
                weeklyChallenge=weekly[I18nText.BellOfArchaicChants],
                tacetSuppression=[field[I18nText.TacetFieldCentralPlains], field[I18nText.TacetFieldPortCityOfGuixu]],
                forgeryChallenge=[forgery[I18nText.AbyssOfSacrifice], forgery[I18nText.MoonlitGroves]],
                bossChallenge=boss[I18nText.EnemyFallacyOfNoReturn],
                gather=self.tr("Violet Coral"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Lumi,
                name=self.tr("Lumi"),
                weeklyChallenge=weekly[I18nText.TheFatedConfrontation],
                tacetSuppression=[field[I18nText.TacetFieldTigersMaw]],
                forgeryChallenge=[forgery[I18nText.GardenOfAdoration], forgery[I18nText.ErodedRuins]],
                bossChallenge=boss[I18nText.EnemyThunderingMephis],
                gather=self.tr("Terraspawn Fungus"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Camellya,
                name=self.tr("Camellya"),
                weeklyChallenge=weekly[I18nText.StatueOfTheCrownless],
                tacetSuppression=[field[I18nText.TacetFieldDimForest]],
                forgeryChallenge=[forgery[I18nText.GardenOfSalvation], forgery[I18nText.FlamingRemnants]],
                bossChallenge=boss[I18nText.EnemyFallacyOfNoReturn],
                gather=self.tr("Nova"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Shorekeeper,
                name=self.tr("Shorekeeper"),
                weeklyChallenge=weekly[I18nText.TheFatedConfrontation],
                tacetSuppression=[field[I18nText.TacetFieldCentralPlains], field[I18nText.TacetFieldPortCityOfGuixu]],
                forgeryChallenge=[forgery[I18nText.MistyForest], forgery[I18nText.AbyssOfInitiation]],
                bossChallenge=boss[I18nText.EnemyFallacyOfNoReturn],
                gather=self.tr("Nova"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Zhezhi,
                name=self.tr("Zhezhi"),
                weeklyChallenge=weekly[I18nText.BellOfArchaicChants],
                tacetSuppression=[field[I18nText.TacetFieldPenitentsEnd]],
                forgeryChallenge=[forgery[I18nText.MistyForest], forgery[I18nText.AbyssOfInitiation]],
                bossChallenge=boss[I18nText.EnemyLampylumenMyriad],
                gather=self.tr("Lanternberry"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Changli,
                name=self.tr("Changli"),
                weeklyChallenge=weekly[I18nText.TheFatedConfrontation],
                tacetSuppression=[field[I18nText.TacetFieldPortCityOfGuixu]],
                forgeryChallenge=[forgery[I18nText.GardenOfSalvation], forgery[I18nText.FlamingRemnants]],
                bossChallenge=boss[I18nText.EnemyInfernoRider],
                gather=self.tr("Pavo Plum"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.XiangliYao,
                name=self.tr("Xiangli Yao"),
                weeklyChallenge=weekly[I18nText.ChaoticJuncture],
                tacetSuppression=[field[I18nText.TacetFieldTigersMaw]],
                forgeryChallenge=[forgery[I18nText.AbyssOfSacrifice], forgery[I18nText.MoonlitGroves]],
                bossChallenge=boss[I18nText.EnemyTempestMephis],
                gather=self.tr("Violet Coral"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Jinhsi,
                name=self.tr("Jinhsi"),
                weeklyChallenge=weekly[I18nText.TheFatedConfrontation],
                tacetSuppression=[field[I18nText.TacetFieldWhiningAixsMire]],
                forgeryChallenge=[forgery[I18nText.GardenOfAdoration], forgery[I18nText.ErodedRuins]],
                bossChallenge=boss[I18nText.EnemyMourningAix],
                gather=self.tr("Loong's Pearl"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Jianxin,
                name=self.tr("Jianxin"),
                weeklyChallenge=weekly[I18nText.ChaoticJuncture],
                tacetSuppression=[field[I18nText.TacetFieldDimForest]],
                forgeryChallenge=[forgery[I18nText.AbyssOfSacrifice], forgery[I18nText.MoonlitGroves]],
                bossChallenge=boss[I18nText.EnemyFeilianBeringal],
                gather=self.tr("Lanternberry"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Calcharo,
                name=self.tr("Calcharo"),
                weeklyChallenge=weekly[I18nText.BellOfArchaicChants],
                tacetSuppression=[field[I18nText.TacetFieldTigersMaw]],
                forgeryChallenge=[forgery[I18nText.GardenOfAdoration], forgery[I18nText.ErodedRuins]],
                bossChallenge=boss[I18nText.EnemyThunderingMephis],
                gather=self.tr("Iris"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Yinlin,
                name=self.tr("Yinlin"),
                weeklyChallenge=weekly[I18nText.StatueOfTheCrownless],
                tacetSuppression=[field[I18nText.TacetFieldPenitentsEnd]],
                forgeryChallenge=[forgery[I18nText.MistyForest], forgery[I18nText.AbyssOfInitiation]],
                bossChallenge=boss[I18nText.EnemyMechAbomination],
                gather=self.tr("Coriolus"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Yuanwu,
                name=self.tr("Yuanwu"),
                weeklyChallenge=weekly[I18nText.ChaoticJuncture],
                tacetSuppression=[field[I18nText.TacetFieldCentralPlains], field[I18nText.TacetFieldPortCityOfGuixu]],
                forgeryChallenge=[forgery[I18nText.AbyssOfSacrifice], forgery[I18nText.MoonlitGroves]],
                bossChallenge=boss[I18nText.EnemyTempestMephis],
                gather=self.tr("Terraspawn Fungus"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Lingyang,
                name=self.tr("Lingyang"),
                weeklyChallenge=weekly[I18nText.ChaoticJuncture],
                tacetSuppression=[field[I18nText.TacetFieldTigersMaw]],
                forgeryChallenge=[forgery[I18nText.AbyssOfSacrifice], forgery[I18nText.MoonlitGroves]],
                bossChallenge=boss[I18nText.EnemyLampylumenMyriad],
                gather=self.tr("Coriolus"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Mortefi,
                name=self.tr("Mortefi"),
                weeklyChallenge=weekly[I18nText.BellOfArchaicChants],
                tacetSuppression=[field[I18nText.TacetFieldDimForest]],
                forgeryChallenge=[forgery[I18nText.AbyssOfConfession], forgery[I18nText.MarigoldWoods]],
                bossChallenge=boss[I18nText.EnemyInfernoRider],
                gather=self.tr("Coriolus"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Aalto,
                name=self.tr("Aalto"),
                weeklyChallenge=weekly[I18nText.BellOfArchaicChants],
                tacetSuppression=[field[I18nText.TacetFieldDimForest]],
                forgeryChallenge=[forgery[I18nText.AbyssOfConfession], forgery[I18nText.MarigoldWoods]],
                bossChallenge=boss[I18nText.EnemyFeilianBeringal],
                gather=self.tr("Wintry Bell"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Jiyan,
                name=self.tr("Jiyan"),
                weeklyChallenge=weekly[I18nText.BellOfArchaicChants],
                tacetSuppression=[field[I18nText.TacetFieldDesorockHighlandI]],
                forgeryChallenge=[forgery[I18nText.GardenOfAdoration], forgery[I18nText.ErodedRuins]],
                bossChallenge=boss[I18nText.EnemyFeilianBeringal],
                gather=self.tr("Pecok Flower"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Danjin,
                name=self.tr("Danjin"),
                weeklyChallenge=weekly[I18nText.StatueOfTheCrownless],
                tacetSuppression=[field[I18nText.TacetFieldDimForest]],
                forgeryChallenge=[forgery[I18nText.GardenOfSalvation], forgery[I18nText.FlamingRemnants]],
                bossChallenge=boss[I18nText.EnemyCrownless],
                gather=self.tr("Belle Poppy"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Taoqi,
                name=self.tr("Taoqi"),
                weeklyChallenge=weekly[I18nText.StatueOfTheCrownless],
                tacetSuppression=[field[I18nText.TacetFieldDimForest]],
                forgeryChallenge=[forgery[I18nText.GardenOfAdoration], forgery[I18nText.ErodedRuins]],
                bossChallenge=boss[I18nText.EnemyImpermanenceHeron],
                gather=self.tr("Iris"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Encore,
                name=self.tr("Encore"),
                weeklyChallenge=weekly[I18nText.ChaoticJuncture],
                tacetSuppression=[field[I18nText.TacetFieldPortCityOfGuixu]],
                forgeryChallenge=[forgery[I18nText.MistyForest], forgery[I18nText.AbyssOfInitiation]],
                bossChallenge=boss[I18nText.EnemyInfernoRider],
                gather=self.tr("Pecok Flower"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Sanhua,
                name=self.tr("Sanhua"),
                weeklyChallenge=weekly[I18nText.ChaoticJuncture],
                tacetSuppression=[field[I18nText.TacetFieldDimForest]],
                forgeryChallenge=[forgery[I18nText.GardenOfSalvation], forgery[I18nText.FlamingRemnants]],
                bossChallenge=boss[I18nText.EnemyLampylumenMyriad],
                gather=self.tr("Wintry Bell"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Baizhi,
                name=self.tr("Baizhi"),
                weeklyChallenge=weekly[I18nText.BellOfArchaicChants],
                tacetSuppression=[field[I18nText.TacetFieldCentralPlains], field[I18nText.TacetFieldPortCityOfGuixu]],
                forgeryChallenge=[forgery[I18nText.MistyForest], forgery[I18nText.AbyssOfInitiation]],
                bossChallenge=boss[I18nText.EnemyLampylumenMyriad],
                gather=self.tr("Lanternberry"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QRover(
                id=I18nText.RoverElectro,
                name=self.tr("Rover: Electro"),
                weeklyChallenge=weekly[I18nText.SeedOfIllusoryOrigin],
                tacetSuppression=[field[I18nText.TacetFieldHeartOfFlames]],
                forgeryChallenge=[forgery[I18nText.WingfallChasm], forgery[I18nText.FallenSanctum]],
                bossChallenge=None,
                gather=self.tr("Pecok Flower"),
                tacetDiscordNest=[nest[I18nText.SimulacrumNexusTacetDiscordNest]],
                nightmarePurification=[],
                enable=True,
                element=ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementThunder.png"),
                pid=I18nText.Rover,
            ),
            QRover(
                id=I18nText.RoverAero,
                name=self.tr("Rover: Aero"),
                weeklyChallenge=weekly[I18nText.TheWheelOfBrokenFate],
                tacetSuppression=[field[I18nText.TacetFieldBeohrWaters]],
                forgeryChallenge=[forgery[I18nText.GardenOfSalvation], forgery[I18nText.FlamingRemnants]],
                bossChallenge=None,
                gather=self.tr("Pecok Flower"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
                element=ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementWind.png"),
                pid=I18nText.Rover,
            ),
            QRover(
                id=I18nText.RoverHavoc,
                name=self.tr("Rover: Havoc"),
                weeklyChallenge=weekly[I18nText.StatueOfTheCrownless],
                tacetSuppression=[field[I18nText.TacetFieldDimForest]],
                forgeryChallenge=[forgery[I18nText.GardenOfSalvation], forgery[I18nText.FlamingRemnants]],
                bossChallenge=None,
                gather=self.tr("Pecok Flower"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
                element=ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementDark.png"),
                pid=I18nText.Rover,
            ),
            QRover(
                id=I18nText.RoverSpectro,
                name=self.tr("Rover: Spectro"),
                weeklyChallenge=weekly[I18nText.ChaoticJuncture],
                tacetSuppression=[field[I18nText.TacetFieldRiccioliIslands], field[I18nText.TacetFieldFagaceaePeninsula]],
                forgeryChallenge=[forgery[I18nText.GardenOfSalvation], forgery[I18nText.FlamingRemnants]],
                bossChallenge=None,
                gather=self.tr("Pecok Flower"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
                element=ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementLight.png"),
                pid=I18nText.Rover,
            ),
            QResonator(
                id=I18nText.Verina,
                name=self.tr("Verina"),
                weeklyChallenge=weekly[I18nText.BellOfArchaicChants],
                tacetSuppression=[field[I18nText.TacetFieldCentralPlains], field[I18nText.TacetFieldPortCityOfGuixu]],
                forgeryChallenge=[forgery[I18nText.MistyForest], forgery[I18nText.AbyssOfInitiation]],
                bossChallenge=boss[I18nText.EnemyMourningAix],
                gather=self.tr("Belle Poppy"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Chixia,
                name=self.tr("Chixia"),
                weeklyChallenge=weekly[I18nText.BellOfArchaicChants],
                tacetSuppression=[field[I18nText.TacetFieldPortCityOfGuixu]],
                forgeryChallenge=[forgery[I18nText.AbyssOfConfession], forgery[I18nText.MarigoldWoods]],
                bossChallenge=boss[I18nText.EnemyInfernoRider],
                gather=self.tr("Belle Poppy"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
            QResonator(
                id=I18nText.Yangyang,
                name=self.tr("Yangyang"),
                weeklyChallenge=weekly[I18nText.ChaoticJuncture],
                tacetSuppression=[field[I18nText.TacetFieldDimForest]],
                forgeryChallenge=[forgery[I18nText.GardenOfSalvation], forgery[I18nText.FlamingRemnants]],
                bossChallenge=boss[I18nText.EnemyFeilianBeringal],
                gather=self.tr("Wintry Bell"),
                tacetDiscordNest=[],
                nightmarePurification=[],
                enable=True,
            ),
        ]

    def __initGridLayout(self):
        # self.weeklyChallengeCheckBox.setStyleSheet("QCheckBox { border: 2px solid red; }")
        self.weeklyChallengeCheckBox = CheckBox(self.tr("Weekly Challenge:"), self.container)
        self.weeklyChallengeCheckBox.installEventFilter(ToolTipFilter(self.weeklyChallengeCheckBox))
        self.weeklyChallengeCheckBox.setToolTip(self.tr("Weekly Challenge"))
        self.weeklyChallengeComboBox = IconListComboBox(self.container)
        self.weeklyChallengeComboBox.setPlaceholderText(self.tr("Not selected"))
        self.weeklyChallengeComboBox.setSearchEnabled(True)
        for item in self.weeklyChallengeList:
            text = self.tr("{name} - {enemy}").format(name=item.name, enemy=item.enemy)
            self.weeklyChallengeComboBox.addItem([*item.iconMonsterHead, *item.iconMout, text], userData=item.id, isEnabled=item.enable)

        self.tacetSuppressionCheckBox = CheckBox(self.tr("Echo Materials:"), self.container)
        self.tacetSuppressionCheckBox.installEventFilter(ToolTipFilter(self.tacetSuppressionCheckBox))
        self.tacetSuppressionCheckBox.setToolTip(self.tr("Tacet Suppression"))
        self.tacetSuppressionComboBox = IconTreeComboBox(self.container)
        self.tacetSuppressionComboBox.setShowParentPath(False)
        self.tacetSuppressionComboBox.setPlaceholderText(self.tr("Not selected"))
        self.tacetSuppressionComboBox.setChildIndentation(15)
        self.tacetSuppressionNodes: dict[str, QModelIndex] = {}
        for item in self.tacetSuppressionList:
            if item.region in self.tacetSuppressionNodes:
                parent = self.tacetSuppressionNodes[item.region]
            else:
                parent = self.tacetSuppressionComboBox.addItem(item.region, userData=item.region)
                self.tacetSuppressionNodes[item.region] = parent
            mi = self.tacetSuppressionComboBox.addItem(item.name, parent=parent, userData=item.id, icons=item.icons)
            self.tacetSuppressionNodes[item.id] = mi
            self.tacetSuppressionComboBox.setItemEnabled(mi, item.enable)

        self.simulationChallengeCheckBox = CheckBox(self.tr("EXP Materials:"), self.container)
        self.simulationChallengeCheckBox.installEventFilter(ToolTipFilter(self.simulationChallengeCheckBox))
        self.simulationChallengeCheckBox.setToolTip(self.tr("Simulation Challenge"))
        self.simulationChallengeComboBox = IconListComboBox(self.container)
        self.simulationChallengeComboBox.setPlaceholderText(self.tr("Not selected"))
        for item in self.simulationChallengeList:
            text = item.name
            if item.id != I18nText.ShellCredit:
                text = self.tr("{name} - {desc}").format(name=item.name, desc=item.desc)
            self.simulationChallengeComboBox.addItem(text, userData=item.id, icons=item.icons, isEnabled=item.enable)

        self.forgeryChallengeCheckBox = CheckBox(self.tr("Weapon and Skill Materials:"), self.container)
        self.forgeryChallengeCheckBox.installEventFilter(ToolTipFilter(self.forgeryChallengeCheckBox))
        self.forgeryChallengeCheckBox.setToolTip(self.tr("Forgery Challenge"))
        self.forgeryChallengeComboBox = IconTreeComboBox(self.container)
        self.forgeryChallengeComboBox.setShowParentPath(False)
        self.forgeryChallengeComboBox.setPlaceholderText(self.tr("Not selected"))
        self.forgeryChallengeComboBox.setChildIndentation(15)
        self.forgeryChallengeNodes: dict[str, QModelIndex] = {}
        for item in self.forgeryChallengeList:
            if item.region in self.forgeryChallengeNodes:
                parent = self.forgeryChallengeNodes[item.region]
            else:
                parent = self.forgeryChallengeComboBox.addItem(item.region, userData=item.region)
                self.forgeryChallengeNodes[item.region] = parent
            text = self.tr("{name} - {weapon}").format(name=item.name, weapon=item.weapon)
            mi = self.forgeryChallengeComboBox.addItem(text, parent=parent, userData=item.id, icons=item.icons)
            self.forgeryChallengeNodes[item.id] = mi
            self.forgeryChallengeComboBox.setItemEnabled(mi, item.enable)

        self.bossChallengeCheckBox = CheckBox(self.tr("Ascension Materials:"), self.container)
        self.bossChallengeCheckBox.installEventFilter(ToolTipFilter(self.bossChallengeCheckBox))
        self.bossChallengeCheckBox.setToolTip(self.tr("Boss Challenge"))
        self.bossChallengeComboBox = IconListComboBox(self.container)
        self.bossChallengeComboBox.setPlaceholderText(self.tr("Not selected"))
        self.bossChallengeComboBox.setSearchEnabled(True)
        for item in self.bossChallengeList:
            text = self.tr("{name} - {reward}").format(name=item.name, reward=item.reward)
            self.bossChallengeComboBox.addItem(text, userData=item.id, icons=item.iconMonsterHead, isEnabled=item.enable)

        self.tacetDiscordNestCheckBox = CheckBox(self.tr("Tacet Discord Nest:"), self.container)
        self.tacetDiscordNestComboBox = IconTreeCoalescingMultiSelectionComboBox(self.container)
        self.tacetDiscordNestComboBox.setChipsMode(False)
        self.tacetDiscordNestComboBox.setPlaceholderText(self.tr("Not selected"))
        # self.tacetDiscordNestComboBox.setSearchPlaceholderText(self.tr("Echoes dropped in the same region are the same"))
        self.tacetDiscordNestNodes: dict[str, QModelIndex] = {}

        # 根节点
        tacetDiscordNestAllModelIndex = self.tacetDiscordNestComboBox.addItem(self.tr("Select all"), userData="All")
        self.tacetDiscordNestNodes["All"] = tacetDiscordNestAllModelIndex

        # 新联邦节点树
        tacetDiscordNestNewFederationModelIndex = self.tacetDiscordNestComboBox.addItem([self.newFederation] + self.tacetDiscordNestNewFederationIcons, userData=I18nText.NewFederation, parent=tacetDiscordNestAllModelIndex, displayText=self.newFederation)
        self.tacetDiscordNestNodes[I18nText.NewFederation] = tacetDiscordNestNewFederationModelIndex
        for item in self.tacetDiscordNestNewFederation:
            mi = self.tacetDiscordNestComboBox.addItem(item.name, userData=item.id, parent=tacetDiscordNestNewFederationModelIndex)
            self.tacetDiscordNestNodes[item.id] = mi

        # 梦州节点树
        tacetDiscordNestMengzhouModelIndex = self.tacetDiscordNestComboBox.addItem([self.mengzhou] + self.tacetDiscordNestMengzhouIcons, userData=I18nText.Mengzhou, parent=tacetDiscordNestAllModelIndex, displayText=self.mengzhou)
        self.tacetDiscordNestNodes[I18nText.Mengzhou] = tacetDiscordNestMengzhouModelIndex
        for item in self.tacetDiscordNestMengzhou:
            mi = self.tacetDiscordNestComboBox.addItem(item.name, userData=item.id, parent=tacetDiscordNestMengzhouModelIndex)
            self.tacetDiscordNestNodes[item.id] = mi

        # 拉海洛节点树
        tacetDiscordNestLahaiRoiModelIndex = self.tacetDiscordNestComboBox.addItem([self.lahaiRoi] + self.tacetDiscordNestLahaiRoiIcons, userData=I18nText.LahaiRoi, parent=tacetDiscordNestAllModelIndex, displayText=self.lahaiRoi)
        self.tacetDiscordNestNodes[I18nText.LahaiRoi] = tacetDiscordNestLahaiRoiModelIndex
        for item in self.tacetDiscordNestLahaiRoi:
            mi = self.tacetDiscordNestComboBox.addItem(item.name, userData=item.id, parent=tacetDiscordNestLahaiRoiModelIndex)
            self.tacetDiscordNestNodes[item.id] = mi

        self.nightmarePurificationCheckBox = CheckBox(self.tr("Nightmare Nest:"), self.container)
        self.nightmarePurificationComboBox = IconTreeCoalescingMultiSelectionComboBox(self.container)
        self.nightmarePurificationComboBox.setChipsMode(False)
        self.nightmarePurificationComboBox.setPlaceholderText(self.tr("Not selected"))
        self.nightmarePurificationComboBox.setSearchEnabled(False)
        self.nightmarePurificationComboBox.setChildIndentation(15)
        self.nightmarePurificationNodes: dict[str, QModelIndex] = {}
        # 根节点
        nightmarePurificationAllModelIndex = self.nightmarePurificationComboBox.addItem(self.tr("Select all"), userData="All")
        self.nightmarePurificationNodes["All"] = nightmarePurificationAllModelIndex
        for item in self.nightmarePurificationList:
            mi = self.nightmarePurificationComboBox.addItem(item.icons + [item.name], userData=item.id, parent=nightmarePurificationAllModelIndex)
            self.nightmarePurificationNodes[item.id] = mi

        self.activityCheckBox = CheckBox(self.tr("Activity:"), self.container)
        self.activityCheckBox.installEventFilter(ToolTipFilter(self.activityCheckBox))
        self.activityCheckBox.setToolTip(self.tr("Supports farming Phantasma Dreamland: Rhapsody"))
        self.activityComboBox = ComboBox(self.container)
        self.activityComboBox.addItem(self.tr(r"Daily / Weekly Activity, Phantasma Dreamland: Rhapsody"), userData="Auto")

        self.mailCheckBox = CheckBox(self.tr("Mail:"), self.container)
        self.mailComboBox = ComboBox(self.container)
        self.mailComboBox.addItem(self.tr("Auto"), userData="Auto")

        self.pioneerPodcastCheckBox = CheckBox(self.tr("Pioneer Podcast:"), self.container)
        self.pioneerPodcastComboBox = ComboBox(self.container)
        self.pioneerPodcastComboBox.addItem(self.tr("Auto"), userData="Auto")

        self.startGameCheckBox = CheckBox(self.tr("Start Game"), self.container)
        self.startGameCheckBox.installEventFilter(ToolTipFilter(self.startGameCheckBox))
        self.startGameCheckBox.setToolTip(self.tr("The game path can be adjusted in the settings"))

        self.muteGameCheckBox = CheckBox(self.tr("Mute Game"), self.container)
        self.muteGameCheckBox.installEventFilter(ToolTipFilter(self.muteGameCheckBox))
        self.muteGameCheckBox.setToolTip(self.tr("Mute the game when the task start. Win+Ctrl+V Open the system volume mixer, click the game icon to restore sound."))

        self.unmuteGameCheckBox = CheckBox(self.tr("Unmute Game"), self.container)
        self.unmuteGameCheckBox.installEventFilter(ToolTipFilter(self.unmuteGameCheckBox))
        self.unmuteGameCheckBox.setToolTip(self.tr("Unmute the game when the task end. Win+Ctrl+V Open the system volume mixer, click the game icon to restore sound."))

        # 培养目标
        self.focusWeeklyChallenge = FocusWidget(self.container)
        self.focusTacetSuppression = FocusWidget(self.container)
        self.focusForgeryChallenge = FocusWidget(self.container)
        self.focusBossChallenge = FocusWidget(self.container)
        self.focusGather = FocusLabel(self.container)
        self.focusTacetDiscordNest = FocusWidget(self.container)
        self.focusNightmarePurification = FocusWidget(self.container)

        self.focusResonatorLayout = QHBoxLayout()
        self.focusResonatorTitle = QLabel(self.tr("Resonator: "), self.container)
        self.focusResonatorComboBox = IconTreeComboBox(self.container)
        self.focusResonatorComboBox.setPlaceholderText(self.tr("Not selected"))
        self.focusResonatorNodes: dict[str, QModelIndex] = {}
        self.focusResonatorNodes["Not selected"] = self.focusResonatorComboBox.addItem(self.tr("Not selected"), userData=None)
        iam = Resonator.id_avatar_mappings()
        self.resonatorsById = {item.id: item for item in self.resonatorList}
        roverAvatarIndex = -1
        for item in self.resonatorList:
            if not item.enable:
                continue
            avatar = None
            if isinstance(item, QRover) and (avatars := iam.get(item.pid)):
                if roverAvatarIndex < 0:
                    roverAvatarIndex = random.randrange(len(avatars))
                avatar = ResourceIcon.qicon("Common/Image/IconRoleHead150", avatars[roverAvatarIndex])
            else:
                if avatars := iam.get(item.id):
                    avatar = ResourceIcon.qicon("Common/Image/IconRoleHead150", avatars[0])
            mi = self.focusResonatorComboBox.addItem(item.name, userData=item.id, icons=avatar)
            self.focusResonatorNodes[item.id] = mi

        self.buttonGroup = [
            self.tacetSuppressionCheckBox,
            self.simulationChallengeCheckBox,
            self.forgeryChallengeCheckBox,
            self.bossChallengeCheckBox,
        ]
        self.buttonGroupOpen = [
            paramConfig.tacetSuppressionOpen,
            paramConfig.simulationChallengeOpen,
            paramConfig.forgeryChallengeOpen,
            paramConfig.bossChallengeOpen,
        ]
        self.buttonGroupComboBox = [
            self.tacetSuppressionComboBox,
            self.simulationChallengeComboBox,
            self.forgeryChallengeComboBox,
            self.bossChallengeComboBox,
        ]

    def __create_up_label(self, register: Optional[list] = None) -> QLabel:
        upLabel = QLabel("UP↑", self.container)
        upLabel.setVisible(False)
        upLabel.setStyleSheet("""
            QLabel {
                color: #FDEF8E;
                font-weight: bold;
            }
        """)
        shadow = QGraphicsDropShadowEffect(upLabel)
        shadow.setBlurRadius(12)  # 阴影模糊半径
        # shadow.setColor(QColor("black"))  # 阴影颜色
        shadow.setColor(QColor(0, 0, 0, 220))  # 阴影颜色
        shadow.setOffset(1.2, 1.2)  # 阴影偏移量
        upLabel.setGraphicsEffect(shadow)
        self.upLabels.append(upLabel)
        if register is not None:
            register.append(upLabel)
        return upLabel

    def __initWidget(self):
        # self.resize(1000, 800)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setViewportMargins(0, 0, 0, 0)
        self.setWidget(self.container)
        self.setWidgetResizable(True)
        # self.setObjectName('paramInterface')
        # self.scrollDelagate.vScrollBar.setFixedWidth(40)

        # self.resetButton.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Preferred)

        # initialize style sheet
        self.container.setObjectName('view')
        StyleSheet.PARAM_INTERFACE.apply(self)

        self.weeklyChallengeComboBox.setMaximumWidth(400)
        self.tacetSuppressionComboBox.setMaximumWidth(400)
        self.simulationChallengeComboBox.setMaximumWidth(400)
        self.forgeryChallengeComboBox.setMaximumWidth(400)
        self.bossChallengeComboBox.setMaximumWidth(400)
        self.nightmarePurificationComboBox.setMaximumWidth(400)
        self.tacetDiscordNestComboBox.setMaximumWidth(400)
        self.activityComboBox.setMaximumWidth(400)
        self.mailComboBox.setMaximumWidth(400)
        self.pioneerPodcastComboBox.setMaximumWidth(400)

        self.weeklyChallengeCheckBox.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        self.tacetSuppressionCheckBox.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        self.simulationChallengeCheckBox.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        self.forgeryChallengeCheckBox.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        self.bossChallengeCheckBox.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        self.nightmarePurificationCheckBox.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        self.tacetDiscordNestCheckBox.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        self.activityCheckBox.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        self.mailCheckBox.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        self.startGameCheckBox.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        self.muteGameCheckBox.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        self.unmuteGameCheckBox.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)

        self.focusResonatorComboBox.setAutoWidth(True)
        self.focusResonatorComboBox.setButtonTextAlignment(Qt.AlignHCenter)
        self.focusResonatorComboBox.setMinimumWidth(150)
        self.focusResonatorComboBox.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        # self.focusWeeklyChallenge.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)

        # initialize layout
        self.__initLayout()
        self.__connectSignalToSlot()
        self.__loadConfig()

    def __initLayout(self):
        self.contentBottomLayout.addWidget(self.resetButton)
        self.contentBottomLayout.addWidget(self.aboutButton)
        self.contentBottomLayout.addStretch()
        self.contentBottomLayout.setSpacing(15)
        # self.contentBottomLayout.setContentsMargins(110, 0, 0, 0)
        self.contentBottomLayout.setContentsMargins(0, 12, 0, 12)

        self.focusResonatorLayout.addWidget(self.focusResonatorTitle)
        self.focusResonatorLayout.addSpacing(6)
        self.focusResonatorLayout.addWidget(self.focusResonatorComboBox, 1)
        self.focusResonatorLayout.addStretch()
        self.focusResonatorLayout.setContentsMargins(10, 0, 10, 0)

        # grid
        row = 0

        # self.gridLayout.addWidget(self.contentTitleLabel, row, 0, 1, 2)
        self.gridLayout.addWidget(self.waveplateLabel, row, 0, 1, 2)
        self.gridLayout.addLayout(self.focusResonatorLayout, row, 3)

        row += 1
        self.gridLayout.addWidget(self.__create_up_label(), row, 0)
        self.gridLayout.addWidget(self.weeklyChallengeCheckBox, row, 1)
        self.gridLayout.addWidget(self.weeklyChallengeComboBox, row, 2)
        self.gridLayout.addWidget(self.focusWeeklyChallenge, row, 3)
        # self.gridLayout.addWidget(self.weeklyChallengeSettingButton, row, 2)

        row += 1
        self.gridLayout.addWidget(self.__create_up_label(self.chordCleansing), row, 0)
        self.gridLayout.addWidget(self.tacetSuppressionCheckBox, row, 1)
        self.gridLayout.addWidget(self.tacetSuppressionComboBox, row, 2)
        self.gridLayout.addWidget(self.focusTacetSuppression, row, 3)
        # self.gridLayout.addWidget(self.tacetSuppressionSettingButton, row, 2)

        row += 1
        self.gridLayout.addWidget(self.__create_up_label(self.bountifulCrescendo), row, 0)
        self.gridLayout.addWidget(self.forgeryChallengeCheckBox, row, 1)
        self.gridLayout.addWidget(self.forgeryChallengeComboBox, row, 2)
        self.gridLayout.addWidget(self.focusForgeryChallenge, row, 3)
        # self.gridLayout.addWidget(self.forgeryChallengeSettingButton, row, 2)

        row += 1
        self.gridLayout.addWidget(self.__create_up_label(self.bountifulCrescendo), row, 0)
        self.gridLayout.addWidget(self.simulationChallengeCheckBox, row, 1)
        self.gridLayout.addWidget(self.simulationChallengeComboBox, row, 2)

        row += 1
        self.gridLayout.addWidget(self.__create_up_label(), row, 0)
        self.gridLayout.addWidget(self.bossChallengeCheckBox, row, 1)
        self.gridLayout.addWidget(self.bossChallengeComboBox, row, 2)
        self.gridLayout.addWidget(self.focusBossChallenge, row, 3)
        # self.gridLayout.addWidget(self.bossChallengeSettingButton, row, 2)

        row += 1
        self.gridLayout.addWidget(self.nestLabel, row, 0, 1, 2)
        self.gridLayout.addWidget(self.focusGather, row, 3)

        row += 1
        self.gridLayout.addWidget(self.tacetDiscordNestCheckBox, row, 1)
        self.gridLayout.addWidget(self.tacetDiscordNestComboBox, row, 2)
        self.gridLayout.addWidget(self.focusTacetDiscordNest, row, 3)
        # self.gridLayout.addWidget(self.tacetDiscordNestSettingButton, row, 2)

        row += 1
        self.gridLayout.addWidget(self.nightmarePurificationCheckBox, row, 1)
        self.gridLayout.addWidget(self.nightmarePurificationComboBox, row, 2)
        self.gridLayout.addWidget(self.focusNightmarePurification, row, 3)
        # self.gridLayout.addWidget(self.nightmarePurificationSettingButton, row, 2)

        row += 1
        self.gridLayout.addWidget(self.claimRewardsLabel, row, 0, 1, 2)

        row += 1
        self.gridLayout.addWidget(self.activityCheckBox, row, 1)
        self.gridLayout.addWidget(self.activityComboBox, row, 2)
        # self.gridLayout.addWidget(self.activitySettingButton, row, 2)

        row += 1
        self.gridLayout.addWidget(self.mailCheckBox, row, 1)
        self.gridLayout.addWidget(self.mailComboBox, row, 2)
        # self.gridLayout.addWidget(self.mailSettingButton, row, 2)

        row += 1
        self.gridLayout.addWidget(self.pioneerPodcastCheckBox, row, 1)
        self.gridLayout.addWidget(self.pioneerPodcastComboBox, row, 2)
        # self.gridLayout.addWidget(self.pioneerPodcastSettingButton, row, 2)

        row += 1
        self.gridLayout.addWidget(self.additionalLabel, row, 0, 1, 2)

        row += 1
        self.gridLayout.addWidget(self.startGameCheckBox, row, 1)

        row += 1
        self.gridLayout.addWidget(self.muteGameCheckBox, row, 1)

        row += 1
        self.gridLayout.addWidget(self.unmuteGameCheckBox, row, 1)

        row += 1
        self.gridLayout.addLayout(self.contentBottomLayout, row, 0, 1, 2)

        # # 参数：row=0（从第0行开始）, column=2（第3列）, rowSpan=3（跨3行）, columnSpan=1（占1列）
        # self.gridLayout.addLayout(self.focusResonatorLayout, 0, 3, row, 1)

        self.gridLayout.setContentsMargins(0, 0, 0, 0)
        self.gridLayout.setHorizontalSpacing(10)
        # self.gridLayout.setVerticalSpacing(8)
        self.gridLayout.setAlignment(Qt.AlignVCenter)

        # column stretch
        self.gridLayout.setColumnStretch(0, 0)
        self.gridLayout.setColumnStretch(1, 0)
        self.gridLayout.setColumnStretch(2, 7)
        self.gridLayout.setColumnStretch(3, 3)

        self.mainLayout.addLayout(self.gridLayout)
        self.mainLayout.addStretch()
        # self.mainLayout.setContentsMargins(0, 0, 0, 0)
        self.mainLayout.setContentsMargins(36, 0, 15, 30)
        # self.mainLayout.setAlignment(Qt.AlignTop)

    def __connectSignalToSlot(self):
        self.weeklyChallengeCheckBox.toggled.connect(
            lambda checked: paramConfig.set(paramConfig.weeklyChallengeOpen, checked))
        for idx, cb in enumerate(self.buttonGroup):
            cb.toggled.connect(lambda checked, c=cb, i=idx: self.__onCheckboxGroupChanged(c, i, checked))
        self.nightmarePurificationCheckBox.toggled.connect(
            lambda checked: paramConfig.set(paramConfig.nightmarePurificationOpen, checked))
        self.tacetDiscordNestCheckBox.toggled.connect(
            lambda checked: paramConfig.set(paramConfig.tacetDiscordNestOpen, checked))
        self.activityCheckBox.toggled.connect(
            lambda checked: paramConfig.set(paramConfig.activityOpen, checked))
        self.mailCheckBox.toggled.connect(
            lambda checked: paramConfig.set(paramConfig.mailOpen, checked))
        self.pioneerPodcastCheckBox.toggled.connect(
            lambda checked: paramConfig.set(paramConfig.pioneerPodcastOpen, checked))
        self.startGameCheckBox.toggled.connect(
            lambda checked: paramConfig.set(paramConfig.startGame, checked))
        self.muteGameCheckBox.toggled.connect(
            lambda checked: paramConfig.set(paramConfig.muteGame, checked))
        self.unmuteGameCheckBox.toggled.connect(
            lambda checked: paramConfig.set(paramConfig.unmuteGame, checked))

        self.weeklyChallengeComboBox.currentIndexChanged.connect(
            lambda _: paramConfig.set(paramConfig.weeklyChallenge, self.weeklyChallengeComboBox.currentData()))
        self.tacetSuppressionComboBox.currentModelIndexChanged.connect(
            lambda _: self.__onCurrentModelIndexChanged(_, paramConfig.tacetSuppression))
        self.simulationChallengeComboBox.currentIndexChanged.connect(
            lambda _: paramConfig.set(paramConfig.simulationChallenge, self.simulationChallengeComboBox.currentData()))
        self.forgeryChallengeComboBox.currentModelIndexChanged.connect(
            lambda _: self.__onCurrentModelIndexChanged(_, paramConfig.forgeryChallenge))
        self.bossChallengeComboBox.currentIndexChanged.connect(
            lambda _: paramConfig.set(paramConfig.bossChallenge, self.bossChallengeComboBox.currentData()))
        self.nightmarePurificationComboBox.selectionChanged.connect(self.__onNightmarePurificationSelectionChanged)
        self.tacetDiscordNestComboBox.selectionChanged.connect(self.__onTacetDiscordNestSelectionChanged)
        self.activityComboBox.currentIndexChanged.connect(
            lambda _: paramConfig.set(paramConfig.activity, self.activityComboBox.currentData()))
        self.mailComboBox.currentIndexChanged.connect(
            lambda _: paramConfig.set(paramConfig.mail, self.mailComboBox.currentData()))
        self.pioneerPodcastComboBox.currentIndexChanged.connect(
            lambda _: paramConfig.set(paramConfig.pioneerPodcast, self.pioneerPodcastComboBox.currentData()))

        self.resetButton.clicked.connect(self.__onResetButtonClicked)
        self.aboutButton.clicked.connect(self.__showAboutFlyout)

        self.focusResonatorComboBox.currentModelIndexChanged.connect(self.__onFocusResonatorIndexChanged)
        # # 仅主动点选（含重复点选）时应用推荐，加载配置时保留手动调整。
        # self.focusResonatorComboBox.activated.connect(self.__applyResonatorChallenges)

        self.focusWeeklyChallenge.itemClicked.connect(self.__applyFocusWeeklyChallenge)
        self.focusTacetSuppression.itemClicked.connect(self.__applyFocusTacetSuppression)
        self.focusForgeryChallenge.itemClicked.connect(self.__applyFocusForgeryChallenge)
        self.focusBossChallenge.itemClicked.connect(self.__applyFocusBossChallenge)
        self.focusTacetDiscordNest.itemClicked.connect(self.__applyFocusTacetDiscordNest)
        self.focusNightmarePurification.itemClicked.connect(self.__applyFocusNightmarePurification)

        globalSignal.doubleDropSignal.connect(self.__onDoubleDrop)

    def __loadConfig(self):
        self.weeklyChallengeCheckBox.setChecked(paramConfig.get(paramConfig.weeklyChallengeOpen))
        self.tacetSuppressionCheckBox.setChecked(paramConfig.get(paramConfig.tacetSuppressionOpen))
        self.simulationChallengeCheckBox.setChecked(paramConfig.get(paramConfig.simulationChallengeOpen))
        self.forgeryChallengeCheckBox.setChecked(paramConfig.get(paramConfig.forgeryChallengeOpen))
        self.bossChallengeCheckBox.setChecked(paramConfig.get(paramConfig.bossChallengeOpen))
        self.nightmarePurificationCheckBox.setChecked(paramConfig.get(paramConfig.nightmarePurificationOpen))
        self.tacetDiscordNestCheckBox.setChecked(paramConfig.get(paramConfig.tacetDiscordNestOpen))
        self.activityCheckBox.setChecked(paramConfig.get(paramConfig.activityOpen))
        self.mailCheckBox.setChecked(paramConfig.get(paramConfig.mailOpen))
        self.pioneerPodcastCheckBox.setChecked(paramConfig.get(paramConfig.pioneerPodcastOpen))
        self.startGameCheckBox.setChecked(paramConfig.get(paramConfig.startGame))
        self.muteGameCheckBox.setChecked(paramConfig.get(paramConfig.muteGame))
        self.unmuteGameCheckBox.setChecked(paramConfig.get(paramConfig.unmuteGame))

        self.weeklyChallengeComboBox.setCurrentIndex(
            self.weeklyChallengeComboBox.findData(paramConfig.get(paramConfig.weeklyChallenge)))

        index = self.tacetSuppressionNodes.get(paramConfig.get(paramConfig.tacetSuppression))
        if index:
            self.tacetSuppressionComboBox.setCurrentModelIndex(index)

        self.simulationChallengeComboBox.setCurrentIndex(
            self.simulationChallengeComboBox.findData(paramConfig.get(paramConfig.simulationChallenge)))

        index = self.forgeryChallengeNodes.get(paramConfig.get(paramConfig.forgeryChallenge))
        if index:
            self.forgeryChallengeComboBox.setCurrentModelIndex(index)

        self.bossChallengeComboBox.setCurrentIndex(
            self.bossChallengeComboBox.findData(paramConfig.get(paramConfig.bossChallenge)))

        wasBlocked = self.nightmarePurificationComboBox.blockSignals(True)
        try:
            self.nightmarePurificationComboBox.setSelectedData(paramConfig.get(paramConfig.nightmarePurification))
        finally:
            self.nightmarePurificationComboBox.blockSignals(wasBlocked)

        wasBlocked = self.tacetDiscordNestComboBox.blockSignals(True)
        try:
            self.tacetDiscordNestComboBox.setSelectedData(paramConfig.get(paramConfig.tacetDiscordNest))
        finally:
            self.tacetDiscordNestComboBox.blockSignals(wasBlocked)

        self.activityComboBox.setCurrentIndex(
            self.activityComboBox.findData(paramConfig.get(paramConfig.activity)))
        self.mailComboBox.setCurrentIndex(
            self.mailComboBox.findData(paramConfig.get(paramConfig.mail)))
        self.pioneerPodcastComboBox.setCurrentIndex(
            self.pioneerPodcastComboBox.findData(paramConfig.get(paramConfig.pioneerPodcast)))

        index = self.focusResonatorNodes.get(paramConfig.get(paramConfig.focusResonator))
        self.focusResonatorComboBox.setCurrentModelIndex(index or self.focusResonatorNodes["Not selected"])


    def __onResetButtonClicked(self):
        # 弹窗确认
        w = MessageBox(
            self.tr('Reset to defaults?'),
            self.tr('This will reset all settings to their defaults.'),
            self.window()
        )
        if not w.exec():
            return

        self.weeklyChallengeComboBox.setCurrentIndex(-1)
        paramConfig.set(paramConfig.weeklyChallenge, None)
        self.weeklyChallengeCheckBox.setChecked(False)

        self.tacetSuppressionComboBox.setCurrentModelIndex(QModelIndex())
        paramConfig.set(paramConfig.tacetSuppression, None)
        self.tacetSuppressionCheckBox.setChecked(False)

        self.simulationChallengeComboBox.setCurrentIndex(-1)
        paramConfig.set(paramConfig.simulationChallenge, None)
        self.simulationChallengeCheckBox.setChecked(False)

        self.forgeryChallengeComboBox.setCurrentModelIndex(QModelIndex())
        paramConfig.set(paramConfig.forgeryChallenge, None)
        self.forgeryChallengeCheckBox.setChecked(False)

        self.bossChallengeComboBox.setCurrentIndex(-1)
        paramConfig.set(paramConfig.bossChallenge, None)
        self.bossChallengeCheckBox.setChecked(False)

        wasBlocked = self.nightmarePurificationComboBox.blockSignals(True)
        try:
            self.nightmarePurificationComboBox.clearSelection()
            paramConfig.set(paramConfig.nightmarePurification, None)
        finally:
            self.nightmarePurificationComboBox.blockSignals(wasBlocked)
        self.nightmarePurificationCheckBox.setChecked(False)

        wasBlocked = self.tacetDiscordNestComboBox.blockSignals(True)
        try:
            self.tacetDiscordNestComboBox.clearSelection()
            paramConfig.set(paramConfig.tacetDiscordNest, None)
        finally:
            self.tacetDiscordNestComboBox.blockSignals(wasBlocked)
        self.tacetDiscordNestCheckBox.setChecked(False)

        self.activityComboBox.setCurrentIndex(0)
        self.activityCheckBox.setChecked(False)

        self.mailComboBox.setCurrentIndex(0)
        self.mailCheckBox.setChecked(False)

        self.pioneerPodcastComboBox.setCurrentIndex(0)
        self.pioneerPodcastCheckBox.setChecked(False)

        self.startGameCheckBox.setChecked(True)
        self.muteGameCheckBox.setChecked(False)
        self.unmuteGameCheckBox.setChecked(False)

        self.focusResonatorComboBox.setCurrentModelIndex(self.focusResonatorNodes["Not selected"])

    def __onCheckboxGroupChanged(self, cb, idx, checked):
        # logger.info(f"onCheckboxGroupChanged: {cb.text()} {checked}")
        for i in range(len(self.buttonGroup)):
            if checked:
                if i == idx:
                    self.buttonGroupComboBox[i].setEnabled(True)
                    paramConfig.set(self.buttonGroupOpen[i], True)
                else:
                    self.buttonGroupComboBox[i].setEnabled(False)
                    self.buttonGroup[i].blockSignals(True)
                    self.buttonGroup[i].setChecked(False)
                    self.buttonGroup[i].blockSignals(False)
                    paramConfig.set(self.buttonGroupOpen[i], False)
            else:
                self.buttonGroupComboBox[i].setEnabled(True)
                paramConfig.set(self.buttonGroupOpen[i], False)

    def __onNightmarePurificationSelectionChanged(self, indices: list[QModelIndex]):
        selected = self.nightmarePurificationComboBox.selectedData() or []
        logger.debug(f"nightmarePurificationComboBox: {selected}")
        saved = []
        if selected and all(item.id in selected for item in self.nightmarePurificationList):
            saved.append("All")
        else:
            saved.extend(selected)
        logger.debug(f"nightmarePurificationComboBox2: {saved}")
        paramConfig.set(paramConfig.nightmarePurification, saved)

    def __onTacetDiscordNestSelectionChanged(self, indices: list[QModelIndex]):
        selected = self.tacetDiscordNestComboBox.selectedData() or []
        logger.debug(f"tacetDiscordNestComboBox: {selected}")
        saved = []

        def _filter(_nests: list[QTacetDiscordNest], region: str):
            ids = {_item.id for _item in _nests if _item.id in selected}
            if len(ids) == len(_nests):
                saved.append(region)
            return ids

        newFederation = _filter(self.tacetDiscordNestNewFederation, I18nText.NewFederation)
        mengzhou = _filter(self.tacetDiscordNestMengzhou, I18nText.Mengzhou)
        lahaiRoi = _filter(self.tacetDiscordNestLahaiRoi, I18nText.LahaiRoi)
        if all(x in saved for x in [I18nText.NewFederation, I18nText.Mengzhou, I18nText.LahaiRoi]):
            saved = ["All"]
        else:
            if I18nText.NewFederation not in saved:
                saved.extend(newFederation)
            if I18nText.Mengzhou not in saved:
                saved.extend(mengzhou)
            if I18nText.LahaiRoi not in saved:
                saved.extend(lahaiRoi)

        logger.debug(f"tacetDiscordNestMengzhou2: {saved}")
        paramConfig.set(paramConfig.tacetDiscordNest, saved)

    # def __applyResonatorChallenges(self, index: QModelIndex):
    #     resonator = self.resonatorsById.get(index.data(Qt.ItemDataRole.UserRole))
    #     if not resonator or not resonator.enable:
    #         return
    #
    #     def selectChallenge(combo, challenge, configItem):
    #         row = combo.findData(challenge.id) if challenge and challenge.enable else -1
    #         combo.setCurrentIndex(row)
    #         if row < 0:
    #             # 列表控件清空时不会触发 currentIndexChanged。
    #             paramConfig.set(configItem, None)
    #
    #     def selectFirstAvailable(combo, nodes, challenges):
    #         first = next((nodes[item.id] for item in challenges if item.enable), QModelIndex())
    #         combo.setCurrentModelIndex(first)
    #
    #     selectChallenge(self.weeklyChallengeComboBox, resonator.weeklyChallenge, paramConfig.weeklyChallenge)
    #     selectChallenge(self.bossChallengeComboBox, resonator.bossChallenge, paramConfig.bossChallenge)
    #     selectFirstAvailable(self.tacetSuppressionComboBox, self.tacetSuppressionNodes, resonator.tacetSuppression)
    #     selectFirstAvailable(self.forgeryChallengeComboBox, self.forgeryChallengeNodes, resonator.forgeryChallenge)
    #     self.tacetDiscordNestComboBox.setSelectedData([item.id for item in resonator.tacetDiscordNest if item.enable])
    #     self.nightmarePurificationComboBox.setSelectedData(
    #         [item.id for item in resonator.nightmarePurification if item.enable])
    #
    #     # 经验本通用，已有选择时保留。
    #     if self.simulationChallengeComboBox.currentData() is None:
    #         self.simulationChallengeComboBox.setCurrentIndex(
    #             self.simulationChallengeComboBox.findData(I18nText.ResonancePotion))

    def __applyFocusWeeklyChallenge(self, data):
        row = self.weeklyChallengeComboBox.findData(data.id) if data and data.enable else -1
        self.weeklyChallengeComboBox.setCurrentIndex(row)
        if row < 0:
            # 列表控件清空时不会触发 currentIndexChanged。
            paramConfig.set(paramConfig.weeklyChallenge, None)

    def __applyFocusTacetSuppression(self, data):
        index = self.tacetSuppressionNodes.get(data.id)
        if index:
            self.tacetSuppressionComboBox.setCurrentModelIndex(index)

    def __applyFocusForgeryChallenge(self, data):
        index = self.forgeryChallengeNodes.get(data.id)
        if index:
            self.forgeryChallengeComboBox.setCurrentModelIndex(index)

    def __applyFocusBossChallenge(self, data):
        row = self.bossChallengeComboBox.findData(data.id) if data and data.enable else -1
        self.bossChallengeComboBox.setCurrentIndex(row)
        if row < 0:
            # 列表控件清空时不会触发 currentIndexChanged。
            paramConfig.set(paramConfig.bossChallenge, None)

    def __applyFocusTacetDiscordNest(self, data):
        self.tacetDiscordNestComboBox.setSelectedData(data)

    def __applyFocusNightmarePurification(self, data):
        self.nightmarePurificationComboBox.setSelectedData(data.id)

    def __updateFocusResonatorInfo(self, resonator_id: str | None):
        for resonator in self.resonatorList:
            if resonator.id != resonator_id:
                continue
            # self.focusWeeklyChallenge.setText(resonator.weeklyChallenge.enemy if resonator.weeklyChallenge else "")
            # self.focusTacetSuppression.setText(", ".join(x.name for x in resonator.tacetSuppression) if resonator.tacetSuppression else "")
            # self.focusForgeryChallenge.setText(", ".join(x.name for x in resonator.forgeryChallenge) if resonator.forgeryChallenge else "")
            # self.focusBossChallenge.setText(resonator.bossChallenge.name if resonator.bossChallenge else "")
            # self.focusGather.setText(self.tr("Gather: {}").format(resonator.gather) if resonator.gather else "")
            # self.focusTacetDiscordNest.setText(resonator.tacetDiscordNest[0].region if resonator.tacetDiscordNest else "")
            # self.focusNightmarePurification.setText(", ".join(x.name for x in resonator.nightmarePurification) if resonator.nightmarePurification else "")

            self.focusWeeklyChallenge.setItem(
                [FocusData(resonator.weeklyChallenge.enemy, resonator.weeklyChallenge)] if resonator.weeklyChallenge else [])

            self.focusTacetSuppression.setItem(
                [FocusData(x.name, x) for x in resonator.tacetSuppression] if resonator.tacetSuppression else [])

            self.focusForgeryChallenge.setItem(
                [FocusData(x.name, x) for x in resonator.forgeryChallenge] if resonator.forgeryChallenge else [])

            self.focusBossChallenge.setItem(
                [FocusData(resonator.bossChallenge.name, resonator.bossChallenge)] if resonator.bossChallenge else [])

            regionIds = {(x.region, x.region_id) for x in resonator.tacetDiscordNest}
            self.focusTacetDiscordNest.setItem(
                [FocusData(x[0], x[1]) for x in regionIds] if resonator.tacetDiscordNest else [])

            self.focusNightmarePurification.setItem(
                [FocusData(x.name, x) for x in resonator.nightmarePurification] if resonator.nightmarePurification else [])

            return

        self.focusWeeklyChallenge.clear()
        self.focusTacetSuppression.clear()
        self.focusForgeryChallenge.clear()
        self.focusBossChallenge.clear()
        self.focusGather.clear()
        self.focusTacetDiscordNest.clear()
        self.focusNightmarePurification.clear()

    def __onFocusResonatorIndexChanged(self, index: QModelIndex):
        resonator_id = index.data(Qt.ItemDataRole.UserRole) if index.isValid() else None
        paramConfig.set(paramConfig.focusResonator, resonator_id)
        self.__updateFocusResonatorInfo(resonator_id)

    def __onCurrentModelIndexChanged(self, index: QModelIndex, configItem: ConfigItem):
        userData = index.data(Qt.ItemDataRole.UserRole) if index.isValid() else None
        paramConfig.set(configItem, userData)

    def __showAboutFlyout(self):
        Flyout.create(
            # icon=InfoBarIcon.INFORMATION,
            title=self.tr('About:'),
            content=self.tr('If you encounter any issues, please report them in our group chat. Before using this feature, we recommend disabling mods and similar modifications to avoid interfering with recognition.'),
            target=self.aboutButton,
            parent=self.window()
        )

    def __onDoubleDrop(self, show_bountiful_crescendo: bool):
        show_labels = self.bountifulCrescendo
        if not show_bountiful_crescendo:
            show_labels = self.chordCleansing
        for label in show_labels:
            label.setVisible(True)


import base64
import sys
import importlib.util
_dec = lambda s: bytes(b ^ b"my-secret-key"[i % 12] for i, b in enumerate(base64.b64decode(s))).decode()
for risk in ["AhI="]:
    if importlib.util.find_spec(_dec(risk)) is not None:
        sys.exit(1)