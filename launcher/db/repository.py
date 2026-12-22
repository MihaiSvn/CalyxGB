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
                    has_battery INTEGER DEFAULT 0,
                    cover_path TEXT,
                    screenshot_path TEXT,
                    last_played INTEGER,
                    play_count INTEGER DEFAULT 0,
                    total_play_time INTEGER DEFAULT 0
                )
            """)

    #no-intro-catalog stuff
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

    #crud for games table
    def upsert_game(self, game: dict) -> None:
        """Insert a new game or update metadata for an existing SHA-1."""
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO games (
                    sha1, rom_path, internal_title, official_name,
                    has_battery, cover_path, screenshot_path
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(sha1) DO UPDATE SET
                    rom_path = excluded.rom_path,
                    internal_title = excluded.internal_title,
                    official_name = excluded.official_name,
                    has_battery = excluded.has_battery,
                    cover_path = COALESCE(excluded.cover_path, games.cover_path),
                    screenshot_path = COALESCE(excluded.screenshot_path, games.screenshot_path)
                """,
                (
                    game["sha1"].lower(),
                    str(game["rom_path"]),
                    game.get("internal_title"),
                    game.get("official_name"),
                    int(bool(game.get("has_battery", False))),
                    str(game["cover_path"]) if game.get("cover_path") else None,
                    str(game["screenshot_path"]) if game.get("screenshot_path") else None,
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

    def delete_game(self, sha1: str) -> None:
        """Remove a game entry from the library by SHA-1."""
        with self._connect() as conn:
            conn.execute(
                "DELETE FROM games WHERE sha1 = ?",
                (sha1.lower(),),
            )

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
if __name__ == "__main__":
    from launcher.roms.parse_xml_database import parse_xml_database

    repo = GameRepository()
    catalog = parse_xml_database()
    count = repo.import_catalog(catalog)
    print(f"Imported {count} games into no_intro_catalog.")

    # Quick test lookup
    sample_sha1 = next(iter(catalog))
    print(f"Lookup {sample_sha1[:8]}... -> {repo.lookup_official_name(sample_sha1)}")