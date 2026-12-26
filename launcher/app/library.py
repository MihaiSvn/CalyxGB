"""Loading and sorting the game list."""
from launcher.state import Screen, SortMode


def sort_games(games: list, mode: SortMode) -> list:
    """Return a new sorted list (in memory, so the library is never truncated)."""
    if mode == SortMode.TITLE:
        return sorted(games, key=lambda g: g.get("display_title", "").lower())

    field = "total_play_time" if mode == SortMode.MOST_PLAYED else "last_played"
    return sorted(games, key=lambda g: g.get(field) or 0, reverse=True)


def load_games(repo, state) -> list:
    """Fetch the games that belong to the current screen."""
    screen = state.current_screen
    if screen == Screen.FILE_BROWSER:
        screen = state.previous_screen
    if screen == Screen.FULL_LIBRARY:
        return sort_games(repo.get_all_games(), state.library_sort_mode)
    return repo.get_recently_played()