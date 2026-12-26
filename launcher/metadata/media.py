import requests, time
from pathlib import Path
from urllib.parse import quote, urljoin #encoding on special characters for URL

_blocked_until = 0.0

LIBRETRO_BASE_URL = (
    "https://raw.githubusercontent.com/libretro-thumbnails/Nintendo_-_Game_Boy/master/"
)
BAD_CHARS = '&*/:`<>?\\|"'
DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
COVERS_DIR = DATA_DIR / "covers"
SCREENSHOTS_DIR = DATA_DIR / "screenshots"

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

def sanitize_libretro_name(name: str) -> str:
    for ch in BAD_CHARS:
        name = name.replace(ch, "_")
    return name


def fetch_libretro_bytes(name: str, category: str) -> bytes | None:
    """Download PNG bytes from Libretro for a given category."""
    global _blocked_until
    if time.monotonic() < _blocked_until:
        return None  # Still rate limited: skip the image for now
    url = f"{LIBRETRO_BASE_URL}{category}/{quote(sanitize_libretro_name(name))}.png"

    for _ in range(3):  # Limit how many symlinks we follow
        try:
            response = requests.get(url, timeout=10)
        except requests.RequestException as e:
            print(f"Network error ({category}) for {name}: {e}")
            return None

        if response.status_code == 429:
            retry = response.headers.get("Retry-After", "")
            wait = int(retry) if retry.isdigit() else 60
            _blocked_until = time.monotonic() + wait
            print(f"Rate limited, pausing downloads for {wait}s")
            return None

        if response.status_code != 200:
            print(f"ERROR ({response.status_code}) [{category}]: Couldn't find image for {name}")
            return None

        if response.content.startswith(PNG_SIGNATURE):
            return response.content

        # Git symlink: the body is the target file name
        target = response.content.decode("utf-8", errors="ignore").strip()
        url = urljoin(url, quote(target))

    return None

def fetch_cover_bytes(name: str) -> bytes | None:
    return fetch_libretro_bytes(name, "Named_Boxarts")


def fetch_screenshot_bytes(name: str) -> bytes | None:
    return fetch_libretro_bytes(name, "Named_Snaps")