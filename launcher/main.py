# from pathlib import Path

# from launcher.db.repository import GameRepository
# from launcher.metadata.parse_xml_database import parse_xml_database
# from launcher.metadata.scanner import scan_folder
# from launcher.runner import launch_game

# ROMS_DIR = Path(__file__).resolve().parent.parent / "data" / "roms"
# LOG_PATH = Path(__file__).resolve().parent.parent / "data" / "logs" / "emulator.log"
# EMULATOR_CMD = ["sameboy"]


# def ensure_catalog_loaded(repo: GameRepository) -> None:
#     """Import the bundled No-Intro DAT into SQLite if the catalog is empty."""
#     if repo.is_catalog_empty():
#         print("Catalog is empty. Importing No-Intro DAT...")
#         catalog = parse_xml_database()
#         count = repo.import_catalog(catalog)
#         print(f"Imported {count} games into no_intro_catalog.")


# def main() -> None:
#     repo = GameRepository()
#     ensure_catalog_loaded(repo)

#     if ROMS_DIR.exists():
#         print(f"Scanning ROMs in {ROMS_DIR}...")
#         scan_folder(ROMS_DIR, repo=repo)
#     else:
#         print(f"ROMs folder not found: {ROMS_DIR}")

#     games = repo.get_all_games()
#     print(f"\nFound {len(games)} game(s) in library:")
#     for idx, game in enumerate(games, start=1):
#         title = game["display_title"] or game["official_name"]
#         region = f" [{game['region']}]" if game["region"] else ""
#         print(
#             f" {idx}. {title}{region} "
#             f"(internal={game['internal_title']}, battery={bool(game['has_battery'])}, "
#             f"played={game['play_count']}x / {game['total_play_time']}s)"
#         )

#     if not games:
#         return

#     choice = input("\nSelect game number to launch (Enter to quit): ").strip()
#     if not choice.isdigit():
#         return

#     index = int(choice) - 1
#     if not (0 <= index < len(games)):
#         print("Invalid selection.")
#         return

#     selected = games[index]
#     selected_title = selected["display_title"] or selected["official_name"]
#     print(f"Launching {selected_title}...")

#     LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
#     try:
#         elapsed, return_code = launch_game(
#             repo=repo,
#             sha1=selected["sha1"],
#             rom_path=Path(selected["rom_path"]),
#             emulator_cmd=EMULATOR_CMD,
#             log_path=LOG_PATH,
#         )
#     except (FileNotFoundError, RuntimeError) as err:
#         print(f"[ERROR] {err}")
#         return

#     if return_code != 0:
#         print(f"[WARN] Emulator exited with error code {return_code}. Check {LOG_PATH}")

#     print(f"Session finished (exit={return_code}). Recorded {elapsed}s.")
    

#     # HERE START UI


# if __name__ == "__main__":
#     main()


from launcher.ui import main

if __name__ == "__main__":
    main()