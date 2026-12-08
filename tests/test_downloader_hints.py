from spoti_stream import downloader


def test_bot_check_error_detected():
    error = "ERROR: [youtube] abc: Sign in to confirm you’re not a bot. Use --cookies-from-browser"
    assert downloader.is_bot_check_error(error)


def test_other_errors_not_bot_check():
    assert not downloader.is_bot_check_error("ERROR: This video is unavailable")
    assert not downloader.is_bot_check_error("HTTP Error 403: Forbidden")


def test_bot_check_hint_mentions_update_and_cookies(capsys):
    downloader.print_bot_check_hint()
    out = capsys.readouterr().out
    assert "spotistream update" in out
    assert "--cookies-from-browser" in out
