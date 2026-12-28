"""Entry point: load the Slint window, connect callbacks and run."""
from pathlib import Path

import slint

from launcher.app.controller import Controller
from launcher.app.gamepad import GamepadReader

import signal
import subprocess

from launcher.app.config import load_command

UI_PATH = Path(__file__).parent / "ui" / "main.slint"


def main() -> None:
    slint_ui = slint.load_file(str(UI_PATH))
    window = slint_ui.MainWindow()
    controller = Controller(slint_ui, window)

    window.input_event = controller.on_keyboard # FOR KEYBOARD INPUT (LINKS CALLBACK FUNCTION IN MAIN.SLINT DIRECTLY AND CAN SEND INPUT DIRECTLY)
    gamepad = GamepadReader(controller.on_gamepad, lambda: controller.state.is_game_running) # FOR GAMEPAD (GOES THROUGH THE MECHANISM OF READING THE FIFO)


    window.library_columns_changed = controller.set_grid_columns
    window.library_game_clicked = controller.launch_at
    window.library_sort_clicked = controller.cycle_sort
    window.library_toggle_view_clicked = controller.toggle_view

    window.close_file_browser = controller.close_file_browser
    window.item_selected_in_browser = controller.activate_browser_item
    window.scan_folder = controller.scan_current_folder
    window.toggle_filter = controller.toggle_browser_filter

    window.close_game_info = controller.close_game_info
    window.recent_game_clicked = controller.select_recent
    window.library_recent_clicked = controller.show_recently_played
    window.game_info_action = controller.click_game_info_action
    window.load_catalog = controller.load_catalog

    controller.refresh()


    command = load_command("input_daemon") #daemon means we start on a console
    window.is_console = not not command # USED FOR TURNING OFF ANIMATIONS ON CONSOLE
    window.use_keys = not command # THIS NEEDS TO CHANGE IN THE FUTURE, CANT DEPEND ON INPUT_DAEMON (MAYBE I WANT TO USE A CONTROLLER BUT AM STILL ON PC)

    daemon = subprocess.Popen(command) if command else None
    try:
        window.run()
    finally:
        if daemon:
            daemon.send_signal(signal.SIGINT)  # The daemon cleans up on SIGINT
            daemon.wait(timeout=3)


if __name__ == "__main__":
    main()