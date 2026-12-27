from launcher.state import Screen

def handle_game_info(code:str, state):

    if code == "L":
        state.game_info_index = max(0,state.game_info_index-1)
    elif code == "R":
        state.game_info_index = min(state.game_info_index+1, 3)

    elif code == "B":
        state.pending_action = "close_game_info"
    elif code == "A":
        state.pending_action = "choose_game_info_action"
    elif code == "U":
        state.game_info_index = -1  # close button
    elif code == "D":
        state.game_info_index = max(0, state.game_info_index)