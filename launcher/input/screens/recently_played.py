from launcher.state import Screen

def handle_recently_played(code:str, state):
    if code == "L":
        state.selected_index = max(0, state.selected_index - 1)
    elif code == "R":
        state.selected_index = max(0, min(len(state.games) - 1, state.selected_index + 1))
    elif code == "E" and state.games:
        state.open_screen(Screen.GAME_INFO)
        state.pending_action = "open_game_info"
    elif code == "A" and state.games:
        print(f"Launch game: {state.games[state.selected_index]['display_title']}")
        state.pending_launch = state.games[state.selected_index]
    elif code == "D":
        state.pending_action = "switch_to_full_library_screen"
    elif code == "S":
        state.open_screen(Screen.FILE_BROWSER)
    elif code == "B":
        state.selected_index = 0