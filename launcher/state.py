from enum import Enum, auto

class Screen(Enum):
    RECENTLY_PLAYED = auto()
    FULL_LIBRARY = auto()
    TECH_INFO = auto()
    SETTINGS_MENU = auto()

class AppState:
    def __init__(self, games: list[dict] | None = None) -> None:
        self.current_screen = Screen.RECENTLY_PLAYED
        self.games = games if games is not None else []
        self.selected_index = 0
        self.menu_index = 0
        self.pressed: set[str] = set()
        self.is_game_running = False
        self.pending_launch: dict | None = None