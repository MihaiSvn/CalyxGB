from launcher.state import Screen

def handle_game_info(code:str, state):

    if code == "L":
        state.game_info_index = max(0,state.game_info_index-1)
    elif code == "R":
        state.game_info_index = min(state.game_info_index+1, 3)

    elif code == "B":
        if state.screen_stack[0] == Screen.FULL_LIBRARY:
            state.pending_action = "switch_to_full_library_screen"
        else:
            state.pending_action = "switch_to_recently_played_screen"
        state.game_info_index = 0
    elif code == "A":
        state.pending_action = "choose_game_info_action"