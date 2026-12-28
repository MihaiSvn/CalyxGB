import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock
 
import pytest
 
# Importing the real slint fails without a display (as on CI), and these tests never draw
sys.modules["slint"] = MagicMock()
 
from launcher.app.controller import Controller
from launcher.db.repository import GameRepository
from launcher.metadata.scanner import ScanReport
from launcher.state import AppState, Screen


@pytest.fixture
def controller(tmp_path: Path) -> Controller:
    """A controller without a window: only the parts these tests use."""
    ctl = Controller.__new__(Controller)
    ctl.repo = GameRepository(db_path=tmp_path / "t.db")
    for sha1 in ("a", "b"):
        ctl.repo.upsert_game(
            {"sha1": sha1, "rom_path": tmp_path / f"{sha1}.gb", "display_title": sha1}
        )
    ctl.state = AppState()
    ctl.state.current_screen = Screen.FULL_LIBRARY
    ctl.state.games = ctl.repo.get_all_games()
    ctl.view = Mock()
    ctl.window = SimpleNamespace()
    return ctl


def test_removing_the_last_game_moves_the_selection(controller) -> None:
    controller.state.library_index = 1
    controller.state.open_screen(Screen.GAME_INFO)
    controller._remove_game()
    assert [g["sha1"] for g in controller.state.games] == ["a"]
    assert controller.state.library_index == 0
    assert controller.state.current_screen == Screen.FULL_LIBRARY


def test_scan_summary_lists_added_and_failed(controller) -> None:
    report = ScanReport()
    report.added = 7
    report.added_names = [f"game{i}" for i in range(7)]
    report.failed = ["bad.gb: too large"]
    controller.report = report
    controller._on_scan_done()

    summary = controller.window.scan_summary
    assert "Games added: 7" in summary
    assert "...and 2 more" in summary
    assert "bad.gb: too large" in summary
    assert controller.window.is_scanning is False