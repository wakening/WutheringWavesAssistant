import json
import logging
from enum import Enum
from functools import cached_property
from pathlib import Path

from src.config.config import (
    Config,
    BossConfig,
    DailyConfig,
    GameConfig,
    SoarToTheBeatConfig,
    ExploreConfig,
    ControlsConfig
)
from src.core.enemy import EnemyGroup
from src.core.i18n import I18nText, Language
from src.util import winreg_util

logger = logging.getLogger(__name__)


# =========================================================
# 运行态配置，由全局配置解析转化而来，仅内部使用
# 全局配置字段类型多为 字符串 | None
# 运行态配置字段有明确且可直接使用的类型，如bool、int、list类型
# =========================================================


class BossRuntimeConfig:

    def __init__(self, cfg: BossConfig):
        self._cfg: BossConfig = cfg

    def __repr__(self):
        return f"{self.__class__.__name__}({self.__dict__})"

    @cached_property
    def restartInterval(self) -> int:
        """ 获取定时重启时间 秒，为空则是关闭定时 """
        if not self._cfg.autoRestartPeriod or self._cfg.autoRestartPeriod == "Close":
            return -1
        try:
            # 定时重启开启时间，格式: 时#分#秒 或 Close
            period = self._cfg.autoRestartPeriod.strip().split("#")
            restart_interval = 3600 * int(period[0]) + 60 * int(period[1]) + int(period[2])
            if restart_interval > 10:
                logger.info(f"Scheduled game restart enabled, interval: {restart_interval}")
                return restart_interval
            logger.warning(f"Restart interval too short: {restart_interval}, auto-disabling")
        except Exception:
            pass
        return -1

    @cached_property
    def bossName(self) -> list[str]:
        names = []
        if self._cfg.bossName:
            enemies = {v.key.name: v for v in EnemyGroup.ALL.values() if v and v.key}
            for x in self._cfg.bossName:
                if not x:
                    pass
                elif v := EnemyGroup.ALL.get(x):
                    names.append(v.id)
                    continue
                elif v := enemies.get(x):
                    names.append(v.id)
                    continue
                logger.warning(f"Invalid boss id: '{x}'")
        return names or [I18nText.EnemyDreamless]


