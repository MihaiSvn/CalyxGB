def format_file_size(size_bytes: int) -> str:
    if size_bytes < 1024:
        return f"{size_bytes} B"

    for unit in ("KB", "MB", "GB"):
        size_bytes /= 1024
        if size_bytes < 1024 or unit == "GB":
            if size_bytes.is_integer():
                return f"{int(size_bytes)} {unit}"
            return f"{size_bytes:.1f} {unit}"