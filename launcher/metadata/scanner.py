from pathlib import Path

from ..utils.sha1_hasher import compute_sha1
from .media import fetch_cover_bytes,fetch_screenshot_bytes, COVERS_DIR, SCREENSHOTS_DIR
from launcher.db.repository import GameRepository
from launcher.roms.parser import parse_rom_header, InvalidRomError
from launcher.utils.save_image_to_destination import save_image

import re

MAX_ROM_SIZE_BYTES = 16 * 1024 * 1024  # 16 MiB (max real GB/GBC e 8 MiB)
def parse_no_intro_name(raw_name: str) -> tuple[str, str | None, str | None]:
    """Return (display_title, region, extra_tags) from a No-Intro game name."""
    # extract all groups from paranthesis ["USA, EUROPE", "Rev 1", ...]
    tags = re.findall(r"\(([^)]+)\)", raw_name)

    # all things that are before the '('
    title = re.split(r"\s*\(", raw_name, maxsplit=1)[0].strip()

    region = tags[0] if tags else None
    extra_tags = ", ".join(tags[1:]) if len(tags) > 1 else None
    return clean_no_intro_title(title), region, extra_tags

import re

def clean_no_intro_title(title: str) -> str:
    # Move ", The" before the principal title
    title = re.sub(r"^(.+),\s*The(\s*-\s*|$)", r"The \1\2", title)

    title = title.replace(" - ", ": ")
    return title

def scan_file(rom_file: Path, repo: GameRepository | None = None) -> bool:
    """Validate, index, and fetch media for a single ROM file. Returns True if newly added."""
    game_repo = repo or GameRepository()

    if not rom_file.is_file():
        return False

    if rom_file.stat().st_size > MAX_ROM_SIZE_BYTES:
        print(f"[SKIP] Too large for a GB ROM: {rom_file.name}")
        return False

    try:
        rom_header = parse_rom_header(rom_file)
    except InvalidRomError as err:
        print(f"[SKIP] Invalid ROM header: {err}")
        return False

    sha1 = compute_sha1(rom_file)
    if game_repo.game_exists(sha1):
        return False

    cover_path: Path | None = None
    screenshot_path: Path | None = None

    official_name = game_repo.lookup_official_name(sha1)
    if official_name is None:
        official_name = rom_file.stem
    else:
        candidate_cover = COVERS_DIR / f"{sha1}.png"
        if not candidate_cover.exists():
            cover_bytes = fetch_cover_bytes(official_name)
            if cover_bytes is not None:
                save_image(cover_bytes, COVERS_DIR, sha1)
        if candidate_cover.exists():
            cover_path = candidate_cover

        candidate_shot = SCREENSHOTS_DIR / f"{sha1}.png"
        if not candidate_shot.exists():
            screenshot_bytes = fetch_screenshot_bytes(official_name)
            if screenshot_bytes is not None:
                save_image(screenshot_bytes, SCREENSHOTS_DIR, sha1)
        if candidate_shot.exists():
            screenshot_path = candidate_shot

    display_title, region, extra_tags = parse_no_intro_name(official_name)

    game_repo.upsert_game({
        "sha1": sha1,
        "rom_path": rom_file,
        "internal_title": rom_header.title,
        "official_name": official_name,
        "display_title": display_title,
        "region": region,
        "extra_tags": extra_tags,
        "has_battery": rom_header.has_battery,
        "cover_path": cover_path,
        "screenshot_path": screenshot_path,
    })
    return True


def scan_folder(folder_path: Path, repo: GameRepository | None = None) -> int:
    """Scan a folder for .gb ROMs and index new ones. Returns count of added games."""
    game_repo = repo or GameRepository()
    added = 0
    for rom_file in sorted(folder_path.glob("*.gb")):
        if scan_file(rom_file, game_repo):
            added += 1
    return added