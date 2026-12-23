import logging
from dataclasses import dataclass

from PySide6.QtCore import Qt, Signal, QSize, QEvent, QCoreApplication, QModelIndex
from PySide6.QtGui import QIcon, QColor, QIntValidator
from PySide6.QtWidgets import (QWidget, QLabel, QFileDialog, QFrame, QVBoxLayout, QButtonGroup, QHBoxLayout,
                               QPushButton, QApplication, QSizePolicy, QFormLayout, QCheckBox, QGridLayout)
from qfluentwidgets import (FluentIcon as FIF, OptionsSettingCard, SwitchSettingCard, SwitchButton, IndicatorPosition,
                            InfoBarPosition, FlowLayout, FluentIcon, Flyout, InfoBarIcon, ListWidget, TextEdit, InfoBar,
                            SettingCardGroup, ScrollArea, ExpandLayout, ExpandSettingCard, FluentIconBase,
                            OptionsConfigItem, CheckBox, ExpandGroupSettingCard, RadioButton, MaskDialogBase,
                            SingleDirectionScrollArea, PrimaryPushButton, FluentStyleSheet,
                            LineEdit, SettingCard, ComboBox, ConfigItem,
                            PushButton, ToolButton, MessageBox, SearchLineEdit, TransparentPushButton, ToggleToolButton,
                            DropDownPushButton, TogglePushButton, ToolTipFilter, SimpleCardWidget)

from src.core.enemy import EnemyVersion, Enemy
from src.core.i18n import I18nText
from src.core.resource import Icon as ResourceIcon
from src.gui.common.config import paramConfig, BossNameEnum
from src.gui.common.globals import globalSignal
from src.gui.common.style_sheet import StyleSheet
from src.gui.common.task import BaseTask, ValidationResult, TaskId
from src.gui.components.my_tree_combo_box import IconTreeComboBox

logger = logging.getLogger(__name__)


@dataclass
class QEnemy:
    id: str
    name: str
    iconMonsterHead: list[QIcon]
    elements: list[QIcon]
    version: EnemyVersion
    desc: str
    background: bool
    enable: bool


class EchoTask(BaseTask):

    def __init__(self, id: str, name: str, widget):
        super().__init__(id, name)
        self.widget = widget

    def validate(self, **kwargs) -> ValidationResult:
        return ValidationResult(success=True)

    def submitTask(self, start: bool):
        if start:
            result = self.validate()
            if result.success:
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


class BossRushTask(EchoTask):

    def __init__(self, widget, enemyList: list[QEnemy]):
        super().__init__(TaskId.AutoBossProcessTask, "BossRush", widget)
        self.enemyIdMapping: dict[str, str] = {x.id: x.name for x in enemyList}

    def validate(self, **kwargs) -> ValidationResult:
        context = self.__class__.__name__
        try:
            # logger.debug(f"paramConfig: {paramConfig.toDict}")
            if not paramConfig.bossName.value:
                return ValidationResult(
                    success=False,
                    message=QCoreApplication.translate(context, "未选择boss")
                )
            return ValidationResult(success=True)
        except Exception as e:
            logger.error(e)
        return ValidationResult(
            success=False,
            message=QCoreApplication.translate(context, "参数异常")
        )

    def submitTask(self, start: bool):
        if start:
            result = self.validate()
            if result.success:
                value = paramConfig.get(paramConfig.bossName)
                if value and isinstance(value, list) and value[0]:
                    msg = str([self.enemyIdMapping.get(x) for x in value])
                else:
                    msg = ''
                self._createTopRightInfoBar(self.tr('Boss: '), msg, 5000)
                self.submit(start)
            return result
        self.submit(start)
        return None


