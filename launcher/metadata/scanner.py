from pathlib import Path
import sqlite3
from ..utils.sha1_hasher import compute_sha1
from .media import fetch_cover_bytes,fetch_screenshot_bytes, COVERS_DIR, SCREENSHOTS_DIR
from launcher.db.repository import GameRepository
from launcher.roms.parser import parse_rom_header, InvalidRomError
from launcher.utils.save_image_to_destination import save_image

import re


MAX_ROM_SIZE_BYTES = 16 * 1024 * 1024  # 16 MiB (max real GB/GBC e 8 MiB)


class ScanSkipped(Exception):
    """A ROM that could not be added. The message is shown to the user."""
 
 
class ScanReport:
    def __init__(self) -> None:
        self.total = 0
        self.done = 0
        self.added = 0
        self.failed: list[str] = []
        self.added_names: list[str] = []


def parse_no_intro_name(raw_name: str) -> tuple[str, str | None, str | None]:
    """Return (display_title, region, extra_tags) from a No-Intro game name."""
    # extract all groups from paranthesis ["USA, EUROPE", "Rev 1", ...]
    tags = re.findall(r"\(([^)]+)\)", raw_name)

    # all things that are before the '('
    title = re.split(r"\s*\(", raw_name, maxsplit=1)[0].strip()

    region = tags[0] if tags else None
    extra_tags = ", ".join(tags[1:]) if len(tags) > 1 else None
    return clean_no_intro_title(title), region, extra_tags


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
        raise ScanSkipped("too large")

    try:
        rom_header = parse_rom_header(rom_file)
    except InvalidRomError as err:
        raise ScanSkipped("invalid ROM header") from err

    sha1 = compute_sha1(rom_file)
    existing = game_repo.get_game(sha1)
    rom_path = rom_file
    if existing:
        old_path = Path(existing["rom_path"])
        old_exists = old_path.exists()
        if old_exists and existing["cover_path"] and existing["screenshot_path"] and Path(existing["cover_path"]).is_file() and Path(existing["screenshot_path"]).is_file():
            return False  # Nothing to repair
        if old_exists:
            rom_path = old_path  # A duplicate copy: keep the original path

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

    try:
        game_repo.upsert_game({
            "sha1": sha1,
            "rom_path": rom_path,
            "internal_title": rom_header.title,
            "official_name": official_name,
            "display_title": display_title,
            "region": region,
            "extra_tags": extra_tags,
            "has_battery": rom_header.has_battery,
            "cgb_support": rom_header.cgb_support,
            "mbc_name": rom_header.mbc_name,
            "rom_size_bytes": rom_header.rom_size_bytes,
            "ram_size_bytes": rom_header.ram_size_bytes,
            "licensee_code": rom_header.licensee_code,
            "cover_path": cover_path,
            "screenshot_path": screenshot_path,
        })
    except sqlite3.IntegrityError as err:
        # Another ROM is already indexed under this path
        raise ScanSkipped("path already used by another game") from err
    return existing is None

def find_roms(folder: Path) -> list[Path]:
    return sorted(p for p in folder.iterdir() if p.suffix.lower() == ".gb")

def scan_files(files: list[Path], repo: GameRepository, report: ScanReport) -> None:
    """Scan the files one by one and record the progress in the report."""
    report.total = len(files)
    for rom_file in files:
        try:
            if scan_file(rom_file, repo):
                report.added += 1
                report.added_names.append(rom_file.stem)
        except Exception as err:  # One bad file must not stop the scan
            report.failed.append(f"{rom_file.name}: {err}")
        report.done += 1

def scan_folder(folder_path: Path, repo: GameRepository | None = None) -> int:
    """Scan a folder and return the number of added games."""
    report = ScanReport()
    scan_files(find_roms(folder_path), repo or GameRepository(), report)
    return report.added