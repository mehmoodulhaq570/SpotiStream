from unittest import mock

from spoti_stream import updater


def test_is_outdated():
    assert updater.is_outdated("2026.8.19", "2026.12.6")
    assert not updater.is_outdated("2026.12.6", "2026.12.6")
    assert not updater.is_outdated("2026.12.6", "2026.8.19")
    assert updater.is_outdated("2026.1.24", "2026.1.24.post1")


def test_is_outdated_missing_values():
    assert not updater.is_outdated(None, "2026.12.6")
    assert not updater.is_outdated("2026.8.19", None)


def test_update_skips_when_current(capsys):
    with mock.patch.object(updater, "installed_ytdlp_version", return_value="2026.12.6"), \
         mock.patch.object(updater, "latest_ytdlp_version", return_value="2026.12.6"), \
         mock.patch.object(updater.subprocess, "run") as run:
        assert updater.run_update() == 0
    run.assert_not_called()
    assert "already up to date" in capsys.readouterr().out


def test_update_runs_pip_when_outdated():
    with mock.patch.object(updater, "installed_ytdlp_version", return_value="2026.8.19"), \
         mock.patch.object(updater, "latest_ytdlp_version", return_value="2026.12.6"), \
         mock.patch.object(updater, "version_after_update", return_value="2026.12.6"), \
         mock.patch.object(updater.subprocess, "run", return_value=mock.Mock(returncode=0)) as run:
        assert updater.run_update() == 0
    assert "yt-dlp[default]" in run.call_args[0][0]


def test_update_reports_pip_failure():
    with mock.patch.object(updater, "installed_ytdlp_version", return_value="2026.8.19"), \
         mock.patch.object(updater, "latest_ytdlp_version", return_value="2026.12.6"), \
         mock.patch.object(updater.subprocess, "run", return_value=mock.Mock(returncode=1)):
        assert updater.run_update() == 1


def test_latest_version_offline_returns_none():
    with mock.patch.object(updater.urllib.request, "urlopen", side_effect=OSError):
        assert updater.latest_ytdlp_version() is None
