"""MP3 tags and cover art: options and tag writing. No network needed."""
import subprocess

import imageio_ffmpeg
import pytest
from mutagen.id3 import ID3

from spoti_stream import downloader


def make_silent_mp3(path):
    subprocess.run(
        [
            imageio_ffmpeg.get_ffmpeg_exe(), '-loglevel', 'error', '-y',
            '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono', '-t', '1',
            '-c:a', 'libmp3lame', str(path),
        ],
        check=True,
    )


def test_audio_options_embed_cover_and_tags(tmp_path):
    options = downloader.build_ydl_options("Song", "Artist", str(tmp_path))
    keys = [pp['key'] for pp in options['postprocessors']]
    assert options['writethumbnail'] is True
    assert keys == ['FFmpegExtractAudio', 'FFmpegThumbnailsConvertor', 'FFmpegMetadata', 'EmbedThumbnail']
    assert options['postprocessors'][1]['format'] == 'jpg'


def test_tag_mp3_writes_title_and_artist(tmp_path):
    mp3 = tmp_path / "song.mp3"
    make_silent_mp3(mp3)
    assert downloader.tag_mp3(str(mp3), "Jay-Z Song", "Jay-Z") is True
    tags = ID3(str(mp3))
    assert str(tags['TIT2']) == "Jay-Z Song"
    assert str(tags['TPE1']) == "Jay-Z"


def test_tag_mp3_replaces_existing_tags(tmp_path):
    mp3 = tmp_path / "song.mp3"
    make_silent_mp3(mp3)
    downloader.tag_mp3(str(mp3), "Artist - Song (Official Audio)", "Channel")
    downloader.tag_mp3(str(mp3), "Song", "Artist")
    tags = ID3(str(mp3))
    assert tags.getall('TIT2')[0].text == ["Song"]
    assert tags.getall('TPE1')[0].text == ["Artist"]


def test_tag_mp3_does_not_raise_on_bad_file(tmp_path):
    missing = tmp_path / "missing.mp3"
    assert downloader.tag_mp3(str(missing), "Song", "Artist") is False


@pytest.mark.parametrize(
    "song, artist, output_name, expected",
    [
        ("Imagine", "John Lennon", None, ("Imagine", "John Lennon")),
        ("Song", "Unknown Artist", None, ("Song", None)),
        ("Track 3", "Unknown Artist", "Queen - Bohemian Rhapsody (Official Video)",
         ("Bohemian Rhapsody", "Queen")),
        ("Track 3", "Unknown Artist", None, (None, None)),
    ],
)
def test_get_tag_names(song, artist, output_name, expected):
    assert downloader.get_tag_names(song, artist, output_name) == expected


@pytest.mark.parametrize("dash", ["-", "–", "—"])
def test_youtube_title_split_on_any_dash(dash):
    title = f"Queen {dash} Bohemian Rhapsody (Official Video Remastered)"
    assert downloader.parse_song_details_from_youtube_title(title, "Queen Official") == (
        "Bohemian Rhapsody", "Queen",
    )