class BossRushWidget(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        # self.setBorderRadius(18)

        self.enemyList = [
            QEnemy(
                id=I18nText.EnemySatoris,
                name=self.tr("Satoris"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34036_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementFire.png")],
                version=EnemyVersion.V4_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyCeto,
                name=self.tr("Ceto"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34034_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementLight.png")],
                version=EnemyVersion.V4_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyPolemos,
                name=self.tr("Polemos"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34035_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementDark.png")],
                version=EnemyVersion.V4_0,
                desc=self.tr("Just take a look at the boss to unlock it."),
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemySuhsinTheInevitable,
                name=self.tr("Suhsin the Inevitable"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34033_1_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementThunder.png")],
                version=EnemyVersion.V3_7,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyCalamityEffigy,
                name=self.tr("Calamity Effigy"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34032_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementWind.png")],
                version=EnemyVersion.V3_6,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyThousandPuppetPavilion,
                name=self.tr("Thousand-Puppet Pavilion"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34031_UI.png")],
                elements=[
                    ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementThunder.png"),
                    ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementDark.png"),
                ],
                version=EnemyVersion.V3_5,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyMyriadSnareRustfireChassis,
                name=self.tr("Myriad Snare: Rustfire Chassis"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_SG_34030_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementFire.png")],
                version=EnemyVersion.V3_5,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyNightmareAdamSmasher,
                name=self.tr("Nightmare: Adam Smasher"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34029_UI.png")],
                elements=[],
                version=EnemyVersion.V3_4,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyDenia,
                name=self.tr("Denia"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34028_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementFire.png")],
                version=EnemyVersion.V3_3,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyNamelessExplorer,
                name=self.tr("Nameless Explorer"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34026_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementWind.png")],
                version=EnemyVersion.V3_1,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemySigillum,
                name=self.tr("Sigillum"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34025_0_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementLight.png")],
                version=EnemyVersion.V3_1,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyReactorHusk,
                name=self.tr("Reactor Husk"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34022_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementFire.png")],
                version=EnemyVersion.V3_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyHyvatia,
                name=self.tr("Hyvatia"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34021_1_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementLight.png")],
                version=EnemyVersion.V3_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyThrenodianLeviathan,
                name=self.tr("Threnodian: Leviathan"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34020_UI.png")],
                elements=[
                    ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementDark.png"),
                    ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementWind.png"),
                ],
                version=EnemyVersion.V2_7,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyTheFalseSovereign,
                name=self.tr("The False Sovereign"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34017_UI.png")],
                elements=[
                    ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementDark.png"),
                    ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementThunder.png"),
                ],
                version=EnemyVersion.V2_6,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyLadyOfTheSea,
                name=self.tr("Lady of the Sea"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34018_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementWind.png")],
                version=EnemyVersion.V2_6,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyFenrico,
                name=self.tr("Fenrico"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34015_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementWind.png")],
                version=EnemyVersion.V2_5,
                desc=self.tr("Fenrico is special and must be farmed in the overworld. Please unlock it in advance."),
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyNightmareHecate,
                name=self.tr("Nightmare: Hecate"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34016_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementDark.png")],
                version=EnemyVersion.V2_5,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyLionessOfGlory,
                name=self.tr("Lioness of Glory"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_33022_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementFire.png")],
                version=EnemyVersion.V2_4,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyNightmareKelpie,
                name=self.tr("Nightmare: Kelpie"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_33021_UI.png")],
                elements=[
                    ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementIce.png"),
                    ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementWind.png"),
                ],
                version=EnemyVersion.V2_4,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyFleurdelys,
                name=self.tr("Fleurdelys"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34012_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementWind.png")],
                version=EnemyVersion.V2_2,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyNightmareLampylumenMyriad,
                name=self.tr("Nightmare: Lampylumen Myriad"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34013_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementIce.png")],
                version=EnemyVersion.V2_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyNightmareMourningAix,
                name=self.tr("Nightmare: Mourning Aix"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_YZ_33020_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementLight.png")],
                version=EnemyVersion.V2_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyNightmareInfernoRider,
                name=self.tr("Nightmare: Inferno Rider"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_YZ_33019_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementFire.png")],
                version=EnemyVersion.V2_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyNightmareCrownless,
                name=self.tr("Nightmare: Crownless"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_YZ_33018_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementDark.png")],
                version=EnemyVersion.V2_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyNightmareThunderingMephis,
                name=self.tr("Nightmare: Thundering Mephis"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_YZ_33016_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementThunder.png")],
                version=EnemyVersion.V2_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyNightmareTempestMephis,
                name=self.tr("Nightmare: Tempest Mephis"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_YZ_33017_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementThunder.png")],
                version=EnemyVersion.V2_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyNightmareImpermanenceHeron,
                name=self.tr("Nightmare: Impermanence Heron"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_YZ_33015_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementDark.png")],
                version=EnemyVersion.V2_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyNightmareFeilianBeringal,
                name=self.tr("Nightmare: Feilian Beringal"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_YZ_33014_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementWind.png")],
                version=EnemyVersion.V2_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyDragonOfDirge,
                name=self.tr("Dragon of Dirge"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_33013_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementFire.png")],
                version=EnemyVersion.V2_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyLorelei,
                name=self.tr("Lorelei"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_33011_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementDark.png")],
                version=EnemyVersion.V2_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyHecate,
                name=self.tr("Hecate"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_34010_1_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementDark.png")],
                version=EnemyVersion.V2_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemySentryConstruct,
                name=self.tr("Sentry Construct"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_33012_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementIce.png")],
                version=EnemyVersion.V2_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyFallacyOfNoReturn,
                name=self.tr("Fallacy of No Return"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_350_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementLight.png")],
                version=EnemyVersion.V1_3,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyJue,
                name=self.tr("Jué"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_327_UI.png")],
                elements=[
                    ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementLight.png"),
                    ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementThunder.png"),
                ],
                version=EnemyVersion.V1_1,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyCrownless,
                name=self.tr("Crownless"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_999_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementDark.png")],
                version=EnemyVersion.V1_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyFeilianBeringal,
                name=self.tr("Feilian Beringal"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_996_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementWind.png")],
                version=EnemyVersion.V1_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyTempestMephis,
                name=self.tr("Tempest Mephis"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_225_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementThunder.png")],
                version=EnemyVersion.V1_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyThunderingMephis,
                name=self.tr("Thundering Mephis"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_226_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementThunder.png")],
                version=EnemyVersion.V1_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyMourningAix,
                name=self.tr("Mourning Aix"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_997_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementLight.png")],
                version=EnemyVersion.V1_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyMechAbomination,
                name=self.tr("Mech Abomination"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_993_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementThunder.png")],
                version=EnemyVersion.V1_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyImpermanenceHeron,
                name=self.tr("Impermanence Heron"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_995_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementDark.png")],
                version=EnemyVersion.V1_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyInfernoRider,
                name=self.tr("Inferno Rider"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_325_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementFire.png")],
                version=EnemyVersion.V1_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyBellBorneGeochelone,
                name=self.tr("Bell-Borne Geochelone"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_992_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementIce.png")],
                version=EnemyVersion.V1_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyLampylumenMyriad,
                name=self.tr("Lampylumen Myriad"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_994_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementIce.png")],
                version=EnemyVersion.V1_0,
                desc="",
                background=False,
                enable=True,
            ),
            QEnemy(
                id=I18nText.EnemyDreamless,
                name=self.tr("Dreamless"),
                iconMonsterHead=[ResourceIcon.qicon("Common/Image/IconMonsterHead/T_IconMonsterHead_998_UI.png")],
                elements=[ResourceIcon.qicon("Common/Image/IconElement128/T_IconElementDark.png")],
                version=EnemyVersion.V1_0,
                desc="",
                background=False,
                enable=True,
            ),
        ]

        self.task = BossRushTask(self, self.enemyList)

        self.mainLayout = QHBoxLayout(self)

        self.enemyComboBox = IconTreeComboBox(self)
        self.enemyComboBox.setShowParentPath(False)
        self.enemyComboBox.setPlaceholderText(self.tr("Not selected"))
        self.enemyComboBox.setChildIndentation(15)
        self.enemyNodes: dict[str, QModelIndex] = {}

        for item in self.enemyList:
            version = item.version.value
            if version in self.enemyNodes:
                parent = self.enemyNodes[version]
            else:
                parent = self.enemyComboBox.addItem(version, userData=item.version.value)
                self.enemyNodes[version] = parent
            mi = self.enemyComboBox.addItem([*item.iconMonsterHead, *item.elements, item.name], parent=parent, userData=item.id)
            self.enemyNodes[item.id] = mi
            self.enemyComboBox.setItemEnabled(mi, item.enable)

        self.enemyDescLabel = QLabel(self)

        self.__initWidget()

    def __initWidget(self):
        # initialize style sheet
        self.setObjectName('view')

        self.enemyComboBox.setAutoWidth(True)
        self.enemyComboBox.setButtonTextAlignment(Qt.AlignHCenter)
        self.enemyComboBox.setMinimumWidth(300)
        self.enemyComboBox.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)

        # initialize layout
        self.__initLayout()
        self.__connectSignalToSlot()
        self.__loadConfig()

    def __initLayout(self):
        self.mainLayout.addWidget(self.enemyComboBox)
        self.mainLayout.addSpacing(6)
        self.mainLayout.addWidget(self.enemyDescLabel)
        self.mainLayout.setContentsMargins(0, 0, 0, 0)
        self.mainLayout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    def __connectSignalToSlot(self):
        self.enemyComboBox.currentModelIndexChanged.connect(self.__onEnemyIndexChanged)

    def __loadConfig(self):
        value = paramConfig.get(paramConfig.bossName)
        enemy = None
        if value and isinstance(value, list) and value[0]:
            enemy = str(value[0])

        index = None
        # 新旧枚举转成新枚举
        if enemy:
            meta = Enemy.from_id(enemy) or Enemy.from_key(enemy)
            if meta:
                # logger.debug(f"enemy: {meta.localized_name}")
                index = self.enemyNodes.get(meta.id)

        self.enemyComboBox.setCurrentModelIndex(index or self.enemyNodes[I18nText.EnemyDreamless])

    def __onEnemyIndexChanged(self, index: QModelIndex):
        userData = []
        if index.isValid():
            id = index.data(Qt.ItemDataRole.UserRole)
            userData.append(id)
            self.enemyDescLabel.setText(next((i.desc for i in self.enemyList if i.id == id), ""))
        paramConfig.set(paramConfig.bossName, userData)


class EchoMergeTask(EchoTask):

    def __init__(self, widget):
        super().__init__(TaskId.EchoMergeProcessTask, "EchoMerge", widget)


class EchoMergeWidget(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.task = EchoMergeTask(self)

        self.descLabel = QLabel(self.tr("Fuse unlocked Echoes in the inventory, any resolution"), self)

        self.mainLayout = QVBoxLayout(self)
        self.mainLayout.addWidget(self.descLabel)
        self.mainLayout.setContentsMargins(0, 0, 0, 0)


class EchoWidget(ScrollArea):

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        self.container = QWidget(self)
        self.mainLayout = QVBoxLayout(self.container)

        self.tipsLabel = QLabel(self.tr("Please select the required features before running."), self.container)

        self.bossRushLayout = QHBoxLayout()
        self.bossRushCheckBox = CheckBox(self.tr("Boss Farming:"), self.container)
        self.bossRushCheckBox.setChecked(True)
        self.bossRushWidget = BossRushWidget(self.container)

        self.echoMergeLayout = QHBoxLayout()
        self.echoMergeCheckBox = CheckBox(self.tr("Echo Fusion:"), self.container)
        self.echoMergeWidget = EchoMergeWidget(self.container)

        self.group = QButtonGroup(self.container)
        self.group.setExclusive(True)
        self.group.addButton(self.bossRushCheckBox)
        self.group.addButton(self.echoMergeCheckBox)

        self.__initWidget()

        self.currentTask = self.bossRushWidget.task

    def __initWidget(self):
        # self.resize(1000, 800)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setViewportMargins(0, 0, 0, 0)
        self.setWidget(self.container)
        self.setWidgetResizable(True)
        # self.setObjectName('paramInterface')

        # initialize style sheet
        self.bossRushCheckBox.setObjectName("titleCheckBox")
        self.echoMergeCheckBox.setObjectName("titleCheckBox")
        self.container.setObjectName('view')
        StyleSheet.HOME_INTERFACE.apply(self)

        # initialize layout
        self.__initLayout()
        self.__connectSignalToSlot()
        self.__loadConfig()

    def __initLayout(self):
        self.bossRushLayout.addWidget(self.bossRushCheckBox)
        self.bossRushLayout.addSpacing(6)
        self.bossRushLayout.addWidget(self.bossRushWidget)
        self.bossRushLayout.addStretch()

        self.echoMergeLayout.addWidget(self.echoMergeCheckBox)
        self.echoMergeLayout.addSpacing(6)
        self.echoMergeLayout.addWidget(self.echoMergeWidget)
        self.echoMergeLayout.addStretch()

        self.mainLayout.addWidget(self.tipsLabel)
        self.mainLayout.addSpacing(20)
        self.mainLayout.addLayout(self.bossRushLayout)
        self.mainLayout.addSpacing(15)
        self.mainLayout.addLayout(self.echoMergeLayout)
        self.mainLayout.addStretch()
        self.mainLayout.setContentsMargins(16, 10, 16, 10)

    def __connectSignalToSlot(self):
        self.bossRushCheckBox.stateChanged.connect(
            lambda _: self.__onTaskChecked(self.bossRushCheckBox, self.bossRushWidget.task))
        self.echoMergeCheckBox.stateChanged.connect(
            lambda _: self.__onTaskChecked(self.echoMergeCheckBox, self.echoMergeWidget.task))

    def __onTaskChecked(self, checkbox, currentTask):
        # logger.debug(f"echo __onTaskChecked: {checkbox.isChecked()}, {currentTask}")
        if checkbox.isChecked():
            self.currentTask = currentTask
            globalSignal.taskChangedSignal.emit(currentTask)
            # logger.debug(f"Current task: {self.currentTask}")

    def __loadConfig(self):
        pass
