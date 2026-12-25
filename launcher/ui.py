from pathlib import Path
import slint
import threading
from launcher.db.repository import GameRepository
from launcher.state import AppState, Screen, FileBrowserState
from launcher.input.handler import handle_input
from launcher.runner import launch_game
from datetime import timedelta
from launcher.file_picker import pick_rom_files,pick_rom_directory
from launcher.metadata.scanner import scan_file,scan_folder
from launcher.file import list_dir_entries

_game_exited = False
def _run_emulator_thread(game:dict) -> None:
    #must be global, or else it just created a local _game_exited and the slint timer loses it
    global _game_exited
    try:
        duration_s, rc = launch_game(
            repo=repo,
            sha1=game["sha1"],
            rom_path=Path(game["rom_path"]),
            log_path=Path("logs/emulator.log"),
        )
        print(f"Exited with {rc} after {duration_s}s")
    except (FileNotFoundError, RuntimeError) as err:
        print(f"[launcher] {err}")
    finally:
        _game_exited = True

def _poll_emulator_exit() -> None:
    global _game_exited
    if _game_exited:
        _game_exited = False
        state.is_game_running = False
        state.games = repo.get_recently_played()
        state.selected_index = 0
        sync_ui()

exit_timer = slint.Timer()
exit_timer.start(
    slint.TimerMode.Repeated,
    timedelta(milliseconds=100),
    _poll_emulator_exit,
)

def format_playtime(total_seconds: int | float | None) -> str:
    if not total_seconds or total_seconds <= 0:
        return "0 mins played"

    total_minutes = total_seconds / 60

    if total_minutes < 1:
        return "<1 min played"

    if total_minutes < 60:
        mins = int(total_minutes)
        unit = "min" if mins == 1 else "mins"
        return f"{mins} {unit} played"

    hours = total_seconds / 3600
    hours_str = f"{int(hours)}" if hours.is_integer() else f"{hours:.1f}"
    unit = "hr" if hours_str == "1" else "hrs"
    return f"{hours_str} {unit} played"

    
UI_PATH = Path(__file__).parent / "ui" / "main.slint"
DEFAULT_BACKGROUND_PATH = Path(__file__).parent / "ui" / "assets" / "default_background.png"
ui = slint.load_file(str(UI_PATH))
window = ui.MainWindow()

repo = GameRepository()
games = repo.get_recently_played() 
state = AppState(games=games)
browser_state = FileBrowserState(extensions=(".gb",))

def _to_file_item(p: Path, is_dir: bool):
    size_str = "DIR" if is_dir else f"{p.stat().st_size // 1024} KB"
    return ui.File(
        name=p.name,
        size=size_str,
        path=str(p),
        is_directory=is_dir,
    )

def sync_ui():
    window.selected_index = state.selected_index
    # window.add_dialog_selected = state.dialog_index
    window.show_file_browser = state.current_screen == Screen.FILE_BROWSER

    window.directories_list = slint.ListModel(
        [_to_file_item(p, True) for p in browser_state.folders_list]
    )
    window.files_list = slint.ListModel(
        [_to_file_item(p, False) for p in browser_state.files_list]
    )

    window.current_path = str(browser_state.current_path)
    window.browser_index = browser_state.selected_index
    window.show_all_files = browser_state.show_all

    # window.show_add_dialog = True if state.current_screen == Screen.ADD_GAMES_MENU else False
    game_items = []
    for game in state.games:
        cover_path = Path(game["cover_path"]) if game.get("cover_path") else None

        screenshot_path = Path(game["screenshot_path"]) if game.get("screenshot_path") else None
        
        if cover_path and cover_path.exists():
            cover_img = slint.Image.load_from_path(str(cover_path))
        else:
            cover_img = slint.Image()

        if screenshot_path and screenshot_path.exists():
            screenshot_image = slint.Image.load_from_path(str(screenshot_path))
            has_ss = True
        elif DEFAULT_BACKGROUND_PATH.exists():
            screenshot_image = slint.Image.load_from_path(str(DEFAULT_BACKGROUND_PATH))
            has_ss = False
        else:
            screenshot_image = slint.Image()
            has_ss = False

        game_items.append(
            ui.GameItem(
                title=game["display_title"],
                hours=format_playtime(game.get("total_play_time")),
                cover=cover_img,
                screenshot = screenshot_image,
                has_screenshot = has_ss,
                cover_color=slint.Color("#1E3A5F"),
                is_new= game["play_count"] == 0,
            )
        )

    window.games = slint.ListModel(game_items)

    if state.pending_launch and not state.is_game_running:
        game = state.pending_launch
        state.pending_launch = None
        state.is_game_running = True
        threading.Thread(
            target=_run_emulator_thread,
            args=(game,),
            daemon=True,
        ).start()


def close_file_browser() -> None:
    state.current_screen = state.previous_screen
    state.selected_index = state.previous_state_index
    browser_state.reset()
    sync_ui()
def refresh_directory() -> None:
    browser_state.load()
    sync_ui()

def toggle_browser_filter() -> None:
    browser_state.show_all = not browser_state.show_all
    browser_state.selected_index = 0
    refresh_directory()

def scan_current_folder() -> None:
    added = scan_folder(browser_state.current_path, repo)
    state.games = repo.get_recently_played()
    close_file_browser()

def activate_browser_item(idx: int) -> None:
    if idx < len(browser_state.folders_list):
        browser_state.current_path = browser_state.folders_list[idx]
        browser_state.selected_index = 0
        refresh_directory()
    else:
        file_path = browser_state.files_list[idx - len(browser_state.folders_list)]
        scan_file(file_path, repo)
        state.games = repo.get_recently_played()
        close_file_browser()

window.close_file_browser = close_file_browser
window.item_selected_in_browser = activate_browser_item
window.scan_folder = scan_current_folder
window.close_file_browser = close_file_browser
window.toggle_filter = toggle_browser_filter

def on_input(code:str)->None:
    if state.is_game_running:
        return
    if state.current_screen == Screen.FILE_BROWSER:
        handle_input(code, state, browser_state)
    else:
        handle_input(code, state)

    action = state.pending_action
    state.pending_action = None

    if action == "close_dialog":
        close_file_browser()
    elif action == "refresh_directory":
        refresh_directory()
    elif action == "scan_directory":
        scan_current_folder()
    elif action == "scan_file_or_switch_directory":
        activate_browser_item(browser_state.selected_index)
    sync_ui()

window.input_event = on_input

sync_ui()
window.run()