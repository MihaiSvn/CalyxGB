# Metadata & Library Scanner

This module identifies Game Boy (`.gb`) ROMs using a bundled **No-Intro** XML `.dat` catalog imported into **SQLite**, automatically downloads box art and screenshots from the **Libretro Thumbnails** GitHub repository (no API key required), and indexes everything in `data/library.db`.

## How the Flow Works

1. **Auto-Import Catalog (`main.py` → `parse_xml_database.py` → `repository.py`)** – On startup, `main.py` checks if the `no_intro_catalog` table is empty. If so, it parses the bundled No-Intro `.dat` file once and bulk-inserts `{sha1: official_name}` entries into SQLite. Subsequent runs skip this step.
2. **Hash & Deduplicate (`hasher.py` / `repository.py`)** – For each `.gb` file in `data/roms/`, `scanner.py` computes the lowercase **SHA-1** hash (read in 64 KiB chunks) and skips the ROM if it is already indexed in the `games` table.
3. **Identify & Fetch Media (`media.py`)** – Looks up the SHA-1 in `no_intro_catalog` (falling back to the filename if missing). If found, it sanitizes the name (replaces `&`, `*`, `/`, `:`, `` ` ``, `<`, `>`, `?`, `\`, `|` with `_`), URL-encodes it, and downloads missing PNGs from:
   - Box arts: `Named_Boxarts/` → `data/covers/<sha1>.png`
   - Screenshots: `Named_Snaps/` → `data/screenshots/<sha1>.png`
4. **Parse & Index (`parser.py` → `repository.py`)** – Extracts the internal header title and `has_battery` flag from the `.gb` binary and saves the complete record into the `games` table in `data/library.db` via `upsert_game()` (preserving existing play stats on updates).

## Directory Structure

```text
CalyxGB/
├── launcher/
│   ├── main.py                  # Entry point (init DB, auto-import DAT, scan ROMs)
│   ├── db/
│   │   └── repository.py        # SQLite layer (GameRepository)
│   ├── roms/
│   │   ├── parser.py            # .gb header parser & validator (offline)
│   │   ├── hasher.py            # SHA-1 hasher (offline)
│       └── constants.py         # Constants for easy use when parsing file
│   └── metadata/
│       ├── parse_xml_database.py
│       ├── media.py
│       └── scanner.py
└── data/
    ├── catalog/
    │   └── nintendo_gb.dat      # Bundled No-Intro DAT (tracked in Git)
    ├── library.db               # Local SQLite database (gitignored)
    ├── roms/                    # Place your .gb files here (gitignored)
    ├── covers/                  # Downloaded box art (gitignored)
    └── screenshots/             # Downloaded screenshots (gitignored)
```

## Usage

From the project root:

```bash
python3 -m launcher.main
```

## Updating the `.dat` Catalog (Optional)

A No-Intro Nintendo Game Boy `.dat` snapshot is already included in the repository, so no manual download is required. To update it to a newer release:

1. Download the XML `.dat` archive from **No-Intro DAT-o-MATIC**:
   https://datomatic.no-intro.org/index.php?page=download&op=dat&s=46
2. Extract it and replace `data/catalog/nintendo_gb.dat`.
3. Delete `data/library.db` (or clear the `no_intro_catalog` table) and re-run `python3 -m launcher.main` to trigger the automatic re-import.