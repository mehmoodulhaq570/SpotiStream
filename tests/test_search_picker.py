from unittest import mock

from spoti_stream import search_picker


def test_parse_selection_single_list_and_range():
    assert search_picker.parse_selection("2", 10) == [1]
    assert search_picker.parse_selection("1,3,5", 10) == [0, 2, 4]
    assert search_picker.parse_selection("2-4", 10) == [1, 2, 3]
    assert search_picker.parse_selection("4-2", 10) == [1, 2, 3]
    assert search_picker.parse_selection(" 1, 2-3 ,3", 10) == [0, 1, 2]


def test_parse_selection_rejects_bad_input():
    for text in ("", "0", "11", "a", "1-x", "1-11", "-3", ","):
        assert search_picker.parse_selection(text, 10) is None, text


def test_format_duration():
    assert search_picker.format_duration(None) == "?:??"
    assert search_picker.format_duration(252) == "4:12"
    assert search_picker.format_duration(3725) == "1:02:05"


def test_entry_names_use_exact_title_and_channel():
    entry = {
        "title": "Interstellar Main Theme - Extra Extended - Soundtrack by  Hans Zimmer",
        "channel": "Cinémavore",
    }
    title = "Interstellar Main Theme - Extra Extended - Soundtrack by Hans Zimmer"
    assert search_picker.get_entry_names(entry) == (title, "Cinémavore", title)
    assert search_picker.get_entry_names({"title": "", "uploader": "X"}) == (
        "YouTube video", "X", "YouTube video",
    )


def make_results(count):
    return [{"title": f"Artist {n} - Song {n}", "url": f"id{n}"} for n in range(1, count + 1)]


def test_picker_downloads_picked_audio():
    answers = iter(["interstellar ost", "1,3", "1"])
    with mock.patch.object(search_picker, "search_youtube", return_value=make_results(10)), \
            mock.patch.object(search_picker, "download_picked") as download_picked:
        search_picker.run_search_picker(ask=lambda _: next(answers))
    entries, kind, _ = download_picked.call_args.args
    assert [entry["url"] for entry in entries] == ["id1", "id3"]
    assert kind == "audio"


def test_picker_more_then_video_with_quality():
    answers = iter(["ost", "m", "15", "2"])
    search = mock.Mock(side_effect=[make_results(10), make_results(20)])
    with mock.patch.object(search_picker, "search_youtube", search), \
            mock.patch.object(search_picker, "download_picked") as download_picked:
        search_picker.run_search_picker(ask=lambda _: next(answers), ask_quality=lambda: "4")
    assert search.call_args_list[1].args == ("ost", 20)
    entries, kind, quality = download_picked.call_args.args
    assert entries[0]["url"] == "id15"
    assert (kind, quality) == ("video", "4")


def test_picker_no_more_results_does_not_search_again():
    answers = iter(["ost", "m", "m", "q"])
    search = mock.Mock(return_value=make_results(4))
    with mock.patch.object(search_picker, "search_youtube", search), \
            mock.patch.object(search_picker, "download_picked") as download_picked:
        search_picker.run_search_picker(ask=lambda _: next(answers))
    assert search.call_count == 1
    download_picked.assert_not_called()


def test_picker_retries_after_invalid_choice():
    answers = iter(["ost", "99", "2", "1"])
    with mock.patch.object(search_picker, "search_youtube", return_value=make_results(10)), \
            mock.patch.object(search_picker, "download_picked") as download_picked:
        search_picker.run_search_picker(ask=lambda _: next(answers))
    assert download_picked.call_args.args[0][0]["url"] == "id2"
