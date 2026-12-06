from pathlib import Path

LAUNCHER_DIR = Path(__file__).resolve().parent.parent
ROMS_DIR = LAUNCHER_DIR / "data" / "roms"

rom_path = ROMS_DIR / "batman.gb"

'''

ROM HEADER: 0x0100 -> 0x014F

NINTENDO LOGO: 0x0104 -> 0x0133
MUST BE: 
CE ED 66 66 CC 0D 00 0B 03 73 00 83 00 0C 00 0D
00 08 11 1F 88 89 00 0E DC CC 6E E6 DD DD D9 99
BB BB 67 63 6E 0E EC CC DD DC 99 9F BB B9 33 3E

bytes 0x0104 - 0x011B -> TOP HALF
bytes 0x011C - 0x0133 -> BOTTOM HALF

TITLE: 0x0134 -> 0x0143
If title isn't long enough, padded with $00 (16 characters)
On some newer cartridges, the title is either $0134 - $0142 (15 chars) or $0134 - $013E (11 chars)

ON NEWER CARTRIDGES
MANUFACTURER CODE: 0x013F - 0x0142 (4 char code, purpose unknown)
CGB FLAG: Flag whether to enable Color mode or to fall back to monochrome
    values: $80 -> supports cgb, but is backwards compatible
            $C0 -> works on cgb only

LICENSEE CODE: 0x0144 - 0x0145
    Two char code for game publisher. Values can be seen: https://gbdev.io/pandocs/The_Cartridge_Header.html#01440145--new-licensee-code  
OLD LICENSEE CODE (pre-SGB cartridges) - 0x014B
    Same as new licensee code. If value is $33, the new licensee code must be used. Values can be seen here: https://gbdev.io/pandocs/The_Cartridge_Header.html#014b--old-licensee-code

SGB flag: 0x0146
    Whether the game supports SGB functions

Cartridge type: 0x0147
    What kind of hardware is present on the cartridge. Values can be seen here: https://gbdev.io/pandocs/The_Cartridge_Header.html#0147--cartridge-type

ROM size: 0x0148
    How much ROM is present on the cartridge.
    ROM size is given by 32 Kib * (1 << <value>)

RAM size: 0x0149
    How much RAM is present on the cartridge.

Destination code: 0x014A
    Whether the version is intended to be sold in Japan ($00) or elsewhere ($01)

Version number: 0x014C
    Version number of game. Usually $00

Header checksum: 0x014D
    8-bit checksum computed from the cartridge header 0x0134 - 0x014C. The boot ROM verifies this checksum. If the byte at $014D does not match the lower 8 bits of the checksum, the cartridge WON'T run

    checksum = 0
    for address in range(0x0134, 0x014D):
        checksum = (checksum - data[address] - 1) & 0xFF

Global checksum: 0x014E - 0x014F
    Checksum of the whole cartridge. Verified only by Pokémon Stadium’s “GB Tower” emulator
'''
try:
 with open(rom_path, "rb") as file:
        print("opened file")
        data = file.read()

        if len(data) < 0x0150:
            raise ValueError("File is too small to be a valid Game Boy ROM.")

        nintendo_logo = data[0x0104:0x0134]  # MUST BE VERIFIED (48 bytes)

        title_bytes = data[0x0134:0x0144]
        cgb_flag = data[0x0143]
        manufacturer_code = data[0x013F:0x0143]

        if cgb_flag in (0x80, 0xC0):
            # CGB flag is set -> title is at most 15 bytes (0x0134 - 0x0142)
            title_bytes = data[0x0134:0x0143]

            # if we use new licensee code, then we might use manufacturer code
            # if the byte before manufacturer code is separator 0x00, we check if the 4 bytes are uppercase ASCII
            if data[0x014B] == 0x33 and data[0x013E] == 0x00:
                if all(0x41 <= byte <= 0x5A for byte in manufacturer_code):
                    title_bytes = data[0x0134:0x013F]

        title = title_bytes.rstrip(b"\x00").decode("ascii", errors="ignore").strip()

        if data[0x014B] == 0x33:
            licensee_code = data[0x0144:0x0146].decode("ascii", errors="ignore")
        else:
            licensee_code = f"0x{data[0x014B]:02X}"

        sgb_flag = data[0x0146]
        cartridge_type = data[0x0147]

        rom_size = data[0x0148]
        ram_size = data[0x0149]

        destination_code = data[0x014A]
        rom_version = data[0x014C]

        header_checksum = data[0x014D]  # MUST BE VERIFIED
        global_checksum = int.from_bytes(data[0x014E:0x0150], byteorder="big")

        print(f"Title: {title} | MBC: 0x{cartridge_type:02X} | Licensee: {licensee_code}")
        

except FileNotFoundError:
    print("Couldn't find file")
except Exception as e:
    print("Unexpected error: ",str(e))