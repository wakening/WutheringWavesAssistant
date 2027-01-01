"""进程启动相关工具。"""

import os
import subprocess

# 启动游戏前要剔除的环境变量前缀。这些是 WWA 启动器 / 内嵌 Python / 调试器留下的，
# 只属于 WWA 自身，不应该传给游戏进程：
#   WWA_ / __WWA_  启动器标记（如 WWA_EMBEDDED_PYTHON、WWA_PYDEVD_*、__WWA_RESTART_STAMPS）
#   PYTHON*        PYTHONPATH、PYTHONHOME、PYTHONIOENCODING ...
#   PYDEVD / PYDEV / DEBUGPY  PyCharm / debugpy 调试器变量
#   PYCHARM*       IDE 注入的变量
#   PYTEST*        pytest 变量
_CLEAN_ENV_PREFIXES = (
    "WWA_",
    "__WWA_",
    "PYTHON",
    "PYDEVD",
    "PYDEV",
    "PYCHARM",
    "DEBUGPY",
    "PYTEST",
)


def get_game_env() -> dict[str, str]:
    """返回启动游戏用的环境变量副本，已去掉 WWA 启动器 / Python / 调试器相关变量。"""
    return {
        key: value
        for key, value in os.environ.items()
        if not key.upper().startswith(_CLEAN_ENV_PREFIXES)
    }


def launch_game(popen_args) -> subprocess.Popen:
    """以 DETACHED_PROCESS 启动游戏，使用清理过的环境变量副本。"""
    return subprocess.Popen(
        popen_args,
        creationflags=subprocess.DETACHED_PROCESS,
        env=get_game_env(),
    )