class DailyRuntimeConfig:

    def __init__(self, cfg: DailyConfig):
        self._cfg: DailyConfig = cfg
        self.weeklyChallenge: bool = bool(cfg.weeklyChallenge)
        self.weeklyChallengeOpen: bool = bool(cfg.weeklyChallengeOpen)
        self.tacetSuppression: bool = bool(cfg.tacetSuppression)
        self.tacetSuppressionOpen: bool = bool(cfg.tacetSuppressionOpen)
        self.forgeryChallenge: bool = bool(cfg.forgeryChallenge)
        self.forgeryChallengeOpen: bool = bool(cfg.forgeryChallengeOpen)
        self.simulationChallenge: bool = bool(cfg.simulationChallenge)
        self.simulationChallengeOpen: bool = bool(cfg.simulationChallengeOpen)
        self.bossChallenge: bool = bool(cfg.bossChallenge)
        self.bossChallengeOpen: bool = bool(cfg.bossChallengeOpen)
        self.nightmarePurification: bool = bool(cfg.nightmarePurification)
        self.nightmarePurificationOpen: bool = bool(cfg.nightmarePurificationOpen)
        self.tacetDiscordNest: bool = bool(cfg.tacetDiscordNest)
        self.tacetDiscordNestOpen: bool = bool(cfg.tacetDiscordNestOpen)
        self.activity: bool = bool(cfg.activity)
        self.activityOpen: bool = bool(cfg.activityOpen)
        self.activityWeeklyOpen: bool = True
        self.mail: bool = bool(cfg.mail)
        self.mailOpen: bool = bool(cfg.mailOpen)
        self.pioneerPodcast: bool = bool(cfg.pioneerPodcast)
        self.pioneerPodcastOpen: bool = bool(cfg.pioneerPodcastOpen)
        self.startGame: bool = cfg.startGame is None or bool(cfg.startGame)
        self.muteGame: bool = bool(cfg.muteGame)
        self.unmuteGame: bool = bool(cfg.unmuteGame)

        self.__init_weeklyChallenge()
        self.__init_tacetSuppression()
        self.__init_forgeryChallenge()
        self.__init_simulationChallenge()
        self.__init_bossChallenge()
        self.__init_nightmarePurification()
        self.__init_tacetDiscordNest()

    def __init_weeklyChallenge(self):
        self.anchorThatDefinesTheEra: bool = self._cfg.weeklyChallenge == I18nText.AnchorThatDefinesTheEra
        self.ordinanceOfTheInevitable: bool = self._cfg.weeklyChallenge == I18nText.OrdinanceOfTheInevitable
        self.courtOfShackledSouls: bool = self._cfg.weeklyChallenge == I18nText.CourtOfShackledSouls
        self.seedOfIllusoryOrigin: bool = self._cfg.weeklyChallenge == I18nText.SeedOfIllusoryOrigin
        self.gateOfTheLostStar: bool = self._cfg.weeklyChallenge == I18nText.GateOfTheLostStar
        self.cinderniteApocalypse: bool = self._cfg.weeklyChallenge == I18nText.CinderniteApocalypse
        self.theWheelOfBrokenFate: bool = self._cfg.weeklyChallenge == I18nText.TheWheelOfBrokenFate
        self.beyondTheCrimsonCurtain: bool = self._cfg.weeklyChallenge == I18nText.BeyondTheCrimsonCurtain
        self.theFatedConfrontation: bool = self._cfg.weeklyChallenge == I18nText.TheFatedConfrontation
        self.statueOfTheCrownless: bool = self._cfg.weeklyChallenge == I18nText.StatueOfTheCrownless
        self.chaoticJuncture: bool = self._cfg.weeklyChallenge == I18nText.ChaoticJuncture
        self.bellOfArchaicChants: bool = self._cfg.weeklyChallenge == I18nText.BellOfArchaicChants

    def __init_tacetSuppression(self):
        self.tacetFieldTheLawlessZone: bool = self._cfg.tacetSuppression == I18nText.TacetFieldTheLawlessZone
        self.tacetFieldHeartOfStillness: bool = self._cfg.tacetSuppression == I18nText.TacetFieldHeartOfStillness
        self.tacetFieldHeartOfFlames: bool = self._cfg.tacetSuppression == I18nText.TacetFieldHeartOfFlames
        self.westernFangPeaksTacetField: bool = self._cfg.tacetSuppression == I18nText.WesternFangPeaksTacetField
        self.easternXuanPeaksTacetField: bool = self._cfg.tacetSuppression == I18nText.EasternXuanPeaksTacetField
        self.tacetFieldSolisiaLanding: bool = self._cfg.tacetSuppression == I18nText.TacetFieldSolisiaLanding
        self.tacetFieldFrostlandsTransitPort: bool = self._cfg.tacetSuppression == I18nText.TacetFieldFrostlandsTransitPort
        self.tacetFieldMountGjallar: bool = self._cfg.tacetSuppression == I18nText.TacetFieldMountGjallar
        self.tacetFieldMawburrowDesert: bool = self._cfg.tacetSuppression == I18nText.TacetFieldMawburrowDesert
        self.tacetFieldStagnantRun: bool = self._cfg.tacetSuppression == I18nText.TacetFieldStagnantRun
        self.tacetFieldMournfellCanyon: bool = self._cfg.tacetSuppression == I18nText.TacetFieldMournfellCanyon
        self.tacetFieldBeohrWaters: bool = self._cfg.tacetSuppression == I18nText.TacetFieldBeohrWaters
        self.tacetFieldRiccioliIslands: bool = self._cfg.tacetSuppression == I18nText.TacetFieldRiccioliIslands
        self.tacetFieldFagaceaePeninsula: bool = self._cfg.tacetSuppression == I18nText.TacetFieldFagaceaePeninsula
        self.tacetFieldPenitentsEnd: bool = self._cfg.tacetSuppression == I18nText.TacetFieldPenitentsEnd
        self.tacetFieldCentralPlains: bool = self._cfg.tacetSuppression == I18nText.TacetFieldCentralPlains
        self.tacetFieldDesorockHighlandI: bool = self._cfg.tacetSuppression == I18nText.TacetFieldDesorockHighlandI
        self.tacetFieldTigersMaw: bool = self._cfg.tacetSuppression == I18nText.TacetFieldTigersMaw
        self.tacetFieldWhiningAixsMire: bool = self._cfg.tacetSuppression == I18nText.TacetFieldWhiningAixsMire
        self.tacetFieldPortCityOfGuixu: bool = self._cfg.tacetSuppression == I18nText.TacetFieldPortCityOfGuixu
        self.tacetFieldDesorockHighlandII: bool = self._cfg.tacetSuppression == I18nText.TacetFieldDesorockHighlandII
        self.tacetFieldDimForest: bool = self._cfg.tacetSuppression == I18nText.TacetFieldDimForest

    def __init_forgeryChallenge(self):
        self.midnightReminiscence: bool = self._cfg.forgeryChallenge == I18nText.MidnightReminiscence
        self.midnightTempest: bool = self._cfg.forgeryChallenge == I18nText.MidnightTempest
        self.midnightPlume: bool = self._cfg.forgeryChallenge == I18nText.MidnightPlume
        self.midnightDetonation: bool = self._cfg.forgeryChallenge == I18nText.MidnightDetonation
        self.midnightMurmur: bool = self._cfg.forgeryChallenge == I18nText.MidnightMurmur
        self.wingfallChasm: bool = self._cfg.forgeryChallenge == I18nText.WingfallChasm
        self.silentChasm: bool = self._cfg.forgeryChallenge == I18nText.SilentChasm
        self.splitChasm: bool = self._cfg.forgeryChallenge == I18nText.SplitChasm
        self.erodedChasm: bool = self._cfg.forgeryChallenge == I18nText.ErodedChasm
        self.ashenChasm: bool = self._cfg.forgeryChallenge == I18nText.AshenChasm
        self.fallenSanctum: bool = self._cfg.forgeryChallenge == I18nText.FallenSanctum
        self.lessonInSunset: bool = self._cfg.forgeryChallenge == I18nText.LessonInSunset
        self.strickenSanctum: bool = self._cfg.forgeryChallenge == I18nText.StrickenSanctum
        self.lessonInVoid: bool = self._cfg.forgeryChallenge == I18nText.LessonInVoid
        self.lessonInEmbers: bool = self._cfg.forgeryChallenge == I18nText.LessonInEmbers
        self.gardenOfSalvation: bool = self._cfg.forgeryChallenge == I18nText.GardenOfSalvation
        self.abyssOfInitiation: bool = self._cfg.forgeryChallenge == I18nText.AbyssOfInitiation
        self.gardenOfAdoration: bool = self._cfg.forgeryChallenge == I18nText.GardenOfAdoration
        self.abyssOfSacrifice: bool = self._cfg.forgeryChallenge == I18nText.AbyssOfSacrifice
        self.abyssOfConfession: bool = self._cfg.forgeryChallenge == I18nText.AbyssOfConfession
        self.flamingRemnants: bool = self._cfg.forgeryChallenge == I18nText.FlamingRemnants
        self.mistyForest: bool = self._cfg.forgeryChallenge == I18nText.MistyForest
        self.erodedRuins: bool = self._cfg.forgeryChallenge == I18nText.ErodedRuins
        self.moonlitGroves: bool = self._cfg.forgeryChallenge == I18nText.MoonlitGroves
        self.marigoldWoods: bool = self._cfg.forgeryChallenge == I18nText.MarigoldWoods

    def __init_simulationChallenge(self):
        self.resonancePotion: bool = self._cfg.simulationChallenge == I18nText.ResonancePotion
        self.energyCore: bool = self._cfg.simulationChallenge == I18nText.EnergyCore
        self.shellCredit: bool = self._cfg.simulationChallenge == I18nText.ShellCredit

    def __init_bossChallenge(self):
        self.enemyPolemos: bool = self._cfg.bossChallenge == I18nText.EnemyPolemos
        self.enemyCeto: bool = self._cfg.bossChallenge == I18nText.EnemyCeto
        self.enemyCalamityEffigy: bool = self._cfg.bossChallenge == I18nText.EnemyCalamityEffigy
        self.enemyMyriadSnareRustfireChassis: bool = self._cfg.bossChallenge == I18nText.EnemyMyriadSnareRustfireChassis
        self.enemyNightmareAdamSmasher: bool = self._cfg.bossChallenge == I18nText.EnemyNightmareAdamSmasher
        self.enemyNamelessExplorer: bool = self._cfg.bossChallenge == I18nText.EnemyNamelessExplorer
        self.enemyHyvatia: bool = self._cfg.bossChallenge == I18nText.EnemyHyvatia
        self.enemyReactorHusk: bool = self._cfg.bossChallenge == I18nText.EnemyReactorHusk
        self.enemyLadyOfTheSea: bool = self._cfg.bossChallenge == I18nText.EnemyLadyOfTheSea
        self.enemyTheFalseSovereign: bool = self._cfg.bossChallenge == I18nText.EnemyTheFalseSovereign
        self.enemyFenrico: bool = self._cfg.bossChallenge == I18nText.EnemyFenrico
        self.enemyLionessOfGlory: bool = self._cfg.bossChallenge == I18nText.EnemyLionessOfGlory
        self.enemyDragonOfDirge: bool = self._cfg.bossChallenge == I18nText.EnemyDragonOfDirge
        self.enemyLorelei: bool = self._cfg.bossChallenge == I18nText.EnemyLorelei
        self.enemySentryConstruct: bool = self._cfg.bossChallenge == I18nText.EnemySentryConstruct
        self.enemyFallacyOfNoReturn: bool = self._cfg.bossChallenge == I18nText.EnemyFallacyOfNoReturn
        self.enemyCrownless: bool = self._cfg.bossChallenge == I18nText.EnemyCrownless
        self.enemyFeilianBeringal: bool = self._cfg.bossChallenge == I18nText.EnemyFeilianBeringal
        self.enemyTempestMephis: bool = self._cfg.bossChallenge == I18nText.EnemyTempestMephis
        self.enemyThunderingMephis: bool = self._cfg.bossChallenge == I18nText.EnemyThunderingMephis
        self.enemyMourningAix: bool = self._cfg.bossChallenge == I18nText.EnemyMourningAix
        self.enemyMechAbomination: bool = self._cfg.bossChallenge == I18nText.EnemyMechAbomination
        self.enemyImpermanenceHeron: bool = self._cfg.bossChallenge == I18nText.EnemyImpermanenceHeron
        self.enemyInfernoRider: bool = self._cfg.bossChallenge == I18nText.EnemyInfernoRider
        self.enemyLampylumenMyriad: bool = self._cfg.bossChallenge == I18nText.EnemyLampylumenMyriad

    def __init_nightmarePurification(self):
        nests = self._cfg.nightmarePurification or []
        if isinstance(nests, list):
            pass
        elif isinstance(nests, str):
            nests = [nests]
        else:
            nests = []
        _all = "All" in nests
        self.honamiCityNightmareNest: bool = _all or I18nText.HonamiCityNightmareNest in nests
        self.threeHeroesCrestNightmareNest: bool = _all or I18nText.ThreeHeroesCrestNightmareNest in nests
        self.tidelineVergeNightmareNest: bool = _all or I18nText.TidelineVergeNightmareNest in nests
        self.theWastelandsNightmareNest: bool = _all or I18nText.TheWastelandsNightmareNest in nests
        self.fallenGraveNightmareNest: bool = _all or I18nText.FallenGraveNightmareNest in nests

    def __init_tacetDiscordNest(self):
        nests = self._cfg.tacetDiscordNest or []
        if isinstance(nests, list):
            pass
        elif isinstance(nests, str):
            nests = [nests]
        else:
            nests = []
        _all = "All"
        self.dustPlainsTacetDiscordNest: bool = any(
            x in nests for x in [_all, I18nText.NewFederation, I18nText.DustPlainsTacetDiscordNest])
        self.simulacrumNexusTacetDiscordNest: bool = any(
            x in nests for x in [_all, I18nText.Mengzhou, I18nText.SimulacrumNexusTacetDiscordNest])
        self.southernYuanHillsTacetDiscordNest: bool = any(
            x in nests for x in [_all, I18nText.Mengzhou, I18nText.SouthernYuanHillsTacetDiscordNest])
        self.starblindCrashsiteTacetDiscordNest: bool = any(
            x in nests for x in [_all, I18nText.LahaiRoi, I18nText.StarblindCrashsiteTacetDiscordNest])
        self.rebirthUplandsTacetDiscordNest: bool = any(
            x in nests for x in [_all, I18nText.LahaiRoi, I18nText.RebirthUplandsTacetDiscordNest])
        self.stagnantRunTacetDiscordNest: bool = any(
            x in nests for x in [_all, I18nText.LahaiRoi, I18nText.StagnantRunTacetDiscordNest])

    def __repr__(self):
        return f"{self.__class__.__name__}({self.__dict__})"


