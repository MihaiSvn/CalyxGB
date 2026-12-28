from types import SimpleNamespace

import pytest

from launcher.metadata import media

PNG = media.PNG_SIGNATURE + b"data"


@pytest.fixture(autouse=True)
def no_cooldown(monkeypatch):
    monkeypatch.setattr(media, "_blocked_until", 0.0)


def fake_get(monkeypatch, *responses) -> list[str]:
    """Replace requests.get with canned (status, body) responses."""
    urls: list[str] = []
    queue = list(responses)

    def get(url, timeout):
        urls.append(url)
        status, body = queue.pop(0)
        return SimpleNamespace(status_code=status, content=body, headers={})

    monkeypatch.setattr(media.requests, "get", get)
    return urls


def test_follows_git_symlink(monkeypatch) -> None:
    urls = fake_get(monkeypatch, (200, b"Real Name.png"), (200, PNG))
    assert media.fetch_cover_bytes("Alias") == PNG
    assert urls[1].endswith("/Named_Boxarts/Real%20Name.png")


def test_missing_image_returns_none(monkeypatch) -> None:
    fake_get(monkeypatch, (404, b""))
    assert media.fetch_cover_bytes("Nothing") is None


def test_rate_limit_stops_further_requests(monkeypatch) -> None:
    urls = fake_get(monkeypatch, (429, b""))
    assert media.fetch_cover_bytes("A") is None
    assert media.fetch_screenshot_bytes("B") is None
    assert len(urls) == 1


def test_bad_characters_are_replaced() -> None:
    assert media.sanitize_libretro_name('A&B: "C"?') == "A_B_ _C__"