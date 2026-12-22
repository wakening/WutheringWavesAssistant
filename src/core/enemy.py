import logging
from dataclasses import dataclass
from enum import Enum
from functools import total_ordering
from typing import List, Optional

import numpy as np

from src.core.geometry import Scaler, AnchorPoint, Align
from src.core.i18n import I18nText, I18nTr
from src.core.movement import Run, MoveStep, Walk, Direction
from src.gui.common.boss import BossNameEnum

logger = logging.getLogger(__name__)


class EnemyElement(Enum):
    """敌人抗性"""
    Aero = "Aero"  # 气动
    Electro = "Electro"  # 导电
    Fusion = "Fusion"  # 热熔
    Spectro = "Spectro"  # 衍射
    Havoc = "Havoc"  # 湮灭
    Glacio = "Glacio"  # 冷凝


class EnemySpecies(Enum):
    """敌人物种枚举"""
    Whisperin = "Whisperin"  # 呓语种
    Howler = "Howler"  # 啸叫种
    Tranquilite = "Tranquilite"  # 静默种
    Clamorling = "Clamorling"  # 轰鸣种
    Staticoid = "Staticoid"  # 噪声种
    Wanderer = "Wanderer"  # 流浪者
    Fractsidus = "Fractsidus"  # 残星会
    Special = "Special"  # 特殊种类
    Tidespawn = "Tidespawn"  # 受黑潮影响的残像
    Gladiator = "Gladiator"  # 角斗士
    Royan = "Royan"  # 罗伊族
    Other = "Other"  # 其他
    Exoswarm = "Exoswarm"  # 隧群
    NightmareTacetDiscord = "Nightmare Tacet Discord"  # 梦魇残象


class EnemyRank(Enum):
    """敌人分类枚举"""
    CommonClass = "Common Class"  # 轻波级
    EliteClass = "Elite Class"  # 巨浪级
    OverlordClass = "Overlord Class"  # 怒涛级
    CalamityClass = "Calamity Class"  # 海啸级
    EndlessArena = "Endless Arena"  # 无穷尽


class EnemyCost(Enum):
    """敌人消耗值枚举"""
    Cost1 = 1
    Cost3 = 3
    Cost4 = 4


class EnemyIcon(Enum):
    """敌人图标枚举 - 对应图片文件名"""
    Icon1 = "icon1.png"
    Icon2 = "icon2.png"
    Icon3 = "icon3.png"
    Icon4 = "icon4.png"
    Icon5 = "icon5.png"


@total_ordering
class EnemyVersion(Enum):
    """实装版本枚举"""
    # 1.x
    V1_0 = "v1.0"
    V1_1 = "v1.1"
    V1_2 = "v1.2"
    V1_3 = "v1.3"
    V1_4 = "v1.4"
    # 2.x
    V2_0 = "v2.0"
    V2_1 = "v2.1"
    V2_2 = "v2.2"
    V2_3 = "v2.3"
    V2_4 = "v2.4"
    V2_5 = "v2.5"
    V2_6 = "v2.6"
    V2_7 = "v2.7"
    V2_8 = "v2.8"
    # 3.x
    V3_0 = "v3.0"
    V3_1 = "v3.1"
    V3_2 = "v3.2"
    V3_3 = "v3.3"
    V3_4 = "v3.4"
    V3_5 = "v3.5"
    V3_6 = "v3.6"
    V3_7 = "v3.7"
    V3_8 = "v3.8"
    # 4.x
    V4_0 = "v4.0"
    V4_1 = "v4.1"
    V4_2 = "v4.2"
    V4_3 = "v4.3"
    V4_4 = "v4.4"
    V4_5 = "v4.5"
    V4_6 = "v4.6"
    V4_7 = "v4.7"
    V4_8 = "v4.8"
    # 5.x
    V5_0 = "v5.0"
    V5_1 = "v5.1"
    V5_2 = "v5.2"
    V5_3 = "v5.3"
    V5_4 = "v5.4"
    V5_5 = "v5.5"
    V5_6 = "v5.6"
    V5_7 = "v5.7"
    V5_8 = "v5.8"

    @property
    def _sort_key(self):
        # "v3.7" -> (3, 7)，按数值比较，未来 v1.10 / v2.10 也不会错
        major, minor = self.value.lstrip("v").split(".")
        return (int(major), int(minor))

    def __lt__(self, other):
        if isinstance(other, EnemyVersion):
            return self._sort_key < other._sort_key
        return NotImplemented

    def __eq__(self, other):
        if isinstance(other, EnemyVersion):
            return self._sort_key == other._sort_key
        return NotImplemented

    def __hash__(self):
        return hash(self._sort_key)

    def major(self) -> int:
        return self._sort_key[0]

    def minor(self) -> int:
        return self._sort_key[1]


