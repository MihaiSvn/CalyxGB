from pathlib import Path

def save_image(image_bytes: bytes, dest_dir: Path, filename: str) -> Path:
    """Create destination folder if missing and write PNG bytes to disk."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    out_path = dest_dir / f"{filename}.png"
    out_path.write_bytes(image_bytes)
    return out_path