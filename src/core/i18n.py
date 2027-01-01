import ctypes
import logging
import re
import sys
from enum import Enum
from functools import lru_cache

logger = logging.getLogger(__name__)


class Language(str, Enum):
    """
    BCP 47 / ISO
    """
    ZH = 'zh-CN'  # Simplified Chinese - 简体中文
    ZH_TW = 'zh-TW'  # Traditional Chinese (Taiwan、Hong Kong) - 繁体中文
    EN = 'en'  # English - 英语
    FR = 'fr'  # French - 法语
    DE = 'de'  # German - 德语
    ES = 'es'  # Spanish - 西班牙语
    JA = 'ja'  # Japanese - 日语
    KO = 'ko'  # Korean - 韩语
    RU = 'ru'  # Russian - 俄语
    PT = 'pt'  # Portuguese - 葡萄牙语
    IT = 'it'  # Italian - 意大利语
    AR = 'ar'  # Arabic - 阿拉伯语
    NL = 'nl'  # Dutch - 荷兰语
    SV = 'sv'  # Swedish - 瑞典语
    DA = 'da'  # Danish - 丹麦语
    NO = 'no'  # Norwegian - 挪威语
    FI = 'fi'  # Finnish - 芬兰语
    PL = 'pl'  # Polish - 波兰语
    TR = 'tr'  # Turkish - 土耳其语
    VI = 'vi'  # Vietnamese - 越南语
    HI = 'hi'  # Hindi - 印地语
    TH = 'th'  # Thai - 泰语
    ID = 'id'  # Indonesian - 印度尼西亚语
    HE = 'he'  # Hebrew - 希伯来语

    def __str__(self):
        return self.value

    @staticmethod
    @lru_cache
    def sys_lang():
        if sys.platform == "win32":
            buf = ctypes.create_unicode_buffer(85)
            ctypes.windll.kernel32.GetUserDefaultLocaleName(buf, len(buf))
            _locale = buf.value.lower()
        else:
            import locale

            try:
                _locale = (locale.getlocale()[0] or "").lower()
            except Exception:
                _locale = ""
            if not _locale:
                import os

                _locale = (os.environ.get("LANG") or "en_US").lower()

        # if _locale in {"zh-tw", "zh-hk", "zh-mo"}:
        #     return Language.ZH_TW

        mapping = {
            "zh": Language.ZH,
            "en": Language.EN,
            "ja": Language.JA,
            "ko": Language.KO,
            "es": Language.ES,
            "fr": Language.FR,
            "de": Language.DE,
            "th": Language.TH,
        }

        return mapping.get(_locale.split("-")[0], Language.EN)


def flex_ws(text: str):
    """将字符串内的空白字符 替换为 任意空白正则字符串"""
    return re.sub(r"\s+", r"\\s*?", text)


class RegexStr(str):
    """
    增强正则字符串，用于解决打印日志时直接展示这条正则过于难看，展示原句更自然

    兼容 str 的所有行为，
    同时可附带额外元信息。
    """

    def __new__(
            cls,
            value: str,
            *,
            raw: str | None = None,
            desc: str | None = None,
            flags: int = re.I,
    ):
        obj = super().__new__(cls, value)
        # 原始文本，用于展示、打印日志等
        obj.raw = raw if raw is not None else value
        # 描述
        obj.desc = desc
        # 可选标记，默认忽略大小写
        obj.flags = flags

        return obj

    def __repr__(self):
        return (
            f"RegexStr("
            f"{super().__repr__()}, "
            f"raw={self.raw!r}, "
            f"desc={self.desc!r}, "
            f"flags={self.flags}"
            f")"
        )


class I18nText:
    """国际化key，唯一，kv必须一样，不然无法保证唯一性，有冲突就加功能前缀"""

    # ------- Game -------
    WutheringWaves = "WutheringWaves"

    # ------- Element -------
    Aero = "Aero"
    Electro = "Electro"
    Fusion = "Fusion"
    Spectro = "Spectro"
    Havoc = "Havoc"
    Glacio = "Glacio"

    # ------- Rover -------
    RoverSpectro = "RoverSpectro"
    RoverHavoc = "RoverHavoc"
    RoverAero = "RoverAero"
    RoverElectro = "RoverElectro"

    # ------- Resonator -------
    Rover = "Rover"
    Generic = "Generic"
    Null = "Null"
    Encore = "Encore"
    Verina = "Verina"
    Calcharo = "Calcharo"
    Lingyang = "Lingyang"
    Jianxin = "Jianxin"
    Yangyang = "Yangyang"
    Baizhi = "Baizhi"
    Chixia = "Chixia"
    Sanhua = "Sanhua"
    Aalto = "Aalto"
    Danjin = "Danjin"
    Mortefi = "Mortefi"
    Yuanwu = "Yuanwu"
    Taoqi = "Taoqi"
    Jiyan = "Jiyan"
    Yinlin = "Yinlin"
    Jinhsi = "Jinhsi"
    Changli = "Changli"
    Zhezhi = "Zhezhi"
    XiangliYao = "XiangliYao"
    Shorekeeper = "Shorekeeper"
    Youhu = "Youhu"
    Camellya = "Camellya"
    Lumi = "Lumi"
    Carlotta = "Carlotta"
    Roccia = "Roccia"
    Phoebe = "Phoebe"
    Brant = "Brant"
    Cantarella = "Cantarella"
    Zanni = "Zanni"
    Ciaccona = "Ciaccona"
    Cartethyia = "Cartethyia"
    Lupa = "Lupa"
    Phrolova = "Phrolova"
    Augusta = "Augusta"
    Iuno = "Iuno"
    Galbrena = "Galbrena"
    Qiuyuan = "Qiuyuan"
    Chisa = "Chisa"
    Buling = "Buling"
    Lynae = "Lynae"
    Mornye = "Mornye"
    Aemeath = "Aemeath"
    LuukHerssen = "LuukHerssen"
    Sigrika = "Sigrika"
    Hiyuki = "Hiyuki"
    Denia = "Denia"
    Lucy = "Lucy"
    Rebecca = "Rebecca"
    Lucilla = "Lucilla"
    YangyangXuanling = "YangyangXuanling"
    Suisui = "Suisui"
    Qingxiao = "Qingxiao"
    Jingran = "Jingran"
    Suoming = "Suoming"
    Hsin = "Hsin"
    Lily = "Lily"
    Anna = "Anna"
    Lucielle = "Lucielle"

    # ------- Combat -------
    BreachTimeRemaining = "BreachTimeRemaining"

    # ------- Task -------
    DailyTask = "DailyTask"
    BossRushTask = "BossRushTask"
    EchoMergeTask = "EchoMergeTask"
    StoryTask = "StoryTask"
    PickupTask = "PickupTask"
    SoarToTheBeatMacroReplayTask = "SoarToTheBeatMacroReplayTask"
    SoarToTheBeatMacroRecordTask = "SoarToTheBeatMacroRecordTask"

    # ------- Enemy Tracing -------
    # 加前缀是因为boss名、角色名有相同的，达妮娅
    EnemyScarAberrantNightmare = "EnemyScarAberrantNightmare"

    EnemyDreamless = "EnemyDreamless"
    EnemyFallacyOfNoReturn = "EnemyFallacyOfNoReturn"
    EnemyLampylumenMyriad = "EnemyLampylumenMyriad"
    EnemyBellBorneGeochelone = "EnemyBellBorneGeochelone"
    EnemyInfernoRider = "EnemyInfernoRider"
    EnemyImpermanenceHeron = "EnemyImpermanenceHeron"
    EnemyMechAbomination = "EnemyMechAbomination"
    EnemyMourningAix = "EnemyMourningAix"
    EnemyThunderingMephis = "EnemyThunderingMephis"
    EnemyTempestMephis = "EnemyTempestMephis"
    EnemyFeilianBeringal = "EnemyFeilianBeringal"
    EnemyCrownless = "EnemyCrownless"
    EnemyJue = "EnemyJue"
    EnemySentryConstruct = "EnemySentryConstruct"
    EnemyHecate = "EnemyHecate"
    EnemyLorelei = "EnemyLorelei"
    EnemyDragonOfDirge = "EnemyDragonOfDirge"
    EnemyNightmareFeilianBeringal = "EnemyNightmareFeilianBeringal"
    EnemyNightmareImpermanenceHeron = "EnemyNightmareImpermanenceHeron"
    EnemyNightmareTempestMephis = "EnemyNightmareTempestMephis"
    EnemyNightmareThunderingMephis = "EnemyNightmareThunderingMephis"
    EnemyNightmareCrownless = "EnemyNightmareCrownless"
    EnemyNightmareInfernoRider = "EnemyNightmareInfernoRider"
    EnemyNightmareMourningAix = "EnemyNightmareMourningAix"
    EnemyNightmareLampylumenMyriad = "EnemyNightmareLampylumenMyriad"
    EnemyFleurdelys = "EnemyFleurdelys"
    EnemyNightmareKelpie = "EnemyNightmareKelpie"
    EnemyLionessOfGlory = "EnemyLionessOfGlory"
    EnemyNightmareHecate = "EnemyNightmareHecate"
    EnemyFenrico = "EnemyFenrico"
    EnemyLadyOfTheSea = "EnemyLadyOfTheSea"
    EnemyTheFalseSovereign = "EnemyTheFalseSovereign"
    EnemyThrenodianLeviathan = "EnemyThrenodianLeviathan"
    EnemyHyvatia = "EnemyHyvatia"
    EnemyReactorHusk = "EnemyReactorHusk"
    EnemySigillum = "EnemySigillum"
    EnemyNamelessExplorer = "EnemyNamelessExplorer"
    EnemyDenia = "EnemyDenia"
    EnemyNightmareAdamSmasher = "EnemyNightmareAdamSmasher"
    EnemyMyriadSnareRustfireChassis = "EnemyMyriadSnareRustfireChassis"
    EnemyThousandPuppetPavilion = "EnemyThousandPuppetPavilion"
    EnemyCalamityEffigy = "EnemyCalamityEffigy"
    EnemySuhsinTheInevitable = "EnemySuhsinTheInevitable"
    EnemySatoris = "EnemySatoris"
    EnemyCeto = "EnemyCeto"
    EnemyPolemos = "EnemyPolemos"

    EnemyScar = "EnemyScar"

    # boss战血条上方显示的名字
    CombatDefeat = "CombatDefeat"
    ContinueTheChallengeOrLeave = "ContinueTheChallengeOrLeave"
    NightmareMourningAixFaceOfLust = "NightmareMourningAixFaceOfLust"
    FenricoDeliveranceInTheDeep = "FenricoDeliveranceInTheDeep"
    HopeAndSalvationShallEndure = "HopeAndSalvationShallEndure"
    NightmareHecateClawsOfRegret = "NightmareHecateClawsOfRegret"
    LadyOfTheSeaEmbersOfGlory = "LadyOfTheSeaEmbersOfGlory"
    ConfrontTheSentinelJue = "ConfrontTheSentinelJue"
    LeaveTheTemporalLoop = "LeaveTheTemporalLoop"

    # ------- Resonator Ascension Material -------
    SilentIronHeart = "SilentIronHeart"
    CagebreakersSlough = "CagebreakersSlough"
    ForgedEmpyreansSigh = "ForgedEmpyreansSigh"
    SolidaritysLoneflame = "SolidaritysLoneflame"
    NightmareFlashdrive = "NightmareFlashdrive"
    OurChoice = "OurChoice"
    SuncovetersReach = "SuncovetersReach"
    BurningJudgment = "BurningJudgment"
    AbyssalHusk = "AbyssalHusk"
    BlightedCrownOfPuppetKing = "BlightedCrownOfPuppetKing"
    TruthInLies = "TruthInLies"
    UnfadingGlory = "UnfadingGlory"
    BlazingBone = "BlazingBone"
    CleansingConch = "CleansingConch"
    PlatinumCore = "PlatinumCore"
    TopologicalConfinement = "TopologicalConfinement"
    StrifeTacetCore = "StrifeTacetCore"
    HiddenThunderTacetCore = "HiddenThunderTacetCore"
    ThunderingTacetCore = "ThunderingTacetCore"
    RageTacetCore = "RageTacetCore"
    RoaringRockFist = "RoaringRockFist"
    ElegyTacetCore = "ElegyTacetCore"
    GoldDissolvingFeather = "GoldDissolvingFeather"
    SoundKeepingTacetCore = "SoundKeepingTacetCore"
    GroupAbominationTacetCore = "GroupAbominationTacetCore"

    # ------- Skill Upgrade Material -------
    ToTomorrow = "ToTomorrow"
    RemnantOfTheWheel = "RemnantOfTheWheel"
    SkywardGlazedHeart = "SkywardGlazedHeart"
    WeWhoQuestion = "WeWhoQuestion"
    GoldInMemory = "GoldInMemory"
    CurseOfTheAbyss = "CurseOfTheAbyss"
    WhenIrisesBloom = "WhenIrisesBloom"
    TheNetherworldsStare = "TheNetherworldsStare"
    SentinelsDagger = "SentinelsDagger"
    DreamlessFeather = "DreamlessFeather"
    UnendingDestruction = "UnendingDestruction"
    MonumentBell = "MonumentBell"

    # ------- Sonata -------
    FreezingFrost = "FreezingFrost"
    MoltenRift = "MoltenRift"
    VoidThunder = "VoidThunder"
    SierraGale = "SierraGale"
    CelestialLight = "CelestialLight"
    HavocEclipse = "HavocEclipse"
    RejuvenatingGlow = "RejuvenatingGlow"
    MoonlitClouds = "MoonlitClouds"
    LingeringTunes = "LingeringTunes"
    FrostyResolve = "FrostyResolve"
    EternalRadiance = "EternalRadiance"
    MidnightVeil = "MidnightVeil"
    EmpyreanAnthem = "EmpyreanAnthem"
    TidebreakingCourage = "TidebreakingCourage"
    GustsOfWelkin = "GustsOfWelkin"
    WindwardPilgrimage = "WindwardPilgrimage"
    FlamingClawprint = "FlamingClawprint"
    DreamOfTheLost = "DreamOfTheLost"
    CrownOfValor = "CrownOfValor"
    LawOfHarmony = "LawOfHarmony"
    FlamewingsShadow = "FlamewingsShadow"
    ThreadOfSeveredFate = "ThreadOfSeveredFate"
    PactOfNeonlightLeap = "PactOfNeonlightLeap"
    HaloOfStarryRadiance = "HaloOfStarryRadiance"
    RiteOfGildedRevelation = "RiteOfGildedRevelation"
    TrailblazingStar = "TrailblazingStar"
    ChromaticFoam = "ChromaticFoam"
    SoundOfTrueName = "SoundOfTrueName"
    WishesOfQuietSnowfall = "WishesOfQuietSnowfall"
    ReelOfSplicedMemories = "ReelOfSplicedMemories"
    ShadowOfShatteredDreams = "ShadowOfShatteredDreams"
    SongOfFeatheredTrace = "SongOfFeatheredTrace"
    HeartOfEvilsPurge = "HeartOfEvilsPurge"
    LampOfNetherRoad = "LampOfNetherRoad"
    HeartOfSwornVigil = "HeartOfSwornVigil"
    FlashOfElectricReflection = "FlashOfElectricReflection"
    FlowerOfTingedYearning = "FlowerOfTingedYearning"
    ThornsOfAmbition = "ThornsOfAmbition"
    VowForTomorrow = "VowForTomorrow"

    # ------- Login -------
    Bulletin = "Bulletin"
    Tools = "Tools"
    Account = "Account"
    Settings = "Settings"
    TapToLandInSolaris3 = "TapToLandInSolaris3"
    Login = "Login"
    ClientLogin = "ClientLogin"

    # ------- Map -------
    FastTravel = "FastTravel"
    EnableNavigation = "EnableNavigation"
    Track = "Track"
    SwitchMap = "SwitchMap"
    RoyaFrostlands = "RoyaFrostlands"
    LahaiRoi = "LahaiRoi"
    NewFederation = "NewFederation"
    Rinascita = "Rinascita"
    TheBlackShores = "TheBlackShores"
    Huanglong = "Huanglong"
    Jinzhou = "Jinzhou"
    JinzhouCity = "JinzhouCity"
    Mengzhou = "Mengzhou"

    # ------- Notice -------
    Notice = "Notice"
    Note = "Note"
    Confirm = "Confirm"
    Restart = "Restart"
    BlitzMode = "BlitzMode"
    LeaveNow = "LeaveNow"
    Exit = "Exit"
    Exit2 = "Exit2"
    Cancel = "Cancel"
    CollectSupplies = "CollectSupplies"
    ItemsObtained = "ItemsObtained"
    TapTheBlankAreaToClose = "TapTheBlankAreaToClose"
    TapTheBlankAreaToContinue = "TapTheBlankAreaToContinue"
    SelectARevivalItem = "SelectARevivalItem"
    DoNotShowAgain = "DoNotShowAgain"
    LuniteSubscriptionReward = "LuniteSubscriptionReward"
    Defeated = "Defeated"
    Revive = "Revive"
    ReplenishWaveplate = "ReplenishWaveplate"
    InternetDisconnecting = "InternetDisconnecting"
    PatchingCompletePleaseRestartTheGame = "PatchingCompletePleaseRestartTheGame"
    PatchingCompleteTheGameIsRestarting = "PatchingCompleteTheGameIsRestarting"
    DevicesDriverIsOutdated = "DevicesDriverIsOutdated"
    RequestTimedOut = "RequestTimedOut"
    ConnectionErrorReconnecting = "ConnectionErrorReconnecting"
    StarpathsIntertwined = "StarpathsIntertwined"
    ClaimStarpathGift = "ClaimStarpathGift"
    PleaseDontForgetToTakeABreak = "PleaseDontForgetToTakeABreak"
    AreYouSureYouWantToProceed = "AreYouSureYouWantToProceed"
    Summary = "Summary"
    SummarySkip = "SummarySkip"
    SummaryResume = "SummaryResume"

    # ------- Dialogue -------
    Absorb = "Absorb"
    ClaimRewards = "ClaimRewards"
    ChallengeAgain = "ChallengeAgain"

    # ------- Terminal -------
    # sidebar
    Terminal = "Terminal"
    Birthday = "Birthday"
    SOL3Phase = "SOL3Phase"
    UnionLevel = "UnionLevel"
    UnionEXP = "UnionEXP"
    # item
    Events = "Events"
    TerminalPioneerPodcast = "TerminalPioneerPodcast"
    Team = "Team"
    DataBank = "DataBank"
    Guidebook = "Guidebook"
    Map = "Map"
    Mail = "Mail"

    # ------- Data Bank -------
    DataBankInfo = "DataBankInfo"
    DataMerge = "DataMerge"
    TargetedMerge = "TargetedMerge"
    StandardMerge = "StandardMerge"
    PleaseSelectAtLeast5Echoes = "PleaseSelectAtLeast5Echoes"
    DataMergeCount = "DataMergeCount"
    DataMergeSelectAll = "DataMergeSelectAll"
    DataMergeNewEcho = "DataMergeNewEcho"

    # ------- Guidebook -------
    Activity = "Activity"
    MaterialCollection = "MaterialCollection"
    RecurringChallenges = "RecurringChallenges"
    PathOfGrowth = "PathOfGrowth"
    EnemyTracing = "EnemyTracing"
    Milestones = "Milestones"

    ## ------- Guidebook Common -------
    CannotPerformThisActionDuringBattle = "CannotPerformThisActionDuringBattle"
    CannotAdjustTheTeamLineupInTheCurrentState = "CannotAdjustTheTeamLineupInTheCurrentState"
    DoubleDropChancesToday = "DoubleDropChancesToday"
    GuidebookNewFederation = "GuidebookNewFederation"
    GuidebookMengzhou = "GuidebookMengzhou"
    GuidebookLahaiRoi = "GuidebookLahaiRoi"
    GuidebookRinascita = "GuidebookRinascita"
    GuidebookTheBlackShores = "GuidebookTheBlackShores"
    GuidebookJinzhou = "GuidebookJinzhou"

    ## ------- Guidebook Activity -------
    ActivityDaily = "ActivityDaily"
    ActivityWeekly = "ActivityWeekly"
    ActivityPts = "ActivityPts"
    WeeklyActivityPts = "WeeklyActivityPts"
    ActivityClaim = "ActivityClaim"

    ## ------- Guidebook MaterialCollection -------
    ForgeryChallenge = "ForgeryChallenge"
    SimulationChallenge = "SimulationChallenge"
    BossChallenge = "BossChallenge"
    TacetSuppression = "TacetSuppression"
    WeeklyChallenge = "WeeklyChallenge"
    NightmarePurification = "NightmarePurification"
    NightmaresEchoes = "NightmaresEchoes"
    TacetDiscordNest = "TacetDiscordNest"

    ### ------- Guidebook common -------
    Go = "Go"
    Challenge = "Challenge"
    DefeatTheEnemies = "DefeatTheEnemies"

    ### ------- Guidebook MaterialCollection SimulationChallenge -------
    ResonancePotion = "ResonancePotion"
    EnergyCore = "EnergyCore"
    ShellCredit = "ShellCredit"
    ResonatorExp = "ResonatorExp"
    WeaponExp = "WeaponExp"
    SimulationChallengeComplete = "SimulationChallengeComplete"
    SimulationChallengeFailed = "SimulationChallengeFailed"
    SimulationClaim = "SimulationClaim"
    SimulationClaimX2 = "SimulationClaimX2"
    SimulationRestart = "SimulationRestart"
    SimulationExit = "SimulationExit"

    ### ------- Guidebook MaterialCollection ForgeryChallenge -------
    MidnightReminiscence = "MidnightReminiscence"
    MidnightTempest = "MidnightTempest"
    MidnightPlume = "MidnightPlume"
    MidnightDetonation = "MidnightDetonation"
    MidnightMurmur = "MidnightMurmur"
    WingfallChasm = "WingfallChasm"
    SilentChasm = "SilentChasm"
    SplitChasm = "SplitChasm"
    ErodedChasm = "ErodedChasm"
    AshenChasm = "AshenChasm"
    FallenSanctum = "FallenSanctum"
    LessonInSunset = "LessonInSunset"
    StrickenSanctum = "StrickenSanctum"
    LessonInVoid = "LessonInVoid"
    LessonInEmbers = "LessonInEmbers"
    GardenOfSalvation = "GardenOfSalvation"
    AbyssOfInitiation = "AbyssOfInitiation"
    GardenOfAdoration = "GardenOfAdoration"
    AbyssOfSacrifice = "AbyssOfSacrifice"
    AbyssOfConfession = "AbyssOfConfession"
    FlamingRemnants = "FlamingRemnants"
    MistyForest = "MistyForest"
    ErodedRuins = "ErodedRuins"
    MoonlitGroves = "MoonlitGroves"
    MarigoldWoods = "MarigoldWoods"
    # weapon
    Sword = "Sword"
    Rectifier = "Rectifier"
    Broadblade = "Broadblade"
    Gauntlets = "Gauntlets"
    Pistols = "Pistols"
    # reward
    Polarizer = "Polarizer"
    String = "String"
    CarvedCrystal = "CarvedCrystal"
    WavewornShard = "WavewornShard"
    Combustor = "Combustor"
    MetallicDrip = "MetallicDrip"
    Helix = "Helix"
    WavewornResidue = "WavewornResidue"
    Cadence = "Cadence"
    Phlogiston = "Phlogiston"

    StormEtchedStone = "StormEtchedStone"
    ShowerEtchedStone = "ShowerEtchedStone"
    DrizzleEtchedStone = "DrizzleEtchedStone"
    RainEtchedStone = "RainEtchedStone"

    BlightedBonewings = "BlightedBonewings"
    EncroachingPlumes = "EncroachingPlumes"
    TatteredWing = "TatteredWing"
    QuiveringFeather = "QuiveringFeather"

    AnnihilatingFire = "AnnihilatingFire"
    ThunderousBlast = "ThunderousBlast"
    ShellburstHaze = "ShellburstHaze"
    StilledMuzzleFlash = "StilledMuzzleFlash"

    BladeOfThePresent = "BladeOfThePresent"
    BygoneBullet = "BygoneBullet"
    AncientArrow = "AncientArrow"
    PrimalFang = "PrimalFang"

    ReverbShell = "ReverbShell"
    RemnantShell = "RemnantShell"
    AftertuneShell = "AftertuneShell"
    FracturedShell = "FracturedShell"

    BrokenWingPolarizer = "BrokenWingPolarizer"
    MonowingPolarizer = "MonowingPolarizer"
    PolywingPolarizer = "PolywingPolarizer"
    LayeredWingPolarizer = "LayeredWingPolarizer"
    SplicedString = "SplicedString"
    BrokenString = "BrokenString"
    SolidifiedString = "SolidifiedString"
    MelodicString = "MelodicString"
    LFCarvedCrystal = "LFCarvedCrystal"
    MFCarvedCrystal = "MFCarvedCrystal"
    HFCarvedCrystal = "HFCarvedCrystal"
    FFCarvedCrystal = "FFCarvedCrystal"
    LFWavewornShard = "LFWavewornShard"
    MFWavewornShard = "MFWavewornShard"
    HFWavewornShard = "HFWavewornShard"
    FFWavewornShard = "FFWavewornShard"
    IncompleteCombustor = "IncompleteCombustor"
    AftertuneCombustor = "AftertuneCombustor"
    RemnantCombustor = "RemnantCombustor"
    ReverbCombustor = "ReverbCombustor"
    InertMetallicDrip = "InertMetallicDrip"
    ReactiveMetallicDrip = "ReactiveMetallicDrip"
    PolarizedMetallicDrip = "PolarizedMetallicDrip"
    HeterizedMetallicDrip = "HeterizedMetallicDrip"
    LentoHelix = "LentoHelix"
    AdagioHelix = "AdagioHelix"
    AndanteHelix = "AndanteHelix"
    PrestoHelix = "PrestoHelix"
    WavewornResidue210 = "WavewornResidue210"
    WavewornResidue226 = "WavewornResidue226"
    WavewornResidue235 = "WavewornResidue235"
    WavewornResidue239 = "WavewornResidue239"
    CadenceSeed = "CadenceSeed"
    CadenceBud = "CadenceBud"
    CadenceLeaf = "CadenceLeaf"
    CadenceBlossom = "CadenceBlossom"
    ImpurePhlogiston = "ImpurePhlogiston"
    ExtractedPhlogiston = "ExtractedPhlogiston"
    RefinedPhlogiston = "RefinedPhlogiston"
    FlawlessPhlogiston = "FlawlessPhlogiston"

    SortByWeaponType = "SortByWeaponType"
    EnterTheForgeryChallenge = "EnterTheForgeryChallenge"
    Level = "Level"
    Match = "Match"
    SoloChallenge = "SoloChallenge"
    DefeatTheEnemiesWithinTimeLimit = "DefeatTheEnemiesWithinTimeLimit"
    ForgeryChallengeComplete = "ForgeryChallengeComplete"
    ForgeryChallengeFailed = "ForgeryChallengeFailed"
    ForgeryClaim = "ForgeryClaim"
    ForgeryClaimX2 = "ForgeryClaimX2"
    ForgeryRestart = "ForgeryRestart"
    ForgeryExit = "ForgeryExit"

    ### ------- Guidebook MaterialCollection TacetSuppression -------
    TacetFieldTheLawlessZone = "TacetFieldTheLawlessZone"
    TacetFieldHeartOfStillness = "TacetFieldHeartOfStillness"
    TacetFieldHeartOfFlames = "TacetFieldHeartOfFlames"
    WesternFangPeaksTacetField = "WesternFangPeaksTacetField"
    EasternXuanPeaksTacetField = "EasternXuanPeaksTacetField"
    TacetFieldSolisiaLanding = "TacetFieldSolisiaLanding"
    TacetFieldFrostlandsTransitPort = "TacetFieldFrostlandsTransitPort"
    TacetFieldMountGjallar = "TacetFieldMountGjallar"
    TacetFieldMawburrowDesert = "TacetFieldMawburrowDesert"
    TacetFieldStagnantRun = "TacetFieldStagnantRun"
    TacetFieldMournfellCanyon = "TacetFieldMournfellCanyon"
    TacetFieldBeohrWaters = "TacetFieldBeohrWaters"
    TacetFieldRiccioliIslands = "TacetFieldRiccioliIslands"
    TacetFieldFagaceaePeninsula = "TacetFieldFagaceaePeninsula"
    TacetFieldPenitentsEnd = "TacetFieldPenitentsEnd"
    TacetFieldCentralPlains = "TacetFieldCentralPlains"
    TacetFieldDesorockHighlandI = "TacetFieldDesorockHighlandI"
    TacetFieldTigersMaw = "TacetFieldTigersMaw"
    TacetFieldWhiningAixsMire = "TacetFieldWhiningAixsMire"
    TacetFieldPortCityOfGuixu = "TacetFieldPortCityOfGuixu"
    TacetFieldDesorockHighlandII = "TacetFieldDesorockHighlandII"
    TacetFieldDimForest = "TacetFieldDimForest"

    TacetField = "TacetField"
    SealedTube = "SealedTube"
    EchoSet = "EchoSet"
    DefeatTheTdsInTheTacetField = "DefeatTheTdsInTheTacetField"
    TacetFieldChallengeComplete = "TacetFieldChallengeComplete"
    TacetFieldChallengeFailed = "TacetFieldChallengeFailed"
    TacetFieldClaim = "TacetFieldClaim"
    TacetFieldClaimX2 = "TacetFieldClaimX2"
    TacetFieldNoticeChallengeComplete = "TacetFieldNoticeChallengeComplete"
    TacetFieldConfirm = "TacetFieldConfirm"
    TacetFieldRestart = "TacetFieldRestart"
    TacetFieldExit = "TacetFieldExit"

    ### ------- Guidebook MaterialCollection BossChallenge -------
    FilterToViewRewardsForEachPhase = "FilterToViewRewardsForEachPhase"

    ### ------- Guidebook MaterialCollection WeeklyChallenge -------
    WeeklyChallengeWeeklyChallenge = "WeeklyChallengeWeeklyChallenge"
    RemainingWeeklyAttempts = "RemainingWeeklyAttempts"
    LimitedTimeEarlyAccess = "LimitedTimeEarlyAccess"
    ArrivingAtTheDestination = "ArrivingAtTheDestination"
    # 周本关卡名
    AnchorThatDefinesTheEra = "AnchorThatDefinesTheEra"
    OrdinanceOfTheInevitable = "OrdinanceOfTheInevitable"
    CourtOfShackledSouls = "CourtOfShackledSouls"
    SeedOfIllusoryOrigin = "SeedOfIllusoryOrigin"
    GateOfTheLostStar = "GateOfTheLostStar"
    CinderniteApocalypse = "CinderniteApocalypse"
    TheWheelOfBrokenFate = "TheWheelOfBrokenFate"
    BeyondTheCrimsonCurtain = "BeyondTheCrimsonCurtain"
    TheFatedConfrontation = "TheFatedConfrontation"
    StatueOfTheCrownless = "StatueOfTheCrownless"
    ChaoticJuncture = "ChaoticJuncture"
    BellOfArchaicChants = "BellOfArchaicChants"
    # 前端用关卡名不好认，使用boss名
    WeeklyBossSuhsinTheInevitable = "WeeklyBossSuhsinTheInevitable"
    WeeklyBossThousandPuppetPavilion = "WeeklyBossThousandPuppetPavilion"
    WeeklyBossDenia = "WeeklyBossDenia"
    WeeklyBossSigillum = "WeeklyBossSigillum"
    WeeklyBossThrenodianLeviathan = "WeeklyBossThrenodianLeviathan"
    WeeklyBossFleurdelys = "WeeklyBossFleurdelys"
    WeeklyBossHecate = "WeeklyBossHecate"
    WeeklyBossJue = "WeeklyBossJue"
    WeeklyBossCrownless = "WeeklyBossCrownless"
    WeeklyBossScarAberrantNightmare = "WeeklyBossScarAberrantNightmare"
    WeeklyBossBellBorneGeochelone = "WeeklyBossBellBorneGeochelone"
    # instance
    EnterTheSonoroSphere = "EnterTheSonoroSphere"
    WeeklySuggestedLv = "WeeklySuggestedLv"
    WeeklyRemainingAttempts = "WeeklyRemainingAttempts"
    WeeklySoloChallenge = "WeeklySoloChallenge"
    YourCurrentSol3Phase = "YourCurrentSol3Phase"
    YouHaveInsufficientWaveplate = "YouHaveInsufficientWaveplate"
    WeeklyDefeatTheEnemy = "WeeklyDefeatTheEnemy"
    WeeklyClaimRewards = "WeeklyClaimRewards"
    WeeklyConfirm = "WeeklyConfirm"
    WeeklyCancel = "WeeklyCancel"
    WeeklyRestart = "WeeklyRestart"
    WeeklyExit = "WeeklyExit"
    YouHaveReachedTheChallengeLimit = "YouHaveReachedTheChallengeLimit"

    ### ------- Guidebook MaterialCollection TacetDiscordNest -------
    TacetDiscordNestTacetDiscordNest = "TacetDiscordNestTacetDiscordNest"
    SonataSetFilter = "SonataSetFilter"
    DustPlainsTacetDiscordNest = "DustPlainsTacetDiscordNest"
    SimulacrumNexusTacetDiscordNest = "SimulacrumNexusTacetDiscordNest"
    SouthernYuanHillsTacetDiscordNest = "SouthernYuanHillsTacetDiscordNest"
    StarblindCrashsiteTacetDiscordNest = "StarblindCrashsiteTacetDiscordNest"
    RebirthUplandsTacetDiscordNest = "RebirthUplandsTacetDiscordNest"
    StagnantRunTacetDiscordNest = "StagnantRunTacetDiscordNest"
    TacetDiscordDefeated = "TacetDiscordDefeated"

    ### ------- Guidebook MaterialCollection NightmarePurification -------
    HonamiCityNightmareNest = "HonamiCityNightmareNest"
    ThreeHeroesCrestNightmareNest = "ThreeHeroesCrestNightmareNest"
    TidelineVergeNightmareNest = "TidelineVergeNightmareNest"
    TheWastelandsNightmareNest = "TheWastelandsNightmareNest"
    FallenGraveNightmareNest = "FallenGraveNightmareNest"
    DungeonNightmarePurification = "DungeonNightmarePurification"
    ThisNightmareNestHasBeenPurified = "ThisNightmareNestHasBeenPurified"
    ThisNightmareNestWillBeRefreshedTomorrow = "ThisNightmareNestWillBeRefreshedTomorrow"

    ## ------- Guidebook EnemyTracing -------
    Detect = "Detect"
    EnemyTracingSearch = "EnemyTracingSearch"
    NoDetectableResult = "NoDetectableResult"
    DetectionTargetNotFound = "DetectionTargetNotFound"
    EnemyDefeat = "EnemyDefeat"

    # ------- Team -------
    QuickSetup = "QuickSetup"
    Deployed = "Deployed"
    Deploy = "Deploy"
    ResonatorDowned = "ResonatorDowned"
    # instance
    StartChallenge = "StartChallenge"

    # ------- Mail -------
    Mailbox = "Mailbox"
    MailClaimAll = "MailClaimAll"
    NoMailToClaim = "NoMailToClaim"

    # ------- Pioneer Podcast -------
    PioneerPodcast = "PioneerPodcast"
    PioneerPodcastUnavailable = "PioneerPodcastUnavailable"
    MaxLevelReached = "MaxLevelReached"
    PodcastTasks = "PodcastTasks"
    PioneerPodcastClaimAll = "PioneerPodcastClaimAll"
    PioneerPodcastConfirm = "PioneerPodcastConfirm"

    # ------- (Home) TacetDiscordNest -------
    ClearTheTacetDiscordNest = "ClearTheTacetDiscordNest"
    TacetDiscordNestCleared = "TacetDiscordNestCleared"
    ClearTheTacetDiscordNestMengzhou = "ClearTheTacetDiscordNestMengzhou"
    TacetDiscordNestClearedMengzhou = "TacetDiscordNestClearedMengzhou"
    RefreshesTomorrow = "RefreshesTomorrow"

    # ------- 大世界拾取材料 -------
    PickAbsorb = "PickAbsorb"
    PickPickUp = "PickPickUp"
    PickActivate = "PickActivate"
    PickLotusSeeds = "PickLotusSeeds"
    PickClimbingFig = "PickClimbingFig"
    PickIris = "PickIris"
    PickTerraspawnFungus = "PickTerraspawnFungus"
    PickLanternberry = "PickLanternberry"
    PickPecokFlower = "PickPecokFlower"
    PickCoriolus = "PickCoriolus"
    PickWintryBell = "PickWintryBell"
    PickVioletCoral = "PickVioletCoral"
    PickBittberry = "PickBittberry"
    PickPearlLeaf = "PickPearlLeaf"
    PickDewvetch = "PickDewvetch"
    PickNoctemint = "PickNoctemint"
    PickHoneysuckle = "PickHoneysuckle"
    PickPerilla = "PickPerilla"
    PickAngelica = "PickAngelica"
    PickLemongrass = "PickLemongrass"
    PickErodorchid = "PickErodorchid"
    PickWaterlamp = "PickWaterlamp"
    PickBunnywort = "PickBunnywort"
    PickChromeshell = "PickChromeshell"
    PickDripsnail = "PickDripsnail"
    PickCliffrecluse = "PickCliffrecluse"
    PickUmbragricus = "PickUmbragricus"
    PickGemberry = "PickGemberry"
    PickGloomSlough = "PickGloomSlough"
    PickPavoPlum = "PickPavoPlum"
    PickLoongsPearl = "PickLoongsPearl"
    PickSilverLotus = "PickSilverLotus"
    PickNova = "PickNova"
    PickAirsailer = "PickAirsailer"
    PickSeaFlytrap = "PickSeaFlytrap"
    PickLaurusSprouts = "PickLaurusSprouts"
    PickGoldcrestScarab = "PickGoldcrestScarab"
    PickSeaBunny = "PickSeaBunny"
    PickHeliobaneFungia = "PickHeliobaneFungia"
    PickBellCrab = "PickBellCrab"
    PickMasticNuvola = "PickMasticNuvola"
    PickSunflareEverlasting = "PickSunflareEverlasting"
    PickViscumBerry = "PickViscumBerry"
    PickFelicitousOlives = "PickFelicitousOlives"
    PickGoldenFleece = "PickGoldenFleece"
    PickSwordAcorus = "PickSwordAcorus"
    PickEdodes = "PickEdodes"
    PickBellePoppy = "PickBellePoppy"
    PickCaltrop = "PickCaltrop"
    PickViola = "PickViola"
    PickFirecrackerJewelweed = "PickFirecrackerJewelweed"
    PickSeasideCendrelis = "PickSeasideCendrelis"
    PickOaknut = "PickOaknut"
    PickBambooIris = "PickBambooIris"
    PickBloodleafViburnum = "PickBloodleafViburnum"
    PickAbyssLuminary = "PickAbyssLuminary"
    PickAfterlife = "PickAfterlife"
    PickPaintedMantisShrimp = "PickPaintedMantisShrimp"
    PickSliverglowBloom = "PickSliverglowBloom"
    PickLuminousCalendula = "PickLuminousCalendula"
    PickStoneRose = "PickStoneRose"
    PickSummerFlower = "PickSummerFlower"
    PickCreepingTorchpineNeedle = "PickCreepingTorchpineNeedle"
    PickDuskHoneypot = "PickDuskHoneypot"
    PickFernSpore = "PickFernSpore"
    PickCradleLichen = "PickCradleLichen"
    PickGeminiSpore = "PickGeminiSpore"
    PickRimewisp = "PickRimewisp"
    PickArithmeticShell = "PickArithmeticShell"
    PickWaxweaverWeb = "PickWaxweaverWeb"
    PickEdelschnee = "PickEdelschnee"
    PickMossAmber = "PickMossAmber"
    PickFoxtailKelp = "PickFoxtailKelp"
    PickFrostwort = "PickFrostwort"
    PickDreamOfStars = "PickDreamOfStars"
    PickRedbell = "PickRedbell"
    PickForgetMeNot = "PickForgetMeNot"
    PickPrismFruit = "PickPrismFruit"
    PickPastReveries = "PickPastReveries"
    PickCloudperchSeed = "PickCloudperchSeed"
    PickFlowborneDream = "PickFlowborneDream"
    PickBladeBlossom = "PickBladeBlossom"
    PickUncrackedJade = "PickUncrackedJade"
    PickClimberShoots = "PickClimberShoots"
    PickWhiteJadeBeauty = "PickWhiteJadeBeauty"
    PickOpusStone = "PickOpusStone"
    PickLeafweaver = "PickLeafweaver"
    PickFloralCrestJade = "PickFloralCrestJade"
    PickBloomOfHearkening = "PickBloomOfHearkening"
    PickMiasmicBranch = "PickMiasmicBranch"
    PickReverieLily = "PickReverieLily"
    PickCaltropUrchin = "PickCaltropUrchin"
    PickTumbleglobe = "PickTumbleglobe"
    PickTongueBloomstalk = "PickTongueBloomstalk"
    PickCoralSalt = "PickCoralSalt"
    PickButterfruit = "PickButterfruit"
    PickNightwatchGinseng = "PickNightwatchGinseng"
    PickAbyssalHorror = "PickAbyssalHorror"
    PickAngelMirage = "PickAngelMirage"
    PickBloodAndMarrow = "PickBloodAndMarrow"
    PickLuckyGold = "PickLuckyGold"
    PickInverseCrystal = "PickInverseCrystal"
    PickShellCreditX20 = "PickShellCreditX20"
    PickSilverBandedLizard = "PickSilverBandedLizard"
    PickAzureLizard = "PickAzureLizard"
    PickGreenPitLizard = "PickGreenPitLizard"
    PickBlackStripedFrog = "PickBlackStripedFrog"
    PickGoldenbackFrog = "PickGoldenbackFrog"
    PickGoldenringedDragonfly = "PickGoldenringedDragonfly"
    PickBlueFeatherButterfly = "PickBlueFeatherButterfly"
    PickRedFeatherButterfly = "PickRedFeatherButterfly"
    PickFeather = "PickFeather"
    PickChrysopa = "PickChrysopa"
    PickPhoenixButterfly = "PickPhoenixButterfly"
    PickFowl = "PickFowl"
    PickBirdEgg = "PickBirdEgg"
    PickRawMeat = "PickRawMeat"
    PickFish = "PickFish"
    PickTetra = "PickTetra"
    PickSuspiciousChest = "PickSuspiciousChest"
    PickBasicSupplyChest = "PickBasicSupplyChest"
    PickStandardSupplyChest = "PickStandardSupplyChest"
    PickAdvancedSupplyChest = "PickAdvancedSupplyChest"
    PickPremiumSupplyChest = "PickPremiumSupplyChest"
    PickTidalSupplyChest = "PickTidalSupplyChest"
    PickTidalHeritage = "PickTidalHeritage"
    PickAdvancedSupplyPack = "PickAdvancedSupplyPack"

    # ------- Phantasma Dreamland: Rhapsody -------
    PhantasmaDreamlandRhapsody = "PhantasmaDreamlandRhapsody"
    PdrDreamGallery = "PdrDreamGallery"
    PdrWeeklyActivityPts = "PdrWeeklyActivityPts"
    PdrLimitReached = "PdrLimitReached"
    DreamOfGradation = "DreamOfGradation"
    DreamOfExchange = "DreamOfExchange"
    DreamOfDevouring = "DreamOfDevouring"
    DreamOfIntegration = "DreamOfIntegration"
    DreamOfConnection = "DreamOfConnection"
    PhantasmaBlessing = "PhantasmaBlessing"
    BlessingAddOn = "BlessingAddOn"
    BlessingTransience = "BlessingTransience"
    BlessingReset = "BlessingReset"
    BlessingTeleport = "BlessingTeleport"
    PdrStart = "PdrStart"
    PdrContinue = "PdrContinue"
    PdrSaved = "PdrSaved"
    PdrNewGame = "PdrNewGame"
    PdrCurrentPhase = "PdrCurrentPhase"
    PdrDreamlandOfTheWeek = "PdrDreamlandOfTheWeek"
    PdrDreamlandDetail = "PdrDreamlandDetail"
    PdrProceedToNextDay = "PdrProceedToNextDay"
    PdrUseBlessing = "PdrUseBlessing"
    PdrRemainingDays = "PdrRemainingDays"
    PdrRemainingDays5 = "PdrRemainingDays5"
    PdrMax = "PdrMax"
    PdrPhaseResult = "PdrPhaseResult"
    PdrNextPhase = "PdrNextPhase"
    PdrDreamlandShop = "PdrDreamlandShop"
    PdrClose = "PdrClose"
    PdrStrangeEncounters = "PdrStrangeEncounters"
    PdrImNotInterestedInThis = "PdrImNotInterestedInThis"
    PdrRefresh = "PdrRefresh"
    PdrSkip = "PdrSkip"
    PdrChallengeFailed = "PdrChallengeFailed"
    PdrChallengeComplete = "PdrChallengeComplete"
    PdrTryAgain = "PdrTryAgain"
    PdrReturn = "PdrReturn"
    PdrFinalize = "PdrFinalize"
    PdrRestart = "PdrRestart"
    PdrResume = "PdrResume"
    PdrConfirmProgressAndLeaveNow = "PdrConfirmProgressAndLeaveNow"

    # ------- Second Coming of Solaris: Unwritten Dreams -------
    SecondComingOfSolarisUnwrittenDreams = "SecondComingOfSolarisUnwrittenDreams"
    ScosUdNewSemester = "ScosUdNewSemester"
    ScosUdContinue = "ScosUdContinue"
    ScosUdGallery = "ScosUdGallery"
    ScosUdLoadProgress = "ScosUdLoadProgress"
    ScosUdHoldToFastForward = "ScosUdHoldToFastForward"
    ScosUdTab = "ScosUdTab"
    ScosUdEsc = "ScosUdEsc"
    ScosUdMon = "ScosUdMon"
    ScosUdTue = "ScosUdTue"
    ScosUdWed = "ScosUdWed"
    ScosUdThu = "ScosUdThu"
    ScosUdFri = "ScosUdFri"
    ScosUdIntimacyIncreased = "ScosUdIntimacyIncreased"
    ScosUdConfirm = "ScosUdConfirm"
    ScosUdSorryKidIKnowIPromisedTo = "ScosUdSorryKidIKnowIPromisedTo"
    ScosUdFinish = "ScosUdFinish"
    ScosUdNextPage = "ScosUdNextPage"
    ScosUdHeadOutAndPick = "ScosUdHeadOutAndPick"


