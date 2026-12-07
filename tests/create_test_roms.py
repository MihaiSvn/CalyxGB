from pathlib import Path

from launcher.roms.constants import (
    CGB_COMPATIBLE,
    CGB_ONLY,
    NINTENDO_LOGO,
    SGB_SUPPORTED,
    USE_NEW_LICENSEE,
)
from launcher.roms.parser import compute_header_checksum


def build_mock_rom(
    title: str,
    cgb_flag: int = 0x00,
    manufacturer_code: str = "",
    sgb_flag: int = 0x00,
    cartridge_type: int = 0x00,
    rom_size_code: int = 0x00,
    ram_size_code: int = 0x00,
    destination_code: int = 0x01,
    old_licensee: int = 0x01,
    new_licensee: str = "01",
    rom_version: int = 0x00,
) -> bytes:
    """Build a synthetic 32 KiB Game Boy ROM with a valid header and checksums."""
    rom = bytearray(32 * 1024)

    # 0x0100 - 0x0103: Entry Point (NOP; JP 0x0150)
    rom[0x0100:0x0104] = bytes([0x00, 0xC3, 0x50, 0x01])

    # 0x0104 - 0x0133: Valid Nintendo Logo
    rom[0x0104:0x0134] = NINTENDO_LOGO

    # 0x0134 - 0x0143: Title, Manufacturer Code & CGB Flag
    encoded_title = title.encode("ascii")
    if manufacturer_code:
        # 11-byte title (0x0134..0x013E) + 4-byte manufacturer (0x013F..0x0142)
        rom[0x0134:0x013F] = encoded_title[:11].ljust(11, b"\x00")
        rom[0x013F:0x0143] = manufacturer_code.encode("ascii")[:4].ljust(4, b"A")
        rom[0x0143] = cgb_flag
    elif cgb_flag in (CGB_COMPATIBLE, CGB_ONLY):
        # 15-byte title (0x0134..0x0142) + CGB flag at 0x0143
        rom[0x0134:0x0143] = encoded_title[:15].ljust(15, b"\x00")
        rom[0x0143] = cgb_flag
    else:
        # Classic DMG: full 16-byte title (0x0134..0x0143)
        rom[0x0134:0x0144] = encoded_title[:16].ljust(16, b"\x00")

    # 0x0144 - 0x014C: Licensee & Hardware Metadata
    rom[0x0144:0x0146] = new_licensee.encode("ascii")[:2].ljust(2, b"0")
    rom[0x0146] = sgb_flag
    rom[0x0147] = cartridge_type
    rom[0x0148] = rom_size_code
    rom[0x0149] = ram_size_code
    rom[0x014A] = destination_code
    rom[0x014B] = old_licensee
    rom[0x014C] = rom_version

    # 0x014D: Valid Header Checksum
    rom[0x014D] = compute_header_checksum(bytes(rom))

    # 0x014E - 0x014F: Valid Global Checksum (sum of all bytes except 0x014E..0x014F)
    global_sum = (sum(rom[:0x014E]) + sum(rom[0x0150:])) & 0xFFFF
    rom[0x014E:0x0150] = global_sum.to_bytes(2, byteorder="big")

    return bytes(rom)


def generate_test_fixtures(fixtures_dir: Path) -> None:
    fixtures_dir.mkdir(parents=True, exist_ok=True)

    # --- VALID ROMS ---
    # 1. Classic DMG Only, 16-char title, ROM ONLY (32 KiB, no save)
    (fixtures_dir / "valid_dmg_16char.gb").write_bytes(
        build_mock_rom(
            title="SUPERCALYXWORLD1",
            cartridge_type=0x00,
            rom_size_code=0x00,
            ram_size_code=0x00,
            old_licensee=0x01,
        )
    )

    # 2. CGB Compatible, 15-char title, MBC1 + RAM + BATTERY (8 KiB save)
    (fixtures_dir / "valid_cgb_compat.gb").write_bytes(
        build_mock_rom(
            title="CALYX QUEST DX!",
            cgb_flag=CGB_COMPATIBLE,
            cartridge_type=0x03,
            rom_size_code=0x03,  # 256 KiB
            ram_size_code=0x02,  # 8 KiB
            old_licensee=USE_NEW_LICENSEE,
            new_licensee="01",
        )
    )

    # 3. CGB Only + Manufacturer Code (11-char title), MBC5 + RAM + BATTERY
    (fixtures_dir / "valid_cgb_only_mfg.gb").write_bytes(
        build_mock_rom(
            title="CALYXCOLOR",  # 10 chars -> byte 0x013E stays 0x00 separator
            cgb_flag=CGB_ONLY,
            manufacturer_code="ACXJ",
            cartridge_type=0x1B,
            rom_size_code=0x05,  # 1 MiB
            ram_size_code=0x03,  # 32 KiB
            destination_code=0x00,  # Japan
            old_licensee=USE_NEW_LICENSEE,
            new_licensee="A4",
        )
    )

    # 4. SGB Supported + MBC3 RTC + Battery
    (fixtures_dir / "valid_sgb_mbc3.gb").write_bytes(
        build_mock_rom(
            title="CALYX MONSTERS",
            cgb_flag=CGB_COMPATIBLE,
            sgb_flag=SGB_SUPPORTED,
            cartridge_type=0x10,  # MBC3 + TIMER + RAM + BATTERY
            rom_size_code=0x05,  # 1 MiB
            ram_size_code=0x03,  # 32 KiB
            old_licensee=USE_NEW_LICENSEE,
            new_licensee="01",
            rom_version=0x01,
        )
    )

    # --- INVALID ROMS ---
    (fixtures_dir / "invalid_too_small.gb").write_bytes(b"\x00" * 100)

    bad_logo = bytearray(0x0150)
    bad_logo[0x0104:0x0134] = b"\xFF" * 48
    (fixtures_dir / "invalid_bad_logo.gb").write_bytes(bad_logo)

    bad_checksum = bytearray(0x0150)
    bad_checksum[0x0104:0x0134] = NINTENDO_LOGO
    bad_checksum[0x0134:0x0139] = b"TEST!"
    bad_checksum[0x014D] = 0xAA
    (fixtures_dir / "invalid_bad_checksum.gb").write_bytes(bad_checksum)


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parents[2]
    target_dir = project_root / "tests" / "fixtures"
    generate_test_fixtures(target_dir)
    print(f"Generated valid and invalid test fixtures in {target_dir}")