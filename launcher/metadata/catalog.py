from launcher.db.repository import GameRepository
from launcher.metadata.parse_xml_database import parse_xml_database


def ensure_catalog_loaded(repo: GameRepository) -> None:
    """Import the bundled No-Intro DAT into SQLite if the catalog is empty."""
    if repo.is_catalog_empty():
        print("Catalog is empty. Importing No-Intro DAT...")
        count = repo.import_catalog(parse_xml_database())
        print(f"Imported {count} games into no_intro_catalog.")