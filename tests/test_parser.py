from pathlib import Path
import pytest

from launcher.roms.parser import InvalidRomError, parse_rom_header
from tests.create_test_roms import generate_test_fixtures 


@pytest.fixture
def fixtures_dir(tmp_path: Path) -> Path:
    generate_test_fixtures(tmp_path)
    return tmp_path


def test_parse_valid_dmg_16char(fixtures_dir: Path) -> None:
    header = parse_rom_header(fixtures_dir / "valid_dmg_16char.gb")

    assert header.title == "SUPERCALYXWORLD1"
    assert header.has_battery is False
    assert header.rom_size_bytes == 32 * 1024


def test_parse_valid_cgb_compat(fixtures_dir: Path) -> None:
    header = parse_rom_header(fixtures_dir / "valid_cgb_compat.gb")

    assert header.title == "CALYX QUEST DX!"
    assert header.has_battery is True
    assert header.rom_size_bytes == 256 * 1024


def test_parse_valid_cgb_only_mfg(fixtures_dir: Path) -> None:
    header = parse_rom_header(fixtures_dir / "valid_cgb_only_mfg.gb")

    assert header.title == "CALYXCOLOR"
    assert header.has_battery is True
    assert header.rom_size_bytes == 1024 * 1024


def test_parse_valid_sgb_mbc3(fixtures_dir: Path) -> None:
    header = parse_rom_header(fixtures_dir / "valid_sgb_mbc3.gb")

    assert header.title == "CALYX MONSTERS"
    assert header.has_battery is True
    assert header.rom_size_bytes == 1024 * 1024


@pytest.mark.parametrize(
    "filename",
    [
        "invalid_too_small.gb",
        "invalid_bad_logo.gb",
        "invalid_bad_checksum.gb",
    ],
)
def test_parse_invalid_roms_raise(fixtures_dir: Path, filename: str) -> None:
    with pytest.raises(InvalidRomError):
        parse_rom_header(fixtures_dir / filename)