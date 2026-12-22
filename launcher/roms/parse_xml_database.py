import xml.etree.ElementTree as ET
from pathlib import Path

def parse_xml_database():
    """Parse a No-Intro XML .dat file and return a {sha1: game_name} mapping. You can obtain this file at https://datomatic.no-intro.org/index.php?page=download&op=dat&s=46"""
    
    game_db: dict[str, str]={} #sha1 -> name
    
    dat_file = Path(__file__).resolve().parent.parent.parent / "data" / "Nintendo - Game Boy (20261217-070718).dat"
    tree = ET.parse(dat_file)
    root = tree.getroot()

    for child in root.findall("game"):
                            
        description_element = child.find("description") #always has the name of the game
        rom_element = child.find("rom") #has attributes like name, sha1

        if description_element is None or rom_element is None:
            continue

        desc_name = description_element.text
        sha1 = rom_element.attrib['sha1']

        if not desc_name or not sha1:
            continue

        game_db[sha1.lower()] = desc_name
    return game_db

          

if __name__ == "__main__":
    db = parse_xml_database()
    print(f"Loaded {len(db)} games from .dat database.")