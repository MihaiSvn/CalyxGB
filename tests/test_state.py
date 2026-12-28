from pathlib import Path

from launcher.state import AppState, FileBrowserState, Screen


def test_modals_close_in_reverse_order() -> None:
    state = AppState()
    state.current_screen = Screen.FULL_LIBRARY
    state.open_screen(Screen.GAME_INFO)
    state.open_screen(Screen.FILE_BROWSER)

    state.close_screen()
    assert state.current_screen == Screen.GAME_INFO
    state.close_screen()
    assert state.current_screen == Screen.FULL_LIBRARY
    state.close_screen()  # the main screen is never removed
    assert state.screen_stack == [Screen.FULL_LIBRARY]


def test_switching_main_screen_closes_modals() -> None:
    state = AppState()
    state.open_screen(Screen.GAME_INFO)
    state.current_screen = Screen.FULL_LIBRARY
    assert state.screen_stack == [Screen.FULL_LIBRARY]


def test_browser_reset_restores_rom_filter(tmp_path: Path) -> None:
    browser = FileBrowserState(current_path=tmp_path, extensions=(".png",))
    browser.pick_column = "custom_cover_path"
    browser.reset()
    assert browser.extensions == (".gb",)
    assert browser.pick_column is None