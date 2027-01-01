import logging
import sys

if sys.platform == "win32":
    import comtypes
    from pycaw.pycaw import AudioUtilities, ISimpleAudioVolume
else:
    comtypes = None
    AudioUtilities = ISimpleAudioVolume = None

logger = logging.getLogger(__name__)


def mute_program(exe_name: str, mute: bool = True) -> bool:
    """
    设置程序是否静音，需要目标进程正在运行

    :param exe_name: 程序的 exe 名称（例如 'chrome.exe'）
    :param mute: True = 静音, False = 取消静音
    :return 是否设置成功
    """
    if sys.platform != "win32":
        return False
    # 初始化COM
    comtypes.CoInitialize()
    try:
        # 获取所有音频会话
        sessions = AudioUtilities.GetAllSessions()
        for session in sessions:
            process = session.Process
            if not process:
                continue
            # noinspection PyProtectedMember
            volume = session._ctl.QueryInterface(ISimpleAudioVolume)
            logger.debug("Process: %s, mute: %s", process.name(), "Muted 🔇" if volume.GetMute() else "Unmuted 🔊")
            if process.name().lower() == exe_name.lower():
                volume.SetMute(mute, None)
                logger.debug("[+] %s: %s", exe_name, "Muted 🔇" if mute else "Unmuted 🔊")
                return True
        return False
    finally:
        comtypes.CoUninitialize()


def is_muted(exe_name: str) -> bool | None:
    """
    程序是否静音了，需要目标进程正在运行

    :param exe_name: 程序的 exe 名称（例如 'chrome.exe'）
    :return True 静音了 False 没静音 None 目标进程不存在
    """
    if sys.platform != "win32":
        return None
    # 初始化COM
    comtypes.CoInitialize()
    try:
        # 获取所有音频会话
        sessions = AudioUtilities.GetAllSessions()
        for session in sessions:
            process = session.Process
            if not process:
                continue
            # noinspection PyProtectedMember
            volume = session._ctl.QueryInterface(ISimpleAudioVolume)
            logger.debug("Process: %s, mute: %s", process.name(), "Muted 🔇" if volume.GetMute() else "Unmuted 🔊")
            if process.name().lower() == exe_name.lower():
                return bool(volume.GetMute())
        logger.debug("Process [%s] is not found!", exe_name)
        return None
    finally:
        comtypes.CoUninitialize()
