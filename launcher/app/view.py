"""Copies the Python state into the Slint window. Never changes the state."""
from functools import lru_cache
from pathlib import Path
from datetime import datetime, timedelta

import slint

from launcher.state import Screen
from launcher.utils.format_file_size import format_file_size
from launcher.utils.format_last_played import format_last_played
from launcher.utils.format_playtime import format_playtime
from launcher.utils.format_region import format_region
from launcher.utils.format_licensee import format_licensee

DEFAULT_BACKGROUND_PATH = (
    Path(__file__).parent.parent / "ui" / "assets" / "default_background.png"
)


@lru_cache(maxsize=None)
def load_image(path: str | None):
    """Decode an image once. Returns None if it is missing or corrupted."""
    if not path or not Path(path).exists():
        return None
    try:
        return slint.Image.load_from_path(path)
    except RuntimeError:
        return None


class View:
    def __init__(self, slint_ui, window, state, browser) -> None:
        self.ui = slint_ui
        self.window = window
        self.state = state
        self.browser = browser
        # What the UI models were last built from
        self._shown_games = None
        self._shown_grid = None
        self._shown_browser = None
        self._clock_timer = slint.Timer()
        self._clock_timer.start(slint.TimerMode.Repeated, timedelta(seconds=10), self._update_clock)
        self._update_clock()

    def clear_image_cache(self) -> None:
        load_image.cache_clear()

    def sync(self) -> None:
        state, browser, window = self.state, self.browser, self.window
        in_browser = state.current_screen == Screen.FILE_BROWSER

        screen = state.screen_stack[0]

        window.current_screen = screen.name.lower()
        window.selected_index = state.selected_index
        window.library_index = state.library_index
        window.library_sort_label = state.library_sort_mode.value
        window.show_file_browser = in_browser
        window.show_game_info = state.current_screen == Screen.GAME_INFO
        window.current_path = str(browser.current_path)
        window.browser_index = browser.selected_index
        window.show_all_files = browser.show_all
        window.game_info_index = state.game_info_index
        window.library_toolbar_index = state.library_toolbar_index
        window.library_columns = state.library_columns
        window.pick_title = {
            "custom_cover_path": "Choose box art",
            "custom_screenshot_path": "Choose background",
        }.get(browser.pick_column, "")

        
        self._sync_games()
        self._sync_browser()

    def _sync_games(self) -> None:
        games, is_grid = self.state.games, self.window.library_is_grid
        # A reload or sort always creates a new list, so identity is enough
        if games is self._shown_games and is_grid == self._shown_grid:
            return
        self._shown_games, self._shown_grid = games, is_grid
        self.window.games = slint.ListModel([self._game_item(g) for g in games])

    def _sync_browser(self) -> None:
        folders = tuple(self.browser.folders_list)
        files = tuple(self.browser.files_list)
        if (folders, files) == self._shown_browser:
            return
        self._shown_browser = (folders, files)
        self.window.directories_list = slint.ListModel(
            [self._file_item(p, True) for p in folders]
        )
        self.window.files_list = slint.ListModel(
            [self._file_item(p, False) for p in files]
        )

    def _file_item(self, path: Path, is_dir: bool):
        size = "DIR" if is_dir else format_file_size(path.stat().st_size)
        return self.ui.File(
            name=path.name, size=size, path=str(path), is_directory=is_dir
        )

    def _game_item(self, game: dict):
        cover = load_image(game.get("custom_cover_path"))
        screenshot = load_image(game.get("custom_screenshot_path"))

        if cover is None:
            cover = load_image(game.get("cover_path"))
        if screenshot is None:
            screenshot = load_image(game.get("screenshot_path"))

        background = screenshot or load_image(str(DEFAULT_BACKGROUND_PATH))

        hours = format_playtime(game.get("total_play_time"))
        if not self.window.library_is_grid:
            hours = hours.replace(" played", "")

        try:
            size = format_file_size(Path(game["rom_path"]).stat().st_size)
        except OSError:
            size = "N/A"  # ROM was moved or deleted

        return self.ui.GameItem(
            title=game["display_title"],
            hours=hours,
            cover=cover or slint.Image(),
            has_cover=cover is not None,
            screenshot=background or slint.Image(),
            has_screenshot=screenshot is not None,
            cover_color=slint.Color("#1E3A5F"),
            is_new=game["play_count"] == 0,
            region=format_region(game["region"]),
            last_played=format_last_played(game["last_played"]),
            size=size,
        )

    def show_game_info(self, game: dict) -> None:
        cover = load_image(game.get("custom_cover_path")) or load_image(game.get("cover_path"))
        screenshot = load_image(game.get("custom_screenshot_path")) or load_image(
            game.get("screenshot_path")
        )

        rom_path = Path(game["rom_path"])
        save_path = Path(game.get("save_path") or rom_path.with_suffix(".sav"))
        if save_path.exists():
            save_status = f"Modified {format_last_played(save_path.stat().st_mtime)}"
        else:
            save_status = "No save yet"

        licensee = format_licensee(game.get("licensee_code"))
        tech = [
            None if licensee == "Unknown" else licensee,
            game.get("mbc_name"),
            f"ROM {format_file_size(game.get('rom_size_bytes') or 0)}",
            f"RAM {format_file_size(game.get('ram_size_bytes') or 0)}",
        ]

        self.window.game_info = self.ui.GameInfo(
            title=game["display_title"],
            platform="GB" if game.get("cgb_support") == "DMG Only" else "GBC",
            region=game.get("region") or "Unknown region",
            cover=cover or slint.Image(),
            has_cover=cover is not None,
            screenshot=screenshot or slint.Image(),
            has_screenshot=screenshot is not None,
            playtime=format_playtime(game.get("total_play_time")).replace(" played", ""),
            sessions=game.get("play_count") or 0,
            last_played=format_last_played(game.get("last_played")),
            has_battery=bool(game.get("has_battery")),
            save_path=f"{save_path.parent.name}/{save_path.name}",
            save_status=save_status,
            tech_line=" · ".join(part for part in tech if part),
        )
    def _update_clock(self) -> None:
        self.window.current_time = datetime.now().strftime("%H:%M")

    def show_launch_screen(self, game: dict) -> None:
        art = load_image(game.get("custom_cover_path")) or load_image(game.get("cover_path"))
        self.window.launch_art = art or slint.Image()
        self.window.launch_title = game["display_title"]
        self.window.is_launching = True