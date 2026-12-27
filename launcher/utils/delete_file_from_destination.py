from pathlib import Path


def delete_file_from_destination(dest: Path | None) -> bool:
    """Delete a file from disk if it exists. Returns True if deleted, False otherwise."""
    if dest is None or not dest.is_file():
        return False
    try:
        dest.unlink()
        return True
    except OSError:
        return False