class SonataEffect(Enum):
    """声骸套装合鸣效果枚举"""
    FreezingFrost = "Freezing Frost"  # 凝夜白霜
    MoltenRift = "Molten Rift"  # 熔山裂谷
    VoidThunder = "Void Thunder"  # 彻空冥雷
    SierraGale = "Sierra Gale"  # 啸谷长风
    CelestialLight = "Celestial Light"  # 浮星祛暗
    HavocEclipse = "Havoc Eclipse"  # 沉日劫明
    RejuvenatingGlow = "Rejuvenating Glow"  # 隐世回光
    MoonlitClouds = "Moonlit Clouds"  # 轻云出月
    LingeringTunes = "Lingering Tunes"  # 不绝余音
    FrostyResolve = "Frosty Resolve"  # 凌冽决断之心
    EternalRadiance = "Eternal Radiance"  # 此间永驻之光
    MidnightVeil = "Midnight Veil"  # 幽夜隐匿之帷
    EmpyreanAnthem = "Empyrean Anthem"  # 高天共奏之曲
    TidebreakingCourage = "Tidebreaking Courage"  # 无惧浪涛之勇
    GustsOfWelkin = "Gusts of Welkin"  # 流云逝尽之空
    WindwardPilgrimage = "Windward Pilgrimage"  # 愿戴荣光之旅
    FlamingClawprint = "Flaming Clawprint"  # 奔狼燎原之焰
    DreamOfTheLost = "Dream of the Lost"  # 失序彼岸之梦
    CrownOfValor = "Crown of Valor"  # 荣斗铸锋之冠
    LawOfHarmony = "Law of Harmony"  # 息界同调之律
    FlamewingShadow = "Flamewing's Shadow"  # 焚羽猎魔之影
    ThreadOfSeveredFate = "Thread of Severed Fate"  # 命理崩毁之弦
    PactOfNeonlightLeap = "Pact of Neonlight Leap"  # 逆光跃彩之约
    HaloOfStarryRadiance = "Halo of Starry Radiance"  # 星构寻辉之环
    RiteOfGildedRevelation = "Rite of Gilded Revelation"  # 流金溯真之式
    TrailblazingStar = "Trailblazing Star"  # 长路启航之星
    ChromaticFoam = "Chromatic Foam"  # 斑驳粉饰之沫
    SoundOfTrueName = "Sound of True Name"  # 听唤语义之愿
    WishesOfQuietSnowfall = "Wishes of Quiet Snowfall"  # 雪落无声之愿
    ReelOfSplicedMemories = "Reel of Spliced Memories"  # 剪心辑梦之影
    ShadowOfShatteredDreams = "Shadow of Shattered Dreams"  # 碎梦亡鬼之魇
    SongOfFeatheredTrace = "Song of Feathered Trace"  # 羽落空尘之歌
    HeartOfEvilsPurge = "Heart of Evil's Purge"  # 清邪荡煞之心
    LampOfNetherRoad = "Lamp of Nether Road"  # 冥途夜行之灯
    HeartOfSwornVigil = "Heart of Sworn Vigil"  # 衔梦照世之心
    FlashOfElectricReflection = "Flash of Electric Reflection"  # 镜影流电之瞬
    FlowerOfTingedYearning = "Flower of Tinged Yearning"  # 茜染怀想之花
    ThornsOfAmbition = "Thorns of Ambition"  # 血棘权欲之路
    VowForTomorrow = "Vow for Tomorrow"  # 心怀明日之誓


class AbsorbMode(Enum):
    OD = "OD"
    Move = "Move"
    Hybrid = "Hybrid"


@dataclass(frozen=True, kw_only=True)
class EnemyRestartAction:
    cycle: int
    step: int
    direction: Direction
    check_text: Optional[list[str]]
    check_hp_bar: bool
    restart_text: list[str]


@dataclass(frozen=True, kw_only=True)
class EnemyRestart:
    """
    传送boss后，需要经过三个步骤才能开始刷
    1、传送后跑向boss，定义如何跑
    2、角色跑速不一致，第一步只能跑个大概，第二步需要一点一点移动并看是否有重新挑战等的提示，定义移动的最大次数、每次移动几步、方向、文本是什么等
    3、点击重新挑战后，少数情况可能离boss较远，无法触发战斗，继续跑向boss，定义如何跑
    """
    after_travel: list[MoveStep]
    restart: EnemyRestartAction
    after_restart: list[MoveStep]


@dataclass(frozen=True, kw_only=True)
class BossMeta:
    """Boss 相关信息"""
    localized_name: str  # Boss 名称 (用于副本/活动显示)
    register: List[dict[str, "EnemyMeta"]]
    is_dungeon: bool  # 是否在独立副本内 (True=副本内, False=野外)
    dungeon_name: Optional[str]  # 副本名称，目前无需填写，默认为敌迹探寻
    auto_respawn: bool  # 是否自动刷新
    enter_text: Optional[str]  # 进入 Boss 房文本，如：进入声之领域
    battle_text: List[str]  # Boss 战进行时特殊文本，如：击败、boss名
    stop_text: List[str]  # Boss 战结束时特殊文本
    routes: List[MoveStep]  # 路线 (如 ["路线1", "路线2"])
    absorb: Optional[AbsorbMode]  # 吸收声骸策略
    restart: Optional[EnemyRestart]  # 重新挑战策略，吸收声骸策略需为Overworld


@dataclass(frozen=True, kw_only=True)
class QuickBossMeta:
    """快速挑战 Boss 相关信息"""
    localized_name: str  # Boss 名称 (用于副本/活动显示)
    register: List[dict[str, "EnemyMeta"]]
    menu: str  # 快捷挑战菜单标识 (如 "weekly_boss", "event_boss" 等)
    dungeon_name: str  # 副本名称
    auto_respawn: bool  # 是否自动刷新
    battle_text: List[str]  # Boss 战进行时特殊文本，如：击败、boss名
    stop_text: List[str]  # Boss 战结束时特殊文本
    routes: List[MoveStep]  # 路线 (如 ["路线1", "路线2"])
    absorb: Optional[AbsorbMode]  # 吸收声骸策略


