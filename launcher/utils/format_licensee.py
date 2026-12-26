from launcher.roms.constants import LICENSEES


def format_licensee(code: str | None) -> str:
    return LICENSEES.get(code or "", "Unknown")