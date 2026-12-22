from launcher.db.repository import GameRepository
from launcher.metadata.parse_xml_database import parse_xml_database


def main() -> None:
    repo = GameRepository()
    catalog = parse_xml_database()
    count = repo.import_catalog(catalog)
    print(f"Imported {count} games into no_intro_catalog.")

   
if __name__ == "__main__":
    main()