@dataclass(frozen=True, kw_only=True)
class EnemyMeta:
    """敌人元数据类 - 用于描述每个敌人"""

    id: str  # 后端唯一标识，I18nText.xxx
    key: Optional[BossNameEnum]  # 前端枚举key，配置文件保存的boss名称，值为BossNameEnum.xxx.name
    localized_name: str  # 显示名称，仅作开发调试用，将id翻译成系统语言，不可用于判断，得用id
    species: EnemySpecies  # 物种/种族 (如呓语种、啸叫种等)
    rank: EnemyRank  # 阶级/等级 (如轻波级、巨浪级等)
    cost: EnemyCost  # 消耗值
    icon: EnemyIcon  # 图标
    version: EnemyVersion  # 实装版本
    sonata: List[SonataEffect]  # 奏鸣效果
    elements: List[EnemyElement]  # 元素属性列表 (拥有该属性即对该属性有抗性)
    prefer_quick: bool = False  # 是否优先从快速菜单进入 (True=快速菜单, False=野外)
    boss_meta: Optional[BossMeta] = None  # Boss 信息 (非 Boss 敌人为 None)
    quick_boss_meta: Optional[QuickBossMeta] = None  # 快速挑战 Boss 信息 (不支持快速挑战或非 Boss 为 None)

    def __post_init__(self):
        # 必填id
        if not self.id:
            raise ValueError("id is empty")

        # 快速入口 素材获取
        if self.prefer_quick:
            if not self.quick_boss_meta:
                raise ValueError("quick_boss_meta is empty")

            # 三个入口，常规boss、周本boss、梦魇boss
            if self.quick_boss_meta.menu not in [
                I18nText.BossChallenge, I18nText.WeeklyChallenge, I18nText.NightmarePurification]:
                raise ValueError(f"Unsupported menu: {self.quick_boss_meta.menu}")

            for register in self.quick_boss_meta.register:
                if self.id in register:
                    raise ValueError(f"Duplicate enemy id: {self.id}")
                register[self.id] = self
        else:
            # 兜底入口，旧入口，敌迹探寻
            if not self.boss_meta:
                raise ValueError("boss_meta is empty")

            for register in self.boss_meta.register:
                if self.id in register:
                    raise ValueError(f"Duplicate enemy id: {self.id}")
                register[self.id] = self

        if self.id in EnemyGroup.ALL:
            raise ValueError(f"Duplicate enemy id: {self.id}")
        EnemyGroup.ALL[self.id] = self

        # if not self.battle_text:
        #     raise ValueError("battle_text is empty")

    @property
    def is_dungeon(self) -> bool:
        """是否是独立空间的副本boss，相对的为野外boss"""
        # 菜单直接挑战的都在独立空间
        if self.prefer_quick:
            return True
        # 野外的
        return self.boss_meta.is_dungeon

    @property
    def battle_text(self) -> List[str]:
        """战斗中文本，如左侧击败、顶部boss名"""
        if self.prefer_quick:
            return self.quick_boss_meta.battle_text
        return self.boss_meta.battle_text

    @property
    def stop_text(self) -> List[str]:
        """战斗结束文本，如左侧击败、顶部boss名"""
        if self.prefer_quick:
            return self.quick_boss_meta.stop_text
        return self.boss_meta.stop_text

    @property
    def auto_respawn(self) -> bool:
        """是否自动刷新，部分梦魇boss"""
        if self.prefer_quick:
            return self.quick_boss_meta.auto_respawn
        return self.boss_meta.auto_respawn

    @property
    def routes(self) -> List[MoveStep]:
        if self.prefer_quick:
            return self.quick_boss_meta.routes
        return self.boss_meta.routes

    @property
    def absorb(self) -> Optional[AbsorbMode]:
        if self.prefer_quick:
            return self.quick_boss_meta.absorb
        return self.boss_meta.absorb

    def __eq__(self, other):
        if not isinstance(other, EnemyMeta):
            return False
        return self.id == other.id

    def __hash__(self):
        return hash(self.id)


class EnemyGroup:
    ALL: dict[str, EnemyMeta] = {}
    BossChallenge: dict[str, EnemyMeta] = {}
    WeeklyChallenge: dict[str, EnemyMeta] = {}
    NightmarePurification: dict[str, EnemyMeta] = {}
    EnemyTracing: dict[str, EnemyMeta] = {}


