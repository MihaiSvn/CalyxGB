import configparser
import os
import shlex
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config.ini"


def load_command(section: str, default: str = "") -> list[str]:
    """Return a command from config.ini as a list of arguments."""
    config = configparser.ConfigParser()
    config.read(CONFIG_PATH)  # A missing file is not an error
    command = config.get(section, "command", fallback=default)
    return [os.path.expanduser(part) for part in shlex.split(command)]