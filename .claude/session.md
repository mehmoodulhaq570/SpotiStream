# SpotiStream session notes

## Done
- v1.5.0 released (2026-12-08): committed, tagged `v1.5.0`, live on PyPI.
- Added `spotistream update` (upgrades yt-dlp, shows old and new version).
- `spotistream doctor` warns when yt-dlp is behind.
- "Sign in to confirm you're not a bot": offers a retry with browser cookies; `SPOTISTREAM_COOKIES_BROWSER` skips the prompt.
- Playlist downloads pause 1.5 s after each real download; `SPOTISTREAM_PAUSE` changes it.
- Tests added: `tests/test_updater.py`, `tests/test_cookies.py`, `tests/test_downloader_hints.py`.
- README and CHANGELOG updated for 1.5.0.

## Left to do
- `spoti_stream.egg-info/PKG-INFO` shows as modified (build output). Decide whether to commit it or stop tracking it.
- New work goes under `[Unreleased]` in CHANGELOG.

## Open questions
- None.

## Decisions
- Cookie retry is opt-in per session, never automatic.
- Version is kept in `setup.py` and `spoti_stream/__init__.py`; bump both.