class Enemy:
    """刷声骸用的敌人参数配置"""

    ScarAberrantNightmare = EnemyMeta(
        id=I18nText.EnemyScarAberrantNightmare,
        key=None,
        localized_name=I18nTr.l10n(I18nText.EnemyScarAberrantNightmare),
        species=EnemySpecies.Other,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V1_0,
        sonata=[],
        elements=[EnemyElement.Fusion, EnemyElement.Spectro, EnemyElement.Havoc],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyScarAberrantNightmare),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyScarAberrantNightmare),
            register=[EnemyGroup.WeeklyChallenge],
            menu=I18nText.WeeklyChallenge,
            dungeon_name=I18nText.ChaoticJuncture,
            auto_respawn=False,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    Dreamless = EnemyMeta(
        id=I18nText.EnemyDreamless,
        key=BossNameEnum.Dreamless,
        localized_name=I18nTr.l10n(I18nText.EnemyDreamless),
        species=EnemySpecies.Whisperin,
        rank=EnemyRank.CalamityClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V1_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Havoc],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyDreamless),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyDreamless),
            register=[EnemyGroup.WeeklyChallenge],
            menu=I18nText.WeeklyChallenge,
            dungeon_name=I18nText.StatueOfTheCrownless,
            auto_respawn=False,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[Walk.forward(3), Run.forward(2.0)],
            absorb=AbsorbMode.OD,
        ),
    )

    LampylumenMyriad = EnemyMeta(
        id=I18nText.EnemyLampylumenMyriad,
        key=BossNameEnum.LampylumenMyriad,
        localized_name=I18nTr.l10n(I18nText.EnemyLampylumenMyriad),
        species=EnemySpecies.Howler,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V1_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Glacio],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyLampylumenMyriad),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyLampylumenMyriad),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyLampylumenMyriad,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    BellBorneGeochelone = EnemyMeta(
        id=I18nText.EnemyBellBorneGeochelone,
        key=BossNameEnum.BellBorneGeochelone,
        localized_name=I18nTr.l10n(I18nText.EnemyBellBorneGeochelone),
        species=EnemySpecies.Howler,
        rank=EnemyRank.CalamityClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V1_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Glacio],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyBellBorneGeochelone),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyBellBorneGeochelone),
            register=[EnemyGroup.WeeklyChallenge],
            menu=I18nText.WeeklyChallenge,
            dungeon_name=I18nText.BellOfArchaicChants,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    InfernoRider = EnemyMeta(
        id=I18nText.EnemyInfernoRider,
        key=BossNameEnum.InfernoRider,
        localized_name=I18nTr.l10n(I18nText.EnemyInfernoRider),
        species=EnemySpecies.Whisperin,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V1_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Fusion],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyInfernoRider),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyInfernoRider),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyInfernoRider,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    ImpermanenceHeron = EnemyMeta(
        id=I18nText.EnemyImpermanenceHeron,
        key=BossNameEnum.ImpermanenceHeron,
        localized_name=I18nTr.l10n(I18nText.EnemyImpermanenceHeron),
        species=EnemySpecies.Howler,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V1_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Havoc],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyImpermanenceHeron),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyImpermanenceHeron),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyImpermanenceHeron,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[I18nText.ClaimRewards],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    MechAbomination = EnemyMeta(
        id=I18nText.EnemyMechAbomination,
        key=BossNameEnum.MechAbomination,
        localized_name=I18nTr.l10n(I18nText.EnemyMechAbomination),
        species=EnemySpecies.Clamorling,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V1_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Electro],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyMechAbomination),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyMechAbomination),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyMechAbomination,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    MourningAix = EnemyMeta(
        id=I18nText.EnemyMourningAix,
        key=BossNameEnum.MourningAix,
        localized_name=I18nTr.l10n(I18nText.EnemyMourningAix),
        species=EnemySpecies.Howler,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V1_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Spectro],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyMourningAix),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyMourningAix),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyMourningAix,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    ThunderingMephis = EnemyMeta(
        id=I18nText.EnemyThunderingMephis,
        key=BossNameEnum.ThunderingMephis,
        localized_name=I18nTr.l10n(I18nText.EnemyThunderingMephis),
        species=EnemySpecies.Whisperin,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V1_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Electro],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyThunderingMephis),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyThunderingMephis),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyThunderingMephis,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    TempestMephis = EnemyMeta(
        id=I18nText.EnemyTempestMephis,
        key=BossNameEnum.TempestMephis,
        localized_name=I18nTr.l10n(I18nText.EnemyTempestMephis),
        species=EnemySpecies.Whisperin,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V1_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Electro],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyTempestMephis),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyTempestMephis),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyTempestMephis,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    FeilianBeringal = EnemyMeta(
        id=I18nText.EnemyFeilianBeringal,
        key=BossNameEnum.FeilianBeringal,
        localized_name=I18nTr.l10n(I18nText.EnemyFeilianBeringal),
        species=EnemySpecies.Howler,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V1_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Aero],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyFeilianBeringal),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyFeilianBeringal),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyFeilianBeringal,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    Crownless = EnemyMeta(
        id=I18nText.EnemyCrownless,
        key=BossNameEnum.Crownless,
        localized_name=I18nTr.l10n(I18nText.EnemyCrownless),
        species=EnemySpecies.Whisperin,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V1_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Havoc],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyCrownless),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyCrownless),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyCrownless,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    Jue = EnemyMeta(
        id=I18nText.EnemyJue,
        key=BossNameEnum.Jue,
        localized_name=I18nTr.l10n(I18nText.EnemyJue),
        species=EnemySpecies.Special,
        rank=EnemyRank.CalamityClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V1_1,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Spectro, EnemyElement.Electro],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyJue),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyJue),
            register=[EnemyGroup.WeeklyChallenge],
            menu=I18nText.WeeklyChallenge,
            dungeon_name=I18nText.TheFatedConfrontation,
            auto_respawn=False,
            battle_text=[I18nText.ConfrontTheSentinelJue],
            stop_text=[I18nText.LeaveTheTemporalLoop],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    FallacyOfNoReturn = EnemyMeta(
        id=I18nText.EnemyFallacyOfNoReturn,
        key=BossNameEnum.FallacyOfNoReturn,
        localized_name=I18nTr.l10n(I18nText.EnemyFallacyOfNoReturn),
        species=EnemySpecies.Special,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V1_3,
        sonata=[SonataEffect.RejuvenatingGlow],
        elements=[EnemyElement.Spectro],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyFallacyOfNoReturn),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyFallacyOfNoReturn),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyFallacyOfNoReturn,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    SentryConstruct = EnemyMeta(
        id=I18nText.EnemySentryConstruct,
        key=BossNameEnum.SentryConstruct,
        localized_name=I18nTr.l10n(I18nText.EnemySentryConstruct),
        species=EnemySpecies.Special,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V2_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Glacio],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemySentryConstruct),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemySentryConstruct),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemySentryConstruct,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    Hecate = EnemyMeta(
        id=I18nText.EnemyHecate,
        key=BossNameEnum.Hecate,
        localized_name=I18nTr.l10n(I18nText.EnemyHecate),
        species=EnemySpecies.Special,
        rank=EnemyRank.CalamityClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V2_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Havoc],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyHecate),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyHecate),
            register=[EnemyGroup.WeeklyChallenge],
            menu=I18nText.WeeklyChallenge,
            dungeon_name=I18nText.BeyondTheCrimsonCurtain,
            auto_respawn=False,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    Lorelei = EnemyMeta(
        id=I18nText.EnemyLorelei,
        key=BossNameEnum.Lorelei,
        localized_name=I18nTr.l10n(I18nText.EnemyLorelei),
        species=EnemySpecies.Special,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V2_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Havoc],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyLorelei),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyLorelei),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyLorelei,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    DragonOfDirge = EnemyMeta(
        id=I18nText.EnemyDragonOfDirge,
        key=BossNameEnum.DragonOfDirge,
        localized_name=I18nTr.l10n(I18nText.EnemyDragonOfDirge),
        species=EnemySpecies.Special,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V2_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Fusion],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyDragonOfDirge),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyDragonOfDirge),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyDragonOfDirge,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    NightmareFeilianBeringal = EnemyMeta(
        id=I18nText.EnemyNightmareFeilianBeringal,
        key=BossNameEnum.NightmareFeilianBeringal,
        localized_name=I18nTr.l10n(I18nText.EnemyNightmareFeilianBeringal),
        species=EnemySpecies.NightmareTacetDiscord,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V2_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Aero],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNightmareFeilianBeringal),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=True,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNightmareFeilianBeringal),
            register=[EnemyGroup.NightmarePurification],
            menu=I18nText.NightmarePurification,
            dungeon_name=I18nText.EnemyNightmareFeilianBeringal,
            auto_respawn=True,
            battle_text=[I18nText.DefeatTheEnemies, I18nText.ContinueTheChallengeOrLeave],
            stop_text=[],
            routes=[],
            absorb=None,
        ),
    )

    NightmareImpermanenceHeron = EnemyMeta(
        id=I18nText.EnemyNightmareImpermanenceHeron,
        key=BossNameEnum.NightmareImpermanenceHeron,
        localized_name=I18nTr.l10n(I18nText.EnemyNightmareImpermanenceHeron),
        species=EnemySpecies.NightmareTacetDiscord,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V2_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Havoc],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNightmareImpermanenceHeron),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=True,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNightmareImpermanenceHeron),
            register=[EnemyGroup.NightmarePurification],
            menu=I18nText.NightmarePurification,
            dungeon_name=I18nText.EnemyNightmareImpermanenceHeron,
            auto_respawn=True,
            battle_text=[I18nText.DefeatTheEnemies, I18nText.ContinueTheChallengeOrLeave],
            stop_text=[],
            routes=[],
            absorb=None,
        ),
    )

    NightmareTempestMephis = EnemyMeta(
        id=I18nText.EnemyNightmareTempestMephis,
        key=BossNameEnum.NightmareTempestMephis,
        localized_name=I18nTr.l10n(I18nText.EnemyNightmareTempestMephis),
        species=EnemySpecies.NightmareTacetDiscord,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V2_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Electro],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNightmareTempestMephis),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=True,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNightmareTempestMephis),
            register=[EnemyGroup.NightmarePurification],
            menu=I18nText.NightmarePurification,
            dungeon_name=I18nText.EnemyNightmareTempestMephis,
            auto_respawn=True,
            battle_text=[I18nText.DefeatTheEnemies, I18nText.ContinueTheChallengeOrLeave],
            stop_text=[],
            routes=[],
            absorb=None,
        ),
    )

    NightmareThunderingMephis = EnemyMeta(
        id=I18nText.EnemyNightmareThunderingMephis,
        key=BossNameEnum.NightmareThunderingMephis,
        localized_name=I18nTr.l10n(I18nText.EnemyNightmareThunderingMephis),
        species=EnemySpecies.NightmareTacetDiscord,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V2_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Electro],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNightmareThunderingMephis),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=True,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNightmareThunderingMephis),
            register=[EnemyGroup.NightmarePurification],
            menu=I18nText.NightmarePurification,
            dungeon_name=I18nText.EnemyNightmareThunderingMephis,
            auto_respawn=True,
            battle_text=[I18nText.DefeatTheEnemies, I18nText.ContinueTheChallengeOrLeave],
            stop_text=[],
            routes=[],
            absorb=None,
        ),
    )

    NightmareCrownless = EnemyMeta(
        id=I18nText.EnemyNightmareCrownless,
        key=BossNameEnum.NightmareCrownless,
        localized_name=I18nTr.l10n(I18nText.EnemyNightmareCrownless),
        species=EnemySpecies.NightmareTacetDiscord,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V2_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Havoc],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNightmareCrownless),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=True,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNightmareCrownless),
            register=[EnemyGroup.NightmarePurification],
            menu=I18nText.NightmarePurification,
            dungeon_name=I18nText.EnemyNightmareCrownless,
            auto_respawn=True,
            battle_text=[I18nText.DefeatTheEnemies, I18nText.ContinueTheChallengeOrLeave],
            stop_text=[],
            routes=[],
            absorb=None,
        ),
    )

    NightmareInfernoRider = EnemyMeta(
        id=I18nText.EnemyNightmareInfernoRider,
        key=BossNameEnum.NightmareInfernoRider,
        localized_name=I18nTr.l10n(I18nText.EnemyNightmareInfernoRider),
        species=EnemySpecies.NightmareTacetDiscord,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V2_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Fusion],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNightmareInfernoRider),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=True,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNightmareInfernoRider),
            register=[EnemyGroup.NightmarePurification],
            menu=I18nText.NightmarePurification,
            dungeon_name=I18nText.EnemyNightmareInfernoRider,
            auto_respawn=True,
            battle_text=[I18nText.DefeatTheEnemies, I18nText.ContinueTheChallengeOrLeave],
            stop_text=[],
            routes=[],
            absorb=None,
        ),
    )

    NightmareMourningAix = EnemyMeta(
        id=I18nText.EnemyNightmareMourningAix,
        key=BossNameEnum.NightmareMourningAix,
        localized_name=I18nTr.l10n(I18nText.EnemyNightmareMourningAix),
        species=EnemySpecies.NightmareTacetDiscord,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V2_0,
        sonata=[SonataEffect.EternalRadiance],
        elements=[EnemyElement.Spectro],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNightmareMourningAix),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=True,
            enter_text=None,
            battle_text=[I18nText.NightmareMourningAixFaceOfLust],
            stop_text=[],
            routes=[Run.forward(3.6)],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNightmareMourningAix),
            register=[EnemyGroup.NightmarePurification],
            menu=I18nText.NightmarePurification,
            dungeon_name=I18nText.EnemyNightmareMourningAix,
            auto_respawn=True,
            battle_text=[I18nText.DefeatTheEnemies, I18nText.ContinueTheChallengeOrLeave],
            stop_text=[],
            routes=[],
            absorb=None,
        ),
    )

    NightmareLampylumenMyriad = EnemyMeta(
        id=I18nText.EnemyNightmareLampylumenMyriad,
        key=BossNameEnum.NightmareLampylumenMyriad,
        localized_name=I18nTr.l10n(I18nText.EnemyNightmareLampylumenMyriad),
        species=EnemySpecies.NightmareTacetDiscord,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V2_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Glacio],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNightmareLampylumenMyriad),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=True,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNightmareLampylumenMyriad),
            register=[EnemyGroup.NightmarePurification],
            menu=I18nText.NightmarePurification,
            dungeon_name=I18nText.EnemyNightmareLampylumenMyriad,
            auto_respawn=True,
            battle_text=[I18nText.DefeatTheEnemies, I18nText.ContinueTheChallengeOrLeave],
            stop_text=[],
            routes=[],
            absorb=None,
        ),
    )

    Fleurdelys = EnemyMeta(
        id=I18nText.EnemyFleurdelys,
        key=BossNameEnum.Fleurdelys,
        localized_name=I18nTr.l10n(I18nText.EnemyFleurdelys),
        species=EnemySpecies.Special,
        rank=EnemyRank.CalamityClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V2_2,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Aero],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyFleurdelys),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.Move,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyFleurdelys),
            register=[EnemyGroup.WeeklyChallenge],
            menu=I18nText.WeeklyChallenge,
            dungeon_name=I18nText.TheWheelOfBrokenFate,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.Move,
        ),
    )

    NightmareKelpie = EnemyMeta(
        id=I18nText.EnemyNightmareKelpie,
        key=BossNameEnum.NightmareKelpie,
        localized_name=I18nTr.l10n(I18nText.EnemyNightmareKelpie),
        species=EnemySpecies.Special,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V2_4,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Glacio, EnemyElement.Aero],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNightmareKelpie),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=True,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNightmareKelpie),
            register=[EnemyGroup.NightmarePurification],
            menu=I18nText.NightmarePurification,
            dungeon_name=I18nText.EnemyNightmareKelpie,
            auto_respawn=True,
            battle_text=[I18nText.DefeatTheEnemies, I18nText.ContinueTheChallengeOrLeave],
            stop_text=[],
            routes=[],
            absorb=None,
        ),
    )

    LionessOfGlory = EnemyMeta(
        id=I18nText.EnemyLionessOfGlory,
        key=BossNameEnum.LionessOfGlory,
        localized_name=I18nTr.l10n(I18nText.EnemyLionessOfGlory),
        species=EnemySpecies.Tranquilite,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V2_4,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Fusion],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyLionessOfGlory),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyLionessOfGlory),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyLionessOfGlory,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    NightmareHecate = EnemyMeta(
        id=I18nText.EnemyNightmareHecate,
        key=BossNameEnum.NightmareHecate,
        localized_name=I18nTr.l10n(I18nText.EnemyNightmareHecate),
        species=EnemySpecies.NightmareTacetDiscord,
        rank=EnemyRank.CalamityClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V2_5,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Havoc],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNightmareHecate),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNightmareHecate),
            register=[EnemyGroup.NightmarePurification],
            menu=I18nText.NightmarePurification,
            dungeon_name=I18nText.EnemyNightmareHecate,
            auto_respawn=True,
            battle_text=[I18nText.NightmareHecateClawsOfRegret],
            stop_text=[],
            routes=[Run.forward(1.8)],
            absorb=None,
        ),
    )

    Fenrico = EnemyMeta(
        id=I18nText.EnemyFenrico,
        key=BossNameEnum.Fenrico,
        localized_name=I18nTr.l10n(I18nText.EnemyFenrico),
        species=EnemySpecies.Special,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V2_5,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Aero],
        prefer_quick=False,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyFenrico),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.FenricoDeliveranceInTheDeep],
            stop_text=[I18nText.HopeAndSalvationShallEndure],
            routes=[],
            absorb=AbsorbMode.OD,
            restart=EnemyRestart(
                after_travel=[Run.forward(0.78)],
                restart=EnemyRestartAction(
                    cycle=14,
                    step=2,
                    direction=Direction.FORWARD,
                    check_text=[I18nText.FenricoDeliveranceInTheDeep],
                    check_hp_bar=True,
                    restart_text=[I18nText.ChallengeAgain, I18nText.Restart],
                ),
                after_restart=[Run.forward(3.4 - 2.0)],
            ),
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyFenrico),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyFenrico,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[Run.forward(0.85)],
            absorb=None,
        ),
    )

    TheFalseSovereign = EnemyMeta(
        id=I18nText.EnemyTheFalseSovereign,
        key=BossNameEnum.TheFalseSovereign,
        localized_name=I18nTr.l10n(I18nText.EnemyTheFalseSovereign),
        species=EnemySpecies.Tidespawn,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V2_6,
        sonata=[SonataEffect.CrownOfValor],
        elements=[EnemyElement.Havoc, EnemyElement.Electro],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyTheFalseSovereign),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyTheFalseSovereign),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyTheFalseSovereign,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    LadyOfTheSea = EnemyMeta(
        id=I18nText.EnemyLadyOfTheSea,
        key=BossNameEnum.LadyOfTheSea,
        localized_name=I18nTr.l10n(I18nText.EnemyLadyOfTheSea),
        species=EnemySpecies.Tidespawn,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V2_6,
        sonata=[SonataEffect.CrownOfValor],
        elements=[EnemyElement.Aero],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyLadyOfTheSea),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyLadyOfTheSea),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyLadyOfTheSea,
            auto_respawn=False,
            battle_text=[I18nText.LadyOfTheSeaEmbersOfGlory],
            stop_text=[],
            routes=[Run.forward(0.8)],
            absorb=AbsorbMode.OD,
        ),
    )

    ThrenodianLeviathan = EnemyMeta(
        id=I18nText.EnemyThrenodianLeviathan,
        key=BossNameEnum.ThrenodianLeviathan,
        localized_name=I18nTr.l10n(I18nText.EnemyThrenodianLeviathan),
        species=EnemySpecies.Special,
        rank=EnemyRank.CalamityClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V2_7,
        sonata=[SonataEffect.FlamewingShadow, SonataEffect.ThreadOfSeveredFate],
        elements=[EnemyElement.Havoc, EnemyElement.Aero],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyThrenodianLeviathan),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.Move,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyThrenodianLeviathan),
            register=[EnemyGroup.WeeklyChallenge],
            menu=I18nText.WeeklyChallenge,
            dungeon_name=I18nText.CinderniteApocalypse,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.Move,
        ),
    )

    ReactorHusk = EnemyMeta(
        id=I18nText.EnemyReactorHusk,
        key=BossNameEnum.ReactorHusk,
        localized_name=I18nTr.l10n(I18nText.EnemyReactorHusk),
        species=EnemySpecies.Exoswarm,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V3_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Fusion],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyReactorHusk),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyReactorHusk),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyReactorHusk,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    Hyvatia = EnemyMeta(
        id=I18nText.EnemyHyvatia,
        key=BossNameEnum.Hyvatia,
        localized_name=I18nTr.l10n(I18nText.EnemyHyvatia),
        species=EnemySpecies.Special,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V3_0,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Spectro],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyHyvatia),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyHyvatia),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyHyvatia,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    Sigillum = EnemyMeta(
        id=I18nText.EnemySigillum,
        key=BossNameEnum.Sigillum,
        localized_name=I18nTr.l10n(I18nText.EnemySigillum),
        species=EnemySpecies.Other,
        rank=EnemyRank.CalamityClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V3_1,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Spectro],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemySigillum),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemySigillum),
            register=[EnemyGroup.WeeklyChallenge],
            menu=I18nText.WeeklyChallenge,
            dungeon_name=I18nText.GateOfTheLostStar,
            auto_respawn=False,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    NamelessExplorer = EnemyMeta(
        id=I18nText.EnemyNamelessExplorer,
        key=BossNameEnum.NamelessExplorer,
        localized_name=I18nTr.l10n(I18nText.EnemyNamelessExplorer),
        species=EnemySpecies.Whisperin,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V3_1,
        sonata=[SonataEffect.SoundOfTrueName],
        elements=[EnemyElement.Aero],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNamelessExplorer),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNamelessExplorer),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyNamelessExplorer,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    Denia = EnemyMeta(
        id=I18nText.EnemyDenia,
        key=BossNameEnum.Denia,
        localized_name=I18nTr.l10n(I18nText.EnemyDenia),
        species=EnemySpecies.Other,
        rank=EnemyRank.CalamityClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V3_3,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Fusion],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyDenia),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyDenia),
            register=[EnemyGroup.WeeklyChallenge],
            menu=I18nText.WeeklyChallenge,
            dungeon_name=I18nText.SeedOfIllusoryOrigin,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.Move,
        ),
    )

    NightmareAdamSmasher = EnemyMeta(
        id=I18nText.EnemyNightmareAdamSmasher,
        key=BossNameEnum.NightmareAdamSmasher,
        localized_name=I18nTr.l10n(I18nText.EnemyNightmareAdamSmasher),
        species=EnemySpecies.NightmareTacetDiscord,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V3_4,
        sonata=[SonataEffect.ShadowOfShatteredDreams],
        elements=[],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNightmareAdamSmasher),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyNightmareAdamSmasher),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyNightmareAdamSmasher,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.Move,
        ),
    )

    MyriadSnareRustfireChassis = EnemyMeta(
        id=I18nText.EnemyMyriadSnareRustfireChassis,
        key=BossNameEnum.MyriadSnareRustfireChassis,
        localized_name=I18nTr.l10n(I18nText.EnemyMyriadSnareRustfireChassis),
        species=EnemySpecies.Other,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V3_5,
        sonata=[SonataEffect.HeartOfEvilsPurge, SonataEffect.LampOfNetherRoad],
        elements=[EnemyElement.Fusion],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyMyriadSnareRustfireChassis),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyMyriadSnareRustfireChassis),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyMyriadSnareRustfireChassis,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    ThousandPuppetPavilion = EnemyMeta(
        id=I18nText.EnemyThousandPuppetPavilion,
        key=BossNameEnum.ThousandPuppetPavilion,
        localized_name=I18nTr.l10n(I18nText.EnemyThousandPuppetPavilion),
        species=EnemySpecies.Whisperin,
        rank=EnemyRank.CalamityClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V3_5,
        sonata=[SonataEffect.FreezingFrost],
        elements=[EnemyElement.Electro, EnemyElement.Havoc],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyThousandPuppetPavilion),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyThousandPuppetPavilion),
            register=[EnemyGroup.WeeklyChallenge],
            menu=I18nText.WeeklyChallenge,
            dungeon_name=I18nText.CourtOfShackledSouls,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    CalamityEffigy = EnemyMeta(
        id=I18nText.EnemyCalamityEffigy,
        key=BossNameEnum.CalamityEffigy,
        localized_name=I18nTr.l10n(I18nText.EnemyCalamityEffigy),
        species=EnemySpecies.Other,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V3_6,
        sonata=[SonataEffect.HeartOfEvilsPurge, SonataEffect.LampOfNetherRoad],
        elements=[EnemyElement.Aero],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyCalamityEffigy),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyCalamityEffigy),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyCalamityEffigy,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    SuhsinTheInevitable = EnemyMeta(
        id=I18nText.EnemySuhsinTheInevitable,
        key=BossNameEnum.SuhsinTheInevitable,
        localized_name=I18nTr.l10n(I18nText.EnemySuhsinTheInevitable),
        species=EnemySpecies.Other,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V3_7,
        sonata=[SonataEffect.HeartOfEvilsPurge, SonataEffect.LampOfNetherRoad],
        elements=[EnemyElement.Electro],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemySuhsinTheInevitable),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemySuhsinTheInevitable),
            register=[EnemyGroup.WeeklyChallenge],
            menu=I18nText.WeeklyChallenge,
            dungeon_name=I18nText.OrdinanceOfTheInevitable,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.Move,
        ),
    )

    Polemos = EnemyMeta(
        id=I18nText.EnemyPolemos,
        key=BossNameEnum.Polemos,
        localized_name=I18nTr.l10n(I18nText.EnemyPolemos),
        species=EnemySpecies.Special,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V4_0,
        sonata=[SonataEffect.ThornsOfAmbition, SonataEffect.VowForTomorrow],
        elements=[EnemyElement.Havoc],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyPolemos),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyPolemos),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyPolemos,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    Ceto = EnemyMeta(
        id=I18nText.EnemyCeto,
        key=BossNameEnum.Ceto,
        localized_name=I18nTr.l10n(I18nText.EnemyCeto),
        species=EnemySpecies.Special,
        rank=EnemyRank.OverlordClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V4_0,
        sonata=[SonataEffect.ThornsOfAmbition, SonataEffect.VowForTomorrow],
        elements=[EnemyElement.Spectro],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyCeto),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemyCeto),
            register=[EnemyGroup.BossChallenge],
            menu=I18nText.BossChallenge,
            dungeon_name=I18nText.EnemyCeto,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.OD,
        ),
    )

    Satoris = EnemyMeta(
        id=I18nText.EnemySatoris,
        key=BossNameEnum.Satoris,
        localized_name=I18nTr.l10n(I18nText.EnemySatoris),
        species=EnemySpecies.Special,
        rank=EnemyRank.CalamityClass,
        cost=EnemyCost.Cost4,
        icon=EnemyIcon.Icon1,
        version=EnemyVersion.V4_0,
        sonata=[SonataEffect.ThornsOfAmbition, SonataEffect.VowForTomorrow],
        elements=[EnemyElement.Fusion],
        prefer_quick=True,
        boss_meta=BossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemySatoris),
            register=[EnemyGroup.EnemyTracing],
            is_dungeon=False,
            dungeon_name=None,
            auto_respawn=False,
            enter_text=None,
            battle_text=[I18nText.CombatDefeat],
            stop_text=[],
            routes=[],
            absorb=None,
            restart=None,
        ),
        quick_boss_meta=QuickBossMeta(
            localized_name=I18nTr.l10n(I18nText.EnemySatoris),
            register=[EnemyGroup.WeeklyChallenge],
            menu=I18nText.WeeklyChallenge,
            dungeon_name=I18nText.AnchorThatDefinesTheEra,
            auto_respawn=False,
            battle_text=[I18nText.DefeatTheEnemies],
            stop_text=[],
            routes=[],
            absorb=AbsorbMode.Move,
        ),
    )


    @classmethod
    def from_key(cls, key: str):
        for v in EnemyGroup.ALL.values():
            if v and v.key and v.key.name == key:
                return v
        return None

    @classmethod
    def from_id(cls, id: str):
        return EnemyGroup.ALL.get(id)


