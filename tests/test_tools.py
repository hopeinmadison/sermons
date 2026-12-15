"""The kit's tools that work on a sermon. The ones that need ffmpeg are run for real on a
short recording made for the test, and skipped on a machine without ffmpeg."""

import json
import subprocess
from types import SimpleNamespace

import pytest

from conftest import needs_ffmpeg, tool, tool_file


# --- Subtitles ---------------------------------------------------------------------------


def test_subtitles_share_a_long_sentences_time_between_its_captions():
    subtitles = tool("make-subtitles")
    long = "For God so loved the world that he gave his only Son, that whoever believes in him should not perish but have eternal life."
    found = subtitles.captions([[10.0, 20.0, long], [21.0, 22.0, "Amen."]], line_length=42, lines=2)
    assert [text.count("\n") for _, _, text in found] == [1, 0, 0]  # two lines at most in a caption
    assert all(len(line) <= 42 for _, _, text in found for line in text.split("\n"))
    assert found[0][0] == 10.0 and found[1][1] == pytest.approx(20.0) and found[0][1] == found[1][0]
    assert found[2] == (21.0, 22.0, "Amen.")


def test_subtitle_files():
    subtitles = tool("make-subtitles")
    segments = [[0.0, 2.5, "Good morning."], [3661.25, 3663.0, "Let us pray."]]
    assert subtitles.written(segments) == (
        "1\n00:00:00,000 --> 00:00:02,500\nGood morning.\n\n2\n01:01:01,250 --> 01:01:03,000\nLet us pray.\n"
    )
    assert subtitles.written(segments, "vtt").startswith("WEBVTT\n\n00:00:00.000 --> 00:00:02.500\nGood morning.\n\n01:01:01.250")


# --- Transcribing ------------------------------------------------------------------------


def test_the_recogniser_is_told_what_is_known():
    job = SimpleNamespace(
        church={"church": {"name": "Grace Chapel", "location": "Springfield, Ohio"}},
        needs={"title": "The Good Shepherd", "passage": "John 10:1-18"},
        settings={"hint": "Pastor Chad preaches."},
    )
    assert tool("transcribe").hint(job) == (
        "A sermon from Grace Chapel in Springfield, Ohio. Turn in your Bibles to Romans 8:28, 1 Corinthians 13:4-7, "
        "and Psalm 23. The Good Shepherd. John 10:1-18. Pastor Chad preaches."
    )
    job.church["church"]["location"], job.needs, job.settings = "", {}, {"hint": ""}
    assert tool("transcribe").hint(job).startswith("A sermon from Grace Chapel. Turn in your Bibles")


def test_words_are_gathered_into_sentences():
    whisper = tool_file("transcribe", "whisper")
    first = "Good morning and welcome to our service today.".split()
    second = "Dr. smith will turn with us to John 10.".split()
    words = [(i * 0.5, i * 0.5 + 0.4, " " + word) for i, word in enumerate(first + second)]
    assert whisper.sentences(words) == [
        [0.0, 3.9, "Good morning and welcome to our service today."],
        [4.0, 8.4, "Dr. smith will turn with us to John 10."],  # not split after "Dr."
    ]
    assert whisper.sentences([(0.0, 0.4, " Amen."), (0.5, 0.9, " Amen.")]) == [[0.0, 0.9, "Amen. Amen."]]  # short ones stay together


def test_loudness_is_read_from_what_ffmpeg_prints():
    printed = 'frame= 1\n[Parsed_loudnorm_0 @ 0x1] \n{\n\t"input_i" : "-23.10",\n\t"input_tp" : "-4.2",\n\t"output_i" : "-16.02"\n}\n'
    assert tool("level-audio").measured(printed)["output_i"] == "-16.02"


# --- Real recordings -----------------------------------------------------------------------

