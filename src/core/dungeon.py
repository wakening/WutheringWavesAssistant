from dataclasses import dataclass
from enum import Enum
from typing import Optional, List

from src.core.i18n import I18nText, I18nTr
from src.core.movement import MoveStep, Run


class DungeonIcon(Enum):
    """图标枚举 - 对应图片文件名"""
    Icon1 = "icon1.png"
    Icon2 = "icon2.png"
    Icon3 = "icon3.png"
    Icon4 = "icon4.png"
    Icon5 = "icon5.png"


@dataclass(frozen=True)
class DungeonMeta:
    id: str
    localized_name: str
    menu: str
    register: List[dict[str, "DungeonMeta"]]
    icon: DungeonIcon
    region: Optional[str]
    waveplate: Optional[int]
    enemy_id: Optional[str]
    rewards: Optional[List[str]]
    camera_reset: bool

    def __post_init__(self):
        if not self.id:
            raise ValueError("id is empty")

        if self.register is not None and len(self.register) > 0:
            for mapping in self.register:
                mapping[self.id] = self

    def __eq__(self, other):
        if not isinstance(other, DungeonMeta):
            return False
        return self.id == other.id

    def __hash__(self):
        return hash(self.id)


@dataclass(frozen=True)
class ForgeryChallengeMeta(DungeonMeta):
    weapon: str


@dataclass(frozen=True)
class SimulationChallengeMeta(DungeonMeta):
    desc: str


@dataclass(frozen=True)
class TacetDiscordNestMeta(DungeonMeta):
    routes: List[MoveStep]


class Dungeon:
    ForgeryChallenge: dict[str, ForgeryChallengeMeta] = {}
    SimulationChallenge: dict[str, SimulationChallengeMeta] = {}
    BossChallenge: dict[str, DungeonMeta] = {}
    TacetSuppression: dict[str, DungeonMeta] = {}
    WeeklyChallenge: dict[str, DungeonMeta] = {}
    TacetDiscordNest: dict[str, TacetDiscordNestMeta] = {}
    NightmarePurification: dict[str, DungeonMeta] = {}


