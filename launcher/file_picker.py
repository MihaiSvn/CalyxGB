from pathlib import Path
import tkinter as tk
from tkinter import filedialog


def pick_rom_files() -> list[Path]:
    """Open a native file dialog to select one or more .gb/.gbc ROM files."""
    root = tk.Tk()
    root.withdraw()          
    root.attributes("-topmost", True) 
    try:
        paths = filedialog.askopenfilenames(
            title="Select Game Boy ROM(s)",
            filetypes=[("Game Boy ROMs", "*.gb"), ("All files", "*.*")],
        )
        return [Path(p) for p in paths]
    finally:
        root.destroy()


def pick_rom_directory() -> Path | None:
    """Open a native directory dialog to select a folder to scan."""
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    try:
        folder = filedialog.askdirectory(title="Select ROMs folder")
        return Path(folder) if folder else None
    finally:
        root.destroy()