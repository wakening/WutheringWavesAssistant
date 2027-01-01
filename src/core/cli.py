import argparse
import sys
import time
from dataclasses import dataclass
from pathlib import Path

from src import __version__
from src.core.message import MsgSource


@dataclass
class TaskMeta:
    id: str
    source: MsgSource


class CLI:

    def __init__(self):
        self.daily_task = TaskMeta(
            id="DailyTask",
            source=MsgSource.DAILY_TASK,
        )
        self.boss_rush_task = TaskMeta(
            id="BossRushTask",
            source=MsgSource.BOSS_RUSH_TASK,
        )
        self.explore_task_task = TaskMeta(
            id="ExploreTask",
            source=MsgSource.EXPLORE_TASK,
        )
        self.tasks = [
            self.daily_task,
            self.boss_rush_task,
            self.explore_task_task,
        ]

        self.parser = argparse.ArgumentParser(
            prog="WWA",
            description="Wuthering Waves Assistant",
            epilog=(
                "examples:\n"
                "  .\\WWA.exe list\n"
                "  .\\WWA.exe run -h\n"
                "  .\\WWA.exe run DailyTask\n"
                "  .\\WWA.exe run DailyTask -c \"D:/config-id1001.json\"\n"
                "\nUse '.\\WWA.exe run -h' for all run options."
            ),
            formatter_class=argparse.RawDescriptionHelpFormatter,
        )

        self.parser.add_argument(
            "-v", "--version",
            action="version",
            version=f"WWA {__version__}",
        )

        self._setup_commands()

    def _setup_commands(self):
        subparsers = self.parser.add_subparsers(
            dest="command",
            title="Commands",
            required=True,
        )

        # run <TaskID>
        run_parser = subparsers.add_parser(
            "run",
            help="run a specified task",
            description="run a specified task.",
            epilog=(
                "examples:\n"
                "  .\\WWA.exe run DailyTask\n"
                "  .\\WWA.exe run DailyTask -c \"D:/config-id1001.json\"\n"
            ),
            formatter_class=argparse.RawDescriptionHelpFormatter,
        )
        run_parser.add_argument(
            "task_id",
            metavar="TaskID",
            help="the ID of the task to run",
        )
        run_parser.add_argument(
            "-c", "--config",
            metavar="PATH",
            help=(
                "path to the task config JSON file "
                "(default: temp/config/param-config.json)"
            ),
        )
        run_parser.add_argument(
            "--host",
            metavar="HOST",
            help=(
                "hostname or IP of the machine running the microservices; "
                "uses ports 8765-8768 and overrides WWA_*_SERVICE_URL"
            ),
        )
        run_parser.add_argument(
            "--remote",
            action="store_true",
            help=(
                "use the HTTP microservices instead of local implementations "
                "(also enabled automatically when --host is provided)"
            ),
        )
        run_parser.add_argument(
            "--microservices",
            dest="remote",
            action="store_true",
            help=argparse.SUPPRESS,
        )
        run_parser.set_defaults(func=self.run_task)

        # list
        list_parser = subparsers.add_parser(
            "list",
            help="list available tasks",
            description="list all available tasks.",
        )
        list_parser.set_defaults(func=self.list_tasks)

    def run_task(self, args: argparse.Namespace):
        """Run the specified task."""
        input_task_id = args.task_id
        task = next((t for t in self.tasks if t.id.lower() == input_task_id.lower()), None)
        if not task:
            print(f"Error: Task '{input_task_id}' not found.")
            raise SystemExit(1)

        config_path = None
        if args.config:
            candidate = Path(args.config).expanduser()
            if not candidate.is_file():
                print(f"Error: Config file '{args.config}' not found.")
                raise SystemExit(1)
            config_path = str(candidate.resolve())

        print(f"Running task: {task.id}")

        from src.core import environs
        environs.load_env()

        from src.config import logging_config
        # CLI 没有 UI 消费日志队列，关闭后避免退出时卡在队列 feeder 线程
        logging_config.set_log_queue_enabled(False)
        logging_config.setup_logging()

        import logging
        logger = logging.getLogger(__name__)

        if args.remote or args.host:
            environs.set_remote_mode(True)
            logger.info("Remote service mode enabled")

        if args.host:
            try:
                urls = environs.set_service_host(args.host)
            except ValueError as exc:
                print(f"Error: {exc}")
                raise SystemExit(2)
            logger.info("Remote service host: %s", args.host)
            logger.info("Remote service URLs: %s", ", ".join(urls.values()))

        logger.info("https://github.com/wakening/WutheringWavesAssistant")

        from src import __version__
        logger.info(f"WWA v{__version__}, free and open-source")

        from src.controller.main_controller import MainController
        from src.core.message import MsgSource, MsgType, Message, MsgTaskStatus
        server = MainController()

        end_status = None
        end_list = [
            MsgTaskStatus.SUCCESS,
            MsgTaskStatus.FAILED,
            MsgTaskStatus.CANCELLED,
        ]

        def _subscribe(_msg: Message):
            logger.debug(_msg)
            nonlocal end_status
            msg_status = _msg.data.get("status")
            if msg_status in end_list:
                end_status = msg_status

        # 先订阅，再启动任务，避免任务结束太快时漏掉终态消息
        server.msg_bus.subscribe(
            _subscribe,
            msg_type=MsgType.TASK_STATUS,
            source=task.source,
        )

        success, message = server.execute(task.id, "START", config_path=config_path)
        if not success:
            logger.error("Failed to start task: %s", message)
            sys.exit(1)

        task_process = server.running_tasks[task.id][0]
        dead_at = None
        dead_grace_seconds = 1.0  # 留一点时间给进程桥交付最后一条状态消息

        while not end_status:
            time.sleep(0.2)

            if task_process.is_alive():
                dead_at = None
                continue

            # 进程已经退出：先记录退出时间，等待宽限期
            if dead_at is None:
                dead_at = time.monotonic()
                continue

            if time.monotonic() - dead_at >= dead_grace_seconds:
                logger.error("Task process exited without a terminal TASK_STATUS; treating as FAILED")
                end_status = MsgTaskStatus.FAILED

        # 任务已到终态：先停止监控线程，避免它重启任务或重复清理
        monitor = server.task_monitor
        if monitor is not None:
            monitor.stop()

        task_entry = server.running_tasks.get(task.id)
        if task_entry is not None:
            task_process = task_entry[0]
            # 给任务进程时间跑完 finally 并输出收尾日志
            task_process.join(timeout=10)
            # 无论进程是否已退出，都走一次 stop 输出任务结束耗时日志
            task_process.stop(timeout=3)
            server.running_tasks.pop(task.id, None)

        # task, event, spec, ipc = server.running_tasks[task_id]
        # if not event.is_set():
        #     break

        logger.info("https://github.com/wakening/WutheringWavesAssistant")

        sys.exit(int(end_status != MsgTaskStatus.SUCCESS))

    def list_tasks(self, args: argparse.Namespace):
        """List available tasks."""

        # TODO: Integrate with the existing task registry
        for task in self.tasks:
            print(task.id)
        print()

    @staticmethod
    def task_info(args: argparse.Namespace):
        """Show detailed task information."""

        print(f"Task: {args.task_id}")

        # TODO: Display task description, arguments, and usage

    def run(self, argv=None):
        args = self.parser.parse_args(argv)
        args.func(args)


if __name__ == "__main__":
    cli = CLI()

    # 方式一：读取终端输入
    # cli.run()

    # 方式二：代码传入参数
    cli.run(["list"])
    cli.run(["run", "DailyTask"])
    # cli.run(["run", "DailyTask1"])
    # cli.run(["info", "DailyTask"])
    # cli.run(["-v"])
    # cli.run(["-h"])
