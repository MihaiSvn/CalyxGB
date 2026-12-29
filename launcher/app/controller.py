"""User actions: change the state, then refresh the view."""
from pathlib import Path

from launcher.app.emulator import EmulatorSession
from launcher.app.library import load_games, sort_games
from launcher.app.view import View
from launcher.app.task import BackgroundTask
from launcher.db.repository import GameRepository
from launcher.input.handler import handle_input
from launcher.metadata.scanner import ScanReport, find_roms, scan_files, scan_file
from launcher.utils.save_image_to_destination import save_image
from launcher.utils.delete_file_from_destination import delete_file_from_destination
from launcher.metadata.media import DATA_DIR
from launcher.metadata.catalog import ensure_catalog_loaded
from launcher.state import AppState, FileBrowserState, Screen, SortMode, SORT_ORDER
import subprocess,sys

import slint
from datetime import timedelta

CUSTOM_DIRS = {
    "custom_cover_path": DATA_DIR / "custom" / "covers",
    "custom_screenshot_path": DATA_DIR / "custom" / "screenshots",
}

class Controller:
    def __init__(self, slint_ui, window) -> None:
        self.window = window
        self.repo = GameRepository()
        self.state = AppState(games=self.repo.get_recently_played())
        self.browser = FileBrowserState(extensions=(".gb",))
        self.view = View(slint_ui, window, self.state, self.browser)
        self.emulator = EmulatorSession(self.repo, on_exit=self._on_game_exit)
        self.grid_columns = 3
        self.scan_task = BackgroundTask(self._on_scan_progress, self._on_scan_done)
        self.catalog_task = BackgroundTask(lambda: None,self._on_catalog_ready)

    # ---------- Input ----------

    def on_keyboard(self,code:str) -> None:
        self.window.use_keys = True
        self.on_input(code)
    def on_gamepad(self,code:str)->None:
        self.window.use_keys = False
        self.on_input(code)
    def on_input(self, code: str) -> None:
        if self.window.booting:
            return
        if self.state.is_game_running or self.scan_task.busy:
            return

        if self.window.scan_summary:
            if code.isupper():  # Ignore button releases
                self.window.scan_summary = ""
            return

        if self.state.current_screen == Screen.FILE_BROWSER:
            handle_input(code, self.state, self.browser)
        else:
            handle_input(code, self.state)

        actions = {
            "close_dialog": self.close_file_browser,
            "refresh_directory": self.refresh_directory,
            "scan_directory": self.scan_current_folder,
            "scan_file_or_switch_directory": lambda: self.activate_browser_item(
                self.browser.selected_index
            ),
            "cycle_sort": self.cycle_sort,
            "switch_grid_list_view": self.toggle_view,
            "switch_to_recently_played_screen": self.show_recently_played,
            "switch_to_full_library_screen": self.show_full_library,
            "open_game_info": self.open_game_info,
            "close_game_info": self.close_game_info,
            "choose_game_info_action": self.choose_game_info_action,
        }
        action = actions.get(self.state.pending_action)
        self.state.pending_action = None

        if action:
            action()  # Every action refreshes the view itself
        else:
            self.refresh()

    def refresh(self) -> None:
        self._redirect_if_empty()   # new
        self.view.sync()
        self._launch_pending_game()

    def _redirect_if_empty(self) -> None:
        """Recently Played has nothing to show without games."""
        if not self.state.games and self.state.screen_stack == [Screen.RECENTLY_PLAYED]:
            self.state.current_screen = Screen.FULL_LIBRARY
            self.state.library_index = 0

    # ---------- Library ----------

    def show_recently_played(self) -> None:
        self.state.current_screen = Screen.RECENTLY_PLAYED
        self.state.library_sort_mode = SortMode.RECENTLY_PLAYED
        self._reload_games()
        self.refresh()

    def show_full_library(self) -> None:
        self.state.current_screen = Screen.FULL_LIBRARY
        self.state.selected_index = 0
        self.state.library_index = 0
        self._reload_games()
        self.refresh()

    def cycle_sort(self) -> None:
        current = SORT_ORDER.index(self.state.library_sort_mode)
        self.state.library_sort_mode = SORT_ORDER[(current + 1) % len(SORT_ORDER)]
        self.state.library_index = 0
        self.state.games = sort_games(self.state.games, self.state.library_sort_mode)
        self.refresh()

    def toggle_view(self) -> None:
        self.window.library_is_grid = not self.window.library_is_grid
        self.state.library_columns = (
            self.grid_columns if self.window.library_is_grid else 1
        )
        self.refresh()

    def set_grid_columns(self, columns: int) -> None:
        self.grid_columns = max(1, columns)
        self.state.library_columns = self.grid_columns

    def launch_at(self, index: int) -> None:
        self.state.library_index = index
        if self.state.games:
            self.state.pending_launch = self.state.games[index]
            self.refresh()

    # ---------- File browser ----------

    def close_file_browser(self) -> None:
        self._leave_file_browser()
        self.refresh()

    def refresh_directory(self) -> None:
        self.browser.load()
        self.refresh()

    def toggle_browser_filter(self) -> None:
        self.browser.show_all = not self.browser.show_all
        self.browser.selected_index = 0
        self.refresh_directory()

    def activate_browser_item(self, index: int) -> None:
        folders = self.browser.folders_list
        if index < len(folders):
            folder = folders[index]
            if folder == Path(".."):
                folder = self.browser.current_path.parent
            self.browser.current_path = folder
            self.browser.selected_index = 0
            self.refresh_directory()
        else:
            file = self.browser.files_list[index - len(folders)]
            if self.browser.pick_column:
                self._use_as_art(file)
            else:
                self._start_scan(lambda: [file])

    def scan_current_folder(self) -> None:
        if self.browser.pick_column:
            return
        folder = self.browser.current_path
        self._start_scan(lambda: find_roms(folder))


    # ---------- Catalog ----------

    def load_catalog(self) -> None:
        def work() -> None:
            if self.repo.is_catalog_empty():
                subprocess.run([sys.executable, "-m", "launcher.db.import_dat"], check=True)

        self.catalog_task.start(work)

    def _on_catalog_ready(self) -> None:
        self.window.catalog_ready = True

    # ---------- Game Info pop-up ----------

    def _current_index(self) -> int:
        in_library = self.state.screen_stack[0] == Screen.FULL_LIBRARY
        return self.state.library_index if in_library else self.state.selected_index

    def _current_game(self) -> dict:
        return self.state.games[self._current_index()]

    def open_game_info(self) -> None:
        if self.state.screen_stack[0]==Screen.RECENTLY_PLAYED:
            index = self.state.selected_index
        elif self.state.screen_stack[0]==Screen.FULL_LIBRARY:
            index = self.state.library_index
        self.view.show_game_info(self.state.games[index])
        self.refresh()

    def close_game_info(self) -> None:
        self.state.close_screen()
        self.state.game_info_index = 0
        self.refresh()

    def choose_game_info_action(self) -> None:
        actions = {
            -1: self.close_game_info,
            0: lambda: self.pick_art("custom_cover_path"),
            1: lambda: self.pick_art("custom_screenshot_path"),
            2: self._restore_art,
            3: self._remove_game,
        }
        actions[self.state.game_info_index]()

    def pick_art(self,column:str)->None:
        """Open the browser to choose a PNG for the current game."""
        self.browser.pick_column = column
        self.browser.extensions = (".png",)
        self.state.open_screen(Screen.FILE_BROWSER)
        self.refresh_directory()
    
    def _use_as_art(self, file: Path) -> None:
        in_library = self.state.screen_stack[0] == Screen.FULL_LIBRARY
        index = self.state.library_index if in_library else self.state.selected_index
        sha1 = self.state.games[index]["sha1"]
        column = self.browser.pick_column

        # Keep our own copy. save_image returns None if the file is not a PNG
        copy = save_image(file.read_bytes(), CUSTOM_DIRS[column], sha1)
        if copy:
            self.repo.set_custom_art(sha1, column, copy)
            self.view.clear_image_cache()
            self._reload_games()

        self._leave_file_browser()
        self.open_game_info()  # Rebuild the details with the new image

    def _delete_custom_files(self, game: dict) -> None:
        for column in CUSTOM_DIRS:
            if game.get(column):
                delete_file_from_destination(Path(game[column]))
    def _delete_scanned_files(self,game:dict)->None:
        if game.get("screenshot_path"):
            delete_file_from_destination(Path(game["screenshot_path"]))
        if game.get("cover_path"):
            delete_file_from_destination(Path(game["cover_path"]))

    def _restore_art(self) -> None:
        game = self._current_game()
        self.repo.reset_custom_art(game["sha1"])
        self._delete_custom_files(game)
        try:
            # Downloads only the official images that are missing
            scan_file(Path(game["rom_path"]), self.repo)
        except Exception as err:
            print(f"[restore] {err}")
        self.view.clear_image_cache()
        self._reload_games()
        self.open_game_info()

    def _remove_game(self) -> None:
        game = self._current_game()
        self.repo.delete_game(game["sha1"])
        self._delete_custom_files(game)
        self._delete_scanned_files(game)
        self._reload_games()
        # Keep the selection inside the shorter list
        last = max(0, len(self.state.games) - 1)
        self.state.selected_index = min(self.state.selected_index, last)
        self.state.library_index = min(self.state.library_index, last)
        self.close_game_info()


                # BUGS TO FIX: SELECTED INDEX WANKY IF CHOSEN BY MOUSE
                # ADD CLOSE BUTTON ON POPUP, (AND IF YOU PUSH U, INDEX BECOMES -1 AND ADD ELIF BRANCH HERE)
                # ALSO BROWSER SHOULD CHANGE TITLE/THAT BUTTON FORM ROMS/ALL 

    def select_recent(self, index: int) -> None:
        self.state.selected_index = index
        self.refresh()
    def click_game_info_action(self, index: int) -> None:
        self.state.game_info_index = index
        self.choose_game_info_action()

    # ---------- Internal helpers ----------

    def _reload_games(self) -> None:
        self.state.games = load_games(self.repo, self.state)

    def _leave_file_browser(self) -> None:
        self.state.close_screen()
        self.browser.reset()

    def _start_scan(self, get_files) -> None:
        if self.scan_task.busy:
            return
        report = self.report = ScanReport()
        self._leave_file_browser()
        self.refresh()
        self.window.scan_status = "Scanning..."
        self.window.is_scanning = True
        self.scan_task.start(lambda: scan_files(get_files(), self.repo, report))

    def _on_scan_progress(self) -> None:
        r = self.report
        if r.total:
            self.window.scan_status = f"Scanning {r.done}/{r.total}"

    def _on_scan_done(self) -> None:
        r = self.report
        lines = [f"Games added: {r.added}"]
        lines += r.added_names[:5]
        if len(r.added_names) > 5:
            lines.append(f"...and {len(r.added_names) - 5} more")
            
        if r.failed:
            lines.append(f"Failed: {len(r.failed)}")
            lines += r.failed[:5]
            if len(r.failed) > 5:
                lines.append(f"...and {len(r.failed) - 5} more")

        self.window.is_scanning = False
        self.window.scan_summary = "\n".join(lines)
        self.view.clear_image_cache()
        self._reload_games()
        self.refresh()
    def _launch_pending_game(self) -> None:
        if not self.state.pending_launch or self.state.is_game_running:
            return
        game = self.state.pending_launch
        self.state.pending_launch = None
        self.state.is_game_running = True
        self.view.show_launch_screen(game)
        # Give the screen time to draw before the emulator starts
        slint.Timer.single_shot(timedelta(milliseconds=200), lambda: self.emulator.start(game))
    def _on_game_exit(self) -> None:
        self.state.is_game_running = False
        self.state.selected_index = 0
        self.window.is_launching = False
        self._reload_games()
        self.refresh()