class DungeonForgeryChallenge:
    # ------- ForgeryChallenge -------

    MidnightReminiscence = ForgeryChallengeMeta(
        id=I18nText.MidnightReminiscence,
        localized_name=I18nTr.l10n(I18nText.MidnightReminiscence),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookNewFederation,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.BladeOfThePresent],
        camera_reset=False,
        weapon=I18nText.Sword,
    )

    MidnightTempest = ForgeryChallengeMeta(
        id=I18nText.MidnightTempest,
        localized_name=I18nTr.l10n(I18nText.MidnightTempest),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookNewFederation,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.StormEtchedStone],
        camera_reset=False,
        weapon=I18nText.Rectifier,
    )

    MidnightPlume = ForgeryChallengeMeta(
        id=I18nText.MidnightPlume,
        localized_name=I18nTr.l10n(I18nText.MidnightPlume),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookNewFederation,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.BlightedBonewings],
        camera_reset=False,
        weapon=I18nText.Broadblade,
    )

    MidnightDetonation = ForgeryChallengeMeta(
        id=I18nText.MidnightDetonation,
        localized_name=I18nTr.l10n(I18nText.MidnightDetonation),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookNewFederation,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.AnnihilatingFire],
        camera_reset=False,
        weapon=I18nText.Gauntlets,
    )

    MidnightMurmur = ForgeryChallengeMeta(
        id=I18nText.MidnightMurmur,
        localized_name=I18nTr.l10n(I18nText.MidnightMurmur),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookNewFederation,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.ReverbShell],
        camera_reset=False,
        weapon=I18nText.Pistols,
    )

    WingfallChasm = ForgeryChallengeMeta(
        id=I18nText.WingfallChasm,
        localized_name=I18nTr.l10n(I18nText.WingfallChasm),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookMengzhou,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.Polarizer],
        camera_reset=False,
        weapon=I18nText.Sword,
    )

    SilentChasm = ForgeryChallengeMeta(
        id=I18nText.SilentChasm,
        localized_name=I18nTr.l10n(I18nText.SilentChasm),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookMengzhou,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.String],
        camera_reset=False,
        weapon=I18nText.Rectifier,
    )

    SplitChasm = ForgeryChallengeMeta(
        id=I18nText.SplitChasm,
        localized_name=I18nTr.l10n(I18nText.SplitChasm),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookMengzhou,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.CarvedCrystal],
        camera_reset=False,
        weapon=I18nText.Broadblade,
    )

    ErodedChasm = ForgeryChallengeMeta(
        id=I18nText.ErodedChasm,
        localized_name=I18nTr.l10n(I18nText.ErodedChasm),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookMengzhou,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.WavewornShard],
        camera_reset=False,
        weapon=I18nText.Gauntlets,
    )

    AshenChasm = ForgeryChallengeMeta(
        id=I18nText.AshenChasm,
        localized_name=I18nTr.l10n(I18nText.AshenChasm),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookMengzhou,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.Combustor],
        camera_reset=False,
        weapon=I18nText.Pistols,
    )

    FallenSanctum = ForgeryChallengeMeta(
        id=I18nText.FallenSanctum,
        localized_name=I18nTr.l10n(I18nText.FallenSanctum),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookLahaiRoi,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.Polarizer],
        camera_reset=False,
        weapon=I18nText.Sword,
    )

    LessonInSunset = ForgeryChallengeMeta(
        id=I18nText.LessonInSunset,
        localized_name=I18nTr.l10n(I18nText.LessonInSunset),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookLahaiRoi,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.String],
        camera_reset=False,
        weapon=I18nText.Rectifier,
    )

    StrickenSanctum = ForgeryChallengeMeta(
        id=I18nText.StrickenSanctum,
        localized_name=I18nTr.l10n(I18nText.StrickenSanctum),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookLahaiRoi,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.CarvedCrystal],
        camera_reset=False,
        weapon=I18nText.Broadblade,
    )

    LessonInVoid = ForgeryChallengeMeta(
        id=I18nText.LessonInVoid,
        localized_name=I18nTr.l10n(I18nText.LessonInVoid),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookLahaiRoi,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.WavewornShard],
        camera_reset=False,
        weapon=I18nText.Gauntlets,
    )

    LessonInEmbers = ForgeryChallengeMeta(
        id=I18nText.LessonInEmbers,
        localized_name=I18nTr.l10n(I18nText.LessonInEmbers),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookLahaiRoi,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.Combustor],
        camera_reset=False,
        weapon=I18nText.Pistols,
    )

    GardenOfSalvation = ForgeryChallengeMeta(
        id=I18nText.GardenOfSalvation,
        localized_name=I18nTr.l10n(I18nText.GardenOfSalvation),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookRinascita,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.MetallicDrip],
        camera_reset=False,
        weapon=I18nText.Sword,
    )

    AbyssOfInitiation = ForgeryChallengeMeta(
        id=I18nText.AbyssOfInitiation,
        localized_name=I18nTr.l10n(I18nText.AbyssOfInitiation),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookRinascita,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.Helix],
        camera_reset=False,
        weapon=I18nText.Rectifier,
    )

    GardenOfAdoration = ForgeryChallengeMeta(
        id=I18nText.GardenOfAdoration,
        localized_name=I18nTr.l10n(I18nText.GardenOfAdoration),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookRinascita,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.WavewornResidue],
        camera_reset=False,
        weapon=I18nText.Broadblade,
    )

    AbyssOfSacrifice = ForgeryChallengeMeta(
        id=I18nText.AbyssOfSacrifice,
        localized_name=I18nTr.l10n(I18nText.AbyssOfSacrifice),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookRinascita,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.Cadence],
        camera_reset=False,
        weapon=I18nText.Gauntlets,
    )

    AbyssOfConfession = ForgeryChallengeMeta(
        id=I18nText.AbyssOfConfession,
        localized_name=I18nTr.l10n(I18nText.AbyssOfConfession),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookRinascita,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.Phlogiston],
        camera_reset=False,
        weapon=I18nText.Pistols,
    )

    FlamingRemnants = ForgeryChallengeMeta(
        id=I18nText.FlamingRemnants,
        localized_name=I18nTr.l10n(I18nText.FlamingRemnants),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.MetallicDrip],
        camera_reset=True,
        weapon=I18nText.Sword,
    )

    MistyForest = ForgeryChallengeMeta(
        id=I18nText.MistyForest,
        localized_name=I18nTr.l10n(I18nText.MistyForest),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.Helix],
        camera_reset=False,
        weapon=I18nText.Rectifier,
    )

    ErodedRuins = ForgeryChallengeMeta(
        id=I18nText.ErodedRuins,
        localized_name=I18nTr.l10n(I18nText.ErodedRuins),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.WavewornResidue],
        camera_reset=False,
        weapon=I18nText.Broadblade,
    )

    MoonlitGroves = ForgeryChallengeMeta(
        id=I18nText.MoonlitGroves,
        localized_name=I18nTr.l10n(I18nText.MoonlitGroves),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.Cadence],
        camera_reset=False,
        weapon=I18nText.Gauntlets,
    )

    MarigoldWoods = ForgeryChallengeMeta(
        id=I18nText.MarigoldWoods,
        localized_name=I18nTr.l10n(I18nText.MarigoldWoods),
        menu=I18nText.ForgeryChallenge,
        register=[Dungeon.ForgeryChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=40,
        enemy_id=None,
        rewards=[I18nText.Phlogiston],
        camera_reset=False,
        weapon=I18nText.Pistols,
    )


class DungeonSimulationChallenge:
    # ------- SimulationChallenge -------

    ResonancePotion = SimulationChallengeMeta(
        id=I18nText.ResonancePotion,
        localized_name=I18nTr.l10n(I18nText.ResonancePotion),
        menu=I18nText.SimulationChallenge,
        register=[Dungeon.SimulationChallenge],
        icon=DungeonIcon.Icon1,
        region=None,
        waveplate=40,
        enemy_id=None,
        rewards=[],
        camera_reset=False,
        desc=I18nText.ResonatorExp,
    )

    EnergyCore = SimulationChallengeMeta(
        id=I18nText.EnergyCore,
        localized_name=I18nTr.l10n(I18nText.EnergyCore),
        menu=I18nText.SimulationChallenge,
        register=[Dungeon.SimulationChallenge],
        icon=DungeonIcon.Icon1,
        region=None,
        waveplate=40,
        enemy_id=None,
        rewards=[],
        camera_reset=False,
        desc=I18nText.WeaponExp,
    )

    ShellCredit = SimulationChallengeMeta(
        id=I18nText.ShellCredit,
        localized_name=I18nTr.l10n(I18nText.ShellCredit),
        menu=I18nText.SimulationChallenge,
        register=[Dungeon.SimulationChallenge],
        icon=DungeonIcon.Icon1,
        region=None,
        waveplate=40,
        enemy_id=None,
        rewards=[],
        camera_reset=False,
        desc=I18nText.ShellCredit,
    )


class DungeonBossChallenge:
    # ------- BossChallenge -------

    EnemyPolemos = DungeonMeta(
        id=I18nText.EnemyPolemos,
        localized_name=I18nTr.l10n(I18nText.EnemyPolemos),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookNewFederation,
        waveplate=60,
        enemy_id=I18nText.EnemyPolemos,
        rewards=[I18nText.SilentIronHeart],
        camera_reset=False,
    )

    EnemyCeto = DungeonMeta(
        id=I18nText.EnemyCeto,
        localized_name=I18nTr.l10n(I18nText.EnemyCeto),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookNewFederation,
        waveplate=60,
        enemy_id=I18nText.EnemyCeto,
        rewards=[I18nText.CagebreakersSlough],
        camera_reset=False,
    )

    EnemyCalamityEffigy = DungeonMeta(
        id=I18nText.EnemyCalamityEffigy,
        localized_name=I18nTr.l10n(I18nText.EnemyCalamityEffigy),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookMengzhou,
        waveplate=60,
        enemy_id=I18nText.EnemyCalamityEffigy,
        rewards=[I18nText.ForgedEmpyreansSigh],
        camera_reset=False,
    )

    EnemyMyriadSnareRustfireChassis = DungeonMeta(
        id=I18nText.EnemyMyriadSnareRustfireChassis,
        localized_name=I18nTr.l10n(I18nText.EnemyMyriadSnareRustfireChassis),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookMengzhou,
        waveplate=60,
        enemy_id=I18nText.EnemyMyriadSnareRustfireChassis,
        rewards=[I18nText.SolidaritysLoneflame],
        camera_reset=False,
    )

    EnemyNightmareAdamSmasher = DungeonMeta(
        id=I18nText.EnemyNightmareAdamSmasher,
        localized_name=I18nTr.l10n(I18nText.EnemyNightmareAdamSmasher),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookLahaiRoi,
        waveplate=60,
        enemy_id=I18nText.EnemyNightmareAdamSmasher,
        rewards=[I18nText.NightmareFlashdrive],
        camera_reset=False,
    )

    EnemyNamelessExplorer = DungeonMeta(
        id=I18nText.EnemyNamelessExplorer,
        localized_name=I18nTr.l10n(I18nText.EnemyNamelessExplorer),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookLahaiRoi,
        waveplate=60,
        enemy_id=I18nText.EnemyNamelessExplorer,
        rewards=[I18nText.OurChoice],
        camera_reset=False,
    )

    EnemyHyvatia = DungeonMeta(
        id=I18nText.EnemyHyvatia,
        localized_name=I18nTr.l10n(I18nText.EnemyHyvatia),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookLahaiRoi,
        waveplate=60,
        enemy_id=I18nText.EnemyHyvatia,
        rewards=[I18nText.SuncovetersReach],
        camera_reset=False,
    )

    EnemyReactorHusk = DungeonMeta(
        id=I18nText.EnemyReactorHusk,
        localized_name=I18nTr.l10n(I18nText.EnemyReactorHusk),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookLahaiRoi,
        waveplate=60,
        enemy_id=I18nText.EnemyReactorHusk,
        rewards=[I18nText.BurningJudgment],
        camera_reset=False,
    )

    EnemyLadyOfTheSea = DungeonMeta(
        id=I18nText.EnemyLadyOfTheSea,
        localized_name=I18nTr.l10n(I18nText.EnemyLadyOfTheSea),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookRinascita,
        waveplate=60,
        enemy_id=I18nText.EnemyLadyOfTheSea,
        rewards=[I18nText.AbyssalHusk],
        camera_reset=False,
    )

    EnemyTheFalseSovereign = DungeonMeta(
        id=I18nText.EnemyTheFalseSovereign,
        localized_name=I18nTr.l10n(I18nText.EnemyTheFalseSovereign),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookRinascita,
        waveplate=60,
        enemy_id=I18nText.EnemyTheFalseSovereign,
        rewards=[I18nText.BlightedCrownOfPuppetKing],
        camera_reset=False,
    )

    EnemyFenrico = DungeonMeta(
        id=I18nText.EnemyFenrico,
        localized_name=I18nTr.l10n(I18nText.EnemyFenrico),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookRinascita,
        waveplate=60,
        enemy_id=I18nText.EnemyFenrico,
        rewards=[I18nText.TruthInLies],
        camera_reset=False,
    )

    EnemyLionessOfGlory = DungeonMeta(
        id=I18nText.EnemyLionessOfGlory,
        localized_name=I18nTr.l10n(I18nText.EnemyLionessOfGlory),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookRinascita,
        waveplate=60,
        enemy_id=I18nText.EnemyLionessOfGlory,
        rewards=[I18nText.UnfadingGlory],
        camera_reset=False,
    )

    EnemyDragonOfDirge = DungeonMeta(
        id=I18nText.EnemyDragonOfDirge,
        localized_name=I18nTr.l10n(I18nText.EnemyDragonOfDirge),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookRinascita,
        waveplate=60,
        enemy_id=I18nText.EnemyDragonOfDirge,
        rewards=[I18nText.BlazingBone],
        camera_reset=False,
    )

    EnemyLorelei = DungeonMeta(
        id=I18nText.EnemyLorelei,
        localized_name=I18nTr.l10n(I18nText.EnemyLorelei),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookRinascita,
        waveplate=60,
        enemy_id=I18nText.EnemyLorelei,
        rewards=[I18nText.CleansingConch],
        camera_reset=False,
    )

    EnemySentryConstruct = DungeonMeta(
        id=I18nText.EnemySentryConstruct,
        localized_name=I18nTr.l10n(I18nText.EnemySentryConstruct),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookRinascita,
        waveplate=60,
        enemy_id=I18nText.EnemySentryConstruct,
        rewards=[I18nText.PlatinumCore],
        camera_reset=False,
    )

    EnemyFallacyOfNoReturn = DungeonMeta(
        id=I18nText.EnemyFallacyOfNoReturn,
        localized_name=I18nTr.l10n(I18nText.EnemyFallacyOfNoReturn),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookTheBlackShores,
        waveplate=60,
        enemy_id=I18nText.EnemyFallacyOfNoReturn,
        rewards=[I18nText.TopologicalConfinement],
        camera_reset=False,
    )

    EnemyCrownless = DungeonMeta(
        id=I18nText.EnemyCrownless,
        localized_name=I18nTr.l10n(I18nText.EnemyCrownless),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=60,
        enemy_id=I18nText.EnemyCrownless,
        rewards=[I18nText.StrifeTacetCore],
        camera_reset=False,
    )

    EnemyTempestMephis = DungeonMeta(
        id=I18nText.EnemyTempestMephis,
        localized_name=I18nTr.l10n(I18nText.EnemyTempestMephis),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=60,
        enemy_id=I18nText.EnemyTempestMephis,
        rewards=[I18nText.HiddenThunderTacetCore],
        camera_reset=False,
    )

    EnemyThunderingMephis = DungeonMeta(
        id=I18nText.EnemyThunderingMephis,
        localized_name=I18nTr.l10n(I18nText.EnemyThunderingMephis),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=60,
        enemy_id=I18nText.EnemyThunderingMephis,
        rewards=[I18nText.ThunderingTacetCore],
        camera_reset=False,
    )

    EnemyInfernoRider = DungeonMeta(
        id=I18nText.EnemyInfernoRider,
        localized_name=I18nTr.l10n(I18nText.EnemyInfernoRider),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=60,
        enemy_id=I18nText.EnemyInfernoRider,
        rewards=[I18nText.RageTacetCore],
        camera_reset=False,
    )

    EnemyFeilianBeringal = DungeonMeta(
        id=I18nText.EnemyFeilianBeringal,
        localized_name=I18nTr.l10n(I18nText.EnemyFeilianBeringal),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=60,
        enemy_id=I18nText.EnemyFeilianBeringal,
        rewards=[I18nText.RoaringRockFist],
        camera_reset=False,
    )

    EnemyMourningAix = DungeonMeta(
        id=I18nText.EnemyMourningAix,
        localized_name=I18nTr.l10n(I18nText.EnemyMourningAix),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=60,
        enemy_id=I18nText.EnemyMourningAix,
        rewards=[I18nText.ElegyTacetCore],
        camera_reset=False,
    )

    EnemyImpermanenceHeron = DungeonMeta(
        id=I18nText.EnemyImpermanenceHeron,
        localized_name=I18nTr.l10n(I18nText.EnemyImpermanenceHeron),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=60,
        enemy_id=I18nText.EnemyImpermanenceHeron,
        rewards=[I18nText.GoldDissolvingFeather],
        camera_reset=False,
    )

    EnemyLampylumenMyriad = DungeonMeta(
        id=I18nText.EnemyLampylumenMyriad,
        localized_name=I18nTr.l10n(I18nText.EnemyLampylumenMyriad),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=60,
        enemy_id=I18nText.EnemyLampylumenMyriad,
        rewards=[I18nText.SoundKeepingTacetCore],
        camera_reset=False,
    )

    EnemyMechAbomination = DungeonMeta(
        id=I18nText.EnemyMechAbomination,
        localized_name=I18nTr.l10n(I18nText.EnemyMechAbomination),
        menu=I18nText.BossChallenge,
        register=[Dungeon.BossChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=60,
        enemy_id=I18nText.EnemyMechAbomination,
        rewards=[I18nText.GroupAbominationTacetCore],
        camera_reset=False,
    )


class DungeonTacetSuppression:
    # ------- TacetSuppression -------

    TacetFieldTheLawlessZone = DungeonMeta(
        id=I18nText.TacetFieldTheLawlessZone,
        localized_name=I18nTr.l10n(I18nText.TacetFieldTheLawlessZone),
        menu=I18nText.TacetSuppression,
        register=[Dungeon.TacetSuppression],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookNewFederation,
        waveplate=60,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    TacetFieldHeartOfStillness = DungeonMeta(
        id=I18nText.TacetFieldHeartOfStillness,
        localized_name=I18nTr.l10n(I18nText.TacetFieldHeartOfStillness),
        menu=I18nText.TacetSuppression,
        register=[Dungeon.TacetSuppression],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookMengzhou,
        waveplate=60,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    TacetFieldHeartOfFlames = DungeonMeta(
        id=I18nText.TacetFieldHeartOfFlames,
        localized_name=I18nTr.l10n(I18nText.TacetFieldHeartOfFlames),
        menu=I18nText.TacetSuppression,
        register=[Dungeon.TacetSuppression],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookMengzhou,
        waveplate=60,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    WesternFangPeaksTacetField = DungeonMeta(
        id=I18nText.WesternFangPeaksTacetField,
        localized_name=I18nTr.l10n(I18nText.WesternFangPeaksTacetField),
        menu=I18nText.TacetSuppression,
        register=[Dungeon.TacetSuppression],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookMengzhou,
        waveplate=60,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    EasternXuanPeaksTacetField = DungeonMeta(
        id=I18nText.EasternXuanPeaksTacetField,
        localized_name=I18nTr.l10n(I18nText.EasternXuanPeaksTacetField),
        menu=I18nText.TacetSuppression,
        register=[Dungeon.TacetSuppression],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookMengzhou,
        waveplate=60,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    TacetFieldSolisiaLanding = DungeonMeta(
        id=I18nText.TacetFieldSolisiaLanding,
        localized_name=I18nTr.l10n(I18nText.TacetFieldSolisiaLanding),
        menu=I18nText.TacetSuppression,
        register=[Dungeon.TacetSuppression],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookLahaiRoi,
        waveplate=60,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    TacetFieldFrostlandsTransitPort = DungeonMeta(
        id=I18nText.TacetFieldFrostlandsTransitPort,
        localized_name=I18nTr.l10n(I18nText.TacetFieldFrostlandsTransitPort),
        menu=I18nText.TacetSuppression,
        register=[Dungeon.TacetSuppression],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookLahaiRoi,
        waveplate=60,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    TacetFieldMountGjallar = DungeonMeta(
        id=I18nText.TacetFieldMountGjallar,
        localized_name=I18nTr.l10n(I18nText.TacetFieldMountGjallar),
        menu=I18nText.TacetSuppression,
        register=[Dungeon.TacetSuppression],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookLahaiRoi,
        waveplate=60,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    TacetFieldMawburrowDesert = DungeonMeta(
        id=I18nText.TacetFieldMawburrowDesert,
        localized_name=I18nTr.l10n(I18nText.TacetFieldMawburrowDesert),
        menu=I18nText.TacetSuppression,
        register=[Dungeon.TacetSuppression],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookLahaiRoi,
        waveplate=60,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    TacetFieldStagnantRun = DungeonMeta(
        id=I18nText.TacetFieldStagnantRun,
        localized_name=I18nTr.l10n(I18nText.TacetFieldStagnantRun),
        menu=I18nText.TacetSuppression,
        register=[Dungeon.TacetSuppression],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookLahaiRoi,
        waveplate=60,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    TacetFieldMournfellCanyon = DungeonMeta(
        id=I18nText.TacetFieldMournfellCanyon,
        localized_name=I18nTr.l10n(I18nText.TacetFieldMournfellCanyon),
        menu=I18nText.TacetSuppression,
        register=[Dungeon.TacetSuppression],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookRinascita,
        waveplate=60,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    TacetFieldBeohrWaters = DungeonMeta(
        id=I18nText.TacetFieldBeohrWaters,
        localized_name=I18nTr.l10n(I18nText.TacetFieldBeohrWaters),
        menu=I18nText.TacetSuppression,
        register=[Dungeon.TacetSuppression],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookRinascita,
        waveplate=60,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    TacetFieldRiccioliIslands = DungeonMeta(
        id=I18nText.TacetFieldRiccioliIslands,
        localized_name=I18nTr.l10n(I18nText.TacetFieldRiccioliIslands),
        menu=I18nText.TacetSuppression,
        register=[Dungeon.TacetSuppression],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookRinascita,
        waveplate=60,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    TacetFieldFagaceaePeninsula = DungeonMeta(
        id=I18nText.TacetFieldFagaceaePeninsula,
        localized_name=I18nTr.l10n(I18nText.TacetFieldFagaceaePeninsula),
        menu=I18nText.TacetSuppression,
        register=[Dungeon.TacetSuppression],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookRinascita,
        waveplate=60,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    TacetFieldPenitentsEnd = DungeonMeta(
        id=I18nText.TacetFieldPenitentsEnd,
        localized_name=I18nTr.l10n(I18nText.TacetFieldPenitentsEnd),
        menu=I18nText.TacetSuppression,
        register=[Dungeon.TacetSuppression],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookRinascita,
        waveplate=60,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    TacetFieldCentralPlains = DungeonMeta(
        id=I18nText.TacetFieldCentralPlains,
        localized_name=I18nTr.l10n(I18nText.TacetFieldCentralPlains),
        menu=I18nText.TacetSuppression,
        register=[Dungeon.TacetSuppression],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=60,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    TacetFieldDesorockHighlandI = DungeonMeta(
        id=I18nText.TacetFieldDesorockHighlandI,
        localized_name=I18nTr.l10n(I18nText.TacetFieldDesorockHighlandI),
        menu=I18nText.TacetSuppression,
        register=[Dungeon.TacetSuppression],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=60,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    TacetFieldTigersMaw = DungeonMeta(
        id=I18nText.TacetFieldTigersMaw,
        localized_name=I18nTr.l10n(I18nText.TacetFieldTigersMaw),
        menu=I18nText.TacetSuppression,
        register=[Dungeon.TacetSuppression],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=60,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    TacetFieldWhiningAixsMire = DungeonMeta(
        id=I18nText.TacetFieldWhiningAixsMire,
        localized_name=I18nTr.l10n(I18nText.TacetFieldWhiningAixsMire),
        menu=I18nText.TacetSuppression,
        register=[Dungeon.TacetSuppression],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=60,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    TacetFieldPortCityOfGuixu = DungeonMeta(
        id=I18nText.TacetFieldPortCityOfGuixu,
        localized_name=I18nTr.l10n(I18nText.TacetFieldPortCityOfGuixu),
        menu=I18nText.TacetSuppression,
        register=[Dungeon.TacetSuppression],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=60,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    TacetFieldDesorockHighlandII = DungeonMeta(
        id=I18nText.TacetFieldDesorockHighlandII,
        localized_name=I18nTr.l10n(I18nText.TacetFieldDesorockHighlandII),
        menu=I18nText.TacetSuppression,
        register=[Dungeon.TacetSuppression],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=60,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    TacetFieldDimForest = DungeonMeta(
        id=I18nText.TacetFieldDimForest,
        localized_name=I18nTr.l10n(I18nText.TacetFieldDimForest),
        menu=I18nText.TacetSuppression,
        register=[Dungeon.TacetSuppression],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=60,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )


class DungeonWeeklyChallenge:
    # ------- WeeklyChallenge -------

    AnchorThatDefinesTheEra = DungeonMeta(
        id=I18nText.AnchorThatDefinesTheEra,
        localized_name=I18nTr.l10n(I18nText.AnchorThatDefinesTheEra),
        menu=I18nText.WeeklyChallenge,
        register=[Dungeon.WeeklyChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookNewFederation,
        waveplate=60,
        enemy_id=I18nText.EnemySatoris,
        rewards=[I18nText.ToTomorrow],
        camera_reset=False,
    )

    OrdinanceOfTheInevitable = DungeonMeta(
        id=I18nText.OrdinanceOfTheInevitable,
        localized_name=I18nTr.l10n(I18nText.OrdinanceOfTheInevitable),
        menu=I18nText.WeeklyChallenge,
        register=[Dungeon.WeeklyChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookMengzhou,
        waveplate=60,
        enemy_id=I18nText.EnemySuhsinTheInevitable,
        rewards=[I18nText.RemnantOfTheWheel],
        camera_reset=False,
    )

    CourtOfShackledSouls = DungeonMeta(
        id=I18nText.CourtOfShackledSouls,
        localized_name=I18nTr.l10n(I18nText.CourtOfShackledSouls),
        menu=I18nText.WeeklyChallenge,
        register=[Dungeon.WeeklyChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookMengzhou,
        waveplate=60,
        enemy_id=I18nText.EnemyThousandPuppetPavilion,
        rewards=[I18nText.SkywardGlazedHeart],
        camera_reset=False,
    )

    SeedOfIllusoryOrigin = DungeonMeta(
        id=I18nText.SeedOfIllusoryOrigin,
        localized_name=I18nTr.l10n(I18nText.SeedOfIllusoryOrigin),
        menu=I18nText.WeeklyChallenge,
        register=[Dungeon.WeeklyChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookLahaiRoi,
        waveplate=60,
        enemy_id=I18nText.EnemyDenia,
        rewards=[I18nText.WeWhoQuestion],
        camera_reset=False,
    )

    GateOfTheLostStar = DungeonMeta(
        id=I18nText.GateOfTheLostStar,
        localized_name=I18nTr.l10n(I18nText.GateOfTheLostStar),
        menu=I18nText.WeeklyChallenge,
        register=[Dungeon.WeeklyChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookLahaiRoi,
        waveplate=60,
        enemy_id=I18nText.EnemySigillum,
        rewards=[I18nText.GoldInMemory],
        camera_reset=False,
    )

    CinderniteApocalypse = DungeonMeta(
        id=I18nText.CinderniteApocalypse,
        localized_name=I18nTr.l10n(I18nText.CinderniteApocalypse),
        menu=I18nText.WeeklyChallenge,
        register=[Dungeon.WeeklyChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookRinascita,
        waveplate=60,
        enemy_id=I18nText.EnemyThrenodianLeviathan,
        rewards=[I18nText.CurseOfTheAbyss],
        camera_reset=False,
    )

    TheWheelOfBrokenFate = DungeonMeta(
        id=I18nText.TheWheelOfBrokenFate,
        localized_name=I18nTr.l10n(I18nText.TheWheelOfBrokenFate),
        menu=I18nText.WeeklyChallenge,
        register=[Dungeon.WeeklyChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookRinascita,
        waveplate=60,
        enemy_id=I18nText.EnemyFleurdelys,
        rewards=[I18nText.WhenIrisesBloom],
        camera_reset=False,
    )

    BeyondTheCrimsonCurtain = DungeonMeta(
        id=I18nText.BeyondTheCrimsonCurtain,
        localized_name=I18nTr.l10n(I18nText.BeyondTheCrimsonCurtain),
        menu=I18nText.WeeklyChallenge,
        register=[Dungeon.WeeklyChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookRinascita,
        waveplate=60,
        enemy_id=I18nText.EnemyHecate,
        rewards=[I18nText.TheNetherworldsStare],
        camera_reset=False,
    )

    TheFatedConfrontation = DungeonMeta(
        id=I18nText.TheFatedConfrontation,
        localized_name=I18nTr.l10n(I18nText.TheFatedConfrontation),
        menu=I18nText.WeeklyChallenge,
        register=[Dungeon.WeeklyChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=60,
        enemy_id=I18nText.EnemyJue,
        rewards=[I18nText.SentinelsDagger],
        camera_reset=False,
    )

    StatueOfTheCrownless = DungeonMeta(
        id=I18nText.StatueOfTheCrownless,
        localized_name=I18nTr.l10n(I18nText.StatueOfTheCrownless),
        menu=I18nText.WeeklyChallenge,
        register=[Dungeon.WeeklyChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=60,
        enemy_id=I18nText.EnemyDreamless,
        rewards=[I18nText.DreamlessFeather],
        camera_reset=False,
    )

    ChaoticJuncture = DungeonMeta(
        id=I18nText.ChaoticJuncture,
        localized_name=I18nTr.l10n(I18nText.ChaoticJuncture),
        menu=I18nText.WeeklyChallenge,
        register=[Dungeon.WeeklyChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=60,
        enemy_id=I18nText.EnemyScarAberrantNightmare,
        rewards=[I18nText.UnendingDestruction],
        camera_reset=False,
    )

    BellOfArchaicChants = DungeonMeta(
        id=I18nText.BellOfArchaicChants,
        localized_name=I18nTr.l10n(I18nText.BellOfArchaicChants),
        menu=I18nText.WeeklyChallenge,
        register=[Dungeon.WeeklyChallenge],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookJinzhou,
        waveplate=60,
        enemy_id=I18nText.EnemyBellBorneGeochelone,
        rewards=[I18nText.MonumentBell],
        camera_reset=False,
    )


class DungeonTacetDiscordNest:
    # ------- TacetDiscordNest -------

    DustPlainsTacetDiscordNest = TacetDiscordNestMeta(
        id=I18nText.DustPlainsTacetDiscordNest,
        localized_name=I18nTr.l10n(I18nText.DustPlainsTacetDiscordNest),
        menu=I18nText.TacetDiscordNest,
        register=[Dungeon.TacetDiscordNest],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookNewFederation,
        waveplate=None,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
        routes=[Run.forward(2.5)],
    )

    SimulacrumNexusTacetDiscordNest = TacetDiscordNestMeta(
        id=I18nText.SimulacrumNexusTacetDiscordNest,
        localized_name=I18nTr.l10n(I18nText.SimulacrumNexusTacetDiscordNest),
        menu=I18nText.TacetDiscordNest,
        register=[Dungeon.TacetDiscordNest],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookMengzhou,
        waveplate=None,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
        routes=[Run.forward(2.5)],
    )

    SouthernYuanHillsTacetDiscordNest = TacetDiscordNestMeta(
        id=I18nText.SouthernYuanHillsTacetDiscordNest,
        localized_name=I18nTr.l10n(I18nText.SouthernYuanHillsTacetDiscordNest),
        menu=I18nText.TacetDiscordNest,
        register=[Dungeon.TacetDiscordNest],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookMengzhou,
        waveplate=None,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
        routes=[Run.forward(4.5)],
    )

    StarblindCrashsiteTacetDiscordNest = TacetDiscordNestMeta(
        id=I18nText.StarblindCrashsiteTacetDiscordNest,
        localized_name=I18nTr.l10n(I18nText.StarblindCrashsiteTacetDiscordNest),
        menu=I18nText.TacetDiscordNest,
        register=[Dungeon.TacetDiscordNest],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookLahaiRoi,
        waveplate=None,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
        routes=[Run.right(0.25), Run.forward(3.5)],
    )

    RebirthUplandsTacetDiscordNest = TacetDiscordNestMeta(
        id=I18nText.RebirthUplandsTacetDiscordNest,
        localized_name=I18nTr.l10n(I18nText.RebirthUplandsTacetDiscordNest),
        menu=I18nText.TacetDiscordNest,
        register=[Dungeon.TacetDiscordNest],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookLahaiRoi,
        waveplate=None,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
        routes=[Run.forward(2.7)],
    )

    StagnantRunTacetDiscordNest = TacetDiscordNestMeta(
        id=I18nText.StagnantRunTacetDiscordNest,
        localized_name=I18nTr.l10n(I18nText.StagnantRunTacetDiscordNest),
        menu=I18nText.TacetDiscordNest,
        register=[Dungeon.TacetDiscordNest],
        icon=DungeonIcon.Icon1,
        region=I18nText.GuidebookLahaiRoi,
        waveplate=None,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
        routes=[Run.forward(5.5)],
    )


class DungeonNightmarePurification:
    # ------- NightmareNest -------

    HonamiCityNightmareNest = DungeonMeta(
        id=I18nText.HonamiCityNightmareNest,
        localized_name=I18nTr.l10n(I18nText.HonamiCityNightmareNest),
        menu=I18nText.NightmarePurification,
        register=[Dungeon.NightmarePurification],
        icon=DungeonIcon.Icon1,
        region=None,
        waveplate=None,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    ThreeHeroesCrestNightmareNest = DungeonMeta(
        id=I18nText.ThreeHeroesCrestNightmareNest,
        localized_name=I18nTr.l10n(I18nText.ThreeHeroesCrestNightmareNest),
        menu=I18nText.NightmarePurification,
        register=[Dungeon.NightmarePurification],
        icon=DungeonIcon.Icon1,
        region=None,
        waveplate=None,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    TidelineVergeNightmareNest = DungeonMeta(
        id=I18nText.TidelineVergeNightmareNest,
        localized_name=I18nTr.l10n(I18nText.TidelineVergeNightmareNest),
        menu=I18nText.NightmarePurification,
        register=[Dungeon.NightmarePurification],
        icon=DungeonIcon.Icon1,
        region=None,
        waveplate=None,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    TheWastelandsNightmareNest = DungeonMeta(
        id=I18nText.TheWastelandsNightmareNest,
        localized_name=I18nTr.l10n(I18nText.TheWastelandsNightmareNest),
        menu=I18nText.NightmarePurification,
        register=[Dungeon.NightmarePurification],
        icon=DungeonIcon.Icon1,
        region=None,
        waveplate=None,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )

    FallenGraveNightmareNest = DungeonMeta(
        id=I18nText.FallenGraveNightmareNest,
        localized_name=I18nTr.l10n(I18nText.FallenGraveNightmareNest),
        menu=I18nText.NightmarePurification,
        register=[Dungeon.NightmarePurification],
        icon=DungeonIcon.Icon1,
        region=None,
        waveplate=None,
        enemy_id=None,
        rewards=None,
        camera_reset=False,
    )


if __name__ == '__main__':
    print(Dungeon.ForgeryChallenge)
    print(Dungeon.BossChallenge)
    print(Dungeon.TacetSuppression)
    print(Dungeon.WeeklyChallenge)
    print(Dungeon.TacetDiscordNest)
    print(Dungeon.NightmarePurification)