class ExploreRuntimeConfig:

    def __init__(self, cfg: ExploreConfig):
        self._cfg: ExploreConfig = cfg
        self.autoCombat: bool = bool(cfg.autoCombat)
        self.autoPickup: bool = bool(cfg.autoPickup)
        self.skipStory: bool = bool(cfg.skipStory)
        self.autoDialogue: bool = bool(cfg.autoDialogue)
        self.autoCombatShortcut1Open: bool = cfg.autoCombatShortcut1Open is None or bool(cfg.autoCombatShortcut1Open)
        self.autoCombatShortcut2Open: bool = cfg.autoCombatShortcut2Open is None or bool(cfg.autoCombatShortcut2Open)
        self.autoCombatShortcut3Open: bool = cfg.autoCombatShortcut3Open is None or bool(cfg.autoCombatShortcut3Open)
        self.autoCombatShortcut4Open: bool = cfg.autoCombatShortcut4Open is None or bool(cfg.autoCombatShortcut4Open)
        self.autoCombatShortcut3: str = self._shortcut(cfg.autoCombatShortcut3, "5")
        self.autoCombatShortcut4: str = self._shortcut(cfg.autoCombatShortcut4, "`")

    def __repr__(self):
        return f"{self.__class__.__name__}({self.__dict__})"


    def _shortcut(self, value: str | None, default):
        if not value:
            return default
        return value.strip()