MEDIA = '''title = "Media"
expects = ["bounds", "transcript"]

[steps.take-in]
tool = "take-in"

[steps.frame]
tool = "grab-frame"
after = ["take-in"]
with = { at = 2 }

[steps.cut]
tool = "cut-recording"
after = ["take-in"]

[steps.level]
tool = "level-audio"
after = ["cut"]

[steps.subtitles]
tool = "make-subtitles"
after = ["cut"]

[steps.video]
tool = "make-video"
after = ["level", "frame"]
'''
AUDIO = '''title = "Audio"

[steps.take-in]
tool = "take-in"

[steps.slide]
tool = "slide-plain"
after = ["take-in"]

[steps.video]
tool = "make-video"
after = ["slide"]
with = { width = 640, height = 360, rate = 5 }
'''


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)], check=True)


def probe(path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)],
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


@needs_ffmpeg
def test_a_video_recording_is_cut_levelled_and_given_a_picture_and_subtitles(church, capsys, tmp_path):
    service = tmp_path / "service 2026-03-08.mp4"
    ffmpeg("-f", "lavfi", "-i", "testsrc=duration=90:size=320x180:rate=10", "-f", "lavfi", "-i", "sine=frequency=440:duration=90",
           "-af", "volume=0.05", "-c:v", "libx264", "-preset", "ultrafast", "-g", "10", "-c:a", "aac", "-shortest", service)
    flow = church.flow("media", MEDIA)
    assert church.flows.problems(flow) == []
    code, said = church.kit("start", "media", "--file", service, "--title", "The Good Shepherd", capsys=capsys)
    assert code == 0, said
    sermon = "2026-03-08-the-good-shepherd"  # the date was read from the file's name
    record = church.records.read(sermon)
    assert record["recording"]["kind"] == "video" and record["recording"]["original"] == "service 2026-03-08.mp4"
    church.records.put(record, "transcript", {"model": "test", "duration": 90.0, "segments": [
        [5.0, 8.0, "Welcome, everyone."], [20.0, 24.0, "Turn with me to John 10."], [50.0, 55.0, "The shepherd knows his sheep."],
        [85.0, 88.0, "Go in peace."]]}, by="tool", tool="transcribe")
    church.records.put(record, "bounds", {"start": 10, "end": 80}, by="person")
    church.records.put(record, "sections", [{"topic": "Grace", "start": 50, "end": 80, "note": ""}], by="agent", tool="read-transcript")
    church.records.put(record, "places", {"stream": {"id": "abc12345678", "url": "https://www.youtube.com/watch?v=abc12345678"}}, by="tool", tool="import-youtube")
    church.records.save(record)

    code, said = church.kit("go", capsys=capsys)
    assert code == 0, said
    record = church.records.read(sermon)
    work = church.home / "work" / sermon

    # Cut: the recording is the sermon now, and every time measured on the service has moved with it.
    assert "bounds" not in record
    assert record["recording"]["original"] == "service 2026-03-08.mp4" and record["recording"]["kind"] == "video"
    assert record["recording"]["duration"] == pytest.approx(70, abs=1.5)
    assert church.records.get(record, "transcript")["segments"] == [[10.0, 14.0, "Turn with me to John 10."], [40.0, 45.0, "The shepherd knows his sheep."]]
    assert record["sections"] == [{"topic": "Grace", "start": 40, "end": 70, "note": ""}]
    assert record["places"]["stream"]["offset"] == 10  # the stream still holds the whole service
    assert church.records.filled_by(record, "bounds") == "person"

    # Levelled: quiet sound brought up to the target, the picture untouched.
    assert -18.5 < record["loudness"] < -13.5
    assert record["recording"]["file"] == "leveled.mp4"
    streams = {s["codec_type"] for s in probe(work / "leveled.mp4")["streams"]}
    assert streams == {"audio", "video"}

    # A frame is the sermon's picture, kept small in the data folder.
    picture = church.home / "data" / record["picture"]["file"]
    assert record["picture"]["file"] == f"pictures/{sermon}.jpg" and 0 < picture.stat().st_size <= 400_000

    # A recording that is already a video is the sermon's video as it stands.
    assert record["video"] == {"file": "leveled.mp4"}
    assert (work / "subtitles.srt").read_text(encoding="utf-8").startswith("1\n00:00:10,000 --> 00:00:14,000\nTurn with me to John 10.")
    assert church.flows.finished(flow, record)
    assert church.kit("check", capsys=capsys)[0] == 0

    # Levelled again, the levelled file is read and written in place.
    code, said = church.kit("do", sermon, "level", "--again", capsys=capsys)
    assert code == 0 and "Done." in said, said
    again = church.records.read(sermon)
    assert again["recording"]["file"] == "leveled.mp4" and -18.5 < again["loudness"] < -13.5
    assert not (work / "leveling.mp4").exists()
    assert {s["codec_type"] for s in probe(work / "leveled.mp4")["streams"]} == {"audio", "video"}

    # Cut again, with bounds measured on the cut recording: it is trimmed further.
    assert church.kit("set", sermon, "bounds", '{"start": 2, "end": 66}', capsys=capsys)[0] == 0
    code, said = church.kit("do", sermon, "cut", "--again", capsys=capsys)
    assert code == 0 and "Done." in said, said
    again = church.records.read(sermon)
    assert "bounds" not in again and again["recording"]["duration"] == pytest.approx(64, abs=1.5)
    assert church.records.get(again, "transcript")["segments"] == [[8.0, 12.0, "Turn with me to John 10."], [38.0, 43.0, "The shepherd knows his sheep."]]


