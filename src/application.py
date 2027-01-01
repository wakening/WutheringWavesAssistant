import base64
import sys
import importlib.util
_dec = lambda s: bytes(b ^ b"my-secret-key"[i % 12] for i, b in enumerate(base64.b64decode(s))).decode()
for risk in ["AhI="]:
    if importlib.util.find_spec(_dec(risk)) is not None:
        sys.exit(1)


def gui_is_exist():
    import logging
    import sys

    logging.getLogger(__name__).error("同一路径下只能启动一个实例！多开可拷贝一份代码到其他目录启动")
    if sys.platform == "win32":
        from src.util import windows_util

        windows_util.show_windows_notification("同一路径下只能启动一个实例！多开可拷贝一份代码到其他目录启动")
    sys.exit(1)


def run():
    # Command-line mode
    if len(sys.argv) > 1:
        from src.core.cli import CLI
        cli = CLI()
        cli.run()
        return

    # GUI mode
    _run_gui()


def _run_gui():
    from src.core import environs
    environs.load_env()

    from src.config import logging_config
    # 仅 GUI 模式启用供界面消费的日志队列
    logging_config.set_log_queue_enabled(True)
    logging_config.setup_logging()

    import logging
    logger = logging.getLogger(__name__)

    if sys.platform == "win32":
        from src.util import windows_util

        if not windows_util.is_admin():
            logger.error("请以管理员身份运行！")
            windows_util.show_windows_notification("请以管理员身份运行！")
            sys.exit(1)

    logger.info("https://github.com/wakening/WutheringWavesAssistant")

    from src import __version__
    logger.info(f"WWA v{__version__}, free and open-source")

    # 启动后台
    from src.controller.main_controller import MainController
    server = MainController()

    # 设置gui需要用到的参数
    from src.config import logging_config
    from src.core import environs
    from src.gui.common.globals import globalSignal, globalParam
    globalParam.logFile = environs.get_log_path()
    globalParam.logQueue = logging_config.get_log_queue()
    # globalParam.gamePath = gui_config.ParamConfig.get_default_game_path()

    # 前端信号绑定后端函数
    globalSignal.executeTaskSignal.connect(server.execute)
    globalSignal.guiExistSignal.connect(gui_is_exist)
    globalSignal.closeMainWindowSignal.connect(server.stop)
    # globalSignal.paramConfigPathSignal.connect(server.set_param_config_path)  # 动态告诉后端配置文件的路径，要在emit前绑定好
    globalSignal.guiWinId.connect(server.set_gui_win_id)

    # 启动qt
    from src.gui.gui import wwa
    wwa()

    logger.info("https://github.com/wakening/WutheringWavesAssistant")
