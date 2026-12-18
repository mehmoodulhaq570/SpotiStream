"""Real downloads from YouTube. Opt-in: set SPOTISTREAM_E2E=1 to run.

Run before each release:
    SPOTISTREAM_E2E=1 python -m pytest tests/test_download_e2e.py -v
"""
import os

import pytest

from spoti_stream import downloader

pytestmark = pytest.mark.skipif(
    os.environ.get("SPOTISTREAM_E2E") != "1",
    reason="real download test; set SPOTISTREAM_E2E=1 to run",
)

# "Me at the zoo": 19 s, the first YouTube upload, unlikely to disappear.
SHORT_VIDEO_URL = "https://www.youtube.com/watch?v=jNQXAC9IVRw"
MIN_SIZE = 50 * 1024


def files_with(directory, extensions):
    return [
        os.path.join(directory, name)
        for name in os.listdir(directory)
        if name.lower().endswith(extensions)
    ]


def test_download_one_song(tmp_path):
    assert downloader.download_song("Imagine", "John Lennon", download_dir=str(tmp_path)) is True
    mp3s = files_with(tmp_path, (".mp3",))
    assert len(mp3s) == 1
    assert os.path.getsize(mp3s[0]) > MIN_SIZE

    from mutagen.id3 import ID3
    tags = ID3(mp3s[0])
    assert str(tags['TIT2']) == "Imagine"
    assert str(tags['TPE1']) == "John Lennon"
    covers = tags.getall('APIC')
    assert covers and covers[0].mime == 'image/jpeg' and len(covers[0].data) > 1000
    assert os.listdir(tmp_path) == [os.path.basename(mp3s[0])], "thumbnail file left behind"


def test_download_one_short_video(tmp_path):
    ok = downloader.download_video(
        SHORT_VIDEO_URL, "Me at the zoo", "jawed", quality="7", download_dir=str(tmp_path)
    )
    assert ok is True
    videos = files_with(tmp_path, (".mp4", ".mkv", ".webm"))
    assert len(videos) == 1
    assert os.path.getsize(videos[0]) > MIN_SIZE