class EnemyHpBar:
    """敌人血条"""

    @staticmethod
    def detect(img: np.ndarray) -> float | None:
        # ===== 调试参数 =====

        left = AnchorPoint(456, 40, Align.Center | Align.Top)
        right = AnchorPoint(829, 40, Align.Center | Align.Top)

        # 渐变两端颜色，BGR
        left_color = (68, 179, 255)
        right_color = (8, 37, 255)

        # 黑条颜色，BGR
        black_color = (44, 24, 9)

        # 渐变颜色容差
        color_tolerance = 10

        # 黑条颜色容差
        black_tolerance = 35

        # 是否要求必须存在渐变
        require_gradient = False

        # 不要求渐变时，黑条至少占血条的多少比例
        # 例如 0.9 = 90%
        min_black_ratio = 0.9

        # ====================

        scaler = Scaler(cur_wh=(img.shape[1], img.shape[0]))
        left = scaler.as_point(left)
        right = scaler.as_point(right)

        height, width = img.shape[:2]

        x1 = max(0, min(left.x, width - 1))
        x2 = max(0, min(right.x, width - 1))
        y = max(0, min(left.y, height - 1))

        if x1 > x2:
            x1, x2 = x2, x1

        pixels = img[y, x1:x2 + 1]

        if len(pixels) == 0:
            return None

        left_color = np.array(left_color, dtype=np.int16)
        right_color = np.array(right_color, dtype=np.int16)
        black_color = np.array(black_color, dtype=np.int16)

        color_min = np.minimum(left_color, right_color) - color_tolerance

        color_max = np.maximum(left_color, right_color) + color_tolerance

        def is_black(pixel: np.ndarray):
            pixel = pixel.astype(np.int16)
            return np.all(np.abs(pixel - black_color) <= black_tolerance)

        def is_gradient(pixel: np.ndarray):
            pixel = pixel.astype(np.int16)
            return np.all(
                (pixel >= color_min) & (pixel <= color_max)
            )

        # --------------------------------------------------
        # 像素分类
        #
        # 0 = 未知
        # 1 = 渐变
        # 2 = 黑色
        # --------------------------------------------------

        states = np.zeros(len(pixels), dtype=np.uint8)

        for i, pixel in enumerate(pixels):
            if is_black(pixel):
                states[i] = 2
            elif is_gradient(pixel):
                states[i] = 1

        gradient_count = np.count_nonzero(states == 1)
        black_count = np.count_nonzero(states == 2)

        total = len(states)
        black_ratio = black_count / total

        # --------------------------------------------------
        # 1. 要求必须存在渐变
        # --------------------------------------------------

        if require_gradient:
            if gradient_count == 0:
                return None

        # --------------------------------------------------
        # 2. 没有渐变
        #
        # 此时必须有足够比例的黑条，
        # 否则不能认为这是血条。
        # --------------------------------------------------

        if gradient_count == 0:
            if black_ratio >= min_black_ratio:
                return 0.0

            return None

        # --------------------------------------------------
        # 3. 有渐变
        #
        # 如果几乎没有黑条，就是满血。
        # --------------------------------------------------

        if black_count == 0:
            return 1.0

        # --------------------------------------------------
        # 4. 有渐变 + 黑条
        #
        # 找 [渐变][黑条] 的分界位置
        # --------------------------------------------------

        black_start = None

        # 连续几个黑像素才认为真正进入黑条
        min_black_pixels = 3

        for i in range(len(states) - min_black_pixels + 1):
            segment = states[i:i + min_black_pixels]

            if np.all(segment == 2):
                black_start = i
                break

        # 有黑像素，但没有形成可靠的黑色区域
        # 认为只是噪声，仍然当作满血
        if black_start is None:
            return 1.0

        # --------------------------------------------------
        # 5. 黑条从最左边开始
        #
        # 渐变已经完全消失。
        # --------------------------------------------------

        if black_start == 0:
            return 0.0

        # --------------------------------------------------
        # 6. 计算血量比例
        # --------------------------------------------------

        hp = black_start / total

        return float(np.clip(hp, 0.0, 1.0))


