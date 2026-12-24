from launcher.state import AppState, Screen
from launcher.input.screens.recently_played import handle_recently_played
from launcher.input.screens.add_games import handle_add_games
SCREEN_HANDLERS = {
    Screen.RECENTLY_PLAYED: handle_recently_played,
    Screen.ADD_GAMES_MENU: handle_add_games,
    #to add next screens
}

def handle_input(code:str, state: AppState):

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
        handler(code,state)