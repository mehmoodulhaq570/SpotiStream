import json
import re
import subprocess
import sys
import threading
import urllib.request
from importlib import metadata

PYPI_URL = "https://pypi.org/pypi/yt-dlp/json"
UPDATE_COMMAND = "spotistream update"


def installed_ytdlp_version():
    try:
        return metadata.version("yt-dlp")
    except metadata.PackageNotFoundError:
        return None


def latest_ytdlp_version(timeout=5):
    """Return the latest yt-dlp version on PyPI, or None if it cannot be reached.

    The socket timeout does not cover slow DNS, so the lookup runs in a
    daemon thread and is abandoned after `timeout` seconds.
    """
    result = []

    def fetch():
        try:
            with urllib.request.urlopen(PYPI_URL, timeout=timeout) as response:
                result.append(json.load(response)["info"]["version"])
        except Exception:
            pass

    worker = threading.Thread(target=fetch, daemon=True)
    worker.start()
    worker.join(timeout)
    return result[0] if result else None


def version_key(version):
    return tuple(int(part) for part in re.findall(r"\d+", version))


def is_outdated(installed, latest):
    if not installed or not latest:
        return False
    return version_key(installed) < version_key(latest)


def version_after_update():
    # Ask a fresh interpreter, since this process may still see the old metadata.
    try:
        result = subprocess.run(
            [sys.executable, "-c", "from importlib import metadata; print(metadata.version('yt-dlp'))"],
            capture_output=True, text=True, timeout=30, check=False,
        )
        return result.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def run_update():
    installed = installed_ytdlp_version()
    latest = latest_ytdlp_version()
    print(f"Installed yt-dlp: {installed or 'not installed'}")
    if latest is None:
        print("Could not reach PyPI to check the latest version. Trying the update anyway.")
    else:
        print(f"Latest yt-dlp:    {latest}")
        if installed and not is_outdated(installed, latest):
            print("yt-dlp is already up to date.")
            return 0

    command = [sys.executable, "-m", "pip", "install", "-U", "yt-dlp[default]"]
    print("Updating yt-dlp...")
    try:
        result = subprocess.run(command, check=False)
    except OSError as error:
        print(f"Could not run pip: {error}")
        return 1
    if result.returncode != 0:
        print("Update failed. See the pip output above.")
        return 1

    print(f"yt-dlp is now {version_after_update() or 'updated'}.")
    return 0
