from launcher.state import AppState, Screen, FileBrowserState
from launcher.input.screens.recently_played import handle_recently_played
from launcher.input.screens.file_browser import handle_file_browser
from launcher.input.screens.full_library import handle_full_library
from launcher.input.screens.game_info import handle_game_info

SCREEN_HANDLERS = {
    Screen.RECENTLY_PLAYED: handle_recently_played,
    Screen.FILE_BROWSER: handle_file_browser,
    Screen.FULL_LIBRARY: handle_full_library,
    Screen.GAME_INFO: handle_game_info,
    #to add next screens
}

def handle_input(code:str, state: AppState, optional_state: FileBrowserState | None = None):

    if not code:
            return
    
    # button release
    if code.islower():
        button = code.upper()
        state.pressed.discard(button)
        return
    
    state.pressed.add(code)

    handler = SCREEN_HANDLERS.get(state.current_screen)
    if handler:
        if optional_state is not None:
            handler(code,state,optional_state)
        else:
            handler(code,state)