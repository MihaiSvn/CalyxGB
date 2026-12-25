from datetime import datetime

def format_last_played(last_played: str | int | float | datetime | None) -> str:
    if not last_played:
        return "Never"

    if isinstance(last_played, (int, float)):
        dt = datetime.fromtimestamp(last_played)
    elif isinstance(last_played, str):
        try:
            dt = datetime.fromisoformat(last_played.replace("Z", "+00:00"))
        except ValueError:
            return "—"
    else:
        dt = last_played

    # if it has time zone, compare with local time to not break
    if dt.tzinfo is not None:
        dt = dt.astimezone().replace(tzinfo=None)

    now = datetime.now()
    delta_days = (now.date() - dt.date()).days

    if delta_days == 0:
        return "Today"
    if delta_days == 1:
        return "Yesterday"
    if dt.year == now.year:
        return dt.strftime("%b %d")      # ex: "Dec 22"
    return dt.strftime("%b %d, %Y")      # ex: "Dec 22, 2025"