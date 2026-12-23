from pathlib import Path
import slint
from launcher.db.repository import GameRepository
from launcher.state import AppState
from launcher.input.handler import handle_input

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
games = repo.get_all_games() 
state = AppState(games=games)

def on_input(code:str)->None:
    handle_input(code,state)

    #sync ui with slint
    window.selected_index = state.selected_index

window.input_event = on_input
game_items = []
for game in games:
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
window.run()