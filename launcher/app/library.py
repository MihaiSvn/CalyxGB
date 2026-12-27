"""Loading and sorting the game list."""
from launcher.state import Screen, SortMode


def sort_games(games: list, mode: SortMode) -> list:
    """Return a new sorted list (in memory, so the library is never truncated)."""
    if mode == SortMode.TITLE:
        return sorted(games, key=lambda g: g.get("display_title", "").lower())

    field = "total_play_time" if mode == SortMode.MOST_PLAYED else "last_played"
    return sorted(games, key=lambda g: g.get(field) or 0, reverse=True)


def load_games(repo, state) -> list:
    # The bottom of the stack is the main screen, even when a modal is open
    if state.screen_stack[0] == Screen.FULL_LIBRARY:
        return sort_games(repo.get_all_games(), state.library_sort_mode)
    return repo.get_recently_played()