class EnemyVsBar:
    """共振度 Vibration Strength Bar"""

    @staticmethod
    def detect(img: np.ndarray) -> float:
        # ==================== 调试参数 ====================

        # 架势条左右端点
        left = AnchorPoint(456, 52, Align.Center | Align.Top)
        right = AnchorPoint(829, 52, Align.Center | Align.Top)

        # 架势条两种有效颜色，BGR
        white_color = (255, 255, 255)
        yellow_color = (24, 235, 255)

        # 颜色容差
        color_tolerance = 20

        # ==================================================

        scaler = Scaler(cur_wh=(img.shape[1], img.shape[0]))
        left = scaler.as_point(left)
        right = scaler.as_point(right)

        height, width = img.shape[:2]

        # 防止坐标超出图片范围
        x1 = max(0, min(left.x, width - 1))
        x2 = max(0, min(right.x, width - 1))
        y = max(0, min(left.y, height - 1))

        if x1 > x2:
            x1, x2 = x2, x1

        pixels = img[y, x1:x2 + 1].astype(np.int16)

        # 区域无效时返回 0
        if len(pixels) == 0:
            return 0.0

        white_color = np.asarray(white_color, dtype=np.int16)

        yellow_color = np.asarray(yellow_color, dtype=np.int16)

        # --------------------------------------------------
        # 判断像素是否接近指定颜色
        # --------------------------------------------------

        def is_color(pixel: np.ndarray, color: np.ndarray):
            return np.all(np.abs(pixel - color) <= color_tolerance)

        # --------------------------------------------------
        # 根据最左边的像素判断当前架势条颜色
        #
        # 白色 → 当前是白色架势条
        # 黄色 → 当前是黄色架势条
        # 其他 → 没有检测到架势条
        # --------------------------------------------------

        first_pixel = pixels[0]

        if is_color(first_pixel, white_color):
            stance_color = white_color
        elif is_color(first_pixel, yellow_color):
            stance_color = yellow_color
        else:
            return 0.0

        stance_end = None

        for i, pixel in enumerate(pixels):
            if not is_color(pixel, stance_color):
                stance_end = i
                break

        # --------------------------------------------------
        # 整条都是同一种有效颜色
        # --------------------------------------------------

        if stance_end is None:
            return 1.0

        # --------------------------------------------------
        # 计算架势条比例
        # --------------------------------------------------

        ratio = stance_end / len(pixels)

        return float(np.clip(ratio, 0.0, 1.0))

if __name__ == '__main__':
    aaa = []
    # for k, v in EnemyGroup.ALL.items():
    #     if v.quick_boss_meta and v.quick_boss_meta.menu == I18nText.BossChallenge:
    #         print(v.id)
    #         aaa.append(v.id)
    # print(aaa[::-1])
