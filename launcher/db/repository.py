import sqlite3
import time
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "library.db"


class GameRepository:
    """Handles all SQLite persistence for the CalyxGB ROM library."""

    def __init__(self, db_path: Path = DEFAULT_DB_PATH) -> None:
        self.db_path = db_path
        self.init_db()

    def _connect(self) -> sqlite3.Connection:
        """Open a SQLite connection with dictionary-like row access."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    #init stuff
    def init_db(self) -> None:
        """Create database tables if they do not already exist."""
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS no_intro_catalog (
                    sha1 TEXT PRIMARY KEY,
                    name TEXT NOT NULL
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS games (
                    sha1 TEXT PRIMARY KEY,
                    rom_path TEXT UNIQUE NOT NULL,
                    internal_title TEXT,
                    official_name TEXT,
                    display_title TEXT,
                    region TEXT,
                    extra_tags TEXT,
                    has_battery INTEGER DEFAULT 0,
                    cgb_support TEXT,
                    mbc_name TEXT,
                    licensee_code TEXT,
                    rom_size_bytes INTEGER,
                    ram_size_bytes INTEGER,
                    cover_path TEXT,
                    screenshot_path TEXT,
                    custom_cover_path TEXT,
                    custom_screenshot_path TEXT,
                    save_path TEXT,
                    last_played INTEGER,
                    added_at INTEGER,
                    play_count INTEGER DEFAULT 0,
                    total_play_time INTEGER DEFAULT 0
                )
            """)

    # NO-INTRO-CATALOG STUFF

    def import_catalog(self, mapping: dict[str,str]) -> int:
        """Bulk insert or update {sha1: official_name} entries in no_intro_catalog."""
        rows = [(sha1.lower(), name) for sha1, name in mapping.items()]
        with self._connect() as conn:
            conn.executemany(
                "INSERT OR REPLACE INTO no_intro_catalog (sha1, name) VALUES (?, ?)",
                rows,
            )
        return len(rows)
    
    def lookup_official_name(self, sha1: str) -> str | None:
        """Return the official No-Intro game name for a SHA-1 hash, or None."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT name FROM no_intro_catalog WHERE sha1 = ?",
                (sha1.lower(),),
            ).fetchone()
        return row["name"] if row else None


    def is_catalog_empty(self) -> bool:
        """Return True if no_intro_catalog has no rows yet."""
        with self._connect() as conn:
            row = conn.execute("SELECT 1 FROM no_intro_catalog LIMIT 1").fetchone()
        return row is None

    # CRUD FOR GAMES TABLE

    def upsert_game(self, game: dict) -> None:
        """Insert a new game or update metadata for an existing SHA-1."""
        now = int(time.time())
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO games (
                    sha1, rom_path, internal_title, official_name,
                    display_title, region, extra_tags,
                    has_battery, cgb_support, mbc_name, rom_size_bytes, ram_size_bytes,
                    licensee_code,
                    cover_path, screenshot_path, added_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(sha1) DO UPDATE SET
                    rom_path = excluded.rom_path,
                    internal_title = excluded.internal_title,
                    official_name = excluded.official_name,
                    display_title = excluded.display_title,
                    region = excluded.region,
                    extra_tags = excluded.extra_tags,
                    has_battery = excluded.has_battery,
                    cgb_support = excluded.cgb_support,
                    mbc_name = excluded.mbc_name,
                    licensee_code = excluded.licensee_code,
                    rom_size_bytes = excluded.rom_size_bytes,
                    ram_size_bytes = excluded.ram_size_bytes,
                    cover_path = COALESCE(excluded.cover_path, games.cover_path),
                    screenshot_path = COALESCE(excluded.screenshot_path, games.screenshot_path)
                """,
                (
                    game["sha1"],
                    str(game["rom_path"]),
                    game.get("internal_title"),
                    game.get("official_name"),
                    game.get("display_title"),
                    game.get("region"),
                    game.get("extra_tags"),
                    int(bool(game.get("has_battery", False))),
                    game.get("cgb_support"),
                    game.get("mbc_name"),
                    game.get("rom_size_bytes"),
                    game.get("ram_size_bytes"),
                    game.get("licensee_code"),
                    str(game["cover_path"]) if game.get("cover_path") else None,
                    str(game["screenshot_path"]) if game.get("screenshot_path") else None,
                    now,
                ),
            )

    def game_exists(self, sha1: str) -> bool:
        """Return True if a game with the given SHA-1 is already indexed."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM games WHERE sha1 = ?",
                (sha1.lower(),),
            ).fetchone()
        return row is not None

    def get_game(self, sha1: str) -> dict | None:
        """Fetch a single game record by SHA-1, or None if missing."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM games WHERE sha1 = ?",
                (sha1.lower(),),
            ).fetchone()
        return dict(row) if row else None

    def get_all_games(self) -> list[dict]:
        """Return all indexed games sorted alphabetically by display title."""
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM games
                ORDER BY COALESCE(official_name, internal_title, rom_path) ASC
                """
            ).fetchall() #coalsece = first one which isnt null
        return [dict(row) for row in rows]
    def get_recently_played(self, limit: int = 10) -> list[dict]:
        """Return games ordered by most recently played, excluding unplayed ones."""
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM games
                WHERE last_played IS NOT NULL OR added_at IS NOT NULL
                ORDER BY last_played IS NULL, COALESCE(last_played, added_at) DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]
    
    def delete_game(self, sha1: str) -> None:
        """Remove a game entry from the library by SHA-1."""
        with self._connect() as conn:
            conn.execute(
                "DELETE FROM games WHERE sha1 = ?",
                (sha1.lower(),),
            )

    def set_custom_art(self, sha1: str, column: str, path: Path | None) -> None:
        """Set a custom image, or pass None to restore the official one."""
    # Column names cannot be SQL parameters, so allow only these two
        if column not in ("custom_cover_path", "custom_screenshot_path"):
            raise ValueError(f"Invalid column: {column}")

        with self._connect() as conn:
            conn.execute(
                f"UPDATE games SET {column} = ? WHERE sha1 = ?",
                (str(path) if path else None, sha1.lower()),
            )

    def reset_custom_art(self,sha1:str) -> None:
        """Set custom_cover_path and custom_screenshot_path to NULL"""
        with self._connect() as conn:
            conn.execute(
                "UPDATE games SET custom_cover_path = NULL, custom_screenshot_path=NULL WHERE sha1= ?",
                (sha1.lower(),),
            )

    def get_save_path(game: dict) -> Path:
        if game.get("save_path"):
            return Path(game["save_path"])
        return Path(game["rom_path"]).with_suffix(".sav")
    #game stats

    # start = time.monotonic()
    # RUN EMULATOR
    # duration = int(time.monotonic() - start)
    # repo.record_play(sha1, duration)

    def record_play(self, sha1: str, duration_seconds: int = 0) -> None: #called after ending play session of launched emulator
        """Increment play_count, update last_played, and add session duration."""
        now = int(time.time())
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE games
                SET play_count = COALESCE(play_count, 0) + 1,
                    last_played = ?,
                    total_play_time = COALESCE(total_play_time, 0) + ?
                WHERE sha1 = ?
                """,
                (now, max(0, int(duration_seconds)), sha1.lower()),
            )