I18N_TEXT = {
    # ------- Game -------
    I18nText.WutheringWaves: {
        Language.ZH: "鸣潮  ",
        Language.EN: "Wuthering Waves  ",
    },

    # ------- Element -------
    I18nText.Aero: {
        Language.ZH: RegexStr(r"^气动$", raw="气动"),
        Language.EN: RegexStr(flex_ws(r"^Aero$"), raw="Aero"),
    },
    I18nText.Electro: {
        Language.ZH: RegexStr(r"^导电$", raw="导电"),
        Language.EN: RegexStr(flex_ws(r"^Electro$"), raw="Electro"),
    },
    I18nText.Fusion: {
        Language.ZH: RegexStr(r"^热熔$", raw="热熔"),
        Language.EN: RegexStr(flex_ws(r"^Fusion$"), raw="Fusion"),
    },
    I18nText.Spectro: {
        Language.ZH: RegexStr(r"^衍射$", raw="衍射"),
        Language.EN: RegexStr(flex_ws(r"^Spectro$"), raw="Spectro"),
    },
    I18nText.Havoc: {
        Language.ZH: RegexStr(r"^湮灭$", raw="湮灭"),
        Language.EN: RegexStr(flex_ws(r"^Havoc$"), raw="Havoc"),
    },
    I18nText.Glacio: {
        Language.ZH: RegexStr(r"^冷凝$", raw="冷凝"),
        Language.EN: RegexStr(flex_ws(r"^Glacio$"), raw="Glacio"),
    },

    # ------- Rover -------
    I18nText.RoverSpectro: {
        Language.ZH: RegexStr(r"^漂泊者.?衍射$", raw="漂泊者·衍射"),
        Language.EN: RegexStr(flex_ws(r"^Rover.*?Spectro"), raw=r"Rover: Spectro"),
    },
    I18nText.RoverHavoc: {
        Language.ZH: RegexStr(r"^漂泊者.?湮灭$", raw="漂泊者·湮灭"),
        Language.EN: RegexStr(flex_ws(r"^Rover.*?Havoc"), raw=r"Rover: Havoc"),
    },
    I18nText.RoverAero: {
        Language.ZH: RegexStr(r"^漂泊者.?气动$", raw="漂泊者·气动"),
        Language.EN: RegexStr(flex_ws(r"^Rover.*?Aero"), raw=r"Rover: Aero"),
    },
    I18nText.RoverElectro: {
        Language.ZH: RegexStr(r"^漂泊者.?导电$", raw="漂泊者·导电"),
        Language.EN: RegexStr(flex_ws(r"^Rover.*?Electro"), raw=r"Rover: Electro"),
    },

    # ------- Resonator -------
    I18nText.Rover: {
        Language.ZH: RegexStr(r"^漂泊者$", raw="漂泊者"),
        Language.EN: RegexStr(flex_ws(r"^Rover$"), raw="Rover"),
    },
    I18nText.Encore: {
        Language.ZH: RegexStr(r"^安可$", raw="安可"),
        Language.EN: RegexStr(flex_ws(r"^Encore$"), raw="Encore"),
    },
    I18nText.Verina: {
        Language.ZH: RegexStr(r"^维里奈$", raw="维里奈"),
        Language.EN: RegexStr(flex_ws(r"^Verina$"), raw="Verina"),
    },
    I18nText.Calcharo: {
        Language.ZH: RegexStr(r"^卡卡罗$", raw="卡卡罗"),
        Language.EN: RegexStr(flex_ws(r"^Calcharo$"), raw="Calcharo"),
    },
    I18nText.Lingyang: {
        Language.ZH: RegexStr(r"^凌阳$", raw="凌阳"),
        Language.EN: RegexStr(flex_ws(r"^Lingyang$"), raw="Lingyang"),
    },
    I18nText.Jianxin: {
        Language.ZH: RegexStr(r"^鉴心$", raw="鉴心"),
        Language.EN: RegexStr(flex_ws(r"^Jianxin$"), raw="Jianxin"),
    },
    I18nText.Yangyang: {
        Language.ZH: RegexStr(r"^秧秧$", raw="秧秧"),
        Language.EN: RegexStr(flex_ws(r"^Yangyang$"), raw="Yangyang"),
    },
    I18nText.Baizhi: {
        Language.ZH: RegexStr(r"^白芷$", raw="白芷"),
        Language.EN: RegexStr(flex_ws(r"^Baizhi$"), raw="Baizhi"),
    },
    I18nText.Chixia: {
        Language.ZH: RegexStr(r"^炽霞$", raw="炽霞"),
        Language.EN: RegexStr(flex_ws(r"^Chixia$"), raw="Chixia"),
    },
    I18nText.Sanhua: {
        Language.ZH: RegexStr(r"^散华$", raw="散华"),
        Language.EN: RegexStr(flex_ws(r"^Sanhua$"), raw="Sanhua"),
    },
    I18nText.Aalto: {
        Language.ZH: RegexStr(r"^秋水$", raw="秋水"),
        Language.EN: RegexStr(flex_ws(r"^Aalto$"), raw="Aalto"),
    },
    I18nText.Danjin: {
        Language.ZH: RegexStr(r"^丹瑾$", raw="丹瑾"),
        Language.EN: RegexStr(flex_ws(r"^Danjin$"), raw="Danjin"),
    },
    I18nText.Mortefi: {
        Language.ZH: RegexStr(r"^莫特.?$", raw="莫特斐"),
        Language.EN: RegexStr(flex_ws(r"^Mortefi$"), raw="Mortefi"),
    },
    I18nText.Yuanwu: {
        Language.ZH: RegexStr(r"^渊武$", raw="渊武"),
        Language.EN: RegexStr(flex_ws(r"^Yuanwu$"), raw="Yuanwu"),
    },
    I18nText.Taoqi: {
        Language.ZH: RegexStr(r"^桃祈$", raw="桃祈"),
        Language.EN: RegexStr(flex_ws(r"^Taoqi$"), raw="Taoqi"),
    },
    I18nText.Jiyan: {
        Language.ZH: RegexStr(r"^忌炎$", raw="忌炎"),
        Language.EN: RegexStr(flex_ws(r"^Jiyan$"), raw="Jiyan"),
    },
    I18nText.Yinlin: {
        Language.ZH: RegexStr(r"^吟霖$", raw="吟霖"),
        Language.EN: RegexStr(flex_ws(r"^Yinlin$"), raw="Yinlin"),
    },
    I18nText.Jinhsi: {
        Language.ZH: RegexStr(r"^今汐$", raw="今汐"),
        Language.EN: RegexStr(flex_ws(r"^Jinhsi$"), raw="Jinhsi"),
    },
    I18nText.Changli: {
        Language.ZH: RegexStr(r"^长离$", raw="长离"),
        Language.EN: RegexStr(flex_ws(r"^Changli$"), raw="Changli"),
    },
    I18nText.Zhezhi: {
        Language.ZH: RegexStr(r"^折枝$", raw="折枝"),
        Language.EN: RegexStr(flex_ws(r"^Zhezhi$"), raw="Zhezhi"),
    },
    I18nText.XiangliYao: {
        Language.ZH: RegexStr(r"^相里要$", raw="相里要"),
        Language.EN: RegexStr(flex_ws(r"^Xiangli Yao$"), raw="Xiangli Yao"),
    },
    I18nText.Shorekeeper: {
        Language.ZH: RegexStr(r"^守岸人$", raw="守岸人"),
        Language.EN: RegexStr(flex_ws(r"^Shorekeeper$"), raw="Shorekeeper"),
    },
    I18nText.Youhu: {
        Language.ZH: RegexStr(r"^釉瑚$", raw="釉瑚"),
        Language.EN: RegexStr(flex_ws(r"^Youhu$"), raw="Youhu"),
    },
    I18nText.Camellya: {
        Language.ZH: RegexStr(r"^椿$", raw="椿"),
        Language.EN: RegexStr(flex_ws(r"^Camellya$"), raw="Camellya"),
    },
    I18nText.Lumi: {
        Language.ZH: RegexStr(r"^灯灯$", raw="灯灯"),
        Language.EN: RegexStr(flex_ws(r"^Lumi$"), raw="Lumi"),
    },
    I18nText.Carlotta: {
        Language.ZH: RegexStr(r"^珂莱塔$", raw="珂莱塔"),
        Language.EN: RegexStr(flex_ws(r"^Carlotta$"), raw="Carlotta"),
    },
    I18nText.Roccia: {
        Language.ZH: RegexStr(r"^洛可可$", raw="洛可可"),
        Language.EN: RegexStr(flex_ws(r"^Roccia$"), raw="Roccia"),
    },
    I18nText.Phoebe: {
        Language.ZH: RegexStr(r"^菲比$", raw="菲比"),
        Language.EN: RegexStr(flex_ws(r"^Phoebe$"), raw="Phoebe"),
    },
    I18nText.Brant: {
        Language.ZH: RegexStr(r"^布兰特$", raw="布兰特"),
        Language.EN: RegexStr(flex_ws(r"^Brant$"), raw="Brant"),
    },
    I18nText.Cantarella: {
        Language.ZH: RegexStr(r"^坎特.?拉$", raw="坎特蕾拉"),
        Language.EN: RegexStr(flex_ws(r"^Cantarella$"), raw="Cantarella"),
    },
    I18nText.Zanni: {
        Language.ZH: RegexStr(r"^赞妮$", raw="赞妮"),
        Language.EN: RegexStr(flex_ws(r"^Zanni$"), raw="Zanni"),
    },
    I18nText.Ciaccona: {
        Language.ZH: RegexStr(r"^夏空$", raw="夏空"),
        Language.EN: RegexStr(flex_ws(r"^Ciaccona$"), raw="Ciaccona"),
    },
    I18nText.Cartethyia: {
        Language.ZH: RegexStr(r"^卡提希娅$", raw="卡提希娅"),
        Language.EN: RegexStr(flex_ws(r"^Cartethyia$"), raw="Cartethyia"),
    },
    I18nText.Lupa: {
        Language.ZH: RegexStr(r"^露帕$", raw="露帕"),
        Language.EN: RegexStr(flex_ws(r"^Lupa$"), raw="Lupa"),
    },
    I18nText.Phrolova: {
        Language.ZH: RegexStr(r"^弗洛洛$", raw="弗洛洛"),
        Language.EN: RegexStr(flex_ws(r"^Phrolova$"), raw="Phrolova"),
    },
    I18nText.Augusta: {
        Language.ZH: RegexStr(r"^奥古斯塔$", raw="奥古斯塔"),
        Language.EN: RegexStr(flex_ws(r"^Augusta$"), raw="Augusta"),
    },
    I18nText.Iuno: {
        Language.ZH: RegexStr(r"^尤诺$", raw="尤诺"),
        Language.EN: RegexStr(flex_ws(r"^[Il]uno$"), raw="Iuno"),
    },
    I18nText.Galbrena: {
        Language.ZH: RegexStr(r"^嘉贝.?娜$", raw="嘉贝莉娜"),
        Language.EN: RegexStr(flex_ws(r"^Galbrena$"), raw="Galbrena"),
    },
    I18nText.Qiuyuan: {
        Language.ZH: RegexStr(r"^仇远$", raw="仇远"),
        Language.EN: RegexStr(flex_ws(r"^Qiuyuan$"), raw="Qiuyuan"),
    },
    I18nText.Chisa: {
        Language.ZH: RegexStr(r"^千.?$", raw="千咲"),
        Language.EN: RegexStr(flex_ws(r"^Chisa$"), raw="Chisa"),
    },
    I18nText.Buling: {
        Language.ZH: RegexStr(r"^卜灵$", raw="卜灵"),
        Language.EN: RegexStr(flex_ws(r"^Buling$"), raw="Buling"),
    },
    I18nText.Lynae: {
        Language.ZH: RegexStr(r"^琳奈$", raw="琳奈"),
        Language.EN: RegexStr(flex_ws(r"^Lynae$"), raw="Lynae"),
    },
    I18nText.Mornye: {
        Language.ZH: RegexStr(r"^莫宁$", raw="莫宁"),
        Language.EN: RegexStr(flex_ws(r"^Mornye$"), raw="Mornye"),
    },
    I18nText.Aemeath: {
        Language.ZH: RegexStr(r"^爱弥斯$", raw="爱弥斯"),
        Language.EN: RegexStr(flex_ws(r"^Aemeath$"), raw="Aemeath"),
    },
    I18nText.LuukHerssen: {
        Language.ZH: RegexStr(r"^陆.?赫斯$", raw="陆·赫斯"),
        Language.EN: RegexStr(flex_ws(r"^Luuk.*?Herssen$"), raw="Luuk Herssen"),
    },
    I18nText.Sigrika: {
        Language.ZH: RegexStr(r"^西格.?卡$", raw="西格莉卡"),
        Language.EN: RegexStr(flex_ws(r"^Sigrika$"), raw="Sigrika"),
    },
    I18nText.Hiyuki: {
        Language.ZH: RegexStr(r"^绯雪$", raw="绯雪"),
        Language.EN: RegexStr(flex_ws(r"^Hiyuki$"), raw="Hiyuki"),
    },
    I18nText.Denia: {
        Language.ZH: RegexStr(r"^达妮娅$", raw="达妮娅"),
        Language.EN: RegexStr(flex_ws(r"^Denia$"), raw="Denia"),
    },
    I18nText.Lucy: {
        Language.ZH: RegexStr(r"^露西$", raw="露西"),
        Language.EN: RegexStr(flex_ws(r"^Lucy$"), raw="Lucy"),
    },
    I18nText.Rebecca: {
        Language.ZH: RegexStr(r"^丽贝卡$", raw="丽贝卡"),
        Language.EN: RegexStr(flex_ws(r"^Rebecca$"), raw="Rebecca"),
    },
    I18nText.Lucilla: {
        Language.ZH: RegexStr(r"^洛瑟.?$", raw="洛瑟菈"),
        Language.EN: RegexStr(flex_ws(r"^Lucilla$"), raw="Lucilla"),
    },
    I18nText.YangyangXuanling: {
        Language.ZH: RegexStr(r"^秧秧.?玄.?$", raw="秧秧·玄翎"),
        Language.EN: RegexStr(flex_ws(r"^Yangyang.*?Xuanling$"), raw="Yangyang: Xuanling"),
    },
    I18nText.Suisui: {
        Language.ZH: RegexStr(r"^穗穗$", raw="穗穗"),
        Language.EN: RegexStr(flex_ws(r"^Suisui$"), raw="Suisui"),
    },
    I18nText.Qingxiao: {
        Language.ZH: RegexStr(r"^清宵$", raw="清宵"),
        Language.EN: RegexStr(flex_ws(r"^Qingxiao$"), raw="Qingxiao"),
    },
    I18nText.Jingran: {
        Language.ZH: RegexStr(r"^景[燃然]$", raw="景燃"),
        Language.EN: RegexStr(flex_ws(r"^Jingran$"), raw="Jingran"),
    },
    I18nText.Suoming: {
        Language.ZH: RegexStr(r"^锁[暝冥]?$", raw="锁暝"),
        Language.EN: RegexStr(flex_ws(r"^Suoming$"), raw="Suoming"),
    },
    I18nText.Hsin: {
        Language.ZH: RegexStr(r"^心$", raw="心"),
        Language.EN: RegexStr(flex_ws(r"^Hsin$"), raw="Hsin"),
    },
    I18nText.Lily: {
        Language.ZH: RegexStr(r"^莉莉$", raw="莉莉"),
        Language.EN: RegexStr(flex_ws(r"^Lily$"), raw="Lily"),
    },
    I18nText.Anna: {
        Language.ZH: RegexStr(r"^安[娜那]$", raw="安娜"),
        Language.EN: RegexStr(flex_ws(r"^Anna$"), raw="Anna"),
    },
    I18nText.Lucielle: {
        Language.ZH: RegexStr(r"^露希尔$", raw="露希尔"),
        Language.EN: RegexStr(flex_ws(r"^Lucielle$"), raw="Lucielle"),
    },

    # ------- Combat -------
    I18nText.BreachTimeRemaining: {
        Language.ZH: RegexStr(r"^破解剩余时间", raw="破解剩余时间"),
        Language.EN: RegexStr(flex_ws(r"^BREACH TIME REMAINING"), raw="BREACH TIME REMAINING"),
    },

    # ------- Task -------
    I18nText.DailyTask: {
        Language.ZH: RegexStr(r"DailyTask", raw="DailyTask"),
        Language.EN: RegexStr(r"DailyTask", raw="DailyTask"),
    },
    I18nText.BossRushTask: {
        Language.ZH: RegexStr(r"BossRushTask", raw="BossRushTask"),
        Language.EN: RegexStr(r"BossRushTask", raw="BossRushTask"),
    },
    I18nText.EchoMergeTask: {
        Language.ZH: RegexStr(r"EchoMergeTask", raw="EchoMergeTask"),
        Language.EN: RegexStr(r"EchoMergeTask", raw="EchoMergeTask"),
    },
    I18nText.StoryTask: {
        Language.ZH: RegexStr(r"StoryTask", raw="StoryTask"),
        Language.EN: RegexStr(r"StoryTask", raw="StoryTask"),
    },
    I18nText.PickupTask: {
        Language.ZH: RegexStr(r"PickupTask", raw="PickupTask"),
        Language.EN: RegexStr(r"PickupTask", raw="PickupTask"),
    },
    I18nText.SoarToTheBeatMacroReplayTask: {
        Language.ZH: RegexStr(r"SoarToTheBeatMacroReplayTask", raw="SoarToTheBeatMacroReplayTask"),
        Language.EN: RegexStr(r"SoarToTheBeatMacroReplayTask", raw="SoarToTheBeatMacroReplayTask"),
    },
    I18nText.SoarToTheBeatMacroRecordTask: {
        Language.ZH: RegexStr(r"SoarToTheBeatMacroRecordTask", raw="SoarToTheBeatMacroRecordTask"),
        Language.EN: RegexStr(r"SoarToTheBeatMacroRecordTask", raw="SoarToTheBeatMacroRecordTask"),
    },

    # ------- Enemy Tracing -------
    I18nText.EnemyScarAberrantNightmare: {
        Language.ZH: RegexStr(r"^伤痕·异生梦魇$", raw="伤痕·异生梦魇"),
        Language.EN: RegexStr(flex_ws(r"^Scar.*?Aberrant Nightmare$"), raw="Scar: Aberrant Nightmare"),
    },

    I18nText.EnemyDreamless: {
        Language.ZH: RegexStr(r"^无妄者$", raw="无妄者"),
        Language.EN: RegexStr(flex_ws(r"^Dreamless$"), raw="Dreamless"),
    },
    I18nText.EnemyFallacyOfNoReturn: {
        Language.ZH: RegexStr(r"^无归的.?误$", raw="无归的谬误"),
        Language.EN: RegexStr(flex_ws(r"^Fallacy of No Return$"), raw="Fallacy of No Return"),
    },
    I18nText.EnemyLampylumenMyriad: {
        Language.ZH: RegexStr(r"^辉萤军势$", raw="辉萤军势"),
        Language.EN: RegexStr(flex_ws(r"^Lampylumen Myriad$"), raw="Lampylumen Myriad"),
    },
    I18nText.EnemyBellBorneGeochelone: {
        Language.ZH: RegexStr(r"^鸣钟之龟$", raw="鸣钟之龟"),
        Language.EN: RegexStr(flex_ws(r"^Bell.Borne Geochelone$"), raw="Bell-Borne Geochelone"),
    },
    I18nText.EnemyInfernoRider: {
        Language.ZH: RegexStr(r"^.?照之骑$", raw="燎照之骑"),
        Language.EN: RegexStr(flex_ws(r"^Inferno Rider$"), raw="Inferno Rider"),
    },
    I18nText.EnemyImpermanenceHeron: {
        Language.ZH: RegexStr(r"^无常凶.?$", raw="无常凶鹭"),
        Language.EN: RegexStr(flex_ws(r"^Impermanence Heron$"), raw="Impermanence Heron"),
    },
    I18nText.EnemyMechAbomination: {
        Language.ZH: RegexStr(r"^聚械机偶$", raw="聚械机偶"),
        Language.EN: RegexStr(flex_ws(r"^Mech Abomination$"), raw="Mech Abomination"),
    },
    I18nText.EnemyMourningAix: {
        Language.ZH: RegexStr(r"^[哀袁]声.?$", raw="哀声鸷"),
        Language.EN: RegexStr(flex_ws(r"^Mourning Aix$"), raw="Mourning Aix"),
    },
    I18nText.EnemyThunderingMephis: {
        Language.ZH: RegexStr(r"^云闪之鳞$", raw="云闪之鳞"),
        Language.EN: RegexStr(flex_ws(r"^Thundering Mephis$"), raw="Thundering Mephis"),
    },
    I18nText.EnemyTempestMephis: {
        Language.ZH: RegexStr(r"^.?雷之鳞$", raw="朔雷之鳞"),
        Language.EN: RegexStr(flex_ws(r"^Tempest Mephis$"), raw="Tempest Mephis"),
    },
    I18nText.EnemyFeilianBeringal: {
        Language.ZH: RegexStr(r"^飞廉之.?$", raw="飞廉之猩"),
        Language.EN: RegexStr(flex_ws(r"^Feilian Beringal$"), raw="Feilian Beringal"),
    },
    I18nText.EnemyCrownless: {
        Language.ZH: RegexStr(r"^无冠者$", raw="无冠者"),
        Language.EN: RegexStr(flex_ws(r"^Crownless$"), raw="Crownless"),
    },
    I18nText.EnemyJue: {
        Language.ZH: RegexStr(r"^角$", raw="角"),
        Language.EN: RegexStr(flex_ws(r"^Ju.$"), raw="Jué"),
    },
    I18nText.EnemySentryConstruct: {
        Language.ZH: RegexStr(r"^异构武装$", raw="异构武装"),
        Language.EN: RegexStr(flex_ws(r"^Sentry Construct$"), raw="Sentry Construct"),
    },
    I18nText.EnemyHecate: {
        Language.ZH: RegexStr(r"^赫卡.?$", raw="赫卡忒"),
        Language.EN: RegexStr(flex_ws(r"^Hecate$"), raw="Hecate"),
    },
    I18nText.EnemyLorelei: {
        Language.ZH: RegexStr(r"^罗.?莱$", raw="罗蕾莱"),
        Language.EN: RegexStr(flex_ws(r"^Lorelei$"), raw="Lorelei"),
    },
    I18nText.EnemyDragonOfDirge: {
        Language.ZH: RegexStr(r"^叹息古龙$", raw="叹息古龙"),
        Language.EN: RegexStr(flex_ws(r"^Dragon of Dirge$"), raw="Dragon of Dirge"),
    },
    I18nText.EnemyNightmareFeilianBeringal: {
        Language.ZH: RegexStr(r"^梦.*?飞廉之.?$", raw="梦魇·飞廉之猩"),
        Language.EN: RegexStr(flex_ws(r"^Nightmare.*?Feilian Beringal$"), raw="Nightmare: Feilian Beringal"),
    },
    I18nText.EnemyNightmareImpermanenceHeron: {
        Language.ZH: RegexStr(r"^梦.*?无常凶.?$", raw="梦魇·无常凶鹭"),
        Language.EN: RegexStr(flex_ws(r"^Nightmare.*?Impermanence Heron$"), raw="Nightmare: Impermanence Heron"),
    },
    I18nText.EnemyNightmareTempestMephis: {
        Language.ZH: RegexStr(r"^梦.*?雷之鳞$", raw="梦魇·朔雷之鳞"),
        Language.EN: RegexStr(flex_ws(r"^Nightmare.*?TempestMephis$"), raw="Nightmare: Tempest Mephis"),
    },
    I18nText.EnemyNightmareThunderingMephis: {
        Language.ZH: RegexStr(r"^梦.*?云闪之鳞$", raw="梦魇·云闪之鳞"),
        Language.EN: RegexStr(flex_ws(r"^Nightmare.*?Thundering Mephis$"), raw="Nightmare: Thundering Mephis"),
    },
    I18nText.EnemyNightmareCrownless: {
        Language.ZH: RegexStr(r"^梦.*?无冠者$", raw="梦魇·无冠者"),
        Language.EN: RegexStr(flex_ws(r"^Nightmare.*?Crownless$"), raw="Nightmare: Crownless"),
    },
    I18nText.EnemyNightmareInfernoRider: {
        Language.ZH: RegexStr(r"^梦.*?照之骑$", raw="梦魇·燎照之骑"),
        Language.EN: RegexStr(flex_ws(r"^Nightmare.*?Inferno Rider$"), raw="Nightmare: Inferno Rider"),
    },
    I18nText.EnemyNightmareMourningAix: {
        Language.ZH: RegexStr(r"^梦.*?[哀袁]声.?$", raw="梦魇·哀声鸷"),
        Language.EN: RegexStr(flex_ws(r"^Nightmare.*?Mourning Aix$"), raw="Nightmare: Mourning Aix"),
    },
    I18nText.EnemyNightmareLampylumenMyriad: {
        Language.ZH: RegexStr(r"^梦.*?辉.?军势$", raw="梦魇·辉萤军势"),
        Language.EN: RegexStr(flex_ws(r"^Nightmare.*?Lampylumen Myriad$"), raw="Nightmare: Lampylumen Myriad"),
    },
    I18nText.EnemyFleurdelys: {
        Language.ZH: RegexStr(r"^芙露德.?斯$", raw="芙露德莉斯"),
        Language.EN: RegexStr(flex_ws(r"^Fleurdelys$"), raw="Fleurdelys"),
    },
    I18nText.EnemyNightmareKelpie: {
        Language.ZH: RegexStr(r"^梦.*?凯尔匹$", raw="梦魇·凯尔匹"),
        Language.EN: RegexStr(flex_ws(r"^Nightmare.*?Kelpie$"), raw="Nightmare: Kelpie"),
    },
    I18nText.EnemyLionessOfGlory: {
        Language.ZH: RegexStr(r"^荣耀狮像$", raw="荣耀狮像"),
        Language.EN: RegexStr(flex_ws(r"^Lioness of Glory$"), raw="Lioness of Glory"),
    },
    I18nText.EnemyNightmareHecate: {
        Language.ZH: RegexStr(r"^梦.*?赫卡.?$", raw="梦魇·赫卡忒"),
        Language.EN: RegexStr(flex_ws(r"^Nightmare.*?Hecate$"), raw="Nightmare: Hecate"),
    },
    I18nText.EnemyFenrico: {
        Language.ZH: RegexStr(r"^芬莱克$", raw="芬莱克"),
        Language.EN: RegexStr(flex_ws(r"^Fenrico$"), raw="Fenrico"),
    },
    I18nText.EnemyLadyOfTheSea: {
        Language.ZH: RegexStr(r"^海之女$", raw="海之女"),
        Language.EN: RegexStr(flex_ws(r"^Lady of the Sea$"), raw="Lady of the Sea"),
    },
    I18nText.EnemyTheFalseSovereign: {
        Language.ZH: RegexStr(r"^伪作的神王$", raw="伪作的神王"),
        Language.EN: RegexStr(flex_ws(r"^The False Sovereign$"), raw="The False Sovereign"),
    },
    I18nText.EnemyThrenodianLeviathan: {
        Language.ZH: RegexStr(r"^鸣式.*?利维亚坦$", raw="鸣式利维亚坦"),
        Language.EN: RegexStr(flex_ws(r"^Threnodian.*?Leviathan$"), raw="Threnodian: Leviathan"),
    },
    I18nText.EnemyHyvatia: {
        Language.ZH: RegexStr(r"^海维夏$", raw="海维夏"),
        Language.EN: RegexStr(flex_ws(r"^Hyvatia$"), raw="Hyvatia"),
    },
    I18nText.EnemyReactorHusk: {
        Language.ZH: RegexStr(r"^炉芯机.?$", raw="炉芯机骸"),
        Language.EN: RegexStr(flex_ws(r"^Reactor Husk$"), raw="Reactor Husk"),
    },
    I18nText.EnemySigillum: {
        Language.ZH: RegexStr(r"^辛吉勒姆$", raw="辛吉勒姆"),
        Language.EN: RegexStr(flex_ws(r"^Sigillum$"), raw="Sigillum"),
    },
    I18nText.EnemyNamelessExplorer: {
        Language.ZH: RegexStr(r"^无.?探索者$", raw="无铭探索者"),
        Language.EN: RegexStr(flex_ws(r"^Nameless Explorer$"), raw="Nameless Explorer"),
    },
    I18nText.EnemyDenia: {
        Language.ZH: RegexStr(r"^达妮娅$", raw="达妮娅"),
        Language.EN: RegexStr(flex_ws(r"^Denia$"), raw="Denia"),
    },
    I18nText.EnemyNightmareAdamSmasher: {
        Language.ZH: RegexStr(r"^梦.?亚当.?重锤$", raw="梦魇亚当·重锤"),
        Language.EN: RegexStr(flex_ws(r"^Nightmare.? Adam Smasher$"), raw="Nightmare: Adam Smasher"),
    },
    I18nText.EnemyMyriadSnareRustfireChassis: {
        Language.ZH: RegexStr(r"^万.?牢.?朽躯$", raw="万囮牢·朽躯"),
        Language.EN: RegexStr(flex_ws(r"^Myriad Snare.? Rustfire Chassis$"), raw="Myriad Snare: Rustfire Chassis"),
    },
    I18nText.EnemyThousandPuppetPavilion: {
        Language.ZH: RegexStr(r"^千.?重楼$", raw="千傀重楼"),
        Language.EN: RegexStr(flex_ws(r"^Thousand.?Puppet Pavilion$"), raw="Thousand-Puppet Pavilion"),
    },
    I18nText.EnemyCalamityEffigy: {
        Language.ZH: RegexStr(r"^天.?劫煞$", raw="天傀劫煞"),
        Language.EN: RegexStr(flex_ws(r"^Calamity Effigy$"), raw="Calamity Effigy"),
    },
    I18nText.EnemySuhsinTheInevitable: {
        Language.ZH: RegexStr(r"^天演.?心$", raw="天演溯心"),
        Language.EN: RegexStr(flex_ws(r"^Suhsin the Inevitable$"), raw="Suhsin the Inevitable"),
    },
    I18nText.EnemySatoris: {
        Language.ZH: RegexStr(r"^沙多里斯$", raw="沙多里斯"),
        Language.EN: RegexStr(flex_ws(r"^Satoris$"), raw="Satoris"),
    },
    I18nText.EnemyCeto: {
        Language.ZH: RegexStr(r"^刻托$", raw="刻托"),
        Language.EN: RegexStr(flex_ws(r"^Ceto$"), raw="Ceto"),
    },
    I18nText.EnemyPolemos: {
        Language.ZH: RegexStr(r"^波.?莫斯$", raw="波莱莫斯"),
        Language.EN: RegexStr(flex_ws(r"^Polemos$"), raw="Polemos"),
    },

    # 战斗文本
    I18nText.CombatDefeat: {
        Language.ZH: RegexStr(r"击败", raw="击败"),
        Language.EN: RegexStr(flex_ws(r"Defeat"), raw="Defeat"),
    },
    I18nText.ContinueTheChallengeOrLeave: {
        Language.ZH: RegexStr(r"续挑战或离开$", raw="继续挑战或离开"),
        Language.EN: RegexStr(flex_ws(r"ntinue the challenge or leave$"), raw="Continue the challenge or leave"),
    },
    I18nText.NightmareMourningAixFaceOfLust: {
        Language.ZH: RegexStr(r"梦.*?声.*?[爱欲之容]|爱欲之容$", raw="梦魇・哀声鸷・爱欲之容"),
        Language.EN: RegexStr(
            flex_ws(r"Nightmare.*?Mourning Aix.*?|Face of Lust$"),
            raw="Nightmare: Mourning Aix- Face of Lust"
        ),
    },
    I18nText.FenricoDeliveranceInTheDeep: {
        Language.ZH: RegexStr(r"芬莱克.*异海|异海归途$", raw="芬莱克・异海归途"),
        Language.EN: RegexStr(
            flex_ws(r"Fenrico.*Deliverance|Deliverance in the Deep$"),
            raw="Fenrico: Deliverance in the Deep"
        ),
    },
    I18nText.HopeAndSalvationShallEndure: {
        Language.ZH: RegexStr(r"即使形.*?仍可留下希望与", raw="即使形殁，仍可留下希望与救赎。"),
        Language.EN: RegexStr(
            flex_ws(r"Even with the body perished|hope and salvation shall endure"),
            raw="Even with the body perished, hope and salvation shall endure."
        ),
    },
    I18nText.NightmareHecateClawsOfRegret: {
        Language.ZH: RegexStr(r"梦.*?赫卡|遗恨之指$", raw="梦魇・赫卡忒・遗恨之指"),
        Language.EN: RegexStr(
            flex_ws(r"Nightmare.*?Hecate|Claws of Regret$"),
            raw="Nightmare: Hecate- Claws of Regret"
        ),
    },
    I18nText.LadyOfTheSeaEmbersOfGlory: {
        Language.ZH: RegexStr(r"海之女|荣光的灰$", raw="海之女・荣光的灰烬"),
        Language.EN: RegexStr(
            flex_ws(r"Lady of the Sea|Embers of Glory$"),
            raw="Lady of the Sea- Embers of Glory"
        ),
    },
    I18nText.ConfrontTheSentinelJue: {
        Language.ZH: RegexStr(r"岁主.?角.?对战", raw="与岁主「角」对战"),
        Language.EN: RegexStr(
            flex_ws(r"onfront the Sentinel \"Jué\""),
            raw="Confront the Sentinel \"Jué\""
        ),
    },
    I18nText.LeaveTheTemporalLoop: {
        Language.ZH: RegexStr(r"开时序之", raw="离开时序之寰"),
        Language.EN: RegexStr(
            flex_ws(r"eave the Temporal Loop"),
            raw="Leave the Temporal Loop"
        ),
    },

    # ------- Resonator Ascension Material -------
    I18nText.SilentIronHeart: {
        Language.ZH: RegexStr(r"^缄默的铁心$", raw="缄默的铁心"),
        Language.EN: RegexStr(flex_ws(r"^Silent Iron Heart$"), raw=r"Silent Iron Heart"),
    },
    I18nText.CagebreakersSlough: {
        Language.ZH: RegexStr(r"^挣开牢笼的鳞蜕$", raw="挣开牢笼的鳞蜕"),
        Language.EN: RegexStr(flex_ws(r"^Cagebreaker.?s Slough$"), raw=r"Cagebreaker's Slough"),
    },
    I18nText.ForgedEmpyreansSigh: {
        Language.ZH: RegexStr(r"^赝仙的嗟叹$", raw="赝仙的嗟叹"),
        Language.EN: RegexStr(flex_ws(r"^Forged Empyrean.?s Sigh$"), raw=r"Forged Empyrean's Sigh"),
    },
    I18nText.SolidaritysLoneflame: {
        Language.ZH: RegexStr(r"^孤焰酬义$", raw="孤焰酬义"),
        Language.EN: RegexStr(flex_ws(r"^Solidarity.?s Loneflame$"), raw=r"Solidarity's Loneflame"),
    },
    I18nText.NightmareFlashdrive: {
        Language.ZH: RegexStr(r"^梦魇烬枢$", raw="梦魇烬枢"),
        Language.EN: RegexStr(flex_ws(r"^Nightmare Flashdrive$"), raw=r"Nightmare Flashdrive"),
    },
    I18nText.OurChoice: {
        Language.ZH: RegexStr(r"^我们的选择$", raw="我们的选择"),
        Language.EN: RegexStr(flex_ws(r"^Our Choice$"), raw=r"Our Choice"),
    },
    I18nText.SuncovetersReach: {
        Language.ZH: RegexStr(r"^觊日者的指尖$", raw="觊日者的指尖"),
        Language.EN: RegexStr(flex_ws(r"^Suncoveter.?s Reach$"), raw=r"Suncoveter's Reach"),
    },
    I18nText.BurningJudgment: {
        Language.ZH: RegexStr(r"^不熄的裁决$", raw="不熄的裁决"),
        Language.EN: RegexStr(flex_ws(r"^Burning Judgment$"), raw=r"Burning Judgment"),
    },
    I18nText.AbyssalHusk: {
        Language.ZH: RegexStr(r"^深海余蚀$", raw="深海余蚀"),
        Language.EN: RegexStr(flex_ws(r"^Abyssal Husk$"), raw=r"Abyssal Husk"),
    },
    I18nText.BlightedCrownOfPuppetKing: {
        Language.ZH: RegexStr(r"^群儡的秽冕$", raw="群儡的秽冕"),
        Language.EN: RegexStr(flex_ws(r"^Blighted Crown of Puppet King$"), raw=r"Blighted Crown of Puppet King"),
    },
    I18nText.TruthInLies: {
        Language.ZH: RegexStr(r"^箴言与谎言$", raw="箴言与谎言"),
        Language.EN: RegexStr(flex_ws(r"^Truth in Lies$"), raw=r"Truth in Lies"),
    },
    I18nText.UnfadingGlory: {
        Language.ZH: RegexStr(r"^不朽荣耀$", raw="不朽荣耀"),
        Language.EN: RegexStr(flex_ws(r"^Unfading Glory$"), raw=r"Unfading Glory"),
    },
    I18nText.BlazingBone: {
        Language.ZH: RegexStr(r"^焚磷厄骨$", raw="焚磷厄骨"),
        Language.EN: RegexStr(flex_ws(r"^Blazing Bone$"), raw=r"Blazing Bone"),
    },
    I18nText.CleansingConch: {
        Language.ZH: RegexStr(r"^涤罪音螺$", raw="涤罪音螺"),
        Language.EN: RegexStr(flex_ws(r"^Cleansing Conch$"), raw=r"Cleansing Conch"),
    },
    I18nText.PlatinumCore: {
        Language.ZH: RegexStr(r"^白金机心$", raw="白金机心"),
        Language.EN: RegexStr(flex_ws(r"^Platinum Core$"), raw=r"Platinum Core"),
    },
    I18nText.TopologicalConfinement: {
        Language.ZH: RegexStr(r"^幽囚拓扑$", raw="幽囚拓扑"),
        Language.EN: RegexStr(flex_ws(r"^Topological Confinement$"), raw=r"Topological Confinement"),
    },
    I18nText.StrifeTacetCore: {
        Language.ZH: RegexStr(r"^纷争声核$", raw="纷争声核"),
        Language.EN: RegexStr(flex_ws(r"^Strife Tacet Core$"), raw=r"Strife Tacet Core"),
    },
    I18nText.HiddenThunderTacetCore: {
        Language.ZH: RegexStr(r"^隐雷声核$", raw="隐雷声核"),
        Language.EN: RegexStr(flex_ws(r"^Hidden Thunder Tacet Core$"), raw=r"Hidden Thunder Tacet Core"),
    },
    I18nText.ThunderingTacetCore: {
        Language.ZH: RegexStr(r"^霍闪声核$", raw="霍闪声核"),
        Language.EN: RegexStr(flex_ws(r"^Thundering Tacet Core$"), raw=r"Thundering Tacet Core"),
    },
    I18nText.RageTacetCore: {
        Language.ZH: RegexStr(r"^怒号声核$", raw="怒号声核"),
        Language.EN: RegexStr(flex_ws(r"^Rage Tacet Core$"), raw=r"Rage Tacet Core"),
    },
    I18nText.RoaringRockFist: {
        Language.ZH: RegexStr(r"^呼啸岩拳$", raw="呼啸岩拳"),
        Language.EN: RegexStr(flex_ws(r"^Roaring Rock Fist$"), raw=r"Roaring Rock Fist"),
    },
    I18nText.ElegyTacetCore: {
        Language.ZH: RegexStr(r"^哀歌声核$", raw="哀歌声核"),
        Language.EN: RegexStr(flex_ws(r"^Elegy Tacet Core$"), raw=r"Elegy Tacet Core"),
    },
    I18nText.GoldDissolvingFeather: {
        Language.ZH: RegexStr(r"^销金之翎$", raw="销金之翎"),
        Language.EN: RegexStr(flex_ws(r"^Gold.?Dissolving Feather$"), raw=r"Gold-Dissolving Feather"),
    },
    I18nText.SoundKeepingTacetCore: {
        Language.ZH: RegexStr(r"^留音声核$", raw="留音声核"),
        Language.EN: RegexStr(flex_ws(r"^Sound.?Keeping Tacet Core$"), raw=r"Sound-Keeping Tacet Core"),
    },
    I18nText.GroupAbominationTacetCore: {
        Language.ZH: RegexStr(r"^群孽异核$", raw="群孽异核"),
        Language.EN: RegexStr(flex_ws(r"^Group Abomination Tacet Core$"), raw=r"Group Abomination Tacet Core"),
    },

    # ------- Skill Upgrade Material -------
    I18nText.ToTomorrow: {
        Language.ZH: RegexStr(r"^敬明日$", raw="敬明日"),
        Language.EN: RegexStr(flex_ws(r"^To Tomorrow$"), raw=r"To Tomorrow"),
    },
    I18nText.RemnantOfTheWheel: {
        Language.ZH: RegexStr(r"^演轮残蜕$", raw="演轮残蜕"),
        Language.EN: RegexStr(flex_ws(r"^Remnant of the Wheel$"), raw=r"Remnant of the Wheel"),
    },
    I18nText.SkywardGlazedHeart: {
        Language.ZH: RegexStr(r"^天衢琉璃之心$", raw="天衢琉璃之心"),
        Language.EN: RegexStr(flex_ws(r"^Skyward Glazed Heart$"), raw=r"Skyward Glazed Heart"),
    },
    I18nText.WeWhoQuestion: {
        Language.ZH: RegexStr(r"^质问的我们$", raw="质问的我们"),
        Language.EN: RegexStr(flex_ws(r"^We Who Question$"), raw=r"We Who Question"),
    },
    I18nText.GoldInMemory: {
        Language.ZH: RegexStr(r"^忆中沉金$", raw="忆中沉金"),
        Language.EN: RegexStr(flex_ws(r"^Gold in Memory$"), raw=r"Gold in Memory"),
    },
    I18nText.CurseOfTheAbyss: {
        Language.ZH: RegexStr(r"^深洋的咒诅$", raw="深洋的咒诅"),
        Language.EN: RegexStr(flex_ws(r"^Curse of the Abyss$"), raw=r"Curse of the Abyss"),
    },
    I18nText.WhenIrisesBloom: {
        Language.ZH: RegexStr(r"^鸢尾盛开之日$", raw="鸢尾盛开之日"),
        Language.EN: RegexStr(flex_ws(r"^When Irises Bloom$"), raw=r"When Irises Bloom"),
    },
    I18nText.TheNetherworldsStare: {
        Language.ZH: RegexStr(r"^冥扉的欢觑$", raw="冥扉的欢觑"),
        Language.EN: RegexStr(flex_ws(r"^The Netherworld.*?s Stare$"), raw=r"The Netherworld's Stare"),
    },
    I18nText.SentinelsDagger: {
        Language.ZH: RegexStr(r"^岁时之角刃$", raw="岁时之角刃"),
        Language.EN: RegexStr(flex_ws(r"^Sentinel.?s Dagger$"), raw=r"Sentinel's Dagger"),
    },
    I18nText.DreamlessFeather: {
        Language.ZH: RegexStr(r"^无妄之羽$", raw="无妄之羽"),
        Language.EN: RegexStr(flex_ws(r"^Dreamless Feather$"), raw=r"Dreamless Feather"),
    },
    I18nText.UnendingDestruction: {
        Language.ZH: RegexStr(r"^不息坏灭$", raw="不息坏灭"),
        Language.EN: RegexStr(flex_ws(r"^Unending Destruction$"), raw=r"Unending Destruction"),
    },
    I18nText.MonumentBell: {
        Language.ZH: RegexStr(r"^碑趺古钟$", raw="碑趺古钟"),
        Language.EN: RegexStr(flex_ws(r"^Monument Bell$"), raw=r"Monument Bell"),
    },

    # ------- Sonata -------
    I18nText.FreezingFrost: {
        Language.ZH: RegexStr(r"^凝夜白霜$", raw="凝夜白霜"),
        Language.EN: RegexStr(flex_ws(r"^Freezing Frost$"), raw="Freezing Frost"),
    },
    I18nText.MoltenRift: {
        Language.ZH: RegexStr(r"^熔山裂谷$", raw="熔山裂谷"),
        Language.EN: RegexStr(flex_ws(r"^Molten Rift$"), raw="Molten Rift"),
    },
    I18nText.VoidThunder: {
        Language.ZH: RegexStr(r"^彻空冥雷$", raw="彻空冥雷"),
        Language.EN: RegexStr(flex_ws(r"^Void Thunder$"), raw="Void Thunder"),
    },
    I18nText.SierraGale: {
        Language.ZH: RegexStr(r"^啸谷长风$", raw="啸谷长风"),
        Language.EN: RegexStr(flex_ws(r"^Sierra Gale$"), raw="Sierra Gale"),
    },
    I18nText.CelestialLight: {
        Language.ZH: RegexStr(r"^浮星祛暗$", raw="浮星祛暗"),
        Language.EN: RegexStr(flex_ws(r"^Celestial Light$"), raw="Celestial Light"),
    },
    I18nText.HavocEclipse: {
        Language.ZH: RegexStr(r"^沉日劫明$", raw="沉日劫明"),
        Language.EN: RegexStr(flex_ws(r"^Havoc Eclipse$"), raw="Havoc Eclipse"),
    },
    I18nText.RejuvenatingGlow: {
        Language.ZH: RegexStr(r"^隐世回光$", raw="隐世回光"),
        Language.EN: RegexStr(flex_ws(r"^Rejuvenating Glow$"), raw="Rejuvenating Glow"),
    },
    I18nText.MoonlitClouds: {
        Language.ZH: RegexStr(r"^轻云出月$", raw="轻云出月"),
        Language.EN: RegexStr(flex_ws(r"^Moonlit Clouds$"), raw="Moonlit Clouds"),
    },
    I18nText.LingeringTunes: {
        Language.ZH: RegexStr(r"^不绝余音$", raw="不绝余音"),
        Language.EN: RegexStr(flex_ws(r"^Lingering Tunes$"), raw="Lingering Tunes"),
    },
    I18nText.FrostyResolve: {
        Language.ZH: RegexStr(r"^凌冽决断之心$", raw="凌冽决断之心"),
        Language.EN: RegexStr(flex_ws(r"^Frosty Resolve$"), raw="Frosty Resolve"),
    },
    I18nText.EternalRadiance: {
        Language.ZH: RegexStr(r"^此间永驻之光$", raw="此间永驻之光"),
        Language.EN: RegexStr(flex_ws(r"^Eternal Radiance$"), raw="Eternal Radiance"),
    },
    I18nText.MidnightVeil: {
        Language.ZH: RegexStr(r"^幽夜隐匿之帷$", raw="幽夜隐匿之帷"),
        Language.EN: RegexStr(flex_ws(r"^Midnight Veil$"), raw="Midnight Veil"),
    },
    I18nText.EmpyreanAnthem: {
        Language.ZH: RegexStr(r"^高天共奏之曲$", raw="高天共奏之曲"),
        Language.EN: RegexStr(flex_ws(r"^Empyrean Anthem$"), raw="Empyrean Anthem"),
    },
    I18nText.TidebreakingCourage: {
        Language.ZH: RegexStr(r"^无惧浪涛之勇$", raw="无惧浪涛之勇"),
        Language.EN: RegexStr(flex_ws(r"^Tidebreaking Courage$"), raw="Tidebreaking Courage"),
    },
    I18nText.GustsOfWelkin: {
        Language.ZH: RegexStr(r"^流云逝尽之空$", raw="流云逝尽之空"),
        Language.EN: RegexStr(flex_ws(r"^Gusts of Welkin$"), raw="Gusts of Welkin"),
    },
    I18nText.WindwardPilgrimage: {
        Language.ZH: RegexStr(r"^愿戴荣光之旅$", raw="愿戴荣光之旅"),
        Language.EN: RegexStr(flex_ws(r"^Windward Pilgrimage$"), raw="Windward Pilgrimage"),
    },
    I18nText.FlamingClawprint: {
        Language.ZH: RegexStr(r"^奔狼燎原之焰$", raw="奔狼燎原之焰"),
        Language.EN: RegexStr(flex_ws(r"^Flaming Clawprint$"), raw="Flaming Clawprint"),
    },
    I18nText.DreamOfTheLost: {
        Language.ZH: RegexStr(r"^失序彼岸之梦$", raw="失序彼岸之梦"),
        Language.EN: RegexStr(flex_ws(r"^Dream of the Lost$"), raw="Dream of the Lost"),
    },
    I18nText.CrownOfValor: {
        Language.ZH: RegexStr(r"^荣斗铸锋之冠$", raw="荣斗铸锋之冠"),
        Language.EN: RegexStr(flex_ws(r"^Crown of Valor$"), raw="Crown of Valor"),
    },
    I18nText.LawOfHarmony: {
        Language.ZH: RegexStr(r"^息界同调之律$", raw="息界同调之律"),
        Language.EN: RegexStr(flex_ws(r"^Law of Harmony$"), raw="Law of Harmony"),
    },
    I18nText.FlamewingsShadow: {
        Language.ZH: RegexStr(r"^焚羽猎魔之影$", raw="焚羽猎魔之影"),
        Language.EN: RegexStr(flex_ws(r"^Flamewing's Shadow$"), raw="Flamewing's Shadow"),
    },
    I18nText.ThreadOfSeveredFate: {
        Language.ZH: RegexStr(r"^命理崩毁之弦$", raw="命理崩毁之弦"),
        Language.EN: RegexStr(flex_ws(r"^Thread of Severed Fate$"), raw="Thread of Severed Fate"),
    },
    I18nText.PactOfNeonlightLeap: {
        Language.ZH: RegexStr(r"^逆光跃彩之约$", raw="逆光跃彩之约"),
        Language.EN: RegexStr(flex_ws(r"^Pact of Neonlight Leap$"), raw="Pact of Neonlight Leap"),
    },
    I18nText.HaloOfStarryRadiance: {
        Language.ZH: RegexStr(r"^星构寻辉之环$", raw="星构寻辉之环"),
        Language.EN: RegexStr(flex_ws(r"^Halo of Starry Radiance$"), raw="Halo of Starry Radiance"),
    },
    I18nText.RiteOfGildedRevelation: {
        Language.ZH: RegexStr(r"^流金溯真之式$", raw="流金溯真之式"),
        Language.EN: RegexStr(flex_ws(r"^Rite of Gilded Revelation$"), raw="Rite of Gilded Revelation"),
    },
    I18nText.TrailblazingStar: {
        Language.ZH: RegexStr(r"^长路启航之星$", raw="长路启航之星"),
        Language.EN: RegexStr(flex_ws(r"^Trailblazing Star$"), raw="Trailblazing Star"),
    },
    I18nText.ChromaticFoam: {
        Language.ZH: RegexStr(r"^斑驳粉饰之沫$", raw="斑驳粉饰之沫"),
        Language.EN: RegexStr(flex_ws(r"^Chromatic Foam$"), raw="Chromatic Foam"),
    },
    I18nText.SoundOfTrueName: {
        Language.ZH: RegexStr(r"^听唤语义之愿$", raw="听唤语义之愿"),
        Language.EN: RegexStr(flex_ws(r"^Sound of True Name$"), raw="Sound of True Name"),
    },
    I18nText.WishesOfQuietSnowfall: {
        Language.ZH: RegexStr(r"^雪落无声之愿$", raw="雪落无声之愿"),
        Language.EN: RegexStr(flex_ws(r"^Wishes of Quiet Snowfall$"), raw="Wishes of Quiet Snowfall"),
    },
    I18nText.ReelOfSplicedMemories: {
        Language.ZH: RegexStr(r"^剪心辑梦之影$", raw="剪心辑梦之影"),
        Language.EN: RegexStr(flex_ws(r"^Reel of Spliced Memories$"), raw="Reel of Spliced Memories"),
    },
    I18nText.ShadowOfShatteredDreams: {
        Language.ZH: RegexStr(r"^碎梦亡鬼之魇$", raw="碎梦亡鬼之魇"),
        Language.EN: RegexStr(flex_ws(r"^Shadow of Shattered Dreams$"), raw="Shadow of Shattered Dreams"),
    },
    I18nText.SongOfFeatheredTrace: {
        Language.ZH: RegexStr(r"^羽落空尘之歌$", raw="羽落空尘之歌"),
        Language.EN: RegexStr(flex_ws(r"^Song of Feathered Trace$"), raw="Song of Feathered Trace"),
    },
    I18nText.HeartOfEvilsPurge: {
        Language.ZH: RegexStr(r"^清邪荡煞之心$", raw="清邪荡煞之心"),
        Language.EN: RegexStr(flex_ws(r"^Heart of Evil.?s Purge$"), raw="Heart of Evil's Purge"),
    },
    I18nText.LampOfNetherRoad: {
        Language.ZH: RegexStr(r"^冥途夜行之灯$", raw="冥途夜行之灯"),
        Language.EN: RegexStr(flex_ws(r"^Lamp of Nether Road$"), raw="Lamp of Nether Road"),
    },
    I18nText.HeartOfSwornVigil: {
        Language.ZH: RegexStr(r"^衔梦照世之心$", raw="衔梦照世之心"),
        Language.EN: RegexStr(flex_ws(r"^Heart of Sworn Vigil$"), raw="Heart of Sworn Vigil"),
    },
    I18nText.FlashOfElectricReflection: {
        Language.ZH: RegexStr(r"^镜影流电之瞬$", raw="镜影流电之瞬"),
        Language.EN: RegexStr(flex_ws(r"^Flash of Electric Reflection$"), raw="Flash of Electric Reflection"),
    },
    I18nText.FlowerOfTingedYearning: {
        Language.ZH: RegexStr(r"^茜染怀想之花$", raw="茜染怀想之花"),
        Language.EN: RegexStr(flex_ws(r"^Flower of Tinged Yearning$"), raw="Flower of Tinged Yearning"),
    },
    I18nText.ThornsOfAmbition: {
        Language.ZH: RegexStr(r"^血棘权欲之路$", raw="血棘权欲之路"),
        Language.EN: RegexStr(flex_ws(r"^Thorns of Ambition$"), raw="Thorns of Ambition"),
    },
    I18nText.VowForTomorrow: {
        Language.ZH: RegexStr(r"^心怀明日之誓$", raw="心怀明日之誓"),
        Language.EN: RegexStr(flex_ws(r"^Vow for Tomorrow$"), raw="Vow for Tomorrow"),
    },

    # ------- Login -------
    I18nText.Bulletin: {
        Language.ZH: RegexStr(r"^公告$", raw="公告"),
        Language.EN: RegexStr(flex_ws(r"^Bulletin$"), raw="Bulletin"),
    },
    I18nText.Tools: {
        Language.ZH: RegexStr(r"^工具$", raw="工具"),
        Language.EN: RegexStr(flex_ws(r"^Tools$"), raw="Tools"),
    },
    I18nText.Account: {
        Language.ZH: RegexStr(r"^账号$", raw="账号"),
        Language.EN: RegexStr(flex_ws(r"^Account$"), raw="Account"),
    },
    I18nText.Settings: {
        Language.ZH: RegexStr(r"^设置$", raw="设置"),
        Language.EN: RegexStr(flex_ws(r"^Settings$"), raw="Settings"),
    },
    # 已登录账号
    I18nText.TapToLandInSolaris3: {
        Language.ZH: RegexStr(r"^点击连接$", raw="点击连接"),
        Language.EN: RegexStr(flex_ws(r"^Tap to land in Solaris.?3$"), raw="Tap to land in Solaris-3"),
    },
    # 未登录账号（可能有手机号登录弹窗）
    I18nText.Login: {
        Language.ZH: RegexStr(r"^登入$", raw="登入"),
        Language.EN: RegexStr(flex_ws(r"^Login$"), raw="Login"),
    },
    # 手机号、邮箱登录弹窗
    I18nText.ClientLogin: {
        Language.ZH: RegexStr(r"^登录$", raw="登录"),
        Language.EN: RegexStr(r"^Login$", raw="Login"),
    },

    # ------- Map -------
    I18nText.FastTravel: {
        Language.ZH: RegexStr(r"^快速旅行$", raw="快速旅行"),
        Language.EN: RegexStr(flex_ws(r"^Fast Travel$"), raw="Fast Travel"),
    },
    I18nText.EnableNavigation: {
        Language.ZH: RegexStr(r"^.?导航追踪$", raw="导航追踪"),
        Language.EN: RegexStr(flex_ws(r"^.?Enable Navigation$"), raw="Enable Navigation"),
    },
    I18nText.Track: {
        Language.ZH: RegexStr(r"^追踪$", raw="追踪"),
        Language.EN: RegexStr(flex_ws(r"^Track$"), raw="Track"),
    },
    I18nText.SwitchMap: {
        Language.ZH: RegexStr(r"^切换地图$", raw="切换地图"),
        Language.EN: RegexStr(flex_ws(r"^Switch Map$"), raw="Switch Map"),
    },
    I18nText.Huanglong: {
        Language.ZH: RegexStr(r"^.?珑$", raw="瑝珑"),
        Language.EN: RegexStr(flex_ws(r"^Huanglong$"), raw="Huanglong"),
    },
    I18nText.Jinzhou: {
        Language.ZH: RegexStr(r"^今州$", raw="今州"),
        Language.EN: RegexStr(flex_ws(r"^Jinzhou$"), raw="Jinzhou"),
    },
    I18nText.JinzhouCity: {
        Language.ZH: RegexStr(r"^今州城$", raw="今州城"),
        Language.EN: RegexStr(flex_ws(r"^Jinzhou$"), raw="Jinzhou"),
    },
    I18nText.Mengzhou: {
        Language.ZH: RegexStr(r"^梦州$", raw="梦州"),
        Language.EN: RegexStr(flex_ws(r"^Mengzhou$"), raw="Mengzhou"),
    },
    I18nText.TheBlackShores: {
        Language.ZH: RegexStr(r"^黑海岸$", raw="黑海岸"),
        Language.EN: RegexStr(flex_ws(r"^The Black Shores$"), raw="The Black Shores"),
    },
    I18nText.Rinascita: {
        Language.ZH: RegexStr(r"^黎那汐塔$", raw="黎那汐塔"),
        Language.EN: RegexStr(flex_ws(r"^Rinascita$"), raw="Rinascita"),
    },
    I18nText.RoyaFrostlands: {
        Language.ZH: RegexStr(r"^罗伊冰原$", raw="罗伊冰原"),
        Language.EN: RegexStr(flex_ws(r"^Roya Frostlands$"), raw="Roya Frostlands"),
    },
    I18nText.LahaiRoi: {
        Language.ZH: RegexStr(r"^拉海洛$", raw="拉海洛"),
        Language.EN: RegexStr(flex_ws(r"^Lahai.*?Roi$"), raw="Lahai-Roi"),
    },
    I18nText.NewFederation: {
        Language.ZH: RegexStr(r"^新联邦$", raw="新联邦"),
        Language.EN: RegexStr(flex_ws(r"^New Federation$"), raw="New Federation"),
    },

    # ------- Notice -------
    I18nText.Notice: {
        Language.ZH: RegexStr(r"^提示$", raw="提示"),
        Language.EN: RegexStr(flex_ws(r"^Notice$"), raw="Notice"),
    },
    I18nText.Note: {
        Language.ZH: RegexStr(r"^提示$", raw="提示"),
        Language.EN: RegexStr(flex_ws(r"^Note$"), raw="Note"),
    },
    I18nText.Confirm: {
        Language.ZH: RegexStr(r"^确认$", raw="确认"),
        Language.EN: RegexStr(flex_ws(r"^Confirm$"), raw="Confirm"),
    },
    I18nText.Restart: {
        Language.ZH: RegexStr(r"^.{0,2}重新挑战$", raw="重新挑战"),
        Language.EN: RegexStr(flex_ws(r"^.{0,2}Restart$"), raw="Restart"),
    },
    I18nText.BlitzMode: {
        Language.ZH: RegexStr(r"^连续挑战模式$", raw="连续挑战模式"),
        Language.EN: RegexStr(flex_ws(r"^Blitz Mode$"), raw="Blitz Mode"),
    },
    I18nText.LeaveNow: {
        Language.ZH: RegexStr(r"^确认离开.?$", raw="确认离开"),
        Language.EN: RegexStr(flex_ws(r"^Leave now.?$"), raw="Leave now?"),
    },
    I18nText.Exit: {
        Language.ZH: RegexStr(r"^离开$", raw="离开"),
        Language.EN: RegexStr(flex_ws(r"^Exit$"), raw="Exit"),
    },
    I18nText.Cancel: {
        Language.ZH: RegexStr(r"^取消$", raw="取消"),
        Language.EN: RegexStr(flex_ws(r"^Cancel$"), raw="Cancel"),
    },
    I18nText.CollectSupplies: {
        Language.ZH: RegexStr(r"^收取物资$", raw="收取物资"),
        Language.EN: RegexStr(flex_ws(r"^Collect Supplies$"), raw="Collect Supplies"),
    },
    I18nText.ItemsObtained: {
        Language.ZH: RegexStr(r"^获得$", raw="获得"),
        Language.EN: RegexStr(flex_ws(r"^Items Obtained$"), raw="Items Obtained"),
    },
    I18nText.TapTheBlankAreaToClose: {
        Language.ZH: RegexStr(r"^点击(任意)?空白(区域|处)关闭$", raw="点击空白处关闭"),
        Language.EN: RegexStr(flex_ws(r"^Tap (the blank area|anywhere) to close$"), raw="Tap the blank area to close"),
    },
    I18nText.TapTheBlankAreaToContinue: {
        Language.ZH: RegexStr(r"^点(击)?空白(区域|处)(可)?继续$", raw="点击空白处继续"),
        Language.EN: RegexStr(flex_ws(r"^Tap (on )?the blank area to continue$"), raw="Tap the blank area to continue"),
    },
    I18nText.SelectARevivalItem: {
        Language.ZH: RegexStr(r"^选择复苏物品$", raw="选择复苏物品"),
        Language.EN: RegexStr(flex_ws(r"^Select a Revival Item$"), raw="Select a Revival Item"),
    },
    I18nText.DoNotShowAgain: {
        Language.ZH: RegexStr(r"^本次登录不再提示$", raw="本次登录不再提示"),
        Language.EN: RegexStr(flex_ws(r"^Do not show again$"), raw="Do not show again"),
    },
    I18nText.LuniteSubscriptionReward: {
        Language.ZH: RegexStr(r"点击领取今日月相观测卡奖励", raw="点击领取今日月相观测卡奖励"),
        Language.EN: RegexStr(
            flex_ws(r"Tap to claim today|Lunite Subscription reward"),
            raw="Tap to claim today's LuniteSubscription reward"
        )
    },
    I18nText.Defeated: {
        Language.ZH: RegexStr(r"^失去意识$", raw="失去意识"),
        Language.EN: RegexStr(flex_ws(r"^Defeated$"), raw="Defeated"),
    },
    I18nText.Revive: {
        Language.ZH: RegexStr(r"^复苏$", raw="复苏"),
        Language.EN: RegexStr(flex_ws(r"^Revive$"), raw="Revive"),
    },
    I18nText.ReplenishWaveplate: {
        Language.ZH: RegexStr(r"^补充结晶波片$", raw="补充结晶波片"),
        Language.EN: RegexStr(flex_ws(r"^Replenish Waveplate$"), raw="Replenish Waveplate"),
    },
    # 全局提示
    I18nText.InternetDisconnecting: {
        Language.ZH: RegexStr(r"^连接已断开$", raw="连接已断开"),
        Language.EN: RegexStr(flex_ws(r"^Internet Disconnecting$"), raw="Internet Disconnecting"),
    },
    I18nText.PatchingCompletePleaseRestartTheGame: {
        Language.ZH: RegexStr(r"^更新完成.*?请重新启动游戏", raw="更新完成，请重新启动游戏。"),
        Language.EN: RegexStr(
            flex_ws(r"^Patching complete.*?Please restart the game"),
            raw="Patching complete. Please restart the game."
        ),
    },
    I18nText.PatchingCompleteTheGameIsRestarting: {
        Language.ZH: RegexStr(r"^更新完成.*?游戏即将重启", raw="更新完成，游戏即将重启。"),
        Language.EN: RegexStr(
            flex_ws(r"^Patching complete. The game is restarting"),
            raw="Patching complete. The game is restarting."
        ),
    },
    I18nText.DevicesDriverIsOutdated: {
        Language.ZH: RegexStr(r"^检测到设备显卡驱动版本过旧", raw="检测到设备显卡驱动版本过旧"),
        Language.EN: RegexStr(
            flex_ws(r"^Your device.?s driver is outdated"),
            raw="Your device's driver is outdated"
        ),
    },
    I18nText.RequestTimedOut: {
        Language.ZH: RegexStr(r"^网络请求超时.*?无法连接服务器", raw="网络请求超时，无法连接服务器，请稍后再尝试。"),
        Language.EN: RegexStr(
            flex_ws(r"^Request timed out.*?Failed to"),
            raw="Request timed out. Failed to connect to the server. Please try again later."
        ),
    },
    I18nText.ConnectionErrorReconnecting: {
        Language.ZH: RegexStr(r"^网络异常.*?正在重新", raw="网络异常, 正在重新连接中"),
        Language.EN: RegexStr(
            flex_ws(r"^Connection error.*?Rec"),
            raw="Connection error. Reconnecting"
        ),
    },
    I18nText.StarpathsIntertwined: {
        Language.ZH: RegexStr(r"^长迹伴行$", raw="长迹伴行"),
        Language.EN: RegexStr(flex_ws(r"^Starpaths Intertwined$"), raw="Starpaths Intertwined"),
    },
    I18nText.ClaimStarpathGift: {
        Language.ZH: RegexStr(r"^领取伴行赠礼$", raw="领取伴行赠礼"),
        Language.EN: RegexStr(flex_ws(r"^Claim Starpath Gift$"), raw="Claim Starpath Gift"),
    },
    I18nText.PleaseDontForgetToTakeABreak: {
        Language.ZH: RegexStr(r"您的游玩时长|请注意休息", raw="您的游玩时长已经达到3小时，请注意休息"),
        Language.EN: RegexStr(
            flex_ws(r"You have been playing|forget to take a break"),
            raw="You have been playing for 3 hours. Please don't forget to take a break."
        ),
    },
    I18nText.AreYouSureYouWantToProceed: {
        Language.ZH: RegexStr(r"^完整观看剧情", raw="完整观看剧情更有助于了解故事发展，是否确认跳过"),
        Language.EN: RegexStr(
            flex_ws(r"^Story Skip may hinder"),
            raw="Story Skip may hinder your understanding of the story's progression. Are you sure you want to proceed?"
        ),
    },
    I18nText.Summary: {
        Language.ZH: RegexStr(r"^剧情梗概$", raw="剧情梗概"),
        Language.EN: RegexStr(flex_ws(r"^Summary$"), raw="Summary"),
    },
    I18nText.SummarySkip: {
        Language.ZH: RegexStr(r"^跳过剧情$", raw="跳过剧情"),
        Language.EN: RegexStr(flex_ws(r"^Skip$"), raw="Skip"),
    },
    I18nText.SummaryResume: {
        Language.ZH: RegexStr(r"^继续观看$", raw="继续观看"),
        Language.EN: RegexStr(flex_ws(r"^Resume$"), raw="Resume"),
    },

    # ------- Dialogue -------
    I18nText.Absorb: {
        Language.ZH: RegexStr(r"^.{0,1}吸收$", raw="吸收"),
        Language.EN: RegexStr(flex_ws(r"^.{0,1}Absorb$"), raw="Absorb"),
    },
    I18nText.ClaimRewards: {
        Language.ZH: RegexStr(r"^.{0,2}领取奖励$", raw="领取奖励"),
        Language.EN: RegexStr(flex_ws(r"^.{0,2}Claim Rewards$"), raw="Claim Rewards"),
    },
    I18nText.ChallengeAgain: {
        Language.ZH: RegexStr(r"^.{0,2}重新挑战$", raw="重新挑战"),
        Language.EN: RegexStr(flex_ws(r"^.{0,2}Challenge Again$"), raw="Challenge Again"),
    },

    # ------- Terminal -------
    I18nText.Terminal: {
        Language.ZH: RegexStr(r"^终端$", raw="终端"),
        Language.EN: RegexStr(flex_ws(r"^Terminal$"), raw="Terminal"),
    },
    I18nText.Birthday: {
        Language.ZH: RegexStr(r"^生日$", raw="生日"),
        Language.EN: RegexStr(flex_ws(r"^Birthday$"), raw="Birthday"),
    },
    I18nText.SOL3Phase: {
        Language.ZH: RegexStr(r"^索拉等级$", raw="索拉等级"),
        Language.EN: RegexStr(flex_ws(r"^SOL3 Phase$"), raw="SOL3 Phase"),
    },
    I18nText.UnionLevel: {
        Language.ZH: RegexStr(r"^联觉等级$", raw="联觉等级"),
        Language.EN: RegexStr(flex_ws(r"^Union Level$"), raw="Union Level"),
    },
    I18nText.UnionEXP: {
        Language.ZH: RegexStr(r"^联觉经验$", raw="联觉经验"),
        Language.EN: RegexStr(flex_ws(r"^Union EXP$"), raw="Union EXP"),
    },
    I18nText.Events: {
        Language.ZH: RegexStr(r"^活动$", raw="活动"),
        Language.EN: RegexStr(flex_ws(r"^Events$"), raw="Events"),
    },
    I18nText.TerminalPioneerPodcast: {
        Language.ZH: RegexStr(r"^先约电台$", raw="先约电台"),
        # 特殊，太长文字换行了
        Language.EN: RegexStr(flex_ws(r"^Pioneer|Podcast$"), raw="Pioneer Podcast"),
    },
    I18nText.Team: {
        Language.ZH: RegexStr(r"^编队$", raw="编队"),
        Language.EN: RegexStr(flex_ws(r"^Team$"), raw="Team"),
    },
    I18nText.DataBank: {
        Language.ZH: RegexStr(r"^数据坞$", raw="数据坞"),
        Language.EN: RegexStr(flex_ws(r"^Data Bank$"), raw="Data Bank"),
    },
    I18nText.Guidebook: {
        Language.ZH: RegexStr(r"^索拉指南$", raw="索拉指南"),
        Language.EN: RegexStr(flex_ws(r"^Guidebook$"), raw="Guidebook$"),
    },
    I18nText.Map: {
        Language.ZH: RegexStr(r"^地图$", raw="地图"),
        Language.EN: RegexStr(flex_ws(r"^Map$"), raw="Map"),
    },
    I18nText.Mail: {
        Language.ZH: RegexStr(r"^邮件$", raw="邮件"),
        Language.EN: RegexStr(flex_ws(r"^Mail$"), raw="Mail"),
    },

    # ------- Pioneer Podcast -------
    I18nText.PioneerPodcast: {
        Language.ZH: RegexStr(r"^先约电台$", raw="先约电台"),
        Language.EN: RegexStr(flex_ws(r"^Pioneer Podcast$"), raw="Pioneer Podcast"),
    },
    I18nText.PioneerPodcastUnavailable: {
        Language.ZH: RegexStr(r"先约电台.*?暂未开播", raw="当前先约电台各频道暂未开播"),
        Language.EN: RegexStr(
            flex_ws(r"Pioneer Podcast.*?unavailable"),
            raw="All channels on the Pioneer Podcast are currently unavailable"),
    },
    I18nText.MaxLevelReached: {
        Language.ZH: RegexStr(r"^已满级$", raw="已满级"),
        Language.EN: RegexStr(flex_ws(r"^Max Level Reached$"), raw="Max Level Reached"),
    },
    I18nText.PodcastTasks: {
        Language.ZH: RegexStr(r"^电台任务$", raw="电台任务"),
        Language.EN: RegexStr(flex_ws(r"^Podcast Tasks$"), raw="Podcast Tasks"),
    },
    I18nText.PioneerPodcastClaimAll: {
        Language.ZH: RegexStr(r"键领取$", raw="一键领取"),
        Language.EN: RegexStr(flex_ws(r"Claim All$"), raw="Claim All"),
    },
    I18nText.PioneerPodcastConfirm: {
        Language.ZH: RegexStr(r"^确定$", raw="确定"),
        Language.EN: RegexStr(flex_ws(r"Confirm$"), raw="Confirm"),
    },

    # ------- Data Bank -------
    I18nText.DataBankInfo: {
        Language.ZH: RegexStr(r"^数据坞信息$", raw="数据坞信息"),
        Language.EN: RegexStr(flex_ws(r"^Data Bank Info$"), raw="Data Bank Info"),
    },
    I18nText.DataMerge: {
        Language.ZH: RegexStr(r"数据融合$", raw="数据融合"),
        Language.EN: RegexStr(flex_ws(r"Data Merge$"), raw="Data Merge"),
    },
    I18nText.TargetedMerge: {
        Language.ZH: RegexStr(r"^定向融合$", raw="定向融合"),
        Language.EN: RegexStr(flex_ws(r"^Targeted Merge$"), raw="Targeted Merge"),
    },
    I18nText.StandardMerge: {
        Language.ZH: RegexStr(r"^标准融合$", raw="标准融合"),
        Language.EN: RegexStr(flex_ws(r"^Standard Merge$"), raw="Standard Merge"),
    },
    I18nText.PleaseSelectAtLeast5Echoes: {
        Language.ZH: RegexStr(r"请至少放入", raw="请至少放入", desc="请至少放入5个声骸"),
        Language.EN: RegexStr(
            flex_ws(r"Please select at least"),
            raw="Please select at least",
            desc="Please select at least 5 Echoes"
        ),
    },
    I18nText.DataMergeCount: {
        Language.ZH: RegexStr(r"^数据融合次数", raw="数据融合次数"),
        Language.EN: RegexStr(flex_ws(r"^Data Merge Count"), raw="Data Merge Count"),
    },
    I18nText.DataMergeSelectAll: {
        Language.ZH: RegexStr(r"^全选", raw="全选"),
        Language.EN: RegexStr(flex_ws(r"^Select All"), raw="Select All"),
    },
    I18nText.DataMergeNewEcho: {
        Language.ZH: RegexStr(r"^获得声骸$", raw="获得声骸"),
        Language.EN: RegexStr(flex_ws(r"^New Echo$"), raw="New Echo"),
    },

    # ------- Guidebook -------
    I18nText.Activity: {
        Language.ZH: RegexStr(r"^.{0,3}活跃行迹$", raw="活跃行迹"),
        Language.EN: RegexStr(flex_ws(r"^.{0,3}Activity$"), raw="Activity"),
    },
    I18nText.MaterialCollection: {
        Language.ZH: RegexStr(r"^.{0,2}素材获取$", raw="素材获取"),
        Language.EN: RegexStr(flex_ws(r"^.{0,2}Material Collection$"), raw="Material Collection"),
    },
    I18nText.RecurringChallenges: {
        Language.ZH: RegexStr(r"^.{0,2}周期挑战$", raw="周期挑战"),
        Language.EN: RegexStr(flex_ws(r"^.{0,2}Recurring Challenges$"), raw="Recurring Challenges"),
    },
    I18nText.PathOfGrowth: {
        Language.ZH: RegexStr(r"^.{0,2}强者之路$", raw="强者之路"),
        Language.EN: RegexStr(flex_ws(r"^.{0,2}Path of Growth$"), raw="Path of Growth"),
    },
    I18nText.EnemyTracing: {
        Language.ZH: RegexStr(r"^.{0,2}敌迹探寻$", raw="敌迹探寻"),
        Language.EN: RegexStr(flex_ws(r"^.{0,2}Enemy Tracing$"), raw="Enemy Tracing"),
    },
    I18nText.Milestones: {
        Language.ZH: RegexStr(r"^.{0,2}漂泊日志$", raw="漂泊日志"),
        Language.EN: RegexStr(flex_ws(r"^.{0,2}Milestones$"), raw="Milestones"),
    },

    ## ------- Guidebook Common -------
    I18nText.CannotPerformThisActionDuringBattle: {
        Language.ZH: RegexStr(r"战斗中无法进行该操作", raw="提示：战斗中无法进行该操作"),
        Language.EN: RegexStr(
            flex_ws(r"Cannot perform this action during battle"),
            raw="Cannot perform this action during battle",
        ),
    },
    I18nText.CannotAdjustTheTeamLineupInTheCurrentState: {
        Language.ZH: RegexStr(r"当前状态无法进行编队", raw="当前状态无法进行编队"),
        Language.EN: RegexStr(
            flex_ws(r"Cannot adjust the team lineup in the current state"),
            raw="Cannot adjust the team lineup in the current state",
        ),
    },
    I18nText.DoubleDropChancesToday: {
        Language.ZH: RegexStr(
            flex_ws(r"^今日剩余双倍奖励次数"),
            raw="今日剩余双倍奖励次数",
            desc="今日剩余双倍奖励次数: 3/3"
        ),
        Language.EN: RegexStr(
            flex_ws(r"^Double Drop Chances Today"),
            raw="Double Drop Chances Today",
            desc="Double Drop Chances Today: 3/3"
        ),
    },
    # 索拉指南内用到的地区
    I18nText.GuidebookNewFederation: {
        Language.ZH: RegexStr(r"^新联邦$", raw="新联邦"),
        Language.EN: RegexStr(flex_ws(r"^New Federation$"), raw="New Federation"),
    },
    I18nText.GuidebookMengzhou: {
        Language.ZH: RegexStr(r"梦州", raw="梦州", desc="瑝珑·梦州"),
        Language.EN: RegexStr(flex_ws(r"Mengzhou"), raw="Mengzhou", desc="Huanglong: Mengzhou"),
    },
    I18nText.GuidebookLahaiRoi: {
        Language.ZH: RegexStr(r"拉海洛", raw="拉海洛", desc="索拉里斯之极·拉海洛"),
        Language.EN: RegexStr(flex_ws(r"Lahai.?Roi"), raw="Lahai-Roi", desc="Solaris's Pole: Lahai-Roi"),
    },
    I18nText.GuidebookRinascita: {
        Language.ZH: RegexStr(r"黎那汐塔", raw="黎那汐塔", desc="黎那汐塔"),
        Language.EN: RegexStr(flex_ws(r"Rinascita"), raw="Rinascita", desc="Rinascita"),
    },
    I18nText.GuidebookTheBlackShores: {
        Language.ZH: RegexStr(r"^黑海岸$", raw="黑海岸"),
        Language.EN: RegexStr(flex_ws(r"^The Black Shores$"), raw=r"The Black Shores"),
    },
    I18nText.GuidebookJinzhou: {
        Language.ZH: RegexStr(r"今州", raw="今州", desc="瑝珑·今州"),
        Language.EN: RegexStr(flex_ws(r"Jinzhou"), raw="Jinzhou", desc="Huanglong: Jinzhou"),
    },

    ## ------- Guidebook Activity -------
    I18nText.ActivityDaily: {
        Language.ZH: RegexStr(r"^活跃度$", raw="活跃度"),
        Language.EN: RegexStr(flex_ws(r"^Daily$"), raw="Daily"),
    },
    I18nText.ActivityWeekly: {
        Language.ZH: RegexStr(r"^周度游历$", raw="周度游历"),
        Language.EN: RegexStr(flex_ws(r"^Weekly$"), raw="Weekly"),
    },
    I18nText.ActivityPts: {
        Language.ZH: RegexStr(r"^活跃度$", raw="活跃度"),
        Language.EN: RegexStr(flex_ws(r"^Activity Pts$"), raw="Activity Pts"),
    },
    I18nText.WeeklyActivityPts: {
        Language.ZH: RegexStr(r"^游历值$", raw="游历值"),
        Language.EN: RegexStr(flex_ws(r"^Weekly Activity Pts$"), raw="Weekly Activity Pts"),
    },
    I18nText.ActivityClaim: {
        Language.ZH: RegexStr(r"^领取$", raw="领取"),
        Language.EN: RegexStr(flex_ws(r"^Claim$"), raw="Claim"),
    },

    ## ------- Guidebook MaterialCollection -------
    # 产出武器及技能材料
    I18nText.ForgeryChallenge: {
        Language.ZH: RegexStr(r"^凝素领域$", raw="凝素领域"),
        Language.EN: RegexStr(flex_ws(r"^Forgery Challenge$"), raw="Forgery Challenge"),
    },
    # 产出经验材料
    I18nText.SimulationChallenge: {
        Language.ZH: RegexStr(r"^模拟领域$", raw="模拟领域"),
        Language.EN: RegexStr(flex_ws(r"^Simulation Challenge$"), raw="Simulation Challenge"),
    },
    # 产出共鸣者突破材料
    I18nText.BossChallenge: {
        Language.ZH: RegexStr(r"^讨伐强敌$", raw="讨伐强敌"),
        Language.EN: RegexStr(flex_ws(r"^Boss Challenge$"), raw="Boss Challenge"),
    },
    # 产出声骸材料
    I18nText.TacetSuppression: {
        Language.ZH: RegexStr(r"^无音清剿$", raw="无音清剿"),
        Language.EN: RegexStr(flex_ws(r"^Tacet Suppression$"), raw="Tacet Suppression"),
    },
    # 产出高级技能材料
    I18nText.WeeklyChallenge: {
        Language.ZH: RegexStr(r"^战歌重奏$", raw="战歌重奏"),
        Language.EN: RegexStr(flex_ws(r"^Weekly Challenge$"), raw="Weekly Challenge"),
    },
    # 产出梦魇声骸
    I18nText.NightmarePurification: {
        Language.ZH: RegexStr(r"^梦.?.?除$", raw="梦魇祓除"),
        Language.EN: RegexStr(flex_ws(r"^Nightmare Purification$"), raw="Nightmare Purification"),
    },
    I18nText.NightmaresEchoes: {
        Language.ZH: RegexStr(r"^产出梦.?声.?$", raw="产出梦魇声骸"),
        Language.ZH_TW: RegexStr(r"^產出夢.?聲.?$", raw="產出夢魘聲骸"),
        Language.EN: RegexStr(flex_ws(r"^Nightmares Echoes$"), raw="Nightmares Echoes"),
    },
    # 产出声骸套件
    I18nText.TacetDiscordNest: {
        Language.ZH: RegexStr(r"^残象聚落$", raw="残象聚落"),
        Language.EN: RegexStr(flex_ws(r"^Tacet Discord Nest$"), raw="Tacet Discord Nest"),
    },

    ### ------- Guidebook common -------
    I18nText.Go: {
        Language.ZH: RegexStr(r"^前往$", raw="前往"),
        Language.EN: RegexStr(flex_ws(r"^G[o0]$"), raw="Go"),
    },
    I18nText.Challenge: {
        Language.ZH: RegexStr(r"^直接挑战$", raw="直接挑战"),
        Language.EN: RegexStr(flex_ws(r"^Challenge$"), raw=r"Challenge"),
    },
    I18nText.DefeatTheEnemies: {
        Language.ZH: RegexStr(r"^.{0,2}击败敌人$", raw="击败敌人"),
        Language.EN: RegexStr(flex_ws(r"^.{0,2}Defeat the (enemies|enemy)$"), raw="Defeat the enemies"),
    },

    ### ------- Guidebook MaterialCollection SimulationChallenge -------
    I18nText.ResonancePotion: {
        Language.ZH: RegexStr(r"^共鸣促剂$", raw="共鸣促剂"),
        Language.ZH_TW: RegexStr(r"^共鳴促劑$", raw="共鳴促劑"),
        Language.EN: RegexStr(flex_ws(r"^Resonance Potion$"), raw=r"Resonance Potion"),
    },
    I18nText.EnergyCore: {
        Language.ZH: RegexStr(r"^能源核心$", raw="能源核心"),
        Language.ZH_TW: RegexStr(r"^能源核心$", raw="能源核心"),
        Language.EN: RegexStr(flex_ws(r"^Energy Core$"), raw=r"Energy Core"),
    },
    I18nText.ShellCredit: {
        Language.ZH: RegexStr(r"^贝币$", raw="贝币"),
        Language.ZH_TW: RegexStr(r"^貝幣$", raw="貝幣"),
        Language.EN: RegexStr(flex_ws(r"^Shell Credit$"), raw=r"Shell Credit"),
    },
    # 副本描述
    I18nText.ResonatorExp: {
        Language.ZH: RegexStr(r"^共鸣者经验$", raw="共鸣者经验"),
        Language.ZH_TW: RegexStr(r"^共鳴者經驗$", raw="共鳴者經驗"),
        Language.EN: RegexStr(flex_ws(r"^Resonator EXP$"), raw=r"Resonator EXP"),
    },
    I18nText.WeaponExp: {
        Language.ZH: RegexStr(r"^武器经验$", raw="武器经验"),
        Language.ZH_TW: RegexStr(r"^武器經驗$", raw="武器經驗"),
        Language.EN: RegexStr(flex_ws(r"^Weapon EXP$"), raw=r"Weapon EXP"),
    },
    # 副本内文本
    I18nText.SimulationChallengeComplete: {
        Language.ZH: RegexStr(r"^挑战成功$", raw="挑战成功"),
        Language.EN: RegexStr(flex_ws(r"^Challenge Complete$"), raw=r"Challenge Complete"),
    },
    I18nText.SimulationChallengeFailed: {
        Language.ZH: RegexStr(r"^挑战失败$", raw="挑战失败"),
        Language.EN: RegexStr(flex_ws(r"^Challenge Failed$"), raw=r"Challenge Failed"),
    },
    I18nText.SimulationClaim: {
        Language.ZH: RegexStr(r"^单倍领取$", raw="单倍领取"),
        Language.EN: RegexStr(flex_ws(r"^Claim$"), raw=r"Claim"),
    },
    I18nText.SimulationClaimX2: {
        Language.ZH: RegexStr(r"^双倍领取$", raw="双倍领取"),
        Language.EN: RegexStr(flex_ws(r"^Claim.?2$"), raw="Claim*2"),
    },
    I18nText.SimulationRestart: {
        Language.ZH: RegexStr(r"^重新挑战$", raw="重新挑战"),
        Language.EN: RegexStr(flex_ws(r"^Restart$"), raw="Restart"),
    },
    I18nText.SimulationExit: {
        Language.ZH: RegexStr(r"^退出副本$", raw="退出副本"),
        Language.EN: RegexStr(flex_ws(r"^Exit$"), raw="Exit"),
    },

    ### ------- Guidebook MaterialCollection ForgeryChallenge -------
    I18nText.MidnightReminiscence: {
        Language.ZH: RegexStr(r"^午夜的追忆$", raw="午夜的追忆"),
        Language.EN: RegexStr(flex_ws(r"^Midnight Reminiscence$"), raw=r"Midnight Reminiscence"),
    },
    I18nText.MidnightTempest: {
        Language.ZH: RegexStr(r"^午夜的暴雨$", raw="午夜的暴雨"),
        Language.EN: RegexStr(flex_ws(r"^Midnight Tempest$"), raw=r"Midnight Tempest"),
    },
    I18nText.MidnightPlume: {
        Language.ZH: RegexStr(r"^午夜的污羽$", raw="午夜的污羽"),
        Language.EN: RegexStr(flex_ws(r"^Midnight Plume$"), raw=r"Midnight Plume"),
    },
    I18nText.MidnightDetonation: {
        Language.ZH: RegexStr(r"^午夜的.?[燃然]$", raw="午夜的轰燃"),
        Language.EN: RegexStr(flex_ws(r"^Midnight Detonation$"), raw=r"Midnight Detonation"),
    },
    I18nText.MidnightMurmur: {
        Language.ZH: RegexStr(r"^午夜的低鸣$", raw="午夜的低鸣"),
        Language.EN: RegexStr(flex_ws(r"^Midnight Murmur$"), raw=r"Midnight Murmur"),
    },
    I18nText.WingfallChasm: {
        Language.ZH: RegexStr(r"^.?翼云渊$", raw="陨翼云渊"),
        Language.EN: RegexStr(flex_ws(r"^Wingfall Chasm$"), raw=r"Wingfall Chasm"),
    },
    I18nText.SilentChasm: {
        Language.ZH: RegexStr(r"^静灭云渊$", raw="静灭云渊"),
        Language.EN: RegexStr(flex_ws(r"^Silent Chasm$"), raw=r"Silent Chasm"),
    },
    I18nText.SplitChasm: {
        Language.ZH: RegexStr(r"^裂斩云渊$", raw="裂斩云渊"),
        Language.EN: RegexStr(flex_ws(r"^Split Chasm$"), raw=r"Split Chasm"),
    },
    I18nText.ErodedChasm: {
        Language.ZH: RegexStr(r"^碎蚀云渊$", raw="碎蚀云渊"),
        Language.EN: RegexStr(flex_ws(r"^Eroded Chasm$"), raw=r"Eroded Chasm"),
    },
    I18nText.AshenChasm: {
        Language.ZH: RegexStr(r"^沉熄云渊$", raw="沉熄云渊"),
        Language.EN: RegexStr(flex_ws(r"^Ashen Chasm$"), raw=r"Ashen Chasm"),
    },
    I18nText.FallenSanctum: {
        Language.ZH: RegexStr(r"^荒.?旧殿$", raw="荒萋旧殿"),
        Language.EN: RegexStr(flex_ws(r"^Fallen Sanctum$"), raw=r"Fallen Sanctum"),
    },
    I18nText.LessonInSunset: {
        Language.ZH: RegexStr(r"^残照终课$", raw="残照终课"),
        Language.EN: RegexStr(flex_ws(r"^Lesson in Sunset$"), raw=r"Lesson in Sunset"),
    },
    I18nText.StrickenSanctum: {
        Language.ZH: RegexStr(r"^灾逆旧殿$", raw="灾逆旧殿"),
        Language.EN: RegexStr(flex_ws(r"^Stricken Sanctum$"), raw=r"Stricken Sanctum"),
    },
    I18nText.LessonInVoid: {
        Language.ZH: RegexStr(r"^虚诞终课$", raw="虚诞终课"),
        Language.EN: RegexStr(flex_ws(r"^Lesson in Void$"), raw=r"Lesson in Void"),
    },
    I18nText.LessonInEmbers: {
        Language.ZH: RegexStr(r"^余.?终课$", raw="余烬终课"),
        Language.EN: RegexStr(flex_ws(r"^Lesson in Embers$"), raw=r"Lesson in Embers"),
    },
    I18nText.GardenOfSalvation: {
        Language.ZH: RegexStr(r"^赦罪庭园$", raw="赦罪庭园"),
        Language.EN: RegexStr(flex_ws(r"^Garden of Salvation$"), raw=r"Garden of Salvation"),
    },
    I18nText.AbyssOfInitiation: {
        Language.ZH: RegexStr(r"^浸礼海渊$", raw="浸礼海渊"),
        Language.EN: RegexStr(flex_ws(r"^Abyss of Initiation$"), raw=r"Abyss of Initiation"),
    },
    I18nText.GardenOfAdoration: {
        Language.ZH: RegexStr(r"^赞颂庭园$", raw="赞颂庭园"),
        Language.EN: RegexStr(flex_ws(r"^Garden of Adoration$"), raw=r"Garden of Adoration"),
    },
    I18nText.AbyssOfSacrifice: {
        Language.ZH: RegexStr(r"^祝祭海渊$", raw="祝祭海渊"),
        Language.EN: RegexStr(flex_ws(r"^Abyss of Sacrifice$"), raw=r"Abyss of Sacrifice"),
    },
    I18nText.AbyssOfConfession: {
        Language.ZH: RegexStr(r"^告解海渊$", raw="告解海渊"),
        Language.EN: RegexStr(flex_ws(r"^Abyss of Confession$"), raw=r"Abyss of Confession"),
    },
    I18nText.FlamingRemnants: {
        Language.ZH: RegexStr(r"^熔毁废都$", raw="熔毁废都"),
        Language.EN: RegexStr(flex_ws(r"^Flaming Remnants$"), raw=r"Flaming Remnants"),
    },
    I18nText.MistyForest: {
        Language.ZH: RegexStr(r"^旋雾之森$", raw="旋雾之森"),
        Language.EN: RegexStr(flex_ws(r"^Misty Forest$"), raw=r"Misty Forest"),
    },
    I18nText.ErodedRuins: {
        Language.ZH: RegexStr(r"^侵蚀废都$", raw="侵蚀废都"),
        Language.EN: RegexStr(flex_ws(r"^Eroded Ruins$"), raw=r"Eroded Ruins"),
    },
    I18nText.MoonlitGroves: {
        Language.ZH: RegexStr(r"^流月之森$", raw="流月之森"),
        Language.EN: RegexStr(flex_ws(r"^Moonlit Groves$"), raw=r"Moonlit Groves"),
    },
    I18nText.MarigoldWoods: {
        Language.ZH: RegexStr(r"^欲燃之森$", raw="欲燃之森"),
        Language.EN: RegexStr(flex_ws(r"^Marigold Woods$"), raw=r"Marigold Woods"),
    },
    # weapon
    I18nText.Sword: {
        Language.ZH: RegexStr(r"迅刀$", raw="迅刀"),
        Language.EN: RegexStr(flex_ws(r"Sword$"), raw=r"Sword"),
    },
    I18nText.Rectifier: {
        Language.ZH: RegexStr(r"音感仪$", raw="音感仪"),
        Language.EN: RegexStr(flex_ws(r"Rectifier$"), raw=r"Rectifier"),
    },
    I18nText.Broadblade: {
        Language.ZH: RegexStr(r"长刃$", raw="长刃"),
        Language.EN: RegexStr(flex_ws(r"Broadblade$"), raw=r"Broadblade"),
    },
    I18nText.Gauntlets: {
        Language.ZH: RegexStr(r"臂铠$", raw="臂铠"),
        Language.EN: RegexStr(flex_ws(r"Gauntlets$"), raw=r"Gauntlets"),
    },
    I18nText.Pistols: {
        Language.ZH: RegexStr(r"佩枪$", raw="佩枪"),
        Language.EN: RegexStr(flex_ws(r"Pistols$"), raw=r"Pistols"),
    },
    # reward
    # 奖励大类
    I18nText.Polarizer: {
        Language.ZH: RegexStr(r"偏振体$", raw="偏振体"),
        Language.EN: RegexStr(flex_ws(r"Polarizer$"), raw=r"Polarizer"),
    },
    I18nText.String: {
        Language.ZH: RegexStr(r"弦线$", raw="弦线"),
        Language.EN: RegexStr(flex_ws(r"String$"), raw=r"String"),
    },
    I18nText.CarvedCrystal: {
        Language.ZH: RegexStr(r"切削晶块$", raw="切削晶块"),
        Language.EN: RegexStr(flex_ws(r"Carved Crystal$"), raw=r"Carved Crystal"),
    },
    I18nText.WavewornShard: {
        Language.ZH: RegexStr(r"海蚀碎晶$", raw="海蚀碎晶"),
        Language.EN: RegexStr(flex_ws(r"Waveworn Shard$"), raw=r"Waveworn Shard"),
    },
    I18nText.Combustor: {
        Language.ZH: RegexStr(r"聚燃体$", raw="^聚燃体"),
        Language.EN: RegexStr(flex_ws(r"Combustor$"), raw=r"Combustor"),
    },
    I18nText.MetallicDrip: {
        Language.ZH: RegexStr(r"金属液滴$", raw="金属液滴"),
        Language.EN: RegexStr(flex_ws(r"Metallic Drip$"), raw=r"Metallic Drip"),
    },
    I18nText.Helix: {
        Language.ZH: RegexStr(r"^涡流$", raw="涡流"),
        Language.EN: RegexStr(flex_ws(r"Helix$"), raw=r"Helix"),
    },
    I18nText.WavewornResidue: {
        Language.ZH: RegexStr(r"海蚀嵌合体$", raw="海蚀嵌合体"),
        Language.EN: RegexStr(flex_ws(r"Waveworn Residue$"), raw=r"Waveworn Residue"),
    },
    I18nText.Cadence: {
        Language.ZH: RegexStr(r"声律$", raw="声律"),
        Language.EN: RegexStr(flex_ws(r"Cadence$"), raw=r"Cadence"),
    },
    I18nText.Phlogiston: {
        Language.ZH: RegexStr(r"晶化燃素$", raw="晶化燃素"),
        Language.EN: RegexStr(flex_ws(r"Phlogiston$"), raw=r"Phlogiston"),
    },
    # 奖励细分
    I18nText.BladeOfThePresent: {
        Language.ZH: RegexStr(r"^此际的锋刃$", raw="此际的锋刃"),
        Language.EN: RegexStr(flex_ws(r"^Blade of the Present$"), raw=r"Blade of the Present"),
    },
    I18nText.BygoneBullet: {
        Language.ZH: RegexStr(r"^旧日的飞弹$", raw="旧日的飞弹"),
        Language.EN: RegexStr(flex_ws(r"^Bygone Bullet$"), raw=r"Bygone Bullet"),
    },
    I18nText.AncientArrow: {
        Language.ZH: RegexStr(r"^亘古的箭矢$", raw="亘古的箭矢"),
        Language.EN: RegexStr(flex_ws(r"^Ancient Arrow$"), raw=r"Ancient Arrow"),
    },
    I18nText.PrimalFang: {
        Language.ZH: RegexStr(r"^蛮荒的獠牙$", raw="蛮荒的獠牙"),
        Language.EN: RegexStr(flex_ws(r"^Primal Fang$"), raw=r"Primal Fang"),
    },

    I18nText.StormEtchedStone: {
        Language.ZH: RegexStr(r"^暴雨蚀岩$", raw="暴雨蚀岩"),
        Language.EN: RegexStr(flex_ws(r"^Storm-Etched Stone$"), raw=r"Storm-Etched Stone"),
    },
    I18nText.ShowerEtchedStone: {
        Language.ZH: RegexStr(r"^阵雨蚀岩$", raw="阵雨蚀岩"),
        Language.EN: RegexStr(flex_ws(r"^Shower-Etched Stone$"), raw=r"Shower-Etched Stone"),
    },
    I18nText.DrizzleEtchedStone: {
        Language.ZH: RegexStr(r"^细雨蚀岩$", raw="细雨蚀岩"),
        Language.EN: RegexStr(flex_ws(r"^Drizzle-Etched Stone$"), raw=r"Drizzle-Etched Stone"),
    },
    I18nText.RainEtchedStone: {
        Language.ZH: RegexStr(r"^雨滴蚀岩$", raw="雨滴蚀岩"),
        Language.EN: RegexStr(flex_ws(r"^Rain-Etched Stone$"), raw=r"Rain-Etched Stone"),
    },

    I18nText.BlightedBonewings: {
        Language.ZH: RegexStr(r"^孽生的骸翼$", raw="孽生的骸翼"),
        Language.EN: RegexStr(flex_ws(r"^Blighted Bonewings$"), raw=r"Blighted Bonewings"),
    },
    I18nText.EncroachingPlumes: {
        Language.ZH: RegexStr(r"^蔓延的羽簇$", raw="蔓延的羽簇"),
        Language.EN: RegexStr(flex_ws(r"^Encroaching Plumes$"), raw=r"Encroaching Plumes"),
    },
    I18nText.TatteredWing: {
        Language.ZH: RegexStr(r"^残存的片翼$", raw="残存的片翼"),
        Language.EN: RegexStr(flex_ws(r"^Tattered Wing$"), raw=r"Tattered Wing"),
    },
    I18nText.QuiveringFeather: {
        Language.ZH: RegexStr(r"^微颤的片羽$", raw="微颤的片羽"),
        Language.EN: RegexStr(flex_ws(r"^Quivering Feather$"), raw=r"Quivering Feather"),
    },

    I18nText.AnnihilatingFire: {
        Language.ZH: RegexStr(r"^毁灭的轰燃$", raw="毁灭的轰燃"),
        Language.EN: RegexStr(flex_ws(r"^Annihilating Fire$"), raw=r"Annihilating Fire"),
    },
    I18nText.ThunderousBlast: {
        Language.ZH: RegexStr(r"^震栗的爆破$", raw="震栗的爆破"),
        Language.EN: RegexStr(flex_ws(r"^Thunderous Blast$"), raw=r"Thunderous Blast"),
    },
    I18nText.ShellburstHaze: {
        Language.ZH: RegexStr(r"^恍惚的烟尘$", raw="恍惚的烟尘"),
        Language.EN: RegexStr(flex_ws(r"^Shellburst Haze$"), raw=r"Shellburst Haze"),
    },
    I18nText.StilledMuzzleFlash: {
        Language.ZH: RegexStr(r"^凝滞的枪焰$", raw="凝滞的枪焰"),
        Language.EN: RegexStr(flex_ws(r"^Stilled Muzzle Flash$"), raw=r"Stilled Muzzle Flash"),
    },

    I18nText.ReverbShell: {
        Language.ZH: RegexStr(r"^回音壳体$", raw="回音壳体"),
        Language.EN: RegexStr(flex_ws(r"^Reverb Shell$"), raw=r"Reverb Shell"),
    },
    I18nText.RemnantShell: {
        Language.ZH: RegexStr(r"^残响壳体$", raw="残响壳体"),
        Language.EN: RegexStr(flex_ws(r"^Remnant Shell$"), raw=r"Remnant Shell"),
    },
    I18nText.AftertuneShell: {
        Language.ZH: RegexStr(r"^余音壳体$", raw="余音壳体"),
        Language.EN: RegexStr(flex_ws(r"^Aftertune Shell$"), raw=r"Aftertune Shell"),
    },
    I18nText.FracturedShell: {
        Language.ZH: RegexStr(r"^缺损壳体$", raw="缺损壳体"),
        Language.EN: RegexStr(flex_ws(r"^Fractured Shell$"), raw=r"Fractured Shell"),
    },

    I18nText.BrokenWingPolarizer: {
        Language.ZH: RegexStr(r"^残翼偏振体$", raw="残翼偏振体"),
        Language.EN: RegexStr(flex_ws(r"^Broken Wing Polarizer$"), raw=r"Broken Wing Polarizer"),
    },
    I18nText.MonowingPolarizer: {
        Language.ZH: RegexStr(r"^单翼偏振体$", raw="单翼偏振体"),
        Language.EN: RegexStr(flex_ws(r"^Monowing Polarizer$"), raw=r"Monowing Polarizer"),
    },
    I18nText.PolywingPolarizer: {
        Language.ZH: RegexStr(r"^多翼偏振体$", raw="多翼偏振体"),
        Language.EN: RegexStr(flex_ws(r"^Polywing Polarizer$"), raw=r"Polywing Polarizer"),
    },
    I18nText.LayeredWingPolarizer: {
        Language.ZH: RegexStr(r"^叠翼偏振体$", raw="叠翼偏振体"),
        Language.EN: RegexStr(flex_ws(r"^Layered Wing Polarizer$"), raw=r"Layered Wing Polarizer"),
    },
    I18nText.SplicedString: {
        Language.ZH: RegexStr(r"拼凑的弦线$", raw="拼凑的弦线"),
        Language.EN: RegexStr(flex_ws(r"Spliced String$"), raw=r"Spliced String"),
    },
    I18nText.BrokenString: {
        Language.ZH: RegexStr(r"断续的弦线$", raw="断续的弦线"),
        Language.EN: RegexStr(flex_ws(r"Broken String$"), raw=r"Broken String"),
    },
    I18nText.SolidifiedString: {
        Language.ZH: RegexStr(r"凝固的弦线$", raw="凝固的弦线"),
        Language.EN: RegexStr(flex_ws(r"Solidified String$"), raw=r"Solidified String"),
    },
    I18nText.MelodicString: {
        Language.ZH: RegexStr(r"如歌的弦线$", raw="如歌的弦线"),
        Language.EN: RegexStr(flex_ws(r"Melodic String$"), raw=r"Melodic String"),
    },
    I18nText.LFCarvedCrystal: {
        Language.ZH: RegexStr(r"低频切削晶块$", raw="低频切削晶块"),
        Language.EN: RegexStr(flex_ws(r"LF Carved Crystal$"), raw=r"LF Carved Crystal"),
    },
    I18nText.MFCarvedCrystal: {
        Language.ZH: RegexStr(r"中频切削晶块$", raw="中频切削晶块"),
        Language.EN: RegexStr(flex_ws(r"MF Carved Crystal$"), raw=r"MF Carved Crystal"),
    },
    I18nText.HFCarvedCrystal: {
        Language.ZH: RegexStr(r"高频切削晶块$", raw="高频切削晶块"),
        Language.EN: RegexStr(flex_ws(r"HF Carved Crystal$"), raw=r"HF Carved Crystal"),
    },
    I18nText.FFCarvedCrystal: {
        Language.ZH: RegexStr(r"全频切削晶块$", raw="全频切削晶块"),
        Language.EN: RegexStr(flex_ws(r"FF Carved Crystal$"), raw=r"FF Carved Crystal"),
    },
    I18nText.LFWavewornShard: {
        Language.ZH: RegexStr(r"低频海蚀碎晶$", raw="低频海蚀碎晶"),
        Language.EN: RegexStr(flex_ws(r"LF Waveworn Shard$"), raw=r"LF Waveworn Shard"),
    },
    I18nText.MFWavewornShard: {
        Language.ZH: RegexStr(r"中频海蚀碎晶$", raw="中频海蚀碎晶"),
        Language.EN: RegexStr(flex_ws(r"MF Waveworn Shard$"), raw=r"MF Waveworn Shard"),
    },
    I18nText.HFWavewornShard: {
        Language.ZH: RegexStr(r"高频海蚀碎晶$", raw="高频海蚀碎晶"),
        Language.EN: RegexStr(flex_ws(r"HF Waveworn Shard$"), raw=r"HF Waveworn Shard"),
    },
    I18nText.FFWavewornShard: {
        Language.ZH: RegexStr(r"全频海蚀碎晶$", raw="全频海蚀碎晶"),
        Language.EN: RegexStr(flex_ws(r"FF Waveworn Shard$"), raw=r"FF Waveworn Shard"),
    },
    I18nText.IncompleteCombustor: {
        Language.ZH: RegexStr(r"缺损聚燃体$", raw="缺损聚燃体"),
        Language.EN: RegexStr(flex_ws(r"Incomplete Combustor$"), raw=r"Incomplete Combustor"),
    },
    I18nText.AftertuneCombustor: {
        Language.ZH: RegexStr(r"余音聚燃体$", raw="余音聚燃体"),
        Language.EN: RegexStr(flex_ws(r"Aftertune Combustor$"), raw=r"Aftertune Combustor"),
    },
    I18nText.RemnantCombustor: {
        Language.ZH: RegexStr(r"残响聚燃体$", raw="残响聚燃体"),
        Language.EN: RegexStr(flex_ws(r"Remnant Combustor$"), raw=r"Remnant Combustor"),
    },
    I18nText.ReverbCombustor: {
        Language.ZH: RegexStr(r"回音聚燃体$", raw="回音聚燃体"),
        Language.EN: RegexStr(flex_ws(r"Reverb Combustor$"), raw=r"Reverb Combustor"),
    },
    I18nText.InertMetallicDrip: {
        Language.ZH: RegexStr(r"惰性金属液滴$", raw="惰性金属液滴"),
        Language.EN: RegexStr(flex_ws(r"Inert Metallic Drip$"), raw=r"Inert Metallic Drip"),
    },
    I18nText.ReactiveMetallicDrip: {
        Language.ZH: RegexStr(r"活性金属液滴$", raw="活性金属液滴"),
        Language.EN: RegexStr(flex_ws(r"Reactive Metallic Drip$"), raw=r"Reactive Metallic Drip"),
    },
    I18nText.PolarizedMetallicDrip: {
        Language.ZH: RegexStr(r"极化金属液滴$", raw="极化金属液滴"),
        Language.EN: RegexStr(flex_ws(r"Polarized Metallic Drip$"), raw=r"Polarized Metallic Drip"),
    },
    I18nText.HeterizedMetallicDrip: {
        Language.ZH: RegexStr(r"异构金属液滴$", raw="异构金属液滴"),
        Language.EN: RegexStr(flex_ws(r"Heterized Metallic Drip$"), raw=r"Heterized Metallic Drip"),
    },
    I18nText.LentoHelix: {
        Language.ZH: RegexStr(r"慢板涡流$", raw="慢板涡流"),
        Language.EN: RegexStr(flex_ws(r"Lento Helix$"), raw=r"Lento Helix"),
    },
    I18nText.AdagioHelix: {
        Language.ZH: RegexStr(r"柔板涡流$", raw="柔板涡流"),
        Language.EN: RegexStr(flex_ws(r"Adagio Helix$"), raw=r"Adagio Helix"),
    },
    I18nText.AndanteHelix: {
        Language.ZH: RegexStr(r"行板涡流$", raw="行板涡流"),
        Language.EN: RegexStr(flex_ws(r"Andante Helix$"), raw=r"Andante Helix"),
    },
    I18nText.PrestoHelix: {
        Language.ZH: RegexStr(r"急板涡流$", raw="急板涡流"),
        Language.EN: RegexStr(flex_ws(r"Presto Helix$"), raw=r"Presto Helix"),
    },
    I18nText.WavewornResidue210: {
        Language.ZH: RegexStr(r"海蚀嵌合体210$", raw="海蚀嵌合体210"),
        Language.EN: RegexStr(flex_ws(r"Waveworn Residue 210$"), raw=r"Waveworn Residue 210"),
    },
    I18nText.WavewornResidue226: {
        Language.ZH: RegexStr(r"海蚀嵌合体226$", raw="海蚀嵌合体226"),
        Language.EN: RegexStr(flex_ws(r"Waveworn Residue 226$"), raw=r"Waveworn Residue 226"),
    },
    I18nText.WavewornResidue235: {
        Language.ZH: RegexStr(r"海蚀嵌合体235$", raw="海蚀嵌合体235"),
        Language.EN: RegexStr(flex_ws(r"Waveworn Residue 235$"), raw=r"Waveworn Residue 235"),
    },
    I18nText.WavewornResidue239: {
        Language.ZH: RegexStr(r"海蚀嵌合体239$", raw="海蚀嵌合体239"),
        Language.EN: RegexStr(flex_ws(r"Waveworn Residue 239$"), raw=r"Waveworn Residue 239"),
    },
    I18nText.CadenceSeed: {
        Language.ZH: RegexStr(r"声律种核$", raw="声律种核"),
        Language.EN: RegexStr(flex_ws(r"Cadence Seed$"), raw=r"Cadence Seed"),
    },
    I18nText.CadenceBud: {
        Language.ZH: RegexStr(r"声律萌芽$", raw="声律萌芽"),
        Language.EN: RegexStr(flex_ws(r"Cadence Bud$"), raw=r"Cadence Bud"),
    },
    I18nText.CadenceLeaf: {
        Language.ZH: RegexStr(r"声律新叶$", raw="声律新叶"),
        Language.EN: RegexStr(flex_ws(r"Cadence Leaf$"), raw=r"Cadence Leaf"),
    },
    I18nText.CadenceBlossom: {
        Language.ZH: RegexStr(r"声律花蕾$", raw="声律花蕾"),
        Language.EN: RegexStr(flex_ws(r"Cadence Blossom$"), raw=r"Cadence Blossom"),
    },
    I18nText.ImpurePhlogiston: {
        Language.ZH: RegexStr(r"含杂晶化燃素$", raw="含杂晶化燃素"),
        Language.EN: RegexStr(flex_ws(r"Impure Phlogiston$"), raw=r"Impure Phlogiston"),
    },
    I18nText.ExtractedPhlogiston: {
        Language.ZH: RegexStr(r"粗萃晶化燃素$", raw="粗萃晶化燃素"),
        Language.EN: RegexStr(flex_ws(r"Extracted Phlogiston$"), raw=r"Extracted Phlogiston"),
    },
    I18nText.RefinedPhlogiston: {
        Language.ZH: RegexStr(r"精馏晶化燃素$", raw="精馏晶化燃素"),
        Language.EN: RegexStr(flex_ws(r"Refined Phlogiston$"), raw=r"Refined Phlogiston"),
    },
    I18nText.FlawlessPhlogiston: {
        Language.ZH: RegexStr(r"高纯晶化燃素$", raw="高纯晶化燃素"),
        Language.EN: RegexStr(flex_ws(r"Flawless Phlogiston$"), raw=r"Flawless Phlogiston"),
    },
    # instance
    I18nText.SortByWeaponType: {
        Language.ZH: RegexStr(r"^武器类型.?选$", raw="武器类型筛选"),
        Language.EN: RegexStr(flex_ws(r"^Sort by Weapon Type$"), raw=r"Sort by Weapon Type"),
    },
    I18nText.EnterTheForgeryChallenge: {
        Language.ZH: RegexStr(r"进入.?凝素领域", raw="进入「凝素领域」"),
        Language.EN: RegexStr(flex_ws(r"Enter the.*?Forgery Challenge"), raw=r"Enter the \"Forgery Challenge\""),
    },
    I18nText.Level: {
        Language.ZH: RegexStr(r"等级\d[\do]", raw="等级", desc="等级40"),
        Language.EN: RegexStr(flex_ws(r"Level \d[\do]"), raw=r"Level", desc=r"Level40"),
    },
    I18nText.Match: {
        Language.ZH: RegexStr(r"^多人匹配$", raw="多人匹配"),
        Language.EN: RegexStr(flex_ws(r"^Match$"), raw=r"Match"),
    },
    I18nText.SoloChallenge: {
        Language.ZH: RegexStr(r"^单人挑战$", raw="单人挑战"),
        Language.EN: RegexStr(flex_ws(r"^Solo Challenge$"), raw=r"Solo Challenge"),
    },
    I18nText.DefeatTheEnemiesWithinTimeLimit: {
        Language.ZH: RegexStr(r"^.{0,2}时击败敌人", raw="限时击败敌人", desc="限时击败敌人: 1/5"),
        Language.EN: RegexStr(
            flex_ws(r"^.{0,2}efeat the (enemies|enemy) within"), raw=r"Defeat the enemies within time limit"),
    },
    I18nText.ForgeryChallengeComplete: {
        Language.ZH: RegexStr(r"^挑战成功$", raw="挑战成功"),
        Language.EN: RegexStr(flex_ws(r"^Challenge Complete$"), raw=r"Challenge Complete"),
    },
    I18nText.ForgeryChallengeFailed: {
        Language.ZH: RegexStr(r"^挑战失败$", raw="挑战失败"),
        Language.EN: RegexStr(flex_ws(r"^Challenge Failed$"), raw=r"Challenge Failed"),
    },
    I18nText.ForgeryClaim: {
        Language.ZH: RegexStr(r"^单倍领取$", raw="单倍领取"),
        Language.EN: RegexStr(flex_ws(r"^Claim$"), raw=r"Claim"),
    },
    I18nText.ForgeryClaimX2: {
        Language.ZH: RegexStr(r"^双倍领取$", raw="双倍领取"),
        Language.EN: RegexStr(flex_ws(r"^Claim.?2$"), raw="Claim*2"),
    },
    I18nText.ForgeryRestart: {
        Language.ZH: RegexStr(r"^重新挑战$", raw="重新挑战"),
        Language.EN: RegexStr(flex_ws(r"^Restart$"), raw="Restart"),
    },
    I18nText.ForgeryExit: {
        Language.ZH: RegexStr(r"^退出副本$", raw="退出副本"),
        Language.EN: RegexStr(flex_ws(r"^Exit$"), raw="Exit"),
    },

    ### ------- Guidebook MaterialCollection TacetSuppression -------
    I18nText.TacetFieldTheLawlessZone: {
        Language.ZH: RegexStr(r"^无法地带无音区$", raw="无法地带无音区"),
        Language.EN: RegexStr(flex_ws(r"Tacet Field.*?The Lawless$"), raw=r"Tacet Field: The Lawless Zone"),
    },
    I18nText.TacetFieldHeartOfStillness: {
        Language.ZH: RegexStr(r"^沉心域无音区$", raw="沉心域无音区"),
        Language.EN: RegexStr(flex_ws(r"Stillness$"), raw=r"Tacet Field: Heart of Stillness"),
    },
    I18nText.TacetFieldHeartOfFlames: {
        Language.ZH: RegexStr(r"^[^沉]?心域无音区$", raw="烬心域无音区"),
        Language.EN: RegexStr(flex_ws(r"Flames$"), raw=r"Tacet Field: Heart of Flames"),
    },
    I18nText.WesternFangPeaksTacetField: {
        Language.ZH: RegexStr(r"^方.?西峰无音区$", raw="方擎西峰无音区"),
        Language.EN: RegexStr(flex_ws(r"^Western Fang Peaks"), raw=r"Western Fang Peaks Tacet Field"),
    },
    I18nText.EasternXuanPeaksTacetField: {
        Language.ZH: RegexStr(r"^玄幽东岳无音区$", raw="玄幽东岳无音区"),
        Language.EN: RegexStr(flex_ws(r"^Eastern Xuan Peaks"), raw=r"Eastern Xuan Peaks Tacet Field"),
    },
    I18nText.TacetFieldSolisiaLanding: {
        Language.ZH: RegexStr(r"^落日.?屿无音区$", raw="落日堤屿无音区"),
        Language.EN: RegexStr(flex_ws(r"^Tacet Field.*?Solisia"), raw=r"Tacet Field: Solisia Landing"),
    },
    I18nText.TacetFieldFrostlandsTransitPort: {
        Language.ZH: RegexStr(r"^冰原运输港无音区$", raw="冰原运输港无音区"),
        Language.EN: RegexStr(flex_ws(r"^Tacet Field.*?Frostlands"), raw=r"Tacet Field: Frostlands Transit Port"),
    },
    I18nText.TacetFieldMountGjallar: {
        Language.ZH: RegexStr(r"^加拉尔冠阶无音区$", raw="加拉尔冠阶无音区"),
        Language.EN: RegexStr(flex_ws(r"^Tacet Field.*?Mount"), raw=r"Tacet Field: Mount Gjallar"),
    },
    I18nText.TacetFieldMawburrowDesert: {
        Language.ZH: RegexStr(r"^隐.?深腹无音区$", raw="隐喙深腹无音区"),
        Language.EN: RegexStr(flex_ws(r"^Tacet Field.*?Mawburrow"), raw=r"Tacet Field: Mawburrow Desert"),
    },
    I18nText.TacetFieldStagnantRun: {
        Language.ZH: RegexStr(r"^陷足流川无音区$", raw="陷足流川无音区"),
        Language.EN: RegexStr(flex_ws(r"^Tacet Field.*?Stagnant"), raw=r"Tacet Field: Stagnant Run"),
    },
    I18nText.TacetFieldMournfellCanyon: {
        Language.ZH: RegexStr(r"^哀.?谷无音区$", raw="哀恸谷无音区"),
        Language.EN: RegexStr(flex_ws(r"^Tacet Field.*?Mournfell Canyon"), raw=r"Tacet Field: Mournfell Canyon"),
    },
    I18nText.TacetFieldBeohrWaters: {
        Language.ZH: RegexStr(r"^贝奥海域无音区$", raw="贝奥海域无音区"),
        Language.EN: RegexStr(flex_ws(r"^Tacet Field.*?Beohr Waters"), raw=r"Tacet Field: Beohr Waters"),
    },
    I18nText.TacetFieldRiccioliIslands: {
        Language.ZH: RegexStr(r"^.?乔利群岛无音区$", raw="黎乔利群岛无音区"),
        Language.EN: RegexStr(flex_ws(r"^Tacet Field.*?Riccioli Islands"), raw=r"Tacet Field: Riccioli Islands"),
    },
    I18nText.TacetFieldFagaceaePeninsula: {
        Language.ZH: RegexStr(r"^.?生半岛无音区$", raw="槲生半岛无音区"),
        Language.EN: RegexStr(flex_ws(r"^Tacet Field.*?Fagaceae Peninsula"), raw=r"Tacet Field: Fagaceae Peninsula"),
    },
    I18nText.TacetFieldPenitentsEnd: {
        Language.ZH: RegexStr(r"^悲叹墓岛无音区$", raw="悲叹墓岛无音区"),
        Language.EN: RegexStr(flex_ws(r"^Tacet Field.*?Penitent's End"), raw=r"Tacet Field: Penitent's End"),
    },
    I18nText.TacetFieldCentralPlains: {
        Language.ZH: RegexStr(r"^中曲台地无音区$", raw="中曲台地无音区"),
        Language.EN: RegexStr(flex_ws(r"^Tacet Field.*?Central Plains"), raw=r"Tacet Field: Central Plains"),
    },
    I18nText.TacetFieldDesorockHighlandI: {
        Language.ZH: RegexStr(r"^荒石高地无音区", raw="荒石高地无音区Ⅰ"),
        Language.EN: RegexStr(
            flex_ws(r"^Tacet Field.*?Desorock Highland"), raw=r"Tacet Field: Desorock Highland I"),
    },
    I18nText.TacetFieldTigersMaw: {
        Language.ZH: RegexStr(r"^虎口山脉无音区$", raw="虎口山脉无音区"),
        Language.EN: RegexStr(flex_ws(r"^Tacet Field.*?Tiger's Maw"), raw=r"Tacet Field: Tiger's Maw"),
    },
    I18nText.TacetFieldWhiningAixsMire: {
        Language.ZH: RegexStr(r"^怨鸟泽无音区$", raw="怨鸟泽无音区"),
        Language.EN: RegexStr(flex_ws(r"^Tacet Field.*?Whining Aix's Mire"), raw=r"Tacet Field: Whining Aix's Mire"),
    },
    I18nText.TacetFieldPortCityOfGuixu: {
        Language.ZH: RegexStr(r"^归墟港市无音区$", raw="归墟港市无音区"),
        Language.EN: RegexStr(flex_ws(r"^Tacet Field.*?Port City of Guixu"), raw=r"Tacet Field: Port City of Guixu"),
    },
    I18nText.TacetFieldDesorockHighlandII: {
        Language.ZH: RegexStr(r"^荒石高地无音区", raw="荒石高地无音区Ⅱ"),
        Language.EN: RegexStr(
            flex_ws(r"^Tacet Field.*?Desorock Highland"), raw=r"Tacet Field: Desorock Highland II"),
    },
    I18nText.TacetFieldDimForest: {
        Language.ZH: RegexStr(r"^无光之森无音区$", raw="无光之森无音区"),
        Language.EN: RegexStr(flex_ws(r"^Tacet Field.*?Dim Forest"), raw=r"Tacet Field: Dim Forest"),
    },

    I18nText.EchoSet: {
        Language.ZH: RegexStr(r"^声骸套装$", raw="声骸套装"),
        Language.EN: RegexStr(flex_ws(r"^Echo Set$"), raw=r"Echo Set"),
    },
    I18nText.TacetField: {
        Language.ZH: RegexStr(r"无音区", raw="无音区"),
        Language.EN: RegexStr(flex_ws(r"Tacet Field"), raw=r"Tacet Field"),
    },
    I18nText.SealedTube: {
        Language.ZH: RegexStr(r"^密音筒$", raw="密音筒"),
        Language.ZH_TW: RegexStr(r"^密音筒$", raw="密音筒"),
        Language.EN: RegexStr(flex_ws(r"^Sealed Tube$"), raw=r"Sealed Tube"),
    },
    # 下面是进入无音区内的文本
    I18nText.DefeatTheTdsInTheTacetField: {
        Language.ZH: RegexStr(r"理无音区中涌现的", raw="清理无音区中涌现的残象"),
        Language.EN: RegexStr(flex_ws(r"efeat the TDs in the"), raw=r"Defeat the TDs in the Tacet Field"),
    },
    I18nText.TacetFieldChallengeComplete: {
        Language.ZH: RegexStr(r"挑战达成", raw="挑战达成"),
        Language.EN: RegexStr(flex_ws(r"Challenge Complete"), raw=r"Challenge Complete"),
    },
    I18nText.TacetFieldChallengeFailed: {
        Language.ZH: RegexStr(r"^挑战失败$", raw="挑战失败"),
        Language.EN: RegexStr(flex_ws(r"^Challenge Failed$"), raw=r"Challenge Failed"),
    },
    I18nText.TacetFieldClaim: {
        Language.ZH: RegexStr(r"^单倍领取$", raw="单倍领取"),
        Language.EN: RegexStr(flex_ws(r"^Claim$"), raw=r"Claim"),
    },
    I18nText.TacetFieldClaimX2: {
        Language.ZH: RegexStr(r"^双倍领取$", raw="双倍领取"),
        Language.EN: RegexStr(flex_ws(r"^Claim.?2$"), raw="Claim*2"),
    },
    I18nText.TacetFieldNoticeChallengeComplete: {
        Language.ZH: RegexStr(r"^挑战成功$", raw="挑战成功"),
        Language.EN: RegexStr(flex_ws(r"^Challenge Complete$"), raw=r"Challenge Complete"),
    },
    I18nText.TacetFieldConfirm: {
        Language.ZH: RegexStr(r"^确定$", raw="确定"),
        Language.EN: RegexStr(flex_ws(r"^Confirm$"), raw=r"Confirm"),
    },
    I18nText.TacetFieldRestart: {
        Language.ZH: RegexStr(r"^重新挑战$", raw="重新挑战"),
        Language.EN: RegexStr(flex_ws(r"^Restart$"), raw="Restart"),
    },
    I18nText.TacetFieldExit: {
        Language.ZH: RegexStr(r"^退出副本$", raw="退出副本"),
        Language.EN: RegexStr(flex_ws(r"^Exit$"), raw="Exit"),
    },

    ### ------- Guidebook MaterialCollection BossChallenge -------
    I18nText.FilterToViewRewardsForEachPhase: {
        Language.ZH: RegexStr(r"^.?选查看各等级奖励$", raw="筛选查看各等级奖励"),
        Language.EN: RegexStr(
            flex_ws(r"^Filter to view rewards for each Phase$"),
            raw="Filter to view rewards for each Phase"
        ),
    },

    ### ------- Guidebook MaterialCollection WeeklyChallenge -------
    I18nText.WeeklyChallengeWeeklyChallenge: {
        Language.ZH: RegexStr(r"战歌重奏", raw="战歌重奏", desc="xxxx·战歌重奏"),
        Language.EN: RegexStr(
            flex_ws(r"Weekly Challenge"),
            raw=r"Weekly Challenge",
            desc=r"Weekly Challenge: xxxx"),
    },
    I18nText.RemainingWeeklyAttempts: {
        Language.ZH: RegexStr(r"^本周剩余可收取次数", raw="本周剩余可收取次数", desc="本周剩余可收取次数: 3/3"),
        Language.EN: RegexStr(
            flex_ws(r"^Remaining Weekly Attempts"),
            raw=r"Remaining Weekly Attempts",
            desc=r"Remaining Weekly Attempts: 3/3"),
    },
    I18nText.LimitedTimeEarlyAccess: {
        Language.ZH: RegexStr(r"限时提前开放", raw="限时提前开放"),
        Language.EN: RegexStr(
            flex_ws(r"Limited-Time Early Access"), raw=r"Limited-Time Early Access")},
    I18nText.ArrivingAtTheDestination: {
        Language.ZH: RegexStr(r"^提前到达目标位置可能", raw="提前到达目标位置可能影响剧情体验"),
        Language.EN: RegexStr(
            flex_ws(r"^Arriving at the destination"),
            raw=r"Arriving at the destination in advance may influence your story experience")
    },
    # 周本关卡名
    I18nText.AnchorThatDefinesTheEra: {
        Language.ZH: RegexStr(r"^划定时代之", raw="划定时代之锚", desc="划定时代之锚·战歌重奏"),
        Language.EN: RegexStr(flex_ws(r"Anchor That Defines"), raw=r"Anchor That Defines the Era"),
    },
    I18nText.OrdinanceOfTheInevitable: {
        Language.ZH: RegexStr(r"^定序.?理之律", raw="定序诸理之律", desc="定序诸理之律·战歌重奏"),
        Language.EN: RegexStr(flex_ws(r"Ordinance of the Inevitable$"), raw=r"Ordinance of the Inevitable"),
    },
    I18nText.CourtOfShackledSouls: {
        Language.ZH: RegexStr(r"^失坠困.?之庭", raw="失坠困咎之庭", desc="失坠困咎之庭·战歌重奏"),
        Language.EN: RegexStr(flex_ws(r"Court of Shackled Souls$"), raw=r"Court of Shackled Souls"),
    },
    I18nText.SeedOfIllusoryOrigin: {
        Language.ZH: RegexStr(r"^虚妄诞生之种", raw="虚妄诞生之种", desc="虚妄诞生之种·战歌重奏"),
        Language.EN: RegexStr(flex_ws(r"llusory Origin$"), raw=r"Seed of Illusory Origin"),
    },
    I18nText.GateOfTheLostStar: {
        Language.ZH: RegexStr(r"^星海迷途之扉", raw="星海迷途之扉", desc="星海迷途之扉·战歌重奏"),
        Language.EN: RegexStr(flex_ws(r"the Lost Star$"), raw=r"Gate of the Lost Star"),
    },
    I18nText.CinderniteApocalypse: {
        Language.ZH: RegexStr(r"^.?夜天启之章", raw="烬夜天启之章", desc="烬夜天启之章·战歌重奏"),
        Language.EN: RegexStr(flex_ws(r"Cindernite Apocalypse$"), raw=r"Cindernite Apocalypse"),
    },
    I18nText.TheWheelOfBrokenFate: {
        Language.ZH: RegexStr(r"^命途断章之轮", raw="命途断章之轮", desc="命途断章之轮·战歌重奏"),
        Language.EN: RegexStr(flex_ws(r"Wheel of Broken Fate$"), raw=r"The Wheel of Broken Fate"),
    },
    I18nText.BeyondTheCrimsonCurtain: {
        Language.ZH: RegexStr(r"^彼世猩红之幕", raw="彼世猩红之幕", desc="彼世猩红之幕·战歌重奏"),
        Language.EN: RegexStr(flex_ws(r"the Crimson Curtain$"), raw=r"Beyond the Crimson Curtain"),
    },
    I18nText.TheFatedConfrontation: {
        Language.ZH: RegexStr(r"^时序命定之争", raw="时序命定之争", desc="时序命定之争·战歌重奏"),
        Language.EN: RegexStr(flex_ws(r"Fated Confrontation$"), raw=r"The Fated Confrontation"),
    },
    I18nText.StatueOfTheCrownless: {
        Language.ZH: RegexStr(r"^无冠巨像之心", raw="无冠巨像之心", desc="无冠巨像之心·战歌重奏"),
        Language.EN: RegexStr(flex_ws(r"Statue of the Crownless$"), raw=r"Statue of the Crownless"),
    },
    I18nText.ChaoticJuncture: {
        Language.ZH: RegexStr(r"^无序边境之火", raw="无序边境之火", desc="无序边境之火·战歌重奏"),
        Language.EN: RegexStr(flex_ws(r"Chaotic Juncture$"), raw=r"Chaotic Juncture"),
    },
    I18nText.BellOfArchaicChants: {
        Language.ZH: RegexStr(r"^昔日咏叹之钟", raw="昔日咏叹之钟", desc="昔日咏叹之钟·战歌重奏"),
        Language.EN: RegexStr(flex_ws(r"of Archaic Chants$"), raw=r"Bell of Archaic Chants"),
    },
    # 周本关卡boss名
    I18nText.WeeklyBossSuhsinTheInevitable: {
        Language.ZH: RegexStr(r"^天演.?心$", raw="天演溯心"),
        Language.EN: RegexStr(flex_ws(r"^Suhsin the Inevitable$"), raw="Suhsin the Inevitable"),
    },
    I18nText.WeeklyBossThousandPuppetPavilion: {
        Language.ZH: RegexStr(r"千.?重楼", raw="千傀重楼"),
        Language.EN: RegexStr(flex_ws(r"Thousand.?Puppet Pavilion"), raw="Thousand-Puppet Pavilion"),
    },
    I18nText.WeeklyBossDenia: {
        Language.ZH: RegexStr(r"达妮娅", raw="达妮娅"),
        Language.EN: RegexStr(flex_ws(r"Denia"), raw="Denia"),
    },
    I18nText.WeeklyBossSigillum: {
        Language.ZH: RegexStr(r"辛吉勒姆", raw="辛吉勒姆"),
        Language.EN: RegexStr(flex_ws(r"Sigillum"), raw="Sigillum"),
    },
    I18nText.WeeklyBossThrenodianLeviathan: {
        Language.ZH: RegexStr(r"鸣式.?利维亚坦", raw="鸣式·利维亚坦"),
        Language.EN: RegexStr(flex_ws(r"Threnodian.?Leviathan"), raw="Threnodian: Leviathan"),
    },
    I18nText.WeeklyBossFleurdelys: {
        Language.ZH: RegexStr(r"芙露德.?斯", raw="芙露德莉斯"),
        Language.EN: RegexStr(flex_ws(r"Fleurdelys"), raw="Fleurdelys"),
    },
    I18nText.WeeklyBossHecate: {
        Language.ZH: RegexStr(r"赫卡.?", raw="赫卡忒"),
        Language.EN: RegexStr(flex_ws(r"Hecate"), raw="Hecate"),
    },
    I18nText.WeeklyBossJue: {
        Language.ZH: RegexStr(r"角", raw="角"),
        Language.EN: RegexStr(flex_ws(r"Ju.?"), raw="Jué"),
    },
    I18nText.WeeklyBossCrownless: {
        Language.ZH: RegexStr(r"无妄者", raw="无妄者"),
        Language.EN: RegexStr(flex_ws(r"Dreamless"), raw="Dreamless"),
    },
    I18nText.WeeklyBossScarAberrantNightmare: {
        Language.ZH: RegexStr(r"伤痕.?异生梦.?", raw="伤痕·异生梦魇"),
        Language.EN: RegexStr(flex_ws(r"Scar: Aberrant Nightmare"), raw=r"Scar: Aberrant Nightmare", desc="Chaotic Juncture"),
    },
    I18nText.WeeklyBossBellBorneGeochelone: {
        Language.ZH: RegexStr(r"鸣钟之龟", raw="鸣钟之龟"),
        Language.EN: RegexStr(flex_ws(r"Bell.?Borne Geochelone"), raw="Bell-Borne Geochelone"),
    },
    # instance
    I18nText.EnterTheSonoroSphere: {
        Language.ZH: RegexStr(r"^进入声之领域$", raw="进入声之领域"),
        Language.EN: RegexStr(flex_ws(r"^Enter the Sonoro Sphere$"), raw=r"Enter the Sonoro Sphere"),
    },
    I18nText.WeeklySuggestedLv: {
        Language.ZH: RegexStr(r"推荐等级.*\d+", raw="推荐等级", desc=r"推荐等级90"),
        Language.EN: RegexStr(flex_ws(r"Suggested.*\d+"), raw=r"Suggested Lv", desc=r"Suggested Lv.90"),
    },
    I18nText.WeeklyRemainingAttempts: {
        Language.ZH: RegexStr(r"本周剩余可收取次数", raw="本周剩余可收取次数", desc="本周剩余可收取次数: 3/3"),
        Language.EN: RegexStr(
            flex_ws(r"Remaining Attempts"), raw=r"Remaining Attempts", desc=r"Remaining Attempts: 3/3"),
    },
    I18nText.WeeklySoloChallenge: {
        Language.ZH: RegexStr(r"^单人挑战$", raw="单人挑战"),
        Language.EN: RegexStr(flex_ws(r"^Solo Challenge$"), raw=r"Solo Challenge"),
    },
    I18nText.YourCurrentSol3Phase: {
        Language.ZH: RegexStr(r"^索拉等级与声之领", raw="索拉等级与声之领域推荐等级差距过大"),
        Language.EN: RegexStr(
            flex_ws(r"^Your current SOL3 Phase"),
            raw=r"Your current SOL3 Phase is significantly higher than the recommended level for this Sonoro Sphere"),
    },
    I18nText.YouHaveInsufficientWaveplate: {
        Language.ZH: RegexStr(r"^结晶波片不足", raw="结晶波片不足，无法获取奖励，请确认是否继续进入？"),
        Language.EN: RegexStr(
            flex_ws(r"^You have insufficient Waveplate"),
            raw=r"You have insufficient Waveplate and will not receive rewards. Continue anyway?"),
    },
    I18nText.WeeklyDefeatTheEnemy: {
        Language.ZH: RegexStr(r"击败", raw="击败", desc="击败敌人|击败辛吉勒姆"),
        Language.EN: RegexStr(
            flex_ws(r"eat the enemy|feat Sig"), raw=r"Defeat", desc=r"Defeat the enemy|Defeat Sigillum"),
    },
    I18nText.WeeklyClaimRewards: {
        Language.ZH: RegexStr(r"^领取奖励$", raw="领取奖励"),
        Language.EN: RegexStr(flex_ws(r"^Claim Rewards|Claim the rewards$"), raw=r"Claim Rewards"),
    },
    # F领取奖励弹出页面
    I18nText.WeeklyConfirm: {
        Language.ZH: RegexStr(r"^确认$", raw="确认"),
        Language.EN: RegexStr(flex_ws(r"^Confirm$"), raw="Confirm", desc="Replenish Waveplate"),
    },
    I18nText.WeeklyCancel: {
        Language.ZH: RegexStr(r"^取消$", raw="取消"),
        Language.EN: RegexStr(flex_ws(r"^Cancel$"), raw="Cancel", desc="Replenish Waveplate"),
    },
    # 消耗体力领取奖励后弹出页面
    I18nText.WeeklyRestart: {
        Language.ZH: RegexStr(r"^重新挑战$", raw="重新挑战"),
        Language.EN: RegexStr(flex_ws(r"^Restart$"), raw="Restart"),
    },
    I18nText.WeeklyExit: {
        Language.ZH: RegexStr(r"^退出副本$", raw="退出副本"),
        Language.EN: RegexStr(flex_ws(r"^Exit$"), raw="Exit"),
    },
    # 领取奖励，但次数用尽时弹出页面的内容
    I18nText.YouHaveReachedTheChallengeLimit: {
        Language.ZH: RegexStr(r"^收取物资次数已达到上限", raw="收取物资次数已达到上限"),
        Language.EN: RegexStr(
            flex_ws(r"^You have reached the challenge limit"), raw="You have reached the challenge limit"),
    },

    ### ------- Guidebook MaterialCollection TacetDiscordNest -------
    I18nText.TacetDiscordNestTacetDiscordNest: {
        Language.ZH: RegexStr(r"残象聚落", raw="残象聚落"),
        Language.EN: RegexStr(flex_ws(r"Tacet Discord Nest"), raw="Tacet Discord Nest"),
    },
    I18nText.SonataSetFilter: {
        Language.ZH: RegexStr(r"^合鸣套装.?选$", raw="合鸣套装筛选"),
        Language.EN: RegexStr(flex_ws(r"^Sonata set filter$"), raw="Sonata set filter"),
    },
    I18nText.DustPlainsTacetDiscordNest: {
        Language.ZH: RegexStr(r"荒弃平原残象聚落$", raw="荒弃平原残象聚落"),
        Language.EN: RegexStr(flex_ws(r"^Dust Plains Tacet"), raw=r"Dust Plains Tacet Discord Nest"),
    },
    I18nText.SimulacrumNexusTacetDiscordNest: {
        Language.ZH: RegexStr(r"梦.?天罗残象聚落$", raw="梦枢天罗残象聚落"),
        Language.EN: RegexStr(flex_ws(r"^Simulacrum Nexus"), raw=r"Simulacrum Nexus Tacet Discord Nest"),
    },
    I18nText.SouthernYuanHillsTacetDiscordNest: {
        Language.ZH: RegexStr(r"落.?南丘残象聚落$", raw="落渊南丘残象聚落"),
        Language.EN: RegexStr(flex_ws(r"^Southern Yuan Hills"), raw=r"Southern Yuan Hills Tacet Discord Nest"),
    },
    I18nText.StarblindCrashsiteTacetDiscordNest: {
        Language.ZH: RegexStr(r".?望之.?残象聚落$", raw="盲望之塌残象聚落"),
        Language.EN: RegexStr(flex_ws(r"^Starblind Crashsite"), raw=r"Starblind Crashsite Tacet Discord Nest"),
    },
    I18nText.RebirthUplandsTacetDiscordNest: {
        Language.ZH: RegexStr(r"复生丘原残象聚落$", raw="复生丘原残象聚落"),
        Language.EN: RegexStr(flex_ws(r"^Rebirth Uplands"), raw=r"Rebirth Uplands Tacet Discord Nest"),
    },
    I18nText.StagnantRunTacetDiscordNest: {
        Language.ZH: RegexStr(r"陷足流川残象聚落$", raw="陷足流川残象聚落"),
        Language.EN: RegexStr(flex_ws(r"^Stagnant Run"), raw=r"Stagnant Run Tacet Discord Nest"),
    },
    I18nText.TacetDiscordDefeated: {
        Language.ZH: RegexStr(r"^已击败残象.*\d.*", raw=r"已击败残象:0/48"),
        Language.EN: RegexStr(flex_ws(r"^Tacet Discords Defeated.*\d.*"), raw=r"Tacet Discords Defeated: 0/48"),
    },

    ### ------- Guidebook MaterialCollection NightmarePurification -------
    I18nText.HonamiCityNightmareNest: {
        Language.ZH: RegexStr(r"^.?波市梦.?聚落$", raw="穂波市梦魇聚落"),
        Language.ZH_TW: RegexStr(r"^.?波市夢.?聚落$", raw="穗波市夢魘聚落"),
        Language.EN: RegexStr(flex_ws(r"^Honami City"), raw="Honami City Nightmare Nest"),
    },
    I18nText.ThreeHeroesCrestNightmareNest: {
        Language.ZH: RegexStr(r"^三王峰梦.?聚落$", raw="三王峰梦魇聚落"),
        Language.ZH_TW: RegexStr(r"^三王峰夢.?聚落$", raw="三王峰夢魘聚落"),
        Language.EN: RegexStr(flex_ws(r"^Three Heroes.*?Crest"), raw="Three Heroes' Crest: Nightmare Nest"),
    },
    I18nText.TidelineVergeNightmareNest: {
        Language.ZH: RegexStr(r"^.?痕岩.?梦.?聚落$", raw="潮痕岩滩梦魇聚落"),
        Language.ZH_TW: RegexStr(r"^.?痕岩.?夢.?聚落$", raw="潮痕岩灘夢魘聚落"),
        Language.EN: RegexStr(flex_ws(r"^Tideline Verge"), raw="Tideline Verge Nightmare Nest"),
    },
    I18nText.TheWastelandsNightmareNest: {
        Language.ZH: RegexStr(r"^受.?地梦.?聚落$", raw="受蚀地梦魇聚落"),
        Language.ZH_TW: RegexStr(r"^受.?地夢.?聚落$", raw="受蝕地夢魘聚落"),
        Language.EN: RegexStr(flex_ws(r"^The Wastelands"), raw="The Wastelands Nightmare Nest"),
    },
    I18nText.FallenGraveNightmareNest: {
        Language.ZH: RegexStr(r"^千.?沉岛梦.?聚落$", raw="千殁沉岛梦魇聚落"),
        Language.ZH_TW: RegexStr(r"^千.?沉島夢.?聚落$", raw="千歿沉島夢魘聚落"),
        Language.EN: RegexStr(flex_ws(r"^Fallen Grave"), raw="Fallen Grave Nightmare Nest"),
    },
    # 聚落副本文本
    I18nText.DungeonNightmarePurification: {
        Language.ZH: RegexStr(r"^.{0,1}梦.?.?除", raw="梦魇祓除"),
        Language.ZH_TW: RegexStr(r"^.{0,1}夢.?.?除", raw="夢魘祓除"),
        Language.EN: RegexStr(
            flex_ws(r"^.{0,2}ightmare Purification"),
            raw="Nightmare Purification"
        ),
    },
    I18nText.ThisNightmareNestHasBeenPurified: {
        Language.ZH: RegexStr(r"^.{0,2}聚落梦.?已", raw="该聚落梦魇已祓除"),
        Language.ZH_TW: RegexStr(r"^.{0,2}聚落夢.?已", raw="該聚落夢魘已祓除"),
        Language.EN: RegexStr(
            flex_ws(r"^.{0,2}his Nightmare Nest has"),
            raw="This Nightmare Nest has been purified"
        ),
    },
    I18nText.ThisNightmareNestWillBeRefreshedTomorrow: {
        Language.ZH: RegexStr(r"聚落的梦.?将于明日刷新", raw="该聚落的梦魇将于明日刷新"),
        Language.ZH_TW: RegexStr(r"聚落的夢.?將於明日刷新", raw="該聚落的夢魘將於明日刷新"),
        Language.EN: RegexStr(
            flex_ws(r"^This Nightmare Nest will be ref"),
            raw="This Nightmare Nest will be refreshed tomorrow"
        ),
    },

    ## ------- Guidebook EnemyTracing -------
    I18nText.Detect: {
        Language.ZH: RegexStr(r"^探测$", raw="探测"),
        Language.EN: RegexStr(flex_ws(r"^Detect$"), raw="Detect"),
    },
    I18nText.EnemyTracingSearch: {
        Language.ZH: RegexStr(r"^输入搜索内容$", raw="输入搜索内容"),
        Language.EN: RegexStr(flex_ws(r"^Search$"), raw="Search"),
    },
    I18nText.NoDetectableResult: {
        Language.ZH: RegexStr(r"^暂无搜索结果$", raw="暂无搜索结果"),
        Language.EN: RegexStr(flex_ws(r"^No detectable result$"), raw="No detectable result"),
    },
    I18nText.DetectionTargetNotFound: {
        Language.ZH: RegexStr(r"找不到探测目标", raw="找不到探测目标"),
        Language.EN: RegexStr(flex_ws(r"Detection target not found"), raw="Detection target not found"),
    },
    I18nText.EnemyDefeat: {
        Language.ZH: RegexStr(r"(击败|对战|泰缇斯系统|凶戾之齿|倦怠之翼|妒恨之眼|(无.?之舌)|(.?越之矛)|(.?妄之爪)|爱欲之容|盖希诺姆|(愚执之.?)|背誓之脊|遗恨之指|异海归途|荣光的灰.?)", raw="击败"),
        Language.EN: RegexStr(flex_ws(r"Defeat"), raw="Defeat"),
    },

    # ------- Team -------
    I18nText.QuickSetup: {
        Language.ZH: RegexStr(r"^快速编队$", raw="快速编队"),
        Language.EN: RegexStr(flex_ws(r"^Quick Setup$"), raw="Quick Setup"),
    },
    I18nText.Deployed: {
        Language.ZH: RegexStr(r"^已出战$", raw="已出战"),
        Language.EN: RegexStr(flex_ws(r"^Deployed$"), raw="Deployed"),
    },
    I18nText.Deploy: {
        Language.ZH: RegexStr(r"^出战$", raw="出战"),
        Language.EN: RegexStr(flex_ws(r"^Deploy$"), raw="Deploy"),
    },
    I18nText.ResonatorDowned: {
        Language.ZH: RegexStr(r"^失去意识$", raw="失去意识"),
        Language.EN: RegexStr(flex_ws(r"^Resonator Downed$"), raw="Resonator Downed"),
    },
    # instance
    I18nText.StartChallenge: {
        Language.ZH: RegexStr(r"^.{0,1}开启挑战$", raw="开启挑战"),
        Language.EN: RegexStr(flex_ws(r"^.{0,2}tart Challenge$"), raw=r"Start Challenge"),
    },

    # ------- Mail -------
    I18nText.Mailbox: {
        Language.ZH: RegexStr(r"^全部邮件", raw="全部邮件"),
        Language.EN: RegexStr(flex_ws(r"Mailbox"), raw="Mailbox"),
    },
    I18nText.MailClaimAll: {
        Language.ZH: RegexStr(r"^全部领取", raw="全部领取"),
        Language.EN: RegexStr(flex_ws(r"Claim All"), raw="Claim All"),
    },
    I18nText.NoMailToClaim: {
        Language.ZH: RegexStr(r"^当前没有邮件$", raw="当前没有邮件"),
        Language.EN: RegexStr(flex_ws(r"^No Mail to claim$"), raw="No Mail to claim"),
    },

    # ------- (Overworld) TacetDiscordNest -------
    I18nText.ClearTheTacetDiscordNest: {
        Language.ZH: RegexStr(r"清?理聚落中的残象?", raw="清理聚落中的残象"),
        Language.EN: RegexStr(flex_ws(r"Clear the Tacet Discord Nest"), raw="Clear the Tacet Discord Nest"),
    },
    I18nText.TacetDiscordNestCleared: {
        Language.ZH: RegexStr(r"残?象聚落已清理?", raw="残象聚落已清理"),
        Language.EN: RegexStr(flex_ws(r"Tacet Discord Nest Cleared"), raw="Tacet Discord Nest Cleared"),
    },
    I18nText.ClearTheTacetDiscordNestMengzhou: {
        Language.ZH: RegexStr(r"(清.|剿)残象聚落?", raw="清剿残象聚落"),
        Language.EN: RegexStr(flex_ws(r"Clear the Tacet Discord Nest"), raw="Clear the Tacet Discord Nest"),
    },
    I18nText.TacetDiscordNestClearedMengzhou: {
        Language.ZH: RegexStr(r"残?象聚落已清剿?", raw="残象聚落已清剿"),
        Language.EN: RegexStr(flex_ws(r"Tacet Discord Nest Cleared"), raw="Tacet Discord Nest Cleared"),
    },
    I18nText.RefreshesTomorrow: {
        Language.ZH: RegexStr(r"^(等待)?明日刷新$", raw="明日刷新"),
        Language.EN: RegexStr(flex_ws(r"^Refreshes tomorrow$"), raw="Refreshes tomorrow"),
    },

    # ------- 大世界拾取材料 -------
    I18nText.PickAbsorb: {
        Language.ZH: RegexStr(r"吸收$", raw="吸收"),
        Language.EN: RegexStr(flex_ws(r"Absorb$"), raw="Absorb"),
    },
    I18nText.PickPickUp: {
        Language.ZH: RegexStr(r"拾取$", raw="拾取"),
        Language.EN: RegexStr(flex_ws(r"Pick Up$"), raw="Pick Up"),
    },
    I18nText.PickActivate: {
        Language.ZH: RegexStr(r"^激活$", raw="激活"),
        Language.EN: RegexStr(flex_ws(r"^Activate$"), raw="Activate"),
    },
    I18nText.PickLotusSeeds: {
        Language.ZH: RegexStr(r"莲实$", raw="莲实"),
        Language.EN: RegexStr(flex_ws(r"Lotus Seeds$"), raw="Lotus Seeds"),
    },
    I18nText.PickClimbingFig: {
        Language.ZH: RegexStr(r"木莲$", raw="木莲"),
        Language.EN: RegexStr(flex_ws(r"Climbing Fig$"), raw="Climbing Fig"),
    },
    I18nText.PickIris: {
        Language.ZH: RegexStr(r"鸢尾花$", raw="鸢尾花"),
        Language.EN: RegexStr(flex_ws(r"Iris$"), raw="Iris"),
    },
    I18nText.PickTerraspawnFungus: {
        Language.ZH: RegexStr(r"地涌莲$", raw="地涌莲"),
        Language.EN: RegexStr(flex_ws(r"Terraspawn Fungus$"), raw="Terraspawn Fungus"),
    },
    I18nText.PickLanternberry: {
        Language.ZH: RegexStr(r"灯笼果$", raw="灯笼果"),
        Language.EN: RegexStr(flex_ws(r"Lanternberry$"), raw="Lanternberry"),
    },
    I18nText.PickPecokFlower: {
        Language.ZH: RegexStr(r"金阳凤$", raw="金阳凤"),
        Language.EN: RegexStr(flex_ws(r"Pecok Flower$"), raw="Pecok Flower"),
    },
    I18nText.PickCoriolus: {
        Language.ZH: RegexStr(r"云芝$", raw="云芝"),
        Language.EN: RegexStr(flex_ws(r"Coriolus$"), raw="Coriolus"),
    },
    I18nText.PickWintryBell: {
        Language.ZH: RegexStr(r"傲寒钟$", raw="傲寒钟"),
        Language.EN: RegexStr(flex_ws(r"Wintry Bell$"), raw="Wintry Bell"),
    },
    I18nText.PickVioletCoral: {
        Language.ZH: RegexStr(r"紫珊瑚$", raw="紫珊瑚"),
        Language.EN: RegexStr(flex_ws(r"Violet Coral$"), raw="Violet Coral"),
    },
    I18nText.PickBittberry: {
        Language.ZH: RegexStr(r"金铃子$", raw="金铃子"),
        Language.EN: RegexStr(flex_ws(r"Bittberry$"), raw="Bittberry"),
    },
    I18nText.PickPearlLeaf: {
        Language.ZH: RegexStr(r"珍珠草$", raw="珍珠草"),
        Language.EN: RegexStr(flex_ws(r"Pearl Leaf$"), raw="Pearl Leaf"),
    },
    I18nText.PickDewvetch: {
        Language.ZH: RegexStr(r"云露$", raw="云露"),
        Language.EN: RegexStr(flex_ws(r"Dewvetch$"), raw="Dewvetch"),
    },
    I18nText.PickNoctemint: {
        Language.ZH: RegexStr(r"夜息香$", raw="夜息香"),
        Language.EN: RegexStr(flex_ws(r"Noctemint$"), raw="Noctemint"),
    },
    I18nText.PickHoneysuckle: {
        Language.ZH: RegexStr(r"鸳鸯花$", raw="鸳鸯花"),
    },
    I18nText.PickPerilla: {
        Language.ZH: RegexStr(r"香苏$", raw="香苏"),
        Language.EN: RegexStr(flex_ws(r"Perilla$"), raw="Perilla"),
    },
    I18nText.PickAngelica: {
        Language.ZH: RegexStr(r"清芬草$", raw="清芬草"),
        Language.EN: RegexStr(flex_ws(r"Angelica$"), raw="Angelica"),
    },
    I18nText.PickLemongrass: {
        Language.ZH: RegexStr(r"香柠草$", raw="香柠草"),
        Language.EN: RegexStr(flex_ws(r"Lemongrass$"), raw="Lemongrass"),
    },
    I18nText.PickErodorchid: {
        Language.ZH: RegexStr(r"蚀夜幽兰$", raw="蚀夜幽兰"),
        Language.EN: RegexStr(flex_ws(r"Erodorchid$"), raw="Erodorchid"),
    },
    I18nText.PickWaterlamp: {
        Language.ZH: RegexStr(r"水灯花$", raw="水灯花"),
        Language.EN: RegexStr(flex_ws(r"Waterlamp$"), raw="Waterlamp"),
    },
    I18nText.PickBunnywort: {
        Language.ZH: RegexStr(r"月藻$", raw="月藻"),
        Language.EN: RegexStr(flex_ws(r"Bunnywort$"), raw="Bunnywort"),
    },
    I18nText.PickChromeshell: {
        Language.ZH: RegexStr(r"锦色贝$", raw="锦色贝"),
        Language.EN: RegexStr(flex_ws(r"Chromeshell$"), raw="Chromeshell"),
    },
    I18nText.PickDripsnail: {
        Language.ZH: RegexStr(r"雨声蜗$", raw="雨声蜗"),
        Language.EN: RegexStr(flex_ws(r"Dripsnail$"), raw="Dripsnail"),
    },
    I18nText.PickCliffrecluse: {
        Language.ZH: RegexStr(r"崖仙子$", raw="崖仙子"),
        Language.EN: RegexStr(flex_ws(r"Cliffrecluse$"), raw="Cliffrecluse"),
    },
    I18nText.PickUmbragricus: {
        Language.ZH: RegexStr(r"伞下客$", raw="伞下客"),
        Language.EN: RegexStr(flex_ws(r"Umbragricus$"), raw="Umbragricus"),
    },
    I18nText.PickGemberry: {
        Language.ZH: RegexStr(r"龙衔珠$", raw="龙衔珠"),
        Language.EN: RegexStr(flex_ws(r"Gemberry$"), raw="Gemberry"),
    },
    I18nText.PickGloomSlough: {
        Language.ZH: RegexStr(r"隐火蜕$", raw="隐火蜕"),
        Language.EN: RegexStr(flex_ws(r"Gloom Slough$"), raw="Gloom Slough"),
    },
    I18nText.PickPavoPlum: {
        Language.ZH: RegexStr(r"雀翎果$", raw="雀翎果"),
        Language.EN: RegexStr(flex_ws(r"Pavo Plum$"), raw="Pavo Plum"),
    },
    I18nText.PickLoongsPearl: {
        Language.ZH: RegexStr(r"龙吐珠$", raw="龙吐珠"),
        Language.EN: RegexStr(flex_ws(r"Loong.?s Pearl$"), raw="Loong's Pearl"),
    },
    I18nText.PickSilverLotus: {
        Language.ZH: RegexStr(r"银雪莲$", raw="银雪莲"),
        Language.EN: RegexStr(flex_ws(r"Silver Lotus$"), raw="Silver Lotus"),
    },
    I18nText.PickNova: {
        Language.ZH: RegexStr(r"[暂智雪]星$", raw="暂星"),
        Language.EN: RegexStr(flex_ws(r"Nova$"), raw="Nova"),
    },
    I18nText.PickAirsailer: {
        Language.ZH: RegexStr(r".?空鱼$", raw="溯空鱼"),
        Language.EN: RegexStr(flex_ws(r"Airsailer$"), raw="Airsailer"),
    },
    I18nText.PickSeaFlytrap: {
        Language.ZH: RegexStr(r"伪贝母$", raw="伪贝母"),
        Language.EN: RegexStr(flex_ws(r"Sea Flytrap$"), raw="Sea Flytrap"),
    },
    I18nText.PickLaurusSprouts: {
        Language.ZH: RegexStr(r"月桂丛$", raw="月桂丛", desc="月桂丛拾取后是桂实、桂叶"),
        Language.EN: RegexStr(flex_ws(r"Laurus Sprouts$"), raw="Laurus Sprouts"),
    },
    I18nText.PickGoldcrestScarab: {
        Language.ZH: RegexStr(r"盾金龟$", raw="盾金龟"),
        Language.EN: RegexStr(flex_ws(r"Goldcrest Scarab$"), raw="Goldcrest Scarab"),
    },
    I18nText.PickSeaBunny: {
        Language.ZH: RegexStr(r"多肉海兔$", raw="多肉海兔", desc="多肉海兔拾取后是毒莴裙藻，击杀是海兔肉"),
        Language.EN: RegexStr(flex_ws(r"Sea Bunny$"), raw="Sea Bunny"),
    },
    I18nText.PickHeliobaneFungia: {
        Language.ZH: RegexStr(r"毒莴裙藻$", raw="毒莴裙藻"),
        Language.EN: RegexStr(flex_ws(r"Heliobane Fungia$"), raw="Heliobane Fungia"),
    },
    I18nText.PickBellCrab: {
        Language.ZH: RegexStr(r"铛铛蟹$", raw="铛铛蟹"),
        Language.EN: RegexStr(flex_ws(r"Bell Crab$"), raw="Bell Crab"),
    },
    I18nText.PickMasticNuvola: {
        Language.ZH: RegexStr(r"云凝乳香$", raw="云凝乳香"),
        Language.EN: RegexStr(flex_ws(r"Mastic Nuvola$"), raw="Mastic Nuvola"),
    },
    I18nText.PickSunflareEverlasting: {
        Language.ZH: RegexStr(r"日冕菊$", raw="日冕菊"),
        Language.EN: RegexStr(flex_ws(r"Sunflare Everlasting$"), raw="Sunflare Everlasting"),
    },
    I18nText.PickViscumBerry: {
        Language.ZH: RegexStr(r"青枝果$", raw="青枝果"),
        Language.EN: RegexStr(flex_ws(r"Viscum Berry$"), raw="Viscum Berry"),
    },
    I18nText.PickFelicitousOlives: {
        Language.ZH: RegexStr(r"垂青橄榄$", raw="垂青橄榄"),
        Language.EN: RegexStr(flex_ws(r"Felicitous Olives$"), raw="Felicitous Olives"),
    },
    I18nText.PickGoldenFleece: {
        Language.ZH: RegexStr(r"金羊毛.?$", raw="金羊毛"),
        Language.EN: RegexStr(flex_ws(r"Golden Fleece$"), raw="Golden Fleece"),
    },
    I18nText.PickSwordAcorus: {
        Language.ZH: RegexStr(r"剑菖蒲$", raw="剑菖蒲"),
        Language.EN: RegexStr(flex_ws(r"Sword Acorus$"), raw="Sword Acorus"),
    },
    I18nText.PickEdodes: {
        Language.ZH: RegexStr(r"花[蕈草]$", raw="花蕈"),
        Language.EN: RegexStr(flex_ws(r"Edodes$"), raw="Edodes"),
    },
    I18nText.PickBellePoppy: {
        Language.ZH: RegexStr(r"妙.?花$", raw="妙弋花"),
        Language.EN: RegexStr(flex_ws(r"Belle Poppy$"), raw="Belle Poppy"),
    },
    I18nText.PickCaltrop: {
        Language.ZH: RegexStr(r"白花菱$", raw="白花菱", desc="白花菱拾取后是菱果"),
        Language.EN: RegexStr(flex_ws(r"Caltrop$"), raw="Caltrop"),
    },
    I18nText.PickViola: {
        Language.ZH: RegexStr(r"地丁.$", raw="地丁堇"),
        Language.EN: RegexStr(flex_ws(r"Viola$"), raw="Viola"),
    },
    I18nText.PickFirecrackerJewelweed: {
        Language.ZH: RegexStr(r"礼花.?$", raw="礼花蒴"),
        Language.EN: RegexStr(flex_ws(r"Firecracker Jewelweed$"), raw="Firecracker Jewelweed"),
    },
    I18nText.PickSeasideCendrelis: {
        Language.ZH: RegexStr(r"海浮棘$", raw="海浮棘"),
        Language.EN: RegexStr(flex_ws(r"Seaside Cendrelis$"), raw="Seaside Cendrelis"),
    },
    I18nText.PickOaknut: {
        Language.ZH: RegexStr(r"栎木果$", raw="栎木果"),
        Language.EN: RegexStr(flex_ws(r"Oaknut$"), raw="Oaknut"),
    },
    I18nText.PickBambooIris: {
        Language.ZH: RegexStr(r"扁竹花$", raw="扁竹花"),
        Language.EN: RegexStr(flex_ws(r"Bamboo Iris$"), raw="Bamboo Iris"),
    },
    I18nText.PickBloodleafViburnum: {
        Language.ZH: RegexStr(r"血叶荚.?$", raw="血叶荚蒾"),
        Language.EN: RegexStr(flex_ws(r"Bloodleaf Viburnum$"), raw="Bloodleaf Viburnum"),
    },
    I18nText.PickAbyssLuminary: {
        Language.ZH: RegexStr(r"暗渊引灯$", raw="暗渊引灯"),
        Language.EN: RegexStr(flex_ws(r"Abyss Luminary$"), raw="Abyss Luminary"),
    },
    I18nText.PickAfterlife: {
        Language.ZH: RegexStr(r"来生.?$", raw="来生"),
        Language.EN: RegexStr(flex_ws(r"Afterlife$"), raw="Afterlife"),
    },
    I18nText.PickPaintedMantisShrimp: {
        Language.ZH: RegexStr(r"彩饰螳螂虾$", raw="彩饰螳螂虾", desc="彩饰螳螂虾拾取后是虾肉"),
        Language.EN: RegexStr(flex_ws(r"Painted Mantis Shrimp$"), raw="Painted Mantis Shrimp"),
    },
    I18nText.PickSliverglowBloom: {
        Language.ZH: RegexStr(r"见月花$", raw="见月花"),
        Language.EN: RegexStr(flex_ws(r"Sliverglow Bloom$"), raw="Sliverglow Bloom"),
    },
    I18nText.PickLuminousCalendula: {
        Language.ZH: RegexStr(r"辉光金盏$", raw="辉光金盏"),
        Language.EN: RegexStr(flex_ws(r"Luminous Calendula$"), raw="Luminous Calendula"),
    },
    I18nText.PickStoneRose: {
        Language.ZH: RegexStr(r"石蔷薇$", raw="石蔷薇"),
        Language.EN: RegexStr(flex_ws(r"Stone Rose$"), raw="Stone Rose"),
    },
    I18nText.PickSummerFlower: {
        Language.ZH: RegexStr(r"长夏花$", raw="长夏花"),
        Language.EN: RegexStr(flex_ws(r"Summer Flower$"), raw="Summer Flower"),
    },
    I18nText.PickCreepingTorchpineNeedle: {
        Language.ZH: RegexStr(r"[葡匍]炬松针?$", raw="匍炬松针", desc="匍炬松、匍炬松针拾取后是松塔"),
        Language.EN: RegexStr(flex_ws(r"Creeping Torchpine Needle$"), raw="Creeping Torchpine Needle"),
    },
    I18nText.PickDuskHoneypot: {
        Language.ZH: RegexStr(r"黄昏蜜罐$", raw="黄昏蜜罐"),
        Language.EN: RegexStr(flex_ws(r"Dusk Honeypot$"), raw="Dusk Honeypot"),
    },
    I18nText.PickFernSpore: {
        Language.ZH: RegexStr(r"蕨团蕨$", raw="蕨团蕨"),
        Language.EN: RegexStr(flex_ws(r"Fern Spore$"), raw="Fern Spore"),
    },
    I18nText.PickCradleLichen: {
        Language.ZH: RegexStr(r"[襁强][褓保]岩绒$", raw="襁褓岩绒"),
        Language.EN: RegexStr(flex_ws(r"Cradle Lichen$"), raw="Cradle Lichen"),
    },
    # I18nText.PickJadeWood: {
    #     Language.ZH: RegexStr(r"玉化木$", raw="玉化木"),
    # },
    I18nText.PickGeminiSpore: {
        Language.ZH: RegexStr(r"双子.?星$", raw="双子蕈星"),
        Language.EN: RegexStr(flex_ws(r"Gemini Spore$"), raw="Gemini Spore"),
    },
    I18nText.PickRimewisp: {
        Language.ZH: RegexStr(r"霜信花$", raw="霜信花"),
        Language.EN: RegexStr(flex_ws(r"Rimewisp$"), raw="Rimewisp"),
    },
    I18nText.PickArithmeticShell: {
        Language.ZH: RegexStr(r"螺算石母$", raw="螺算石母"),
        Language.EN: RegexStr(flex_ws(r"Arithmetic Shell$"), raw="Arithmetic Shell"),
    },
    I18nText.PickWaxweaverWeb: {
        Language.ZH: RegexStr(r"白蜡蛛网$", raw="白蜡蛛网"),
        Language.EN: RegexStr(flex_ws(r"Waxweaver Web$"), raw="Waxweaver Web"),
    },
    I18nText.PickEdelschnee: {
        Language.ZH: RegexStr(r"雪抚绒$", raw="雪抚绒"),
        Language.EN: RegexStr(flex_ws(r"Edelschnee$"), raw="Edelschnee"),
    },
    I18nText.PickMossAmber: {
        Language.ZH: RegexStr(r"时苔茧$", raw="时苔茧"),
        Language.EN: RegexStr(flex_ws(r"Moss Amber$"), raw="Moss Amber"),
    },
    I18nText.PickFoxtailKelp: {
        Language.ZH: RegexStr(r"狐尾蒲藻$", raw="狐尾蒲藻"),
        Language.EN: RegexStr(flex_ws(r"Foxtail Kelp$"), raw="Foxtail Kelp"),
    },
    I18nText.PickFrostwort: {
        Language.ZH: RegexStr(r"寒(地星|星地)苔$", raw="寒地星苔", desc="寒地星苔"),
        Language.EN: RegexStr(flex_ws(r"Frostwort$"), raw="Frostwort"),
    },
    I18nText.PickDreamOfStars: {
        Language.ZH: RegexStr(r"星之梦$", raw="星之梦"),
        Language.EN: RegexStr(flex_ws(r"Dream of Stars$"), raw="Dream of Stars"),
    },
    I18nText.PickRedbell: {
        Language.ZH: RegexStr(r"赤铃兰$", raw="赤铃兰"),
        Language.EN: RegexStr(flex_ws(r"Redbell$"), raw="Redbell"),
    },
    I18nText.PickForgetMeNot: {
        Language.ZH: RegexStr(r"勿忘我.?$", raw="勿忘我"),
        Language.EN: RegexStr(flex_ws(r"Forget.?Me.?Not$"), raw="Forget-Me-Not"),
    },
    I18nText.PickPrismFruit: {
        Language.ZH: RegexStr(r"折光果$", raw="折光果"),
        Language.EN: RegexStr(flex_ws(r"Prism Fruit$"), raw="Prism Fruit"),
    },
    I18nText.PickPastReveries: {
        Language.ZH: RegexStr(r"往昔幻梦$", raw="往昔幻梦"),
        Language.EN: RegexStr(flex_ws(r"Past Reveries$"), raw="Past Reveries"),
    },
    I18nText.PickCloudperchSeed: {
        Language.ZH: RegexStr(r"栖云翼$", raw="栖云翼"),
        Language.EN: RegexStr(flex_ws(r"Cloudperch Seed$"), raw="Cloudperch Seed"),
    },
    I18nText.PickFlowborneDream: {
        Language.ZH: RegexStr(r"游霞惊梦$", raw="游霞惊梦"),
        Language.EN: RegexStr(flex_ws(r"Flowborne Dream$"), raw="Flowborne Dream"),
    },
    I18nText.PickBladeBlossom: {
        Language.ZH: RegexStr(r"白刃.?$", raw="白刃繁"),
        Language.EN: RegexStr(flex_ws(r"Blade Blossom$"), raw="Blade Blossom"),
    },
    I18nText.PickUncrackedJade: {
        Language.ZH: RegexStr(r"未琢玉$", raw="未琢玉"),
        Language.EN: RegexStr(flex_ws(r"Uncracked Jade$"), raw="Uncracked Jade"),
    },
    I18nText.PickClimberShoots: {
        Language.ZH: RegexStr(r"登青云$", raw="登青云"),
        Language.EN: RegexStr(flex_ws(r"Climber Shoots$"), raw="Climber Shoots"),
    },
    I18nText.PickWhiteJadeBeauty: {
        Language.ZH: RegexStr(r"白玉美人$", raw="白玉美人"),
        Language.EN: RegexStr(flex_ws(r"White Jade Beauty$"), raw="White Jade Beauty"),
    },
    I18nText.PickOpusStone: {
        Language.ZH: RegexStr(r".?音石$", raw="洄音石"),
        Language.EN: RegexStr(flex_ws(r"Opus Stone$"), raw="Opus Stone"),
    },
    I18nText.PickLeafweaver: {
        Language.ZH: RegexStr(r"叶中匠$", raw="叶中匠"),
        Language.EN: RegexStr(flex_ws(r"Leafweaver$"), raw="Leafweaver"),
    },
    I18nText.PickFloralCrestJade: {
        Language.ZH: RegexStr(r".?华璧$", raw="玟华璧"),
        Language.EN: RegexStr(flex_ws(r"Floral Crest Jade$"), raw="Floral Crest Jade"),
    },
    # 3.7
    I18nText.PickBloomOfHearkening: {
        Language.ZH: RegexStr(r"倾念华$", raw="倾念华"),
        Language.EN: RegexStr(flex_ws(r"Bloom of Hearkening$"), raw="Bloom of Hearkening"),
    },
    I18nText.PickMiasmicBranch: {
        Language.ZH: RegexStr(r".?痕残株$", raw="瘴痕残株"),
        Language.EN: RegexStr(flex_ws(r"Miasmic Branch$"), raw="Miasmic Branch"),
    },
    # 3.8
    I18nText.PickReverieLily: {
        Language.ZH: RegexStr(r"绮梦百合$", raw="绮梦百合"),
        Language.EN: RegexStr(flex_ws(r"Reverie Lily$"), raw="Reverie Lily"),
    },
    # 4.0
    I18nText.PickCaltropUrchin: {
        Language.ZH: RegexStr(r"^.?.?.?海胆$", raw="蒺藜海胆"),
        Language.EN: RegexStr(flex_ws(r"Caltrop Urchin$"), raw="Caltrop Urchin"),
    },
    I18nText.PickTumbleglobe: {
        Language.ZH: RegexStr(r"风追.?$", raw="风追蓟"),
        Language.EN: RegexStr(flex_ws(r"Tumbleglobe$"), raw="Tumbleglobe"),
    },
    I18nText.PickTongueBloomstalk: {
        Language.ZH: RegexStr(r"舌花.?$", raw="舌花薹"),
        Language.EN: RegexStr(flex_ws(r"Tongue Bloomstalk$"), raw="Tongue Bloomstalk"),
    },
    I18nText.PickCoralSalt: {
        Language.ZH: RegexStr(r"珊瑚盐$", raw="珊瑚盐"),
        Language.EN: RegexStr(flex_ws(r"Coral Salt$"), raw="Coral Salt"),
    },
    I18nText.PickButterfruit: {
        Language.ZH: RegexStr(r"油棘果$", raw="油棘果"),
        Language.EN: RegexStr(flex_ws(r"Butterfruit$"), raw="Butterfruit"),
    },
    I18nText.PickNightwatchGinseng: {
        Language.ZH: RegexStr(r"守夜参$", raw="守夜参"),
        Language.EN: RegexStr(flex_ws(r"Nightwatch Ginseng$"), raw="Nightwatch Ginseng"),
    },
    I18nText.PickAbyssalHorror: {
        Language.ZH: RegexStr(r"海底谭.?$", raw="海底谭"),
        Language.EN: RegexStr(flex_ws(r"Abyssal Horror.?$"), raw="Abyssal Horror"),
    },
    I18nText.PickAngelMirage: {
        Language.ZH: RegexStr(r"天使.?影$", raw="天使蜃影"),
        Language.EN: RegexStr(flex_ws(r"Angel Mirage$"), raw="Angel Mirage"),
    },
    I18nText.PickBloodAndMarrow: {
        Language.ZH: RegexStr(r"血与.?.?$", raw="血与髓"),
        Language.EN: RegexStr(flex_ws(r"Blood and Marrow.?$"), raw="Blood and Marrow"),
    },
    I18nText.PickLuckyGold: {
        Language.ZH: RegexStr(r"好运金.?$", raw="好运金"),
        Language.EN: RegexStr(flex_ws(r"Lucky Gold.?$"), raw="Lucky Gold"),
    },
    I18nText.PickInverseCrystal: {
        Language.ZH: RegexStr(r"相流晶$", raw="相流晶"),
        Language.EN: RegexStr(flex_ws(r"Inverse Crystal$"), raw="Inverse Crystal"),
    },
    I18nText.PickShellCreditX20: {
        Language.ZH: RegexStr(r"^.?贝币x\d0$", raw="贝币x20"),
        Language.EN: RegexStr(flex_ws(r"^.?Shell Creditx\d0$"), raw="Shell Creditx20"),
    },
    # 通用
    I18nText.PickSilverBandedLizard: {
        Language.ZH: RegexStr(r"银环蜥$", raw="银环蜥"),
        Language.EN: RegexStr(flex_ws(r"Silver.?Banded Lizard$"), raw="Silver-Banded Lizard"),
    },
    I18nText.PickAzureLizard: {
        Language.ZH: RegexStr(r"蓝棘蜥$", raw="蓝棘蜥"),
        Language.EN: RegexStr(flex_ws(r"Azure Lizard$"), raw="Azure Lizard"),
    },
    I18nText.PickGreenPitLizard: {
        Language.ZH: RegexStr(r"青竹蜥$", raw="青竹蜥"),
        Language.EN: RegexStr(flex_ws(r"Green Pit Lizard$"), raw="Green Pit Lizard"),
    },
    I18nText.PickBlackStripedFrog: {
        Language.ZH: RegexStr(r"黑纹蛙$", raw="黑纹蛙"),
        Language.EN: RegexStr(flex_ws(r"Black-Striped Frog$"), raw="Black-Striped Frog"),
    },
    I18nText.PickGoldenbackFrog: {
        Language.ZH: RegexStr(r"金背蛙$", raw="金背蛙"),
        Language.EN: RegexStr(flex_ws(r"Goldenback Frog$"), raw="Goldenback Frog"),
    },
    I18nText.PickGoldenringedDragonfly: {
        Language.ZH: RegexStr(r"金环蜓$", raw="金环蜓"),
        Language.EN: RegexStr(flex_ws(r"Golden-ringed Dragonfly$"), raw="Golden-ringed Dragonfly"),
    },
    I18nText.PickBlueFeatherButterfly: {
        Language.ZH: RegexStr(r"蓝羽蝶$", raw="蓝羽蝶"),
        Language.EN: RegexStr(flex_ws(r"Blue Feather Butterfly$"), raw="Blue Feather Butterfly"),
    },
    I18nText.PickRedFeatherButterfly: {
        Language.ZH: RegexStr(r"赤羽蝶$", raw="赤羽蝶"),
        Language.EN: RegexStr(flex_ws(r"Red Feather Butterfly$"), raw="Red Feather Butterfly"),
    },
    I18nText.PickFeather: {
        Language.ZH: RegexStr(r"羽毛$", raw="羽毛"),
        Language.EN: RegexStr(flex_ws(r"Feather$"), raw="Feather"),
    },
    I18nText.PickChrysopa: {
        Language.ZH: RegexStr(r"叶翅.?$", raw="叶翅蛉"),
        Language.EN: RegexStr(flex_ws(r"Chrysopa$"), raw="Chrysopa"),
    },
    I18nText.PickPhoenixButterfly: {
        Language.ZH: RegexStr(r".?凤蝶$", raw="霄凤蝶"),
        Language.EN: RegexStr(flex_ws(r"Phoenix Butterfly$"), raw="Phoenix Butterfly"),
    },
    I18nText.PickFowl: {
        Language.ZH: RegexStr(r"禽肉$", raw="禽肉"),
        Language.EN: RegexStr(flex_ws(r"Fowl$"), raw="Fowl"),
    },
    I18nText.PickBirdEgg: {
        Language.ZH: RegexStr(r"鸟蛋$", raw="鸟蛋"),
        Language.EN: RegexStr(flex_ws(r"Bird Egg$"), raw="Bird Egg"),
    },
    I18nText.PickRawMeat: {
        Language.ZH: RegexStr(r"兽肉$", raw="兽肉"),
        Language.EN: RegexStr(flex_ws(r"Raw Meat$"), raw="Raw Meat"),
    },
    I18nText.PickFish: {
        Language.ZH: RegexStr(r"鱼肉$", raw="鱼肉"),
        Language.EN: RegexStr(flex_ws(r"Fish$"), raw="Fish"),
    },
    I18nText.PickTetra: {
        Language.ZH: RegexStr(r"群彩$", raw="群彩"),
        Language.EN: RegexStr(flex_ws(r"Tetra$"), raw="Tetra"),
    },
    I18nText.PickSuspiciousChest: {
        Language.ZH: RegexStr(r"可疑的宝箱$", raw="可疑的宝箱"),
        Language.EN: RegexStr(flex_ws(r"Suspicious Chest$"), raw="Suspicious Chest"),
    },
    I18nText.PickBasicSupplyChest: {
        Language.ZH: RegexStr(r"朴素奇藏箱$", raw="朴素奇藏箱"),
        Language.EN: RegexStr(flex_ws(r"Basic Supply Chest$"), raw="Basic Supply Chest"),
    },
    I18nText.PickStandardSupplyChest: {
        Language.ZH: RegexStr(r"基准奇藏箱$", raw="基准奇藏箱"),
        Language.EN: RegexStr(flex_ws(r"Standard Supply Chest$"), raw="Standard Supply Chest"),
    },
    I18nText.PickAdvancedSupplyChest: {
        Language.ZH: RegexStr(r"精密奇藏箱$", raw="精密奇藏箱"),
        Language.EN: RegexStr(flex_ws(r"Advanced Supply Chest$"), raw="Advanced Supply Chest"),
    },
    I18nText.PickPremiumSupplyChest: {
        Language.ZH: RegexStr(r"辉光奇藏箱$", raw="辉光奇藏箱"),
        Language.EN: RegexStr(flex_ws(r"Premium Supply Chest$"), raw="Premium Supply Chest"),
    },
    I18nText.PickTidalSupplyChest: {
        Language.ZH: RegexStr(r"涡纹奇藏箱$", raw="涡纹奇藏箱"),
        Language.EN: RegexStr(flex_ws(r"Tidal Supply Chest$"), raw="Tidal Supply Chest"),
    },
    I18nText.PickTidalHeritage: {
        Language.ZH: RegexStr(r"潮汐之遗$", raw="潮汐之遗"),
        Language.EN: RegexStr(flex_ws(r"Tidal Heritage$"), raw="Tidal Heritage"),
    },
    I18nText.PickAdvancedSupplyPack: {
        Language.ZH: RegexStr(r"精密物资箱$", raw="精密物资箱"),  # v3.0
        Language.EN: RegexStr(flex_ws(r"Advanced Supply Pack$"), raw="Advanced Supply Pack"),
    },

    # ------- 幻梦游园·狂想 -------
    I18nText.PhantasmaDreamlandRhapsody: {
        Language.ZH: RegexStr(r"幻梦游园.?狂想", raw="幻梦游园·狂想"),
        Language.EN: RegexStr(flex_ws(r"Phantasma Dreamland"), raw="Phantasma Dreamland: Rhapsody"),
    },
    I18nText.PdrDreamGallery: {
        Language.ZH: RegexStr(r"^梦境图鉴$", raw="梦境图鉴"),
        Language.EN: RegexStr(flex_ws(r"^Dream Gallery$"), raw="Dream Gallery"),
    },
    I18nText.PdrWeeklyActivityPts: {
        Language.ZH: RegexStr(r"^本周游历值$", raw="本周游历值"),
        Language.EN: RegexStr(flex_ws(r"^Weekly Activity Pts.?$"), raw="Weekly Activity Pts"),
    },
    I18nText.PdrLimitReached: {
        Language.ZH: RegexStr(r"已达到上限$", raw="已达到上限"),
        Language.EN: RegexStr(flex_ws(r"Limit Reached$"), raw="Limit Reached"),
    },
    I18nText.DreamOfGradation: {
        Language.ZH: RegexStr(r"^.?递变之梦$", raw="递变之梦"),
        Language.EN: RegexStr(flex_ws(r"Dream of Gradation"), raw="Dream of Gradation"),
    },
    I18nText.DreamOfExchange: {
        Language.ZH: RegexStr(r"^.?换取之梦$", raw="换取之梦"),
        Language.EN: RegexStr(flex_ws(r"Dream of Exchange"), raw="Dream of Exchange"),
    },
    I18nText.DreamOfDevouring: {
        Language.ZH: RegexStr(r"^.?吞噬之梦$", raw="吞噬之梦"),
        Language.EN: RegexStr(flex_ws(r"Dream of Devouring"), raw="Dream of Devouring"),
    },
    I18nText.DreamOfIntegration: {
        Language.ZH: RegexStr(r"^.?融合之梦$", raw="融合之梦"),
        Language.EN: RegexStr(flex_ws(r"Dream of Integration"), raw="Dream of Integration"),
    },
    I18nText.DreamOfConnection: {
        Language.ZH: RegexStr(r"^.?共通之梦$", raw="共通之梦"),
        Language.EN: RegexStr(flex_ws(r"Dream of Connection"), raw="Dream of Connection"),
    },
    I18nText.PhantasmaBlessing: {
        Language.ZH: RegexStr(r"^幻梦祝福$", raw="幻梦祝福"),
        Language.EN: RegexStr(flex_ws(r"^Phantasma Blessing$"), raw="Phantasma Blessing"),
    },
    I18nText.BlessingAddOn: {
        Language.ZH: RegexStr(r"^祝福.?幻梦机遇$", raw="祝福·幻梦机遇"),
        Language.EN: RegexStr(flex_ws(r"^Blessing.*?Add.?on$"), raw="Blessing: Add-on"),
    },
    I18nText.BlessingTransience: {
        Language.ZH: RegexStr(r"^祝福.?美梦一瞬$", raw="祝福·美梦一瞬"),
        Language.EN: RegexStr(flex_ws(r"^Blessing.*?Transience$"), raw="Blessing: Transience"),
    },
    I18nText.BlessingReset: {
        Language.ZH: RegexStr(r"^祝福.?归零重整$", raw="祝福·归零重整"),
        Language.EN: RegexStr(flex_ws(r"^Blessing.*?Reset$"), raw="Blessing: Reset"),
    },
    I18nText.BlessingTeleport: {
        Language.ZH: RegexStr(r"^祝福.?惊喜传送$", raw="祝福·惊喜传送"),
        Language.EN: RegexStr(flex_ws(r"^Blessing.*?Teleport$"), raw="Blessing: Teleport"),
    },
    I18nText.PdrStart: {
        Language.ZH: RegexStr(r"^开始游戏$", raw="开始游戏"),
        Language.EN: RegexStr(flex_ws(r"^Start$"), raw="Start"),
    },
    I18nText.PdrContinue: {
        Language.ZH: RegexStr(r"^继续游戏$", raw="继续游戏"),
        Language.EN: RegexStr(flex_ws(r"^Continue$"), raw="Continue"),
    },
    I18nText.PdrSaved: {
        Language.ZH: RegexStr(r"已存档$", raw="已存档"),
        Language.EN: RegexStr(flex_ws(r"Saved$"), raw="Saved"),
    },
    I18nText.PdrNewGame: {
        Language.ZH: RegexStr(r"^新游戏$", raw="新游戏"),
        Language.EN: RegexStr(flex_ws(r"^New Game$"), raw="New Game"),
    },
    I18nText.PdrCurrentPhase: {
        Language.ZH: RegexStr(r"^乐园阶段\d/\d目标$", raw="乐园阶段1/7目标"),
        Language.EN: RegexStr(flex_ws(r"Current Phase \d/\d"), raw="Current Phase 1/7"),
    },
    I18nText.PdrDreamlandOfTheWeek: {
        Language.ZH: RegexStr(r"^本周游园$", raw="本周游园"),
        Language.EN: RegexStr(flex_ws(r"^Dreamland of the Week"), raw="Dreamland of the Week"),
    },
    I18nText.PdrDreamlandDetail: {
        Language.ZH: RegexStr(r"^乐园详情$", raw="乐园详情"),
        Language.EN: RegexStr(flex_ws(r"^Dreamland Detail$"), raw="Dreamland Detail"),
    },
    I18nText.PdrProceedToNextDay: {
        Language.ZH: RegexStr(r"^进入下一天$", raw="进入下一天"),
        Language.EN: RegexStr(flex_ws(r"^Proceed to Next Day$"), raw="Proceed to Next Day"),
    },
    I18nText.PdrUseBlessing: {
        Language.ZH: RegexStr(r"^使用祝福$", raw="使用祝福"),
        Language.EN: RegexStr(flex_ws(r"^Use Blessing$"), raw="Use Blessing"),
    },
    I18nText.PdrRemainingDays: {
        Language.ZH: RegexStr(r"^剩余\d天$", raw="剩余{0}天"),
        Language.EN: RegexStr(flex_ws(r"^(Remaining )?Days.? \d$"), raw="Remaining Days: {0}"),
    },
    I18nText.PdrRemainingDays5: {
        Language.ZH: RegexStr(r"^剩余5天$", raw="剩余5天"),
        Language.EN: RegexStr(flex_ws(r"^(Remaining )?Days.? 5$"), raw="Remaining Days: 5"),
    },
    I18nText.PdrMax: {
        Language.ZH: RegexStr(r"^MAX", raw="MAX"),
        Language.EN: RegexStr(flex_ws(r"^MAX"), raw="MAX"),
    },
    I18nText.PdrPhaseResult: {
        Language.ZH: RegexStr(r"^第.?阶段收益结算$", raw="第{0}阶段收益结算"),
        Language.EN: RegexStr(flex_ws(r"^Phase \d Result$"), raw="Phase {0} Result"),
    },
    I18nText.PdrNextPhase: {
        Language.ZH: RegexStr(r"^进入新阶段$", raw="进入新阶段"),
        Language.EN: RegexStr(flex_ws(r"^Next Phase$"), raw="Next Phase"),
    },
    I18nText.PdrDreamlandShop: {
        Language.ZH: RegexStr(r"^乐园商店$", raw="乐园商店"),
        Language.EN: RegexStr(flex_ws(r"^Dreamland Shop$"), raw="Dreamland Shop"),
    },
    I18nText.PdrClose: {
        Language.ZH: RegexStr(r"^关闭.{0,2}$", raw="关闭"),
        Language.EN: RegexStr(flex_ws(r"^Close.{0,2}$"), raw="Close"),
    },
    I18nText.PdrStrangeEncounters: {
        Language.ZH: RegexStr(r"^奇缘异遇$", raw="奇缘异遇"),
        Language.EN: RegexStr(flex_ws(r"^Strange Encounters$"), raw="Strange Encounters"),
    },
    I18nText.PdrImNotInterestedInThis: {
        Language.ZH: RegexStr(r"^你对此不感兴趣$", raw="你对此不感兴趣"),
        Language.EN: RegexStr(flex_ws(r"^I.?m not interested in this.*?$"), raw="I'm not interested in this."),
    },
    I18nText.PdrRefresh: {
        Language.ZH: RegexStr(r"^刷新$", raw="刷新"),
        Language.EN: RegexStr(flex_ws(r"^Refresh$"), raw="Refresh"),
    },
    I18nText.PdrSkip: {
        Language.ZH: RegexStr(r"^跳过$", raw="跳过"),
        Language.EN: RegexStr(flex_ws(r"^Skip$"), raw="Skip"),
    },
    I18nText.PdrChallengeFailed: {
        Language.ZH: RegexStr(r"^挑战失败$", raw="挑战失败"),
        Language.EN: RegexStr(flex_ws(r"^Challenge Failed$"), raw="Challenge Failed"),
    },
    I18nText.PdrChallengeComplete: {
        Language.ZH: RegexStr(r"^挑战成功$", raw="挑战成功"),
        Language.EN: RegexStr(flex_ws(r"^Challenge Complete$"), raw="Challenge Complete"),
    },
    I18nText.PdrTryAgain: {
        Language.ZH: RegexStr(r"^重新挑战$", raw="重新挑战"),
        Language.EN: RegexStr(flex_ws(r"^Try Again$"), raw="Try Again"),
    },
    I18nText.PdrReturn: {
        Language.ZH: RegexStr(r"^返回主页$", raw="返回主页"),
        Language.EN: RegexStr(flex_ws(r"^Return$"), raw="Return"),
    },
    I18nText.PdrFinalize: {
        Language.ZH: RegexStr(r"^结算并离开$", raw="结算并离开"),
        Language.EN: RegexStr(flex_ws(r"^Finalize$"), raw="Finalize"),
    },
    I18nText.PdrRestart: {
        Language.ZH: RegexStr(r"^重新开始$", raw="重新开始"),
        Language.EN: RegexStr(flex_ws(r"^Restart$"), raw="Restart"),
    },
    I18nText.PdrResume: {
        Language.ZH: RegexStr(r"^继续$", raw="继续"),
        Language.EN: RegexStr(flex_ws(r"^Resume$"), raw="Resume"),
    },
    I18nText.PdrConfirmProgressAndLeaveNow: {
        Language.ZH: RegexStr(r"^是否确认立刻结算并退出.?$", raw="是否确认立刻结算并退出？"),
        Language.EN: RegexStr(flex_ws(r"^Confirm progress and leave now.?$"), raw="Confirm progress and leave now?"),
    },

    # ------- 第二索拉：未名之梦 -------
    I18nText.SecondComingOfSolarisUnwrittenDreams: {
        Language.ZH: RegexStr(r"第二索拉.*?未名之梦", raw="第二索拉：未名之梦"),
        Language.EN: RegexStr(flex_ws(r"Second Coming of Solaris.*?Unwritten Dreams"), raw="Second Coming of Solaris: Unwritten Dreams"),
    },
    I18nText.ScosUdNewSemester: {
        Language.ZH: RegexStr(r"^开始新学期.?$", raw="开始新学期"),
        Language.EN: RegexStr(flex_ws(r"^New Semester.?$"), raw="New Semester"),
    },
    I18nText.ScosUdContinue: {
        Language.ZH: RegexStr(r"^继续旅程.?$", raw="继续旅程"),
        Language.EN: RegexStr(flex_ws(r"^Continue.?$"), raw="Continue"),
    },
    I18nText.ScosUdGallery: {
        Language.ZH: RegexStr(r"^学院画廊$", raw="学院画廊"),
        Language.EN: RegexStr(flex_ws(r"^Gallery$"), raw="Gallery"),
    },
    I18nText.ScosUdLoadProgress: {
        Language.ZH: RegexStr(r"^档案读取$", raw="档案读取"),
        Language.EN: RegexStr(flex_ws(r"^Load Progress$"), raw="Load Progress"),
    },
    I18nText.ScosUdHoldToFastForward: {
        Language.ZH: RegexStr(r"^长按加速$", raw="长按加速"),
        Language.EN: RegexStr(flex_ws(r"^Hold to Fast.?Forward$"), raw="Hold to Fast-Forward"),
    },
    I18nText.ScosUdTab: {
        Language.ZH: RegexStr(r"^Tab$", raw="Tab"),
        Language.EN: RegexStr(flex_ws(r"^Tab$"), raw="Tab"),
    },
    I18nText.ScosUdEsc: {
        Language.ZH: RegexStr(r"^Esc$", raw="Esc"),
        Language.EN: RegexStr(flex_ws(r"^Esc$"), raw="Esc"),
    },
    I18nText.ScosUdMon: {
        Language.ZH: RegexStr(r"^周一$", raw="周一"),
        Language.EN: RegexStr(flex_ws(r"^Mon$"), raw="Mon"),
    },
    I18nText.ScosUdTue: {
        Language.ZH: RegexStr(r"^周二$", raw="周二"),
        Language.EN: RegexStr(flex_ws(r"^Tue$"), raw="Tue"),
    },
    I18nText.ScosUdWed: {
        Language.ZH: RegexStr(r"^周三$", raw="周三"),
        Language.EN: RegexStr(flex_ws(r"^Wed$"), raw="Wed"),
    },
    I18nText.ScosUdThu: {
        Language.ZH: RegexStr(r"^周四$", raw="周四"),
        Language.EN: RegexStr(flex_ws(r"^Thu$"), raw="Thu"),
    },
    I18nText.ScosUdFri: {
        Language.ZH: RegexStr(r"^周五$", raw="周五"),
        Language.EN: RegexStr(flex_ws(r"^Fri$"), raw="Fri"),
    },
    I18nText.ScosUdIntimacyIncreased: {
        Language.ZH: RegexStr(r"^好感度提升.?$", raw="好感度提升.?"),
        Language.EN: RegexStr(flex_ws(r"^Intimacy Increased.?$"), raw="Intimacy Increased.?"),
    },
    I18nText.ScosUdConfirm: {
        Language.ZH: RegexStr(r"^确定$", raw="确定"),
        Language.EN: RegexStr(flex_ws(r"^Confirm$"), raw="Confirm"),
    },
    I18nText.ScosUdSorryKidIKnowIPromisedTo: {
        Language.ZH: RegexStr(r"^抱歉.*?本来说好了要", raw="抱歉啦，本来说好了要"),
        Language.EN: RegexStr(flex_ws(r"^Sorry.*?kid.*?I know I promised to"), raw="Sorry, kid! I know I promised to"),
    },
    I18nText.ScosUdFinish: {
        Language.ZH: RegexStr(r"^结束$", raw="结束"),
        Language.EN: RegexStr(flex_ws(r"^Finish$"), raw="Finish"),
    },
    I18nText.ScosUdNextPage: {
        Language.ZH: RegexStr(r"^下一页$", raw="下一页"),
        Language.EN: RegexStr(flex_ws(r"^Next.?Page$"), raw="Next Page"),
    },
    I18nText.ScosUdHeadOutAndPick: {
        Language.ZH: RegexStr(r"^点击.?外出.?即可打开地图.?选择地点探索小镇", raw="点击【外出】即可打开地图，选择地点探索小镇"),
        Language.EN: RegexStr(
            flex_ws(r"^Head Out and pick a town location to visit on the map"),
            raw="Head Out and pick a town location to visit on the map."
        ),
    },
    # 06:01


}


class I18nTr:

    def __init__(self, lang: Language):
        self._lang: Language = lang

    def __call__(self, text_key: str | list[str], lang: Language | None = None):
        if text_key is None:
            return None
        if isinstance(text_key, str):
            return self.t(text_key, lang)
        return [self.t(key, lang) for key in text_key]

    def t(self, text_key: str, lang: Language | None = None):
        if text_key is None:
            return None
        lang_map = I18N_TEXT.get(text_key)
        if not lang_map:
            return None
        if lang is None:
            lang = self._lang
        return lang_map.get(lang)

    @classmethod
    def l10n(cls, key: str) -> str:
        return I18nTr(Language.sys_lang())(key).raw
