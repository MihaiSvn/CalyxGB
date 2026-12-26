"""User actions: change the state, then refresh the view."""
from pathlib import Path

from launcher.app.emulator import EmulatorSession
from launcher.app.library import load_games, sort_games
from launcher.app.view import View
from launcher.app.task import BackgroundTask
from launcher.db.repository import GameRepository
from launcher.input.handler import handle_input
from launcher.metadata.scanner import ScanReport, find_roms, scan_files
from launcher.state import AppState, FileBrowserState, Screen, SortMode, SORT_ORDER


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

    # ---------- Input ----------

    def on_input(self, code: str) -> None:
        if self.state.is_game_running or self.scan_task.busy:
            return

        if self.window.scan_summary:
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
        }
        action = actions.get(self.state.pending_action)
        self.state.pending_action = None

        if action:
            action()  # Every action refreshes the view itself
        else:
            self.refresh()

    def refresh(self) -> None:
        self.view.sync()
        self._launch_pending_game()

    # ---------- Library ----------

    def show_recently_played(self) -> None:
        self.state.current_screen = Screen.RECENTLY_PLAYED
        self.state.library_sort_mode = SortMode.RECENTLY_PLAYED
        self._reload_games()
        self.refresh()

    def show_full_library(self) -> None:
        self.state.previous_screen = Screen.RECENTLY_PLAYED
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
            self._start_scan(lambda: [file])

    def scan_current_folder(self) -> None:
        folder = self.browser.current_path
        self._start_scan(lambda: find_roms(folder))

    # ---------- Internal helpers ----------

    def _reload_games(self) -> None:
        self.state.games = load_games(self.repo, self.state)

    def _leave_file_browser(self) -> None:
        self.state.current_screen = self.state.previous_screen
        self.state.selected_index = self.state.previous_state_index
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
        self.emulator.start(game)

    def _on_game_exit(self) -> None:
        self.state.is_game_running = False
        self.state.selected_index = 0
        self._reload_games()
        self.refresh()