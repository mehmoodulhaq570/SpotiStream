# Changelog

All notable changes to SpotiStream are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.7.0] - 2026-12-19

### Added

- New menu option 7, "Search YouTube and pick what to download": type a search, see the top 10 results with channel and length, pick one or more (`2`, `1,3,5`, `2-4`, `m` for more), then download them as audio or video. Exit is now option 8.

### Changed

- Single song download: if you leave the artist blank, the file is named from the YouTube title (for example `Hate Me by Ellie Goulding & Juice WRLD.mp3`) instead of `Hate me by .mp3`.

## [1.6.0] - 2026-12-18

### Added

- MP3 files now get the song title, artist and cover art (from the YouTube thumbnail), so music players and phones show them. If cover art fails, the MP3 is still kept.

### Fixed

- YouTube titles that use a long dash (– or —) between artist and song are now split correctly.

## [1.5.1] - 2026-12-18

### Added

- Opt-in real download tests (`SPOTISTREAM_E2E=1`) for one song and one short video.

### Fixed

- Video search now prefers official uploads and the artist's channel. It skips live, cover, remix, karaoke and similar versions unless the search asks for them.
- TXT lists now accept hyphens inside song or artist names (for example `Jay-Z`). The last ` - ` on a line separates song and artist. Blank lines are skipped.

## [1.5.0] - 2026-12-08

### Added

- Added a `spotistream update` command that upgrades yt-dlp and shows the old and new version.
- `spotistream doctor` now warns when yt-dlp is behind the latest release.

### Changed

- The HTTP 403 download tips now point to `spotistream update`.
- When YouTube asks for a sign-in check, SpotiStream now offers to retry with your browser's cookies (Firefox, Chrome, Edge, Brave, Opera, Chromium). The choice lasts for the session. Set `SPOTISTREAM_COOKIES_BROWSER` to use it without a prompt.
- Playlist downloads now pause 1.5 seconds after each real download to lower the chance of being blocked. Change it with `SPOTISTREAM_PAUSE` (seconds).
- Audio and video downloads now show a hint when YouTube asks for a sign-in check ("not a bot").

## [1.4.0] - 2026-09-16

### Added

- Added a `spotistream doctor` command for checking Python, yt-dlp, EJS, FFmpeg, Deno, and Spotify configuration.
- Added an installable `spotistream` console command while preserving `python -m spoti_stream`.
- Added live, in-place video and audio progress with size, speed, ETA, and merge status.
- Added overall/current playlist progress and downloaded, skipped, and failed summary totals.
- Added audio downloads from YouTube videos, playlists, channels, URLs, and search queries.
- Added video downloads by song and artist name.
- Added video downloads from YouTube videos, playlists, channels, URLs, and search queries.
- Added video quality selection for best available, 4K, 1440p, 1080p, 720p, 480p, and 360p.
- Added inspection and display of the selected video and audio streams before downloading.
- Added detection of the actual resolution represented by each YouTube format.
- Added graceful cancellation messages when a download is stopped with `Ctrl+C`.

### Changed

- Removed unused MoviePy and pydub runtime dependencies.
- Raised the declared minimum Python version to 3.11 to match the current yt-dlp toolchain.
- Updated `yt-dlp` to `2026.08.19` and installed it with its default dependency set.
- Added `yt-dlp-ejs` support and documented Deno as the recommended JavaScript runtime for full YouTube support.
- Preserved original YouTube titles when naming downloaded audio and video files.
- Improved download progress output with percentage, speed, and estimated time remaining.
- Improved format selection and fallback behavior when the requested resolution is unavailable.

### Fixed

- Made CLI imports lazy so `spotistream doctor` can report missing optional tools instead of failing during startup.
- Removed automatic Scoop and FFmpeg installation during package import; diagnostics now reports actionable setup instructions instead.
- Fixed YouTube media downloads failing partway through with `HTTP Error 403: Forbidden` by updating yt-dlp's extractor and JavaScript challenge-solving support.
- Removed the obsolete hard-coded Chrome 126 user-agent so yt-dlp can manage compatible YouTube request headers.
- Added up to three refreshed attempts for the selected stream before trying automatic, MP4 up-to-1080p, and muxed fallback formats.
- Kept retries on the same resolved video instead of accidentally switching search results.
- Improved the error message shown when all YouTube 403 retry paths fail.

## [1.3] - 2026-06-04

### Added

- Added visible progress feedback while downloading songs.
- Added bundled FFmpeg discovery through `imageio-ffmpeg` for direct MP3 conversion.

### Changed

- Updated package metadata and build configuration for the 1.3 PyPI release.
- Updated project badges and documentation links.

### Fixed

- Improved compatibility with YouTube's SABR delivery changes and related HTTP 403 failures.

## [1.1] - 2024-10-18

### Added

- Added Spotify playlist downloads through Spotify API authentication.
- Added CSV and TXT song-list inputs.
- Added manual song and artist input.
- Added saved Spotify credentials and authentication timeout handling.

### Changed

- Renamed the package to `spoti_stream` and added the `python -m spoti_stream` entry point.

[Unreleased]: https://github.com/mehmoodulhaq570/SpotiStream/compare/v1.7.0...HEAD
[1.7.0]: https://github.com/mehmoodulhaq570/SpotiStream/compare/v1.6.0...v1.7.0
[1.6.0]: https://github.com/mehmoodulhaq570/SpotiStream/compare/v1.5.1...v1.6.0
[1.5.1]: https://github.com/mehmoodulhaq570/SpotiStream/compare/v1.5.0...v1.5.1
[1.5.0]: https://github.com/mehmoodulhaq570/SpotiStream/compare/v1.4.0...v1.5.0
[1.4.0]: https://github.com/mehmoodulhaq570/SpotiStream/compare/SoptiStream-1.3...v1.4.0
[1.3]: https://github.com/mehmoodulhaq570/SpotiStream/releases/tag/SoptiStream-1.3
[1.1]: https://github.com/mehmoodulhaq570/SpotiStream/releases/tag/version_1.1
