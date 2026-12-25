from launcher.state import Screen

def handle_full_library(code: str, state):
    total = len(state.games)
    idx = state.library_index
    cols = state.library_columns

    if total == 0:
        if code == "B":
            state.current_screen = Screen.RECENTLY_PLAYED
        return

    if code == "R" and idx + 1 < total:
        state.library_index += 1
    elif code == "L" and idx - 1 >= 0:
        state.library_index -= 1
    elif code == "D" and idx + cols < total:
        state.library_index += cols
    elif code == "U" and idx - cols >= 0:
        state.library_index -= cols
    elif code == "A":
        state.pending_launch = state.games[state.library_index]
    elif code == "B":
        state.pending_action = "switch_to_recently_played_screen"
    elif code == "E":
        state.pending_action = "cycle_sort"
    elif code == "S":
        state.pending_action = "switch_grid_list_view"