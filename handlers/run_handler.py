"""Module to handle the 'run' command for executing the main application process."""

import argparse
import logging
from typing import Any, cast, override

from features.gui_options import CURRENT_GUI_OPTIONS
from gui.main_form import MainForm
from handlers.base_handler import BaseHandler

RUN_COMMAND = "run"


class RunHandler(BaseHandler):
    """
    Handles the 'run' command which initiates the main application process.
    This handler supports various operational modes such as GUI, dry run (no game
    launch), and trainer execution. It also facilitates execution of the specified
    game command with its parameters.
    """

    def __init__(
        self,
        subparser: Any,  # pyright: ignore[reportAny, reportExplicitAny]
        handlers: dict[str, BaseHandler],
    ) -> None:
        handlers[RUN_COMMAND] = self
        run_parser: argparse.ArgumentParser = cast(
            argparse.ArgumentParser,
            subparser.add_parser(  # pyright: ignore[reportAny]
                RUN_COMMAND,
                help="Run the main application process.",
                description="This command starts the main application process"
                + " with the specified configurations.",
            ),
        )
        _ = run_parser.add_argument(
            "--gui",
            action="store_true",
            help="Run in GUI mode",
        )
        _ = run_parser.add_argument(
            "--nogui",
            action="store_true",
            help="Run without the GUI, overriding the configured default",
        )
        _ = run_parser.add_argument(
            "--dry", action="store_true", help="Run in DRY mode (no game launch)"
        )
        _ = run_parser.add_argument(
            "--trainer", action="store_true", help="Run with trainer"
        )
        _ = run_parser.add_argument(
            "game_command",
            # Everything after the executable belongs to the game, including
            # dash-prefixed options such as "-uplay_steam_mode".
            nargs=argparse.REMAINDER,
            help=(
                "The command to launch the game followed by its parameters"
                " (e.g., executable + arguments)"
            ),
        )

    @override
    def handle(
        self,
        args: object,
        logger: logging.Logger,
    ) -> None:
        """
        Parses run-mode flags and either shows the GUI (`MainForm`) or runs the
        configured pipeline directly, based on --gui/--nogui/CURRENT_GUI_OPTIONS.
        """
        dry_run = getattr(args, "dry", False)
        execute_trainer = getattr(args, "trainer", True)
        game_command = getattr(args, "game_command", [])
        if not game_command:
            logger.error("The run command requires the game command to execute.")
            return

        try:
            runtime = self.get_runtime_provider(game_command, dry_run)
            runtime.build_configuration(True)
            runtime.runtime_configuration.execute_trainers = execute_trainer
            # Uses the read setting for GUI if not explicitly provided
            use_gui = not getattr(args, "nogui") and (
                getattr(args, "gui") or CURRENT_GUI_OPTIONS.use_ui
            )
            if use_gui:
                logger.info("💡 Using Graphical User Interface Display")
                main_form = MainForm(
                    runtime,
                    CURRENT_GUI_OPTIONS.autorun_timeout,
                    CURRENT_GUI_OPTIONS.close_after_running_game,
                )
                main_form.show()
            else:
                runtime.run()

        except RuntimeError as e:
            logger.error("An error occurred during runtime execution. %s", e)
