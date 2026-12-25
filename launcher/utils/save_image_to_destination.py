from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

def save_image(image_bytes: bytes, dest_dir: Path, filename: str) -> Path | None:
    """Create destination folder if missing and write PNG bytes to disk."""
    if not image_bytes.startswith(PNG_SIGNATURE):
        return None
    dest_dir.mkdir(parents=True, exist_ok=True)
    out_path = dest_dir / f"{filename}.png"
    out_path.write_bytes(image_bytes)
    return out_path