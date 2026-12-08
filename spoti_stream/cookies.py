import os
import sys
from contextlib import nullcontext

SUPPORTED_BROWSERS = ("firefox", "chrome", "edge", "brave", "opera", "chromium")
ENV_VARIABLE = "SPOTISTREAM_COOKIES_BROWSER"

_session_browser = None


def get_cookie_browser():
    """Return the browser whose cookies yt-dlp should use, or None."""
    if _session_browser:
        return _session_browser
    value = os.environ.get(ENV_VARIABLE, "").strip().lower()
    return value if value in SUPPORTED_BROWSERS else None


def apply_cookies(options):
    browser = get_cookie_browser()
    if browser:
        options["cookiesfrombrowser"] = (browser,)
    return options


def ask_cookie_browser(progress=None):
    """Ask once per session which browser to use. Returns True if a browser was chosen."""
    global _session_browser
    if get_cookie_browser() or not sys.stdin.isatty():
        return False

    with progress.paused() if progress else nullcontext():
        print("\nYouTube wants a sign-in check. SpotiStream can use your browser's login to retry.")
        print("Your cookies are only read on this computer and are not saved or sent anywhere else.")
        print("Firefox works best. Chrome and Edge on Windows often lock their cookie files.")
        try:
            answer = input(f"Browser ({', '.join(SUPPORTED_BROWSERS)}) or Enter to skip: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            return False

    if answer in SUPPORTED_BROWSERS:
        _session_browser = answer
        return True
    return False


def reset_session_browser():
    global _session_browser
    _session_browser = None