class Device(str, Enum):
    Auto = "Auto"
    CUDA = "CUDA"
    DML = "DML"
    WebGPU = "WebGPU"
    CPU = "CPU"

    def is_gpu(self):
        return self not in [Device.CPU]

    def is_cpu(self):
        return not self.is_gpu()


class ResourceQuality(str, Enum):
    UHD = "UHD"
    HD = "HD"
    SD = "SD"


class GameRuntimeConfig:

    def __init__(self, cfg: GameConfig):
        self._cfg: GameConfig = cfg

        self.cloudGamingMode: bool = bool(cfg.cloudGamingMode)

    def __repr__(self):
        return f"{self.__class__.__name__}({self.__dict__})"

    @cached_property
    def gameLanguage(self) -> Language:
        lang = Language.ZH
        if self._cfg.gameLanguage:
            try:
                lang = Language(self._cfg.gameLanguage)
            except Exception:
                logger.warning(f"Invalid game language: '{self._cfg.gameLanguage}', using default: {lang}")
                return lang
        logger.info(f"Using game language: '{lang}'")
        return lang

    @cached_property
    def resourceQuality(self) -> ResourceQuality:
        resourceQuality = ResourceQuality.HD
        if self._cfg.resourceQuality:
            try:
                resourceQuality = ResourceQuality(self._cfg.resourceQuality)
            except Exception:
                return resourceQuality
        logger.info(f"Resource quality: {resourceQuality.value}")
        return resourceQuality

    @cached_property
    def gamePath(self) -> Path | None:
        gamePath = self._cfg.gamePath
        if gamePath and gamePath != "Auto":
            try:
                path = Path(gamePath)
                if path.is_file():
                    logger.debug(f"Using game path: '{path}'")
                    return path
            except Exception:
                pass
            logger.warning(f"Invalid game path: '{gamePath}'")

        gamePath = winreg_util.get_install_path()
        if gamePath:
            try:
                path = Path(gamePath)
                if path.is_file():
                    logger.debug(f"Using game path: '{path}'")
                    return path
            except Exception:
                pass
        logger.warning(f"Invalid game path: '{gamePath}'")
        return None

    @cached_property
    def device(self) -> Device:
        device = self._cfg.device
        if not device:
            logger.info(f"Device: '{Device.Auto.value}'")
            return Device.Auto
        if device.upper() == "GPU":
            device = Device.Auto
        else:
            try:
                device = Device(device)
            except Exception:
                logger.warning(f"Invalid device: '{self._cfg.device}', using default: {Device.Auto.value}")
                return Device.Auto
        logger.info(f"Device: '{device.value}'")
        return device


