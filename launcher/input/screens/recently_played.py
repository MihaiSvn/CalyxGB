from launcher.runner import launch_game

def handle_recently_played(code:str, state):
    if code == "L":
        state.selected_index = max(0, state.selected_index - 1)
    elif code == "R":
        state.selected_index = min(len(state.games) - 1, state.selected_index + 1)
    elif code == "E":
        print("Toggle Tech Info overlay")
    elif code == "S":
        print("Toggle Start Menu overlay")
    elif code == "A":
        print(f"Launch game: {state.games[state.selected_index]['display_title']}")
        state.pending_launch = state.games[state.selected_index]
    elif code == "D":
        print(f"Moving to full list screen (WIP)")

