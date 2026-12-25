def _close_browser(state,browser_state):
    browser_state.reset()
    state.current_screen = state.previous_screen
    # because I don't need history of what happend before on add games dialog
    state.previous_state_index = 0
    state.previous_screen = state.current_screen

def handle_file_browser(code:str, state, browser_state):
    if code == "L" or code == "R":
        browser_state.show_all = not browser_state.show_all
        browser_state.selected_index = 0
        state.pending_action = "refresh_directory"
    elif code == "U":
        browser_state.selected_index = max(-1,browser_state.selected_index-1) #let it be -1 so i can hover over exit button
    elif code == "D":
        browser_state.selected_index = min(len(browser_state.folders_list)+len(browser_state.files_list)-1,browser_state.selected_index+1) #dont let it go under all possible files/folders
    elif code == "B":
        # If we can go up a directory, do that. otherwise close the browser
        if browser_state.current_path.parent != browser_state.current_path:
            browser_state.current_path = browser_state.current_path.parent
            browser_state.selected_index = 0
            state.pending_action = "refresh_directory"
        else:
            _close_browser(state,browser_state)
    elif code == "A":
        if browser_state.selected_index == -1:
            _close_browser(state,browser_state)
        else:
            state.pending_action = "scan_file_or_switch_directory"
    elif code == "S":
        state.pending_action = "scan_directory"
    elif code == "E":
        _close_browser(state,browser_state)

    