class SoarToTheBeatRuntimeConfig:

    def __init__(self, cfg: SoarToTheBeatConfig):
        self._cfg: SoarToTheBeatConfig = cfg
        self.defaultTemplate: str | None = cfg.defaultTemplate
        self.useUserTemplate: bool | None = cfg.useUserTemplate
        self.userTemplate: str | None = cfg.userTemplate

    def __repr__(self):
        return f"{self.__class__.__name__}({self.__dict__})"


class ControlsRuntimeConfig:

    def __init__(self, cfg: ControlsConfig):
        self._cfg: ControlsConfig = cfg
        self.moveForward: str | None = self._format(cfg.moveForward)
        self.moveBackward: str | None = self._format(cfg.moveBackward)
        self.moveLeft: str | None = self._format(cfg.moveLeft)
        self.moveRight: str | None = self._format(cfg.moveRight)

        self.resonanceSkill: str | None = self._format(cfg.resonanceSkill)
        self.echoSkill: str | None = self._format(cfg.echoSkill)
        self.resonanceLiberation: str | None = self._format(cfg.resonanceLiberation)

        self.teamMember1: str | None = self._format(cfg.teamMember1)
        self.teamMember2: str | None = self._format(cfg.teamMember2)
        self.teamMember3: str | None = self._format(cfg.teamMember3)
        self.teamMember4: str | None = self._format(cfg.teamMember4)

        self.jump: str | None = self._format(cfg.jump)
        self.pickUp: str | None = self._format(cfg.pickUp)
        self.useUtility: str | None = self._format(cfg.useUtility)
        self.map: str | None = self._format(cfg.map)

        self._mapping = {
            "W": self.moveForward,
            "S": self.moveBackward,
            "A": self.moveLeft,
            "D": self.moveRight,
            "E": self.resonanceSkill,
            "Q": self.echoSkill,
            "R": self.resonanceLiberation,
            "1": self.teamMember1,
            "2": self.teamMember2,
            "3": self.teamMember3,
            "4": self.teamMember4,
            "SPACE": self.jump,
            "F": self.pickUp,
            "T": self.useUtility,
            "M": self.map,
        }

        self._is_print = False

    def get_key(self, key: str, default: str | int):
        self.keybindings_modified()
        mkey = self._mapping.get(key) or default
        # logger.debug(f"Getting key: '{key}' -> {mkey}")
        return mkey

    def keybindings_modified(self):
        if self._is_print:
            return
        self._is_print = True
        modified = {k: v for k, v in self._mapping.items() if v}
        if not modified:
            return
        logger.info(f"Keybindings modified: {json.dumps(modified, ensure_ascii=False)}")

    def _format(self, value: str | None) -> str | None:
        if not value:
            return None
        # 配置文件里的值遵循Qt命名规则
        value = value.upper()
        # 为一些特殊按键统一名称
        # keymouse_util.KEYBOARD_VK_MAPPING
        if value == "SHIFT":
            return "LSHIFT"
        if value == "RETURN":
            return "ENTER"
        return value

    def __repr__(self):
        return f"{self.__class__.__name__}({self.__dict__})"