@needs_ffmpeg
def test_an_audio_recording_gets_a_slide_and_a_video(church, capsys, tmp_path):
    sound = tmp_path / "Sunday morning.mp3"
    ffmpeg("-f", "lavfi", "-i", "sine=frequency=330:duration=12", "-c:a", "libmp3lame", "-b:a", "64k", sound)
    flow = church.flow("audio", AUDIO)
    code, said = church.kit("start", "audio", "--file", sound, "--date", "2026-03-08", "--title", "The Good Shepherd",
                            "--passage", "John 10:1-18", "--speaker", "John Smith", capsys=capsys)
    assert code == 0, said
    code, said = church.kit("go", capsys=capsys)
    assert code == 0, said
    record = church.records.read("2026-03-08-the-good-shepherd")
    from PIL import Image

    with Image.open(church.home / "data" / record["picture"]["file"]) as slide:
        assert slide.size == (1920, 1080)
    assert record["filled"]["picture"]["tool"] == "slide-plain"
    video = church.home / "work" / record["id"] / record["video"]["file"]
    info = probe(video)
    picture = next(s for s in info["streams"] if s["codec_type"] == "video")
    assert (picture["width"], picture["height"]) == (640, 360)
    assert float(info["format"]["duration"]) == pytest.approx(12, abs=0.6)  # as long as the sound, and no longer
    assert record["recording"]["kind"] == "audio"  # the audio is kept as it is
    assert church.flows.finished(flow, record)


@needs_ffmpeg
def test_a_frame_cannot_be_grabbed_from_audio(church, capsys, tmp_path):
    sound = tmp_path / "2026-03-08.mp3"
    ffmpeg("-f", "lavfi", "-i", "sine=frequency=330:duration=3", "-c:a", "libmp3lame", sound)
    church.flow("frame", 'title = "Frame"\n[steps.take-in]\ntool = "take-in"\n[steps.frame]\ntool = "grab-frame"\nafter = ["take-in"]\n')
    church.kit("start", "frame", "--file", sound, "--title", "T", capsys=capsys)
    code, said = church.kit("go", capsys=capsys)
    assert code == 1 and "audio only" in said


