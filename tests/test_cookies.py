from unittest import mock

import pytest

from spoti_stream import cookies, downloader


@pytest.fixture(autouse=True)
def clean_state(monkeypatch):
    monkeypatch.delenv(cookies.ENV_VARIABLE, raising=False)
    cookies.reset_session_browser()
    yield
    cookies.reset_session_browser()


def test_no_browser_by_default():
    assert cookies.get_cookie_browser() is None
    assert "cookiesfrombrowser" not in cookies.apply_cookies({})


def test_env_variable_sets_browser(monkeypatch):
    monkeypatch.setenv(cookies.ENV_VARIABLE, "Firefox")
    assert cookies.apply_cookies({})["cookiesfrombrowser"] == ("firefox",)


def test_invalid_env_value_ignored(monkeypatch):
    monkeypatch.setenv(cookies.ENV_VARIABLE, "netscape")
    assert cookies.get_cookie_browser() is None


def test_ask_sets_session_browser():
    with mock.patch.object(cookies.sys.stdin, "isatty", return_value=True), \
         mock.patch("builtins.input", return_value="firefox"):
        assert cookies.ask_cookie_browser() is True
    assert cookies.apply_cookies({})["cookiesfrombrowser"] == ("firefox",)


def test_ask_skip_returns_false():
    with mock.patch.object(cookies.sys.stdin, "isatty", return_value=True), \
         mock.patch("builtins.input", return_value=""):
        assert cookies.ask_cookie_browser() is False
    assert cookies.get_cookie_browser() is None


def test_ask_does_nothing_when_not_interactive():
    with mock.patch.object(cookies.sys.stdin, "isatty", return_value=False), \
         mock.patch("builtins.input") as prompt:
        assert cookies.ask_cookie_browser() is False
    prompt.assert_not_called()


def test_ask_does_not_repeat_once_set(monkeypatch):
    monkeypatch.setenv(cookies.ENV_VARIABLE, "firefox")
    with mock.patch("builtins.input") as prompt:
        assert cookies.ask_cookie_browser() is False
    prompt.assert_not_called()


def test_download_options_include_cookies(monkeypatch):
    monkeypatch.setenv(cookies.ENV_VARIABLE, "edge")
    assert downloader.get_ydl_extract_options()["cookiesfrombrowser"] == ("edge",)
    assert downloader.build_ydl_options("a", "b", "x")["cookiesfrombrowser"] == ("edge",)
    assert downloader.build_video_ydl_options("a", "b", "x")["cookiesfrombrowser"] == ("edge",)


def test_audio_retries_once_with_cookies():
    calls = []

    class FakeYDL:
        def __init__(self, opts):
            self.opts = opts

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def download(self, urls):
            calls.append(self.opts.get("cookiesfrombrowser"))
            if "cookiesfrombrowser" not in self.opts:
                raise downloader.yt_dlp.utils.DownloadError("Sign in to confirm you’re not a bot")

    with mock.patch.object(downloader.yt_dlp, "YoutubeDL", FakeYDL), \
         mock.patch.object(cookies.sys.stdin, "isatty", return_value=True), \
         mock.patch("builtins.input", return_value="firefox"), \
         mock.patch.object(downloader.os.path, "exists", return_value=False), \
         mock.patch.object(downloader.os, "makedirs"):
        assert downloader.download_audio("src", "Song", "Artist", "somedir") is True
    assert calls == [None, ("firefox",)]


def test_pause_only_after_real_download():
    progress = mock.Mock(current_status="downloaded")
    with mock.patch.object(downloader.time, "sleep") as sleep:
        downloader.pause_between_downloads(progress)
        sleep.assert_called_once()
        sleep.reset_mock()
        progress.current_status = "skipped"
        downloader.pause_between_downloads(progress)
        sleep.assert_not_called()


def test_pause_seconds_from_env(monkeypatch):
    monkeypatch.setenv("SPOTISTREAM_PAUSE", "0")
    assert downloader.get_pause_seconds() == 0.0
    monkeypatch.setenv("SPOTISTREAM_PAUSE", "abc")
    assert downloader.get_pause_seconds() == 1.5
