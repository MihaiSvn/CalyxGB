from enum import Enum, auto

class Screen(Enum):
    RECENTLY_PLAYED = auto()
    FULL_LIBRARY = auto()
    TECH_INFO = auto()
    SETTINGS_MENU = auto()
    ADD_GAMES_MENU = auto()

class AppState:
    def __init__(self, games: list[dict] | None = None) -> None:
        self.current_screen = Screen.RECENTLY_PLAYED
        self.games = games if games is not None else []
        self.selected_index = 0
        self.menu_index = 0
        self.pressed: set[str] = set()
        self.is_game_running = False
        self.pending_launch: dict | None = None
        self.previous_state_index = 0
        self.previous_screen = Screen.RECENTLY_PLAYED
        self.pending_action: str | None = None # "pick_files" or "pick_dir"
        self.dialog_index = 0