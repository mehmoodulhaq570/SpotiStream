from unittest import mock

from spoti_stream import downloader


def test_simple_line():
    assert downloader.parse_txt_line("Imagine - John Lennon\n") == ("Imagine", "John Lennon")


def test_hyphen_in_artist_name():
    assert downloader.parse_txt_line("Empire State of Mind - Jay-Z") == ("Empire State of Mind", "Jay-Z")


def test_hyphen_in_song_name():
    assert downloader.parse_txt_line("Anti-Hero - Taylor Swift") == ("Anti-Hero", "Taylor Swift")


def test_dash_in_song_title_splits_on_last_separator():
    assert downloader.parse_txt_line("Hey Jude - Remastered 2015 - The Beatles") == (
        "Hey Jude - Remastered 2015",
        "The Beatles",
    )


def test_bare_hyphen_still_accepted():
    assert downloader.parse_txt_line("Imagine-John Lennon") == ("Imagine", "John Lennon")


def test_invalid_lines():
    assert downloader.parse_txt_line("No separator here") is None
    assert downloader.parse_txt_line("Song - ") is None
    assert downloader.parse_txt_line("a-b-c") is None


def test_download_songs_from_txt_skips_blank_lines(tmp_path):
    txt = tmp_path / "list.txt"
    txt.write_text("Empire State of Mind - Jay-Z\n\nbad line\n", encoding="utf-8")
    with mock.patch.object(downloader, "download_song") as download_song:
        downloader.download_songs_from_txt(str(txt), "out")
    download_song.assert_called_once_with("Empire State of Mind", "Jay-Z", "out")
