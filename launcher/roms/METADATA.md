# Metadata & Cover Art Scraper

This module identifies Game Boy (`.gb`) ROMs using a local **No-Intro** XML `.dat` database and automatically downloads box art and screenshots from the **Libretro Thumbnails** GitHub repository (no API key required).

## How the Flow Works

1. **Hash ROM (`hasher.py`)** – Computes the lowercase **SHA-1** hash of each `.gb` file in `data/roms/` (read in 64 KiB chunks).
2. **Identify Game (`parse_xml_database.py`)** – Looks up the SHA-1 hash in the local No-Intro `.dat` file to get the exact official game name (e.g., `Legend of Zelda, The - Link's Awakening (Canada) (Fr)`).
3. **Fetch Media (`media.py`)** – Sanitizes the name (replaces invalid characters like `&`, `*`, `/`, `:`, `` ` ``, `<`, `>`, `?`, `\`, `|` with `_`), URL-encodes it, and downloads the PNG from:
   * Box arts: `Named_Boxarts/`
   * Screenshots: `Named_Snaps/`
4. **Save Locally (`scan_for_images.py`)** – Skips files that already exist locally and saves downloaded PNGs under `data/covers/` and `data/screenshots/` using `<sha1>.png` as the filename.

## Setup: Where to Get the `.dat` File

1. Go to the **No-Intro DAT-o-MATIC** download page for Nintendo Game Boy:
   https://datomatic.no-intro.org/index.php?page=download&op=dat&s=46
2. Download the **`.dat` (XML)** file (it usually comes inside a `.zip` archive).
3. Extract the `.dat` file and place it inside the project's `data/` directory:
   ```text
   CalyxGB/
   └── data/
       ├── Nintendo - Game Boy (YYYYMMDD-HHMMSS).dat
       ├── roms/
       ├── covers/
       └── screenshots/