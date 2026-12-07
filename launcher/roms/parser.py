from pathlib import Path

from .constants import (
    CARTRIDGE_TYPES,
    CGB_COMPATIBLE,
    CGB_ONLY,
    DESTINATION_CODES,
    NINTENDO_LOGO,
    RAM_SIZES,
    SGB_SUPPORTED,
    USE_NEW_LICENSEE,
)


class InvalidRomError(Exception):
    """Raised when a file fails Game Boy ROM header validation."""


class RomHeader:
    def __init__(
        self,
        file_path: Path,
        title: str,
        cgb_support: str,
        sgb_support: bool,
        licensee_code: str,
        cartridge_type: int,
        mbc_name: str,
        has_battery: bool,
        rom_size_bytes: int,
        ram_size_bytes: int,
        destination: str,
        rom_version: int,
        header_checksum: int,
        global_checksum: int,
    ) -> None:
        self.file_path = file_path
        self.title = title
        self.cgb_support = cgb_support
        self.sgb_support = sgb_support
        self.licensee_code = licensee_code
        self.cartridge_type = cartridge_type
        self.mbc_name = mbc_name
        self.has_battery = has_battery
        self.rom_size_bytes = rom_size_bytes
        self.ram_size_bytes = ram_size_bytes
        self.destination = destination
        self.rom_version = rom_version
        self.header_checksum = header_checksum
        self.global_checksum = global_checksum

    def __str__(self) -> str:
        return (
            f"RomHeader(title={self.title!r}, mbc={self.mbc_name!r}, "
            f"rom_size={self.rom_size_bytes}, battery={self.has_battery})"
        )

def compute_header_checksum(data:bytes) -> int:
    checksum = 0
    for address in range(0x0134, 0x014D):
        checksum = (checksum-data[address] -1) & 0xFF # simulate overflow of a 8-bit register
    return checksum
def parse_rom_header(rom_path: Path) -> RomHeader:
    with open(rom_path, "rb") as file:
                data = file.read(0x0150)

                #validate size
                if len(data) < 0x0150:
                    raise InvalidRomError(f"{rom_path.name}: File smaller than 0x0150 bytes.")

                # validate Nintendo Logo (0x0104 - 0x0133)
                nintendo_logo = data[0x0104:0x0134]  # MUST BE VERIFIED (48 bytes)

                if nintendo_logo != NINTENDO_LOGO:
                    raise InvalidRomError(f"{rom_path.name}: Invalid Nintendo logo sequence.")

                # validate checksum
                
                header_checksum = data[0x014D]  # MUST BE VERIFIED
                computed_header_checksum = compute_header_checksum(data)
                if header_checksum != computed_header_checksum:
                    raise InvalidRomError(
                        f"{rom_path.name}: Header checksum mismatch "
                        f"(expected 0x{computed_header_checksum:02X}, got 0x{header_checksum:02X})."
                    )

                #check cgb flag and actual length of title
                
                cgb_flag = data[0x0143]
                if cgb_flag == CGB_ONLY:
                    cgb_support = "CGB Only"
                elif cgb_flag == CGB_COMPATIBLE:
                    cgb_support = "CGB Compatible"
                else:
                    cgb_support = "DMG Only"

                title_bytes = data[0x0134:0x0144]
                manufacturer_code = data[0x013F:0x0143]

                if cgb_flag in (CGB_COMPATIBLE, CGB_ONLY):
                    # CGB flag is set -> title is at most 15 bytes (0x0134 - 0x0142)
                    title_bytes = data[0x0134:0x0143]

                    # if we use new licensee code, then we might use manufacturer code
                    # if the byte before manufacturer code is separator 0x00, we check if the 4 bytes are uppercase ASCII
                    if data[0x014B] == USE_NEW_LICENSEE and data[0x013E] == 0x00:
                        if all(0x41 <= byte <= 0x5A for byte in manufacturer_code):
                            title_bytes = data[0x0134:0x013F]

                title = title_bytes.rstrip(b"\x00").decode("ascii", errors="ignore").strip()

                old_licensee = data[0x014B]
                if old_licensee == USE_NEW_LICENSEE:
                    licensee_code = data[0x0144:0x0146].decode("ascii", errors="ignore")
                else:
                    licensee_code = f"0x{old_licensee:02X}"

                sgb_support = data[0x0146] == SGB_SUPPORTED and old_licensee == USE_NEW_LICENSEE

                cartridge_type = data[0x0147]

                # has_battery sees if you can save files, because the SRAM used by the Game Boy deletes the data once the current is interupted if it doens't have a battery
                mbc_name, has_battery = CARTRIDGE_TYPES.get(
                    cartridge_type, (f"UNKNOWN (0x{cartridge_type:02X})", False)
                )

                rom_size_bytes = 32 * 1024 * (1 << data[0x0148]) # 1Kib = 2^10 = 1024 bytes
                ram_size_bytes = RAM_SIZES.get(data[0x0149], 0)

                destination = DESTINATION_CODES.get(data[0x014A], "Unknown")
                rom_version = data[0x014C]

                global_checksum = int.from_bytes(data[0x014E:0x0150], byteorder="big")


                return RomHeader(
                    file_path=rom_path,
                    title=title,
                    cgb_support=cgb_support,
                    sgb_support=sgb_support,
                    licensee_code=licensee_code,
                    cartridge_type=cartridge_type,
                    mbc_name=mbc_name,
                    has_battery=has_battery,
                    rom_size_bytes=rom_size_bytes,
                    ram_size_bytes=ram_size_bytes,
                    destination=destination,
                    rom_version=rom_version,
                    header_checksum=header_checksum,
                    global_checksum=global_checksum,
                )


if __name__ == "__main__":
    roms_dir = Path(__file__).resolve().parent.parent.parent / "tests" / "fixtures"
    # roms_dir = Path(__file__).resolve().parent.parent.parent / "data" / "roms"


    for rom_file in sorted(roms_dir.glob("*.gb")):
        try:
            info = parse_rom_header(rom_file)
            print(
                f"[OK] {info.file_path.name} -> Title: '{info.title}' | "
                f"{info.mbc_name} | ROM: {info.rom_size_bytes // 1024} KiB | "
                f"RAM: {info.ram_size_bytes // 1024} KiB | Save: {info.has_battery}"
            )
        except InvalidRomError as e:
            print(f"[INVALID] {e}")