def format_playtime(total_seconds: int | float | None) -> str:
    if not total_seconds or total_seconds <= 0:
        return "0 mins played"

    total_minutes = total_seconds / 60

    if total_minutes < 1:
        return "<1 min played"

    if total_minutes < 60:
        mins = int(total_minutes)
        unit = "min" if mins == 1 else "mins"
        return f"{mins} {unit} played"

    hours = total_seconds / 3600
    hours_str = f"{int(hours)}" if hours.is_integer() else f"{hours:.1f}"
    unit = "hr" if hours_str == "1" else "hrs"
    return f"{hours_str} {unit} played"
