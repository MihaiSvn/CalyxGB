from pathlib import Path
from launcher.utils.format_file_size import format_file_size
def list_dir_entries(
        current_dir: Path,
        allowed_extensions: tuple[str, ...] | None = None,
):
    folders_list: list[Path] = []
    files_list: list[Path] = []

    folders_list.append(Path('..'))
    for item in current_dir.iterdir():
        if item.is_dir():
            folders_list.append(item)
        else:
            if allowed_extensions is not None:
                if item.suffix.lower() in allowed_extensions:
                    files_list.append(item)
            else:
                files_list.append(item)

    folders_list.sort(key=lambda e:e.name.lower())
    files_list.sort(key=lambda e:e.name.lower())

    return folders_list,files_list

ROMS_DIR = Path(__file__).resolve().parent.parent / "data"

folders,files = list_dir_entries(ROMS_DIR, (".db"))



