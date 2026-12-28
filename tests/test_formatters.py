from datetime import datetime, timedelta

import pytest

from launcher.utils.format_file_size import format_file_size
from launcher.utils.format_last_played import format_last_played
from launcher.utils.format_licensee import format_licensee
from launcher.utils.format_playtime import format_playtime
from launcher.utils.format_region import format_region


@pytest.mark.parametrize("seconds, expected", [
    (None, "0 mins played"), (30, "<1 min played"), (60, "1 min played"),
    (120, "2 mins played"), (3600, "1 hr played"), (21960, "6.1 hrs played"),
])
def test_playtime(seconds, expected) -> None:
    assert format_playtime(seconds) == expected


@pytest.mark.parametrize("size, expected", [
    (0, "0 B"), (1024, "1 KB"), (1536, "1.5 KB"), (2 * 1024 * 1024, "2 MB"),
])
def test_file_size(size, expected) -> None:
    assert format_file_size(size) == expected


@pytest.mark.parametrize("raw, expected", [
    (None, "N/A"), ("USA, Europe", "US, EU"), ("Japan", "JP"),
])
def test_region(raw, expected) -> None:
    assert format_region(raw) == expected


def test_last_played() -> None:
    assert format_last_played(None) == "Never"
    assert format_last_played(datetime.now()) == "Today"
    assert format_last_played(datetime.now() - timedelta(days=1)) == "Yesterday"
    assert format_last_played("garbage") == "—"


def test_unknown_licensee() -> None:
    assert format_licensee(None) == "Unknown"