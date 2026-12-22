from .hasher import compute_sha1
from .parse_xml_database import parse_xml_database
from .media import fetch_cover_bytes,fetch_screenshot_bytes,save_image, COVERS_DIR, SCREENSHOTS_DIR
from pathlib import Path
# roms_dir = Path(__file__).resolve().parent.parent.parent / "tests" / "fixtures"
roms_dir = Path(__file__).resolve().parent.parent.parent / "data" / "roms"


if __name__ == "__main__":
    game_db = parse_xml_database()
    for rom_file in sorted(roms_dir.glob("*.gb")):
        sha1 = compute_sha1(rom_file)
        name = game_db.get(sha1)
        if name is None:
            print(f"{rom_file.name}: not found in .dat, using default settings")
            continue
        
        cover_path = COVERS_DIR / f"{sha1}.png"
        if not cover_path.exists():
            cover_bytes = fetch_cover_bytes(name)
            if cover_bytes is not None:
                save_image(cover_bytes, COVERS_DIR, sha1)

        screenshot_path = SCREENSHOTS_DIR / f"{sha1}.png"
        if not screenshot_path.exists():
            screenshot_bytes = fetch_screenshot_bytes(name)
            if screenshot_bytes is not None:
                save_image(screenshot_bytes, SCREENSHOTS_DIR, sha1)
