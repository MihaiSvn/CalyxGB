def handle_add_games(code:str, state):
    if code == "L" or code == "R":
        state.dialog_index = 1 - state.dialog_index
    elif code == "U":
        state.dialog_index = -1 #hover over close button
    elif code == "D":
        state.dialog_index = 0
    elif code == "B":
        state.dialog_index = 0
        state.current_screen = state.previous_screen
        # because I don't need history of what happend before on add games dialog
        state.previous_state_index = 0
        state.previous_screen = state.current_screen
    elif code == "A":
        if state.dialog_index==0:
            state.pending_action = "pick_files"
        elif state.dialog_index==1:
            state.pending_action = "pick_dir"
        elif state.dialog_index==-1:
            state.pending_action = "close_dialog"