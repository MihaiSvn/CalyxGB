from enum import Enum, auto
from pathlib import Path
from launcher.utils.get_directory_entries import list_dir_entries
class Screen(Enum):
    RECENTLY_PLAYED = auto()
    FULL_LIBRARY = auto()
    GAME_INFO = auto()
    SETTINGS_MENU = auto()
    FILE_BROWSER = auto()

class SortMode(Enum):
    RECENTLY_PLAYED = "Recently Played"
    TITLE = "Title (A-Z)"
    MOST_PLAYED = "Most Played"

SORT_ORDER = [
    SortMode.RECENTLY_PLAYED,
    SortMode.TITLE,
    SortMode.MOST_PLAYED,
]

class AppState:
    def __init__(self, games: list[dict] | None = None) -> None:
        self.screen_stack = [Screen.RECENTLY_PLAYED]
        self.games = games if games is not None else []
        self.selected_index = 0
        self.menu_index = 0
        self.pressed: set[str] = set()
        self.is_game_running = False
        self.pending_launch: dict | None = None
        self.previous_state_index = 0
        self.pending_action: str | None = None # "close_dialog" or "scan_file_or_switch_directory" or "scan_directory" or "refresh_directory"
        self.dialog_index = 0
        self.library_index: int = 0
        self.library_columns: int = 3  # updated dynamically by Slint on window resize
        self.library_sort_mode: SortMode = SortMode.RECENTLY_PLAYED
        self.game_info_index = 0
        self.library_toolbar_index = -1


    @property
    def current_screen(self) -> Screen:
        return self.screen_stack[-1]  # the last one is on top

    @current_screen.setter
    def current_screen(self, screen: Screen) -> None:
        self.screen_stack = [screen]

    def open_screen(self, screen: Screen) -> None:
        self.screen_stack.append(screen)

    def close_screen(self) -> None:
        if len(self.screen_stack) > 1:
            self.screen_stack.pop()

class FileBrowserState:
    def __init__(self,
                 current_path: Path = Path.home(),
                 extensions: tuple[str, ...] | None = None
                 )->None:
        self.current_path = current_path
        self.extensions = extensions
        self.selected_index: int = 0
        self.show_all: bool = False
        self.folders_list: list[Path] = []
        self.files_list: list[Path] = []

        folders_list, files_list = list_dir_entries(current_path,allowed_extensions=extensions)
        self.files_list = files_list.copy()
        self.folders_list = folders_list.copy()
        self.pick_column: str | None = None

    def load(self) -> None:
        ext = None if self.show_all else self.extensions
        folders_list, files_list = list_dir_entries(self.current_path, allowed_extensions=ext)
        self.folders_list = folders_list
        self.files_list = files_list

    def reset(self):
        self.selected_index = 0
        self.current_path = Path.home()
        self.show_all = False
        self.extensions = (".gb",)
        self.pick_column = None
        self.load()