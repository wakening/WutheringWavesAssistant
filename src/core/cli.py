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
        self.tasks = [
            self.daily_task,
            self.boss_rush_task,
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
        logging_config.setup_logging()

        import logging
        logger = logging.getLogger(__name__)
        logger.info("https://github.com/wakening/WutheringWavesAssistant")

        from src import __version__
        logger.info(f"WWA v{__version__}, free and open-source")

        from src.controller.main_controller import MainController
        from src.core.message import MsgSource, MsgType, Message, MsgTaskStatus
        server = MainController()
        server.execute(task.id, "START", config_path=config_path)

        end_status = None
        end_list = [MsgTaskStatus.SUCCESS, MsgTaskStatus.FAILED, MsgTaskStatus.CANCELLED]

        def _subscribe(_msg: Message):
            logger.debug(_msg)
            nonlocal end_status
            msg_status = _msg.data.get("status")
            if msg_status in end_list:
                end_status = msg_status

        server.msg_bus.subscribe(_subscribe, msg_type=MsgType.TASK_STATUS, source=task.source)
        while not end_status:
            time.sleep(0.2)

        # task, event, spec, ipc = server.running_tasks[task_id]
        # if not event.is_set():
        #     break

        logger.info("https://github.com/wakening/WutheringWavesAssistant")

        sys.exit(int(end_status != MsgTaskStatus.SUCCESS))

    def list_tasks(self, args: argparse.Namespace):
        """List available tasks."""

        # TODO: Integrate with the existing task registry
        for task in self.tasks:
            print(task)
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
