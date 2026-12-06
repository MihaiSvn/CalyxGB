# CalyxGB — ROM Binary Specification & Header Parsing (`.gb`)

This document defines the cartridge header structure of a Game Boy ROM file (`.gb`) and the validation rules used by the `launcher/roms/` module to identify files and extract baseline hardware metadata before querying external APIs.

---

## 1. Cartridge Header Map (`0x0100` – `0x014F`)

The memory region between `0x0100` and `0x014F` (80 bytes) contains the execution entry point and the cartridge's hardware metadata:

| Offset | Size | Field | Description |
| :--- | :--- | :--- | :--- |
| `0x0100` – `0x0103` | 4 bytes | **Entry Point** | Start instruction executed after the Boot ROM (typically `NOP` followed by `JP 0x0150`). |
| `0x0104` – `0x0133` | 48 bytes | **Nintendo Logo** | Fixed bitmap byte sequence verified by the Boot ROM to validate the cartridge. |
| `0x0134` – `0x0143` | 11–16 bytes | **Title** | Internal game title in uppercase ASCII, padded with `0x00` if shorter. |
| `0x013F` – `0x0142` | 4 bytes | **Manufacturer Code** | 4-character code on newer cartridges (overlaps the end of the title area). |
| `0x0143` | 1 byte | **CGB Flag** | Indicates Game Boy Color support (overlaps the last byte of the title area). |
| `0x0144` – `0x0145` | 2 bytes | **New Licensee Code** | 2-character ASCII publisher code (used when `0x014B == 0x33`). |
| `0x0146` | 1 byte | **SGB Flag** | Indicates Super Game Boy feature support (`0x03` = enabled, `0x00` = disabled). |
| `0x0147` | 1 byte | **Cartridge Type** | Cartridge hardware configuration (MBC type, external RAM, battery, RTC). |
| `0x0148` | 1 byte | **ROM Size** | Total ROM capacity on the cartridge. |
| `0x0149` | 1 byte | **RAM Size** | Total external SRAM capacity on the cartridge (if present). |
| `0x014A` | 1 byte | **Destination Code** | Target market (`0x00` = Japan, `0x01` = Overseas / Non-Japan). |
| `0x014B` | 1 byte | **Old Licensee Code** | Publisher code for pre-SGB cartridges. A value of `0x33` signals the use of `0x0144`–`0x0145`. |
| `0x014C` | 1 byte | **Mask ROM Version** | Game revision version number (usually `0x00`). |
| `0x014D` | 1 byte | **Header Checksum** | 8-bit checksum computed across `0x0134` – `0x014C`. |
| `0x014E` – `0x014F` | 2 bytes | **Global Checksum** | 16-bit big-endian checksum of the entire ROM file. |

---

## 2. Validation & Extraction Rules

### A. Initial Integrity Checks
1. **Minimum File Size:** The file must be at least `0x0150` (336) bytes (in practice, a valid ROM is a multiple of `16 KiB` / `0x4000`).
2. **Nintendo Logo (`0x0104` – `0x0133`):** All 48 bytes must match the official bitmap sequence; otherwise, real hardware locks up and refuses to boot the ROM:
   * **Top Half (`0x0104` – `0x011B`):**
     `CE ED 66 66 CC 0D 00 0B 03 73 00 83 00 0C 00 0D 00 08 11 1F 88 89 00 0E`
   * **Bottom Half (`0x011C` – `0x0133`):**
     `DC CC 6E E6 DD DD D9 99 BB BB 67 63 6E 0E EC CC DD DC 99 9F BB B9 33 3E`
3. **Header Checksum (`0x014D`):**
   Computed iteratively across `0x0134` – `0x014C` inclusive:
   ```text
   checksum = 0
   for address in range(0x0134, 0x014D):
       checksum = (checksum - data[address] - 1) & 0xFF
   ```
   The resulting 8-bit value must match the byte stored at `0x014D`.
4. **Global Checksum (`0x014E` – `0x014F`):**
   Represents the 16-bit big-endian sum of all bytes in the ROM excluding the 2 checksum bytes at `0x014E`–`0x014F`. Not verified by the original console (only checked by *Pokémon Stadium*'s *GB Tower* emulator), so it is used for informational purposes only.

---

### B. Title Extraction & Compatibility Flags
On original monochrome (DMG) cartridges, the title occupies all 16 bytes (`0x0134` – `0x0143`). On newer revisions, the trailing bytes are repurposed:
* **CGB Flag (`0x0143`):**
  * `0x80` — Supports Game Boy Color features, while remaining backwards compatible with monochrome Game Boy (DMG).
  * `0xC0` — Runs exclusively on Game Boy Color hardware.
  * *Parsing rule:* If the byte at `0x0143` is `0x80` or `0xC0`, strip it from the title slice (reducing the title to at most 15 chars: `0x0134` – `0x0142`, or 11 chars: `0x0134` – `0x013E` when a *Manufacturer Code* is also present).
* **SGB Flag (`0x0146`):**
  * `0x03` — Enables Super Game Boy features (only valid if `0x014B == 0x33`).

---

## 3. Decoding Hardware Specifications

### Cartridge Type (`0x0147`) — Common Values
Determines which Memory Bank Controller (MBC) the emulator must instantiate and whether the game supports persistent `.sav` files:

| Hex Code | Hardware Configuration | `.sav` Support (Battery) |
| :--- | :--- | :--- |
| `0x00` | ROM ONLY (32 KiB, no bank switching) | No |
| `0x01` | MBC1 | No |
| `0x02` | MBC1 + RAM | No |
| `0x03` | MBC1 + RAM + BATTERY | Yes |
| `0x05` / `0x06` | MBC2 / MBC2 + BATTERY | Yes (`0x06`) |
| `0x0F` / `0x10` | MBC3 + TIMER + BATTERY / + RAM | Yes (includes RTC) |
| `0x11` / `0x12` / `0x13` | MBC3 / + RAM / + BATTERY | Yes (`0x13`) |
| `0x19` / `0x1A` / `0x1B` | MBC5 / + RAM / + BATTERY | Yes (`0x1B`) |

### ROM Size (`0x0148`)
For standard values (`0x00` – `0x08`), total ROM capacity is given by:
`ROM Size = 32 KiB * (1 << value)`

* `0x00` → `32 KiB` (2 banks of 16 KiB — no bank switching)
* `0x01` → `64 KiB` (4 banks)
* `0x02` → `128 KiB` (8 banks)
* `0x03` → `256 KiB` (16 banks)
* `0x04` → `512 KiB` (32 banks)
* `0x05` → `1 MiB` (64 banks)
* `0x06` → `2 MiB` (128 banks)

### RAM Size (`0x0149`)
| Hex Code | SRAM Capacity | Notes |
| :--- | :--- | :--- |
| `0x00` | `0 KiB` (No RAM) | Note: MBC2 includes 512 × 4 bits of internal RAM despite reporting `0x00`. |
| `0x02` | `8 KiB` | 1 bank of 8 KiB |
| `0x03` | `32 KiB` | 4 banks of 8 KiB each |
| `0x04` | `128 KiB` | 16 banks of 8 KiB each |
| `0x05` | `64 KiB` | 8 banks of 8 KiB each |

---

## 4. Technical References
* [Pan Docs — The Cartridge Header](https://gbdev.io/pandocs/The_Cartridge_Header.html)