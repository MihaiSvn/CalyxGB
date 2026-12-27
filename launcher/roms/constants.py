"""
Hardware lookup tables and binary signatures for Game Boy (.gb) cartridges.
"""

# 48-byte Nintendo logo bitmap sequence (0x0104 - 0x0133)
NINTENDO_LOGO: bytes = bytes.fromhex(
    "CE ED 66 66 CC 0D 00 0B 03 73 00 83 00 0C 00 0D "
    "00 08 11 1F 88 89 00 0E DC CC 6E E6 DD DD D9 99 "
    "BB BB 67 63 6E 0E EC CC DD DC 99 9F BB B9 33 3E"
)

# CGB compatibility flags (0x0143)
CGB_COMPATIBLE = 0x80
CGB_ONLY = 0xC0

# SGB support flag (0x0146)
SGB_SUPPORTED = 0x03

# Old Licensee Code value indicating New Licensee Code usage (0x014B)
USE_NEW_LICENSEE = 0x33

# Cartridge Type (0x0147) -> (Hardware description, Has battery / .sav support)
CARTRIDGE_TYPES: dict[int, tuple[str, bool]] = {
    0x00: ("ROM ONLY", False),
    0x01: ("MBC1", False),
    0x02: ("MBC1 + RAM", False),
    0x03: ("MBC1 + RAM + BATTERY", True),
    0x05: ("MBC2", False),
    0x06: ("MBC2 + BATTERY", True),
    0x08: ("ROM + RAM", False),
    0x09: ("ROM + RAM + BATTERY", True),
    0x0B: ("MMM01", False),
    0x0C: ("MMM01 + RAM", False),
    0x0D: ("MMM01 + RAM + BATTERY", True),
    0x0F: ("MBC3 + TIMER + BATTERY", True),
    0x10: ("MBC3 + TIMER + RAM + BATTERY", True),
    0x11: ("MBC3", False),
    0x12: ("MBC3 + RAM", False),
    0x13: ("MBC3 + RAM + BATTERY", True),
    0x19: ("MBC5", False),
    0x1A: ("MBC5 + RAM", False),
    0x1B: ("MBC5 + RAM + BATTERY", True),
    0x1C: ("MBC5 + RUMBLE", False),
    0x1D: ("MBC5 + RUMBLE + RAM", False),
    0x1E: ("MBC5 + RUMBLE + RAM + BATTERY", True),
    0x20: ("MBC6", False),
    0x22: ("MBC7 + SENSOR + RUMBLE + RAM + BATTERY", True),
    0xFC: ("POCKET CAMERA", True),
    0xFD: ("BANDAI TAMA5", False),
    0xFE: ("HuC3", False),
    0xFF: ("HuC1 + RAM + BATTERY", True),
}

# RAM Size (0x0149) -> Capacity in bytes
RAM_SIZES: dict[int, int] = {
    0x00: 0,
    0x01: 2 * 1024,
    0x02: 8 * 1024,
    0x03: 32 * 1024,
    0x04: 128 * 1024,
    0x05: 64 * 1024,
}

# Destination codes (0x014A)
DESTINATION_CODES: dict[int, str] = {
    0x00: "Japan",
    0x01: "Overseas",
}

LICENSEES = {
    "0x01": "Nintendo", "0x08": "Capcom", "0x0A": "Jaleco", "0x18": "Hudson Soft",
    "0x31": "Nintendo", "0x34": "Konami", "0x41": "Ubisoft", "0x51": "Acclaim",
    "0x52": "Activision", "0x67": "Ocean", "0x69": "Electronic Arts", "0x78": "THQ",
    "0x79": "Accolade", "0xA4": "Konami", "0xAF": "Namco", "0xB2": "Bandai",
    "0xBB": "Sunsoft", "0xC0": "Taito", "0xC3": "Square",
    "01": "Nintendo", "08": "Capcom", "13": "Electronic Arts", "18": "Hudson Soft",
    "34": "Konami", "41": "Ubisoft", "51": "Acclaim", "52": "Activision",
    "69": "Electronic Arts", "78": "THQ", "8P": "Sega", "A4": "Konami",
    "AF": "Namco", "B2": "Bandai",
}