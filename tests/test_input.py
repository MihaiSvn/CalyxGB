import pytest

from launcher.input.handler import handle_input
from launcher.state import AppState, Screen


def make_state(count: int, screen: Screen = Screen.RECENTLY_PLAYED) -> AppState:
    games = [{"sha1": str(i), "display_title": f"Game {i}"} for i in range(count)]
    state = AppState(games=games)
    state.current_screen = screen
    return state


def press(state: AppState, codes: str) -> None:
    for code in codes:
        handle_input(code, state)


def test_recent_navigation_stays_inside_the_list() -> None:
    state = make_state(3)
    press(state, "LL")
    assert state.selected_index == 0
    press(state, "RRRRR")
    assert state.selected_index == 2
    press(state, "B")
    assert state.selected_index == 0


@pytest.mark.parametrize("code", ["A", "E", "R"])
def test_recent_with_empty_library_does_nothing(code: str) -> None:
    state = make_state(0)
    press(state, code)
    assert state.current_screen == Screen.RECENTLY_PLAYED
    assert state.pending_launch is None
    assert state.selected_index == 0


def test_button_release_does_not_move() -> None:
    state = make_state(3)
    press(state, "r")
    assert state.selected_index == 0


def test_library_grid_navigation_and_toolbar() -> None:
    state = make_state(5, Screen.FULL_LIBRARY)
    state.library_columns = 3
    press(state, "D")
    assert state.library_index == 3
    press(state, "D")
    assert state.library_index == 4  # clamped to the last game
    press(state, "UU")
    assert state.library_toolbar_index == 0  # up from the first row
    press(state, "R")
    press(state, "A")
    assert state.pending_action == "switch_grid_list_view"


def test_library_b_returns_to_the_first_game() -> None:
    state = make_state(5, Screen.FULL_LIBRARY)
    state.library_index = 4
    press(state, "B")
    assert state.library_index == 0


def test_game_info_selection_limits() -> None:
    state = make_state(1, Screen.GAME_INFO)
    press(state, "RRRRRR")
    assert state.game_info_index == 3
    press(state, "U")
    assert state.game_info_index == -1
    press(state, "D")
    assert state.game_info_index == 0