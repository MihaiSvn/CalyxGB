from pathlib import Path
import slint
import threading
from launcher.db.repository import GameRepository
from launcher.state import AppState
from launcher.input.handler import handle_input
from launcher.runner import launch_game
from datetime import timedelta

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

def sync_ui():
    window.selected_index = state.selected_index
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

def on_input(code:str)->None:
    if state.is_game_running:
        return
    handle_input(code,state)

    #sync ui with slint
    sync_ui()

window.input_event = on_input

sync_ui()
window.run()