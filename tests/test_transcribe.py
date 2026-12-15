"""transcribe: a sermon whose audio can't be fetched is left pending and the run goes on."""

import json
import sys

import pytest

from sermons import transcribe


class Source:
    def fetch_audio(self, record, dest):
        if record["id"] == "blocked":
            raise RuntimeError("ERROR: [youtube] abc: Sign in to confirm you're not a bot\nmore detail")
        path = dest / "audio.m4a"
        path.write_bytes(b"audio")
        return path


class Transcriber:
    model = "fake"

    def transcribe(self, audio):
        assert audio.exists()
        return {"duration": 60.0, "segments": [[0.0, 2.0, "Hello."]]}


def test_blocked_fetch_is_left_pending(tmp_path, monkeypatch, capsys):
    sermons = [
        {"id": "blocked", "published": "2026-11-02T00:00:00+00:00"},
        {"id": "fine", "published": "2026-11-01T00:00:00+00:00"},
    ]
    monkeypatch.setattr(transcribe, "TRANSCRIPT_DIR", tmp_path)
    monkeypatch.setattr(transcribe, "load_sermons", lambda: sermons)
    monkeypatch.setattr(transcribe.sources, "get", lambda: Source())
    monkeypatch.setattr(transcribe.transcription, "get", lambda **_: Transcriber())
    monkeypatch.setattr(sys, "argv", ["transcribe"])
    with pytest.raises(SystemExit) as done:
        transcribe.main()
    out = capsys.readouterr().out
    assert "could not fetch audio for blocked: [youtube] abc: Sign in to confirm you're not a bot. Left for the next run." in out
    assert "more detail" not in out  # one line
    assert not (tmp_path / "blocked.json").exists()
    assert json.loads((tmp_path / "fine.json").read_text(encoding="utf-8"))["segments"] == [[0.0, 2.0, "Hello."]]
    assert done.value.code == 1  # reported, like any failure, so a scheduled run shows it
