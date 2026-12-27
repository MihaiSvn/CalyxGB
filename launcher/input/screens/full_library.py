from launcher.state import Screen

def handle_full_library(code: str, state):
    if code == "B":
        # Back to the start of the list
        state.library_index = 0
        state.library_toolbar_index = -1
    elif code == "S":
        state.open_screen(Screen.FILE_BROWSER)
    elif state.library_toolbar_index >= 0:  # focus is on the toolbar
        if code == "U":
            state.library_toolbar_index = -1
            state.pending_action = "switch_to_recently_played_screen"
        elif code == "L":
            state.library_toolbar_index = 0
        elif code == "R":
            state.library_toolbar_index = 1
        elif code == "D":
            state.library_toolbar_index = -1
        elif code == "A":
            actions = ("cycle_sort", "switch_grid_list_view")
            state.pending_action = actions[state.library_toolbar_index]
    else:
        last = max(0, len(state.games) - 1)
        columns = state.library_columns
        if code == "U":
            if state.library_index < columns:
                state.library_toolbar_index = 0
            else:
                state.library_index -= columns
        elif code == "D":
            state.library_index = min(last, state.library_index + columns)
        elif code == "L":
            state.library_index = max(0, state.library_index - 1)
        elif code == "R":
            state.library_index = min(last, state.library_index + 1)
        elif code == "A" and state.games:
            state.pending_launch = state.games[state.library_index]
        elif code == "E" and state.games:
            state.open_screen(Screen.GAME_INFO)
            state.pending_action = "open_game_info"