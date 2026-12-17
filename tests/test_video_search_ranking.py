from spoti_stream import downloader


def entry(title, channel=""):
    return {"title": title, "channel": channel, "url": title}


def pick(entries, song="Yesterday", artist="The Beatles"):
    return downloader.pick_best_video_entry(entries, song, artist)["title"]


def test_prefers_studio_over_live_version():
    entries = [
        entry("The Beatles - Yesterday (Live With Spoken Word Intro, New York)", "The Beatles"),
        entry("The Beatles - Yesterday (Official Audio)", "The Beatles"),
    ]
    assert pick(entries) == "The Beatles - Yesterday (Official Audio)"


def test_penalises_cover_remix_and_karaoke():
    entries = [
        entry("Yesterday - Beatles cover by Some Guitarist", "Some Guitarist"),
        entry("Yesterday (Karaoke Version)", "Karaoke Hits"),
        entry("Yesterday remix 2026", "DJ Someone"),
        entry("Yesterday", "The Beatles - Topic"),
    ]
    assert pick(entries) == "Yesterday"


def test_keeps_penalty_word_when_user_asked_for_it():
    entries = [
        entry("Wonderwall (Official Video)", "Oasis"),
        entry("Wonderwall (Live at Knebworth)", "Oasis"),
    ]
    assert pick(entries, "Wonderwall live", "Oasis") == "Wonderwall (Live at Knebworth)"


def test_word_inside_song_name_is_not_penalised():
    entries = [entry("Live Forever (Official Video)", "Oasis")]
    assert downloader.score_video_search_entry(entries[0], "Live Forever", "Oasis") > 0


def test_alive_is_not_treated_as_live():
    assert downloader.score_video_search_entry(entry("Alive (Official Video)", "Sia"), "Alive", "Sia") > 0


def test_prefers_artist_channel_and_vevo():
    entries = [
        entry("Adele - Hello", "Random Uploads"),
        entry("Adele - Hello", "AdeleVEVO"),
    ]
    assert downloader.pick_best_video_entry(entries, "Hello", "Adele")["channel"] == "AdeleVEVO"


def test_ties_keep_youtube_order():
    entries = [entry("Song A"), entry("Song B")]
    assert pick(entries, "Other", "Nobody") == "Song A"


def test_without_song_details_uses_first_result():
    entries = [entry("Something live"), entry("Something (Official Video)")]
    assert downloader.pick_best_video_entry(entries)["title"] == "Something live"


def test_empty_results():
    assert downloader.pick_best_video_entry([], "a", "b") is None
