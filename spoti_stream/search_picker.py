"""Search YouTube, show the results, and download the ones the user picks."""

import re

import yt_dlp

from .downloader import (
    download_audio,
    download_video,
    get_video_url,
    get_ydl_extract_options,
    is_placeholder_title,
    pause_between_downloads,
)
from .progress import DownloadProgress

PAGE_SIZE = 10


def search_youtube(query, count):
    """Return up to `count` search results without downloading anything."""
    try:
        with yt_dlp.YoutubeDL(get_ydl_extract_options(extract_flat=True)) as ydl:
            info = ydl.extract_info(f"ytsearch{count}:{query}", download=False)
    except Exception as e:
        print(f"Could not search YouTube: {e}")
        return []
    entries = info.get('entries', []) if info else []
    return [entry for entry in entries if entry and get_video_url(entry)]


def format_duration(seconds):
    if not seconds:
        return '?:??'
    seconds = int(seconds)
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def format_result(number, entry):
    title = entry.get('title') or 'Unknown title'
    channel = entry.get('channel') or entry.get('uploader') or 'Unknown channel'
    return f"{number:>2}. {title}  ({channel} · {format_duration(entry.get('duration'))})"


def parse_selection(text, total):
    """Turn '1,3,5' or '2-4' into zero-based indexes. Returns None if invalid."""
    picks = []
    for part in text.replace(' ', '').split(','):
        if not part:
            continue
        if '-' in part:
            start, _, end = part.partition('-')
            if not (start.isdigit() and end.isdigit()):
                return None
            start, end = int(start), int(end)
            if start > end:
                start, end = end, start
            numbers = range(start, end + 1)
        elif part.isdigit():
            numbers = [int(part)]
        else:
            return None
        for number in numbers:
            if number < 1 or number > total:
                return None
            if number - 1 not in picks:
                picks.append(number - 1)
    return picks or None


def get_entry_names(entry):
    """Return (title, channel, file name) for a search result.

    The file is named with the exact title shown in the list, because search
    results (OSTs, mixes, live versions) often do not follow "Artist - Song".
    """
    title = re.sub(r'\s+', ' ', entry.get('title') or '').strip()
    if is_placeholder_title(title):
        title = 'YouTube video'
    channel = entry.get('channel') or entry.get('uploader') or ''
    return title, channel, title


def download_picked(entries, kind, quality=None):
    label = "Search audio" if kind == 'audio' else "Search videos"
    seen = set()
    with DownloadProgress(label, len(entries)) as progress:
        for index, entry in enumerate(entries, start=1):
            song_name, artist_name, output_name = get_entry_names(entry)
            progress.start_item(index, entry.get('title') or output_name)
            url = get_video_url(entry)
            if url in seen:
                progress.finish_item("skipped")
                continue
            seen.add(url)

            if kind == 'audio':
                success = download_audio(
                    url, song_name, artist_name, 'songs',
                    f"Downloading: {output_name}", output_name, False, progress,
                )
            else:
                success = download_video(
                    url, song_name, artist_name, quality, 'videos',
                    f"Downloading video: {output_name}", output_name, progress,
                )
            pause_between_downloads(progress)
            if progress.current_status is None:
                progress.finish_item("downloaded" if success else "failed")


def ask_kind(ask=input):
    while True:
        answer = ask("Download as 1. Audio (MP3) or 2. Video? Enter 1 or 2: ").strip()
        if answer == '1':
            return 'audio'
        if answer == '2':
            return 'video'
        print("Please enter 1 or 2.")


def run_search_picker(ask=input, ask_quality=None):
    query = ask("Enter what you want to search for: ").strip()
    if not query:
        print("No search entered.")
        return

    count = PAGE_SIZE
    shown = 0
    results = []
    need_search = True
    while True:
        if need_search:
            print(f"Searching YouTube for: {query} ...")
            results = search_youtube(query, count)
            need_search = False
            if not results:
                print("No results found.")
                return
            if shown >= len(results):
                print("No more results.")
            else:
                print()
                for number in range(shown + 1, len(results) + 1):
                    print(format_result(number, results[number - 1]))
                shown = len(results)

        answer = ask(
            "\nPick results to download (e.g. 2 or 1,3,5 or 2-4), "
            "'m' for more, 'q' to go back: "
        ).strip().lower()
        if answer == 'q':
            return
        if answer == 'm':
            if len(results) < count:
                print("No more results.")
                continue
            count += PAGE_SIZE
            need_search = True
            continue

        picks = parse_selection(answer, len(results))
        if picks is None:
            print(f"Invalid choice. Enter numbers from 1 to {len(results)}.")
            continue

        picked = [results[index] for index in picks]
        print("\nYou picked:")
        for entry in picked:
            print(f"  - {entry.get('title') or 'Unknown title'}")
        kind = ask_kind(ask)
        quality = ask_quality() if kind == 'video' and ask_quality else 'best'
        download_picked(picked, kind, quality)
        return
