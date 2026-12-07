from pathlib import Path
from .constants import NINTENDO_LOGO


def create_invalid_test_roms(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)

    # File too small (< 0x0150 bytes)
    (out_dir / "test_too_small.gb").write_bytes(b"\x00" * 100)

    # Nintendo logo wrong (valid size, corrupted logo)
    bad_logo = bytearray(0x0150)
    bad_logo[0x0104:0x0134] = b"\xFF" * 48
    (out_dir / "test_bad_logo.gb").write_bytes(bad_logo)

    # Valid logo, wrong header checksum (0x014D)
    bad_checksum = bytearray(0x0150)
    bad_checksum[0x0104:0x0134] = NINTENDO_LOGO
    bad_checksum[0x0134:0x0139] = b"TEST!"
    bad_checksum[0x014D] = 0xAA
    (out_dir / "test_bad_checksum.gb").write_bytes(bad_checksum)


if __name__ == "__main__":
    roms_dir = Path(__file__).resolve().parents[2] / "data" / "roms"
    create_invalid_test_roms(roms_dir)
    print(f"Created 3 invalid test ROMs in {roms_dir}")