class RuntimeConfig:

    def __init__(self, cfg):
        self._cfg: Config = self.format_config(cfg)
        self.boss: BossRuntimeConfig = BossRuntimeConfig(self._cfg.bossRush)
        self.daily: DailyRuntimeConfig = DailyRuntimeConfig(self._cfg.daily)
        self.explore: ExploreRuntimeConfig = ExploreRuntimeConfig(self._cfg.explore)
        self.game: GameRuntimeConfig = GameRuntimeConfig(self._cfg.game)
        self.soarToTheBeat: SoarToTheBeatRuntimeConfig = SoarToTheBeatRuntimeConfig(self._cfg.soarToTheBeat)
        self.controls: ControlsRuntimeConfig = ControlsRuntimeConfig(self._cfg.controls)

    def __repr__(self):
        return f"{self.__class__.__name__}({self.__dict__})"

    @staticmethod
    def format_config(cfg: Config | dict | str | None) -> Config:
        if not cfg:
            # gui提交的任务都有，pytest等提交的可能没有
            logger.warning(f"Using default config because cfg is: '{cfg}'")
            cfg = Config.load_user_config()
        elif isinstance(cfg, dict):
            cfg = Config.from_dict(cfg)
        elif isinstance(cfg, str):
            cfg = Config.from_json(cfg)
        return cfg
