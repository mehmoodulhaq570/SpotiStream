# SpotiStream session notes

## Done
- v1.5.0 released (2026-12-08): committed, tagged `v1.5.0`, live on PyPI.
- Added `spotistream update` (upgrades yt-dlp, shows old and new version).
- `spotistream doctor` warns when yt-dlp is behind.
- "Sign in to confirm you're not a bot": offers a retry with browser cookies; `SPOTISTREAM_COOKIES_BROWSER` skips the prompt.
- Playlist downloads pause 1.5 s after each real download; `SPOTISTREAM_PAUSE` changes it.
- Tests added: `tests/test_updater.py`, `tests/test_cookies.py`, `tests/test_downloader_hints.py`.
- README and CHANGELOG updated for 1.5.0.
- egg-info is no longer tracked and is in `.gitignore` (04d651d).
- v1.5.1 released (2026-12-18): pushed, tagged `v1.5.1`, live on PyPI. TXT lists accept hyphens in names, opt-in real download tests `SPOTISTREAM_E2E=1`, video search prefers official versions.
- Release check used: pytest + E2E tests, `python -m build` to temp dir, `twine check`, install wheel in clean venv.

- v1.6.0 released (2026-12-18): pushed, tagged `v1.6.0`, live on PyPI. MP3 title/artist/cover art tags (f3109bd): yt-dlp embeds JPG thumbnail, `tag_mp3()` writes clean title/artist with mutagen. Long-dash YouTube titles now split.
- Blank artist in single song download now names the file from the YouTube title (in v1.7.0).
- Menu option 7 "Search YouTube and pick what to download" (`spoti_stream/search_picker.py`): top 10 results, pick `2`/`1,3,5`/`2-4`, `m` for more, audio or video. Files named with the exact YouTube title. Exit moved to 8 (in v1.7.0).
- v1.7.0 released (2026-12-19): pushed, tagged `v1.7.0`, live on PyPI. Contains the two items above. Video picker download not yet tested live.

## Left to do
- New work goes under `[Unreleased]` in CHANGELOG.
- Ideas list (user picks later): retry-only-failures (`failed.txt`), one-step Spotify download, parallel downloads, audio quality option, album/track tags, folder sorting, M3U, lyrics, config file, sync mode.
- Next idea: command-line downloads without the menu (`spotistream file songs.txt`, `spotistream audio "<url>"`).
- Later: album tag (needs `spotify_utils.py` to return album).
- Optional: create a GitHub release page for v1.5.1 (only the tag exists).

## Open questions
- None.

## Decisions
- Cookie retry is opt-in per session, never automatic.
- Version is kept in `setup.py` and `spoti_stream/__init__.py`; bump both.
