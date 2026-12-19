from unittest import mock

from spoti_stream import downloader


def test_basename_without_artist_has_no_trailing_by():
    assert downloader.get_output_basename("Hate me", "") == "Hate me"
    assert downloader.get_output_basename("Hate me", None) == "Hate me"


def test_blank_artist_uses_youtube_title():
    with mock.patch.object(
        downloader, "get_source_title",
        return_value="Ellie Goulding, Juice WRLD - Hate Me (Official Video)",
    ), mock.patch.object(downloader, "download_audio", return_value=True) as download_audio:
        assert downloader.download_song("Hate me", "", "out") is True

    args = download_audio.call_args.args
    assert args[0] == "ytsearch1:Hate me audio"
    assert args[1:4] == ("Hate Me", "Ellie Goulding, Juice WRLD", "out")


def test_blank_artist_title_without_separator():
    with mock.patch.object(downloader, "get_source_title", return_value="Hate Me"), \
            mock.patch.object(downloader, "download_audio", return_value=True) as download_audio:
        downloader.download_song("Hate me", "", "out")
    assert download_audio.call_args.args[1:3] == ("Hate Me", "")


def test_blank_artist_lookup_fails_keeps_typed_name():
    with mock.patch.object(downloader, "get_source_title", return_value=None), \
            mock.patch.object(downloader, "download_audio", return_value=True) as download_audio:
        downloader.download_song("Hate me", "", "out")
    assert download_audio.call_args.args[1:3] == ("Hate me", "")


def test_given_artist_skips_lookup():
    with mock.patch.object(downloader, "get_source_title") as get_source_title, \
            mock.patch.object(downloader, "download_audio", return_value=True):
        downloader.download_song("Hate Me", "Ellie Goulding", "out")
    get_source_title.assert_not_called()
