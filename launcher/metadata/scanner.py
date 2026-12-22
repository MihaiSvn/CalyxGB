from pathlib import Path

from .hasher import compute_sha1
from .parse_xml_database import parse_xml_database
from .media import fetch_cover_bytes,fetch_screenshot_bytes,save_image, COVERS_DIR, SCREENSHOTS_DIR
from launcher.db.repository import GameRepository
from launcher.roms.parser import parse_rom_header
from pathlib import Path

def scan_folder(folder_path: Path, repo: GameRepository | None = None):
    game_repo = repo or GameRepository()
    for rom_file in sorted(folder_path.glob("*.gb")):
        sha1 = compute_sha1(rom_file)
        if game_repo.game_exists(sha1):
            continue

        cover_path: Path | None = None
        screenshot_path: Path | None = None

        official_name = game_repo.lookup_official_name(sha1)
        if official_name is None:
            official_name = rom_file.name.rsplit(".",1)[0]
        else:
        
            cover_path = COVERS_DIR / f"{sha1}.png"
            if not cover_path.exists():
                cover_bytes = fetch_cover_bytes(official_name)
                if cover_bytes is not None:
                    save_image(cover_bytes, COVERS_DIR, sha1)
           
            screenshot_path = SCREENSHOTS_DIR / f"{sha1}.png"
            if not screenshot_path.exists():
                screenshot_bytes = fetch_screenshot_bytes(official_name)
                if screenshot_bytes is not None:
                    save_image(screenshot_bytes, SCREENSHOTS_DIR, sha1)

        rom_header = parse_rom_header(rom_file)

        game_repo.upsert_game({
            "sha1": sha1,
            "rom_path": rom_file,
            "internal_title": rom_header.title,
            "official_name": official_name,
            "has_battery": rom_header.has_battery,
            "cover_path": cover_path,
            "screenshot_path": screenshot_path,
        })