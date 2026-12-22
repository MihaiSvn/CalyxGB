import requests
from pathlib import Path
from urllib.parse import quote #encoding on special characters for URL

LIBRETRO_BASE_URL = (
    "https://raw.githubusercontent.com/libretro-thumbnails/Nintendo_-_Game_Boy/master/"
)
BAD_CHARS = '&*/:`<>?\\|'
DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
COVERS_DIR = DATA_DIR / "covers"
SCREENSHOTS_DIR = DATA_DIR / "screenshots"

def sanitize_libretro_name(name: str) -> str:
    for ch in BAD_CHARS:
        name = name.replace(ch, "_")
    return name

def fetch_libretro_bytes(name: str, category: str) -> bytes | None:
    """Download raw PNG bytes from Libretro for a given category."""
    safe_name = sanitize_libretro_name(name)
    request_string = f"{LIBRETRO_BASE_URL}{category}/{quote(safe_name)}.png"

    try:
        data = requests.get(request_string, timeout=10)
    except requests.RequestException as e:
        print(f"Network error ({category}) for {name}: {e}")
        return None

    status_code = data.status_code
    if status_code == 200:
        return data.content

    print(f"ERROR ({status_code}) [{category}]: Couldn't find image for {name}")
    return None

def fetch_cover_bytes(name: str) -> bytes | None:
    return fetch_libretro_bytes(name, "Named_Boxarts")


def fetch_screenshot_bytes(name: str) -> bytes | None:
    return fetch_libretro_bytes(name, "Named_Snaps")

def save_image(image_bytes: bytes, dest_dir: Path, filename: str) -> Path:
    """Create destination folder if missing and write PNG bytes to disk."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    out_path = dest_dir / f"{filename}.png"
    out_path.write_bytes(image_bytes)
    return out_path