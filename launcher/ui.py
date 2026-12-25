from pathlib import Path
import slint
import threading
from launcher.db.repository import GameRepository
from launcher.state import AppState, Screen, FileBrowserState, SortMode, SORT_ORDER
from launcher.input.handler import handle_input
from launcher.runner import launch_game
from datetime import timedelta
from launcher.metadata.scanner import scan_file,scan_folder
from launcher.utils.format_last_played import format_last_played
from launcher.utils.format_file_size import format_file_size
from launcher.utils.format_playtime import format_playtime
from launcher.utils.format_region import format_region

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
        apply_library_sort()
        state.selected_index = 0
        sync_ui()

exit_timer = slint.Timer()
exit_timer.start(
    slint.TimerMode.Repeated,
    timedelta(milliseconds=100),
    _poll_emulator_exit,
)


    
UI_PATH = Path(__file__).parent / "ui" / "main.slint"
DEFAULT_BACKGROUND_PATH = Path(__file__).parent / "ui" / "assets" / "default_background.png"
ui = slint.load_file(str(UI_PATH))
window = ui.MainWindow()

repo = GameRepository()
games = repo.get_recently_played() 
state = AppState(games=games)
browser_state = FileBrowserState(extensions=(".gb",))

def _to_file_item(p: Path, is_dir: bool):
    size_str = "DIR" if is_dir else format_file_size(p.stat().st_size)
    return ui.File(
        name=p.name,
        size=size_str,
        path=str(p),
        is_directory=is_dir,
    )


def sync_ui():
    display_screen = (
        state.previous_screen
        if state.current_screen == Screen.FILE_BROWSER and state.previous_screen
        else state.current_screen
    )
    window.current_screen = display_screen.name.lower()
    window.selected_index = state.selected_index
    window.library_index = state.library_index
    window.show_file_browser = state.current_screen == Screen.FILE_BROWSER
    window.library_sort_label = state.library_sort_mode.value

    window.directories_list = slint.ListModel(
        [_to_file_item(p, True) for p in browser_state.folders_list]
    )
    window.files_list = slint.ListModel(
        [_to_file_item(p, False) for p in browser_state.files_list]
    )

    window.current_path = str(browser_state.current_path)
    window.browser_index = browser_state.selected_index
    window.show_all_files = browser_state.show_all

    game_items = []
    for game in state.games:
        cover_path = Path(game["cover_path"]) if game.get("cover_path") else None

        screenshot_path = Path(game["screenshot_path"]) if game.get("screenshot_path") else None
        
        if cover_path and cover_path.exists():
            try:
                cover_img = slint.Image.load_from_path(str(cover_path))
                has_cover = True
            except RuntimeError:
                cover_img = slint.Image()
                has_cover = False
        else:
            cover_img = slint.Image()
            has_cover = False

        if screenshot_path and screenshot_path.exists():
            try:
                screenshot_image = slint.Image.load_from_path(str(screenshot_path))
                has_ss = True
            except RuntimeError:
                screenshot_image = (
                    slint.Image.load_from_path(str(DEFAULT_BACKGROUND_PATH))
                    if DEFAULT_BACKGROUND_PATH.exists()
                    else slint.Image()
                )
                has_ss = False

        elif DEFAULT_BACKGROUND_PATH.exists():
            screenshot_image = slint.Image.load_from_path(str(DEFAULT_BACKGROUND_PATH))
            has_ss = False
        else:
            screenshot_image = slint.Image()
            has_ss = False


        hours = format_playtime(game.get("total_play_time"))
        if window.library_is_grid == False:
            hours = hours.replace(" played", "")
        game_path = Path(game["rom_path"])
        if game_path is not None:
            game_items.append(
                ui.GameItem(
                    title=game["display_title"],
                    hours=hours,
                    cover=cover_img,
                    has_cover=has_cover,
                    screenshot = screenshot_image,
                    has_screenshot = has_ss,
                    cover_color=slint.Color("#1E3A5F"),
                    is_new= game["play_count"] == 0,
                    region=format_region(game["region"]),
                    last_played=format_last_played(game["last_played"]),
                    size=format_file_size(game_path.stat().st_size),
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

def on_library_columns_changed(cols: int) -> None:
    state.library_columns = max(1, cols)

def on_library_game_clicked(idx: int) -> None:
    state.library_index = idx
    if state.games:
        state.pending_launch = state.games[idx]
        sync_ui()


def apply_library_sort() -> None:
    if state.library_sort_mode == SortMode.RECENTLY_PLAYED:
        state.games = sorted(
            state.games,
            key=lambda g: g.get("last_played") or 0,
            reverse=True,
        )
    elif state.library_sort_mode == SortMode.TITLE:
        state.games = sorted(
            state.games,
            key=lambda g: g.get("display_title", "").lower(),
        )
    elif state.library_sort_mode == SortMode.MOST_PLAYED:
        state.games = sorted(
            state.games,
            key=lambda g: g.get("total_play_time") or 0,
            reverse=True,
        )

def on_library_sort_clicked() -> None:
    current_idx = SORT_ORDER.index(state.library_sort_mode)
    next_idx = (current_idx + 1) % len(SORT_ORDER)
    state.library_sort_mode = SORT_ORDER[next_idx]
    state.library_index = 0
    apply_library_sort()
    sync_ui()

def on_library_toggle_view_clicked() -> None:
    window.library_is_grid = not window.library_is_grid
    if not window.library_is_grid:
        state.library_columns = 1
    else:
        state.library_columns = 3
    sync_ui()

def on_library_switch_to_recently_played_screen() -> None:
    state.current_screen = Screen.RECENTLY_PLAYED
    state.games = repo.get_recently_played()
    state.library_sort_mode=SortMode.RECENTLY_PLAYED

def on_switch_to_full_library_screen() -> None:
    state.previous_screen = Screen.RECENTLY_PLAYED
    state.current_screen = Screen.FULL_LIBRARY
    state.selected_index = 0
    state.library_index = 0
    state.games = repo.get_all_games()
    apply_library_sort()

window.library_columns_changed = on_library_columns_changed
window.library_game_clicked = on_library_game_clicked
window.library_sort_clicked = on_library_sort_clicked
window.library_toggle_view_clicked = on_library_toggle_view_clicked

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
    elif action == "cycle_sort":
        on_library_sort_clicked()
    elif action == "switch_grid_list_view":
        on_library_toggle_view_clicked()
    elif action == "switch_to_recently_played_screen":
        on_library_switch_to_recently_played_screen()
    elif action == "switch_to_full_library_screen":
        on_switch_to_full_library_screen()
    sync_ui()

window.input_event = on_input

sync_ui()
window.run()