@needs_ffmpeg
def test_an_audio_recording_is_cut_to_the_sermon(church, capsys, tmp_path):
    sound = tmp_path / "2026-03-08 service.mp3"
    ffmpeg("-f", "lavfi", "-i", "sine=frequency=330:duration=120", "-c:a", "libmp3lame", "-b:a", "64k", sound)
    church.flow("cut", 'title = "Cut"\nexpects = ["bounds"]\n[steps.take-in]\ntool = "take-in"\n[steps.cut]\ntool = "cut-recording"\nafter = ["take-in"]\n')
    church.kit("start", "cut", "--file", sound, "--title", "The Good Shepherd", capsys=capsys)
    sermon = "2026-03-08-the-good-shepherd"
    record = church.records.read(sermon)
    church.records.put(record, "bounds", {"start": 15, "end": 45}, by="agent", tool="read-transcript")
    church.records.save(record)
    code, said = church.kit("go", capsys=capsys)
    assert code == 1 and "leave only 30 seconds. Nothing was cut." in said  # too short to be a sermon: a mistake
    church.kit("set", sermon, "bounds", '{"start": 15, "end": 105}', capsys=capsys)
    code, said = church.kit("go", capsys=capsys)
    assert code == 0, said
    record = church.records.read(sermon)
    cut = church.home / "work" / sermon / record["recording"]["file"]
    assert record["recording"]["kind"] == "audio" and record["recording"]["original"] == "2026-03-08 service.mp3"
    assert float(probe(cut)["format"]["duration"]) == pytest.approx(90, abs=1.0)
    assert "bounds" not in record  # the recording is the sermon now
    assert (church.home / "work" / sermon / "2026-03-08 service.mp3").exists()  # what was handed over is kept


# --- Sending the data to GitHub ----------------------------------------------------------

PUSH = '''title = "Push"
expects = ["summary"]

[steps.publish]
tool = "push-to-github"
'''


