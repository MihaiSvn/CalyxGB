import hashlib
from pathlib import Path

CHUNK_SIZE = 64 * 1024  # 64 KiB

def compute_sha1(rom_path: Path):
    sha1 = hashlib.sha1()
    with open(rom_path,"rb") as file:
        while chunk:=file.read(CHUNK_SIZE):
            sha1.update(chunk)
    return sha1.hexdigest()


# if __name__ == "__main__":
#     # roms_dir = Path(__file__).resolve().parent.parent.parent / "tests" / "fixtures"
#     roms_dir = Path(__file__).resolve().parent.parent.parent / "data" / "roms"


#     for rom_file in sorted(roms_dir.glob("*.gb")):
#         print(compute_sha1(rom_file))