def git(where, *args) -> str:
    done = subprocess.run(["git", *args], cwd=where, capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0, done.stderr
    return done.stdout.strip()


@pytest.fixture
def pushed(church, tmp_path):
    """The church's folder as a git repository, with somewhere on this machine to push to."""
    remote = tmp_path / "remote.git"
    subprocess.run(["git", "init", "--bare", "-b", "main", str(remote)], check=True, capture_output=True)
    church.write(".gitignore", "work/\ndist/\n.env\n")
    git(church.home, "init", "-b", "main")
    git(church.home, "config", "user.name", "A Test")
    git(church.home, "config", "user.email", "test@example.org")
    git(church.home, "config", "commit.gpgsign", "false")
    git(church.home, "add", "-A")
    git(church.home, "commit", "-m", "The church's folder")
    git(church.home, "remote", "add", "origin", str(remote))
    git(church.home, "push", "-u", "origin", "main")
    church.write("config/push-to-github.toml", "[setup]\nwrite-access = true\n")
    church.remote = remote
    return church


needs_git = pytest.mark.skipif(__import__("shutil").which("git") is None, reason="git is not installed")


@needs_git
def test_the_data_is_committed_and_pushed_with_the_step_already_marked_done(pushed, capsys):
    church = pushed
    flow = church.flow("push", PUSH)
    church.sermon(flow="push", summary="Jesus knows his sheep.")
    church.sermon("2026-03-15-the-vine", flow="push", summary="Abide in him.")
    code, said = church.kit("go", capsys=capsys)
    assert code == 0, said
    assert git(church.home, "status", "--porcelain") == ""  # nothing is left changed after the push
    assert git(church.remote, "log", "-1", "--format=%s") == "Sermon data: 2 sermons"  # one commit for both
    sent = json.loads(git(church.remote, "show", "main:data/sermons/2026-03-08-the-good-shepherd.json"))
    assert sent["flow"]["steps"]["publish"]["tool"] == "push-to-github"  # what was sent already says so
    assert church.flows.finished(flow, church.records.read("2026-03-15-the-vine"))
    assert "work" not in git(church.remote, "ls-tree", "--name-only", "main").split()

    # One sermon: its title is the commit's message.
    record = church.sermon("2026-03-22-the-way", flow="push", summary="He is the way.")
    record["title"] = "The Way"
    church.records.save(record)
    assert church.kit("go", capsys=capsys)[0] == 0
    assert git(church.remote, "log", "-1", "--format=%s") == "Sermon data: The Way"


@needs_git
def test_a_push_that_fails_leaves_the_step_to_be_done(pushed, capsys):
    church = pushed
    flow = church.flow("push", PUSH)
    church.sermon(flow="push", summary="Jesus knows his sheep.")
    git(church.home, "remote", "set-url", "origin", str(church.home / "nowhere.git"))
    code, said = church.kit("go", capsys=capsys)
    assert code == 1 and "git pull failed" in said or "git push failed" in said
    record = church.records.read("2026-03-08-the-good-shepherd")
    assert "publish" not in record["flow"]["steps"] and not church.flows.finished(flow, record)


@needs_git
def test_nothing_is_sent_while_something_private_is_written_in_a_public_folder(pushed, capsys):
    church = pushed
    church.flow("push", PUSH)
    church.sermon(flow="push", summary="Jesus knows his sheep.")
    church.write("agent/flow.md", "Codes arrive at pastor.john@firstchurch.org\n")
    before = git(church.remote, "rev-parse", "main")
    code, said = church.kit("go", capsys=capsys)
    assert code == 1 and "Nothing was sent, because something private is written where the public can read it" in said
    assert "pastor.john" not in said
    assert git(church.remote, "rev-parse", "main") == before


# --- A folder of old recordings ----------------------------------------------------------


@needs_ffmpeg
def test_a_folder_of_old_recordings_is_taken_in(church, capsys, tmp_path):
    archive = tmp_path / "old sermons"
    (archive / "2019").mkdir(parents=True)
    names = ["2019/2019-03-10 - The Good Shepherd.mp3", "2019/2019-03-17 - Romans 8_28-30.mp3", "Christmas Eve.mp3", "notes.txt"]
    for name in names[:3]:
        ffmpeg("-f", "lavfi", "-i", "sine=frequency=330:duration=2", "-c:a", "libmp3lame", "-b:a", "32k", archive / name)
    (archive / names[3]).write_text("Not a recording.", encoding="utf-8")
    church.write("config/import-archive.toml", 'speaker = "John Smith"\n')
    church.flow("archive", 'title = "Archive"\n[steps.import]\ntool = "import-archive"\n')

    code, said = church.kit("start", "archive", "--folder", archive, capsys=capsys)
    assert code == 0, said
    assert "left alone, no date could be read in its name: Christmas Eve.mp3" in said
    found = {r["id"]: r for r in church.records.every()}
    assert sorted(found) == ["2019-03-10-the-good-shepherd", "2019-03-17-romans-8-28-30"]
    shepherd, romans = found["2019-03-10-the-good-shepherd"], found["2019-03-17-romans-8-28-30"]
    assert shepherd["title"] == "The Good Shepherd" and shepherd["date"] == "2019-03-10" and shepherd["speaker"] == "John Smith"
    assert shepherd["recording"]["original"] == "2019-03-10 - The Good Shepherd.mp3" and shepherd["recording"]["kind"] == "audio"
    assert romans["passage"] == "Romans 8:28-30"  # a reference written in the name
    assert (church.home / "work" / shepherd["id"] / shepherd["recording"]["file"]).is_file()
    assert (archive / names[0]).is_file()  # the church's own copy is never moved

    before = {r["id"]: r for r in church.records.every()}
    code, said = church.kit("start", "archive", "--folder", archive, capsys=capsys)
    assert code == 0 and "0 new" in said
    assert {r["id"]: r for r in church.records.every()} == before
