"""Verify the sound, timing, editable parts and MIDI of an exported group."""

import argparse
import csv
import json
from pathlib import Path

import kalimba as k
import mido
import numpy as np
import soundfile as sf


def check(prefix, score):
    def file(ext):
        return Path(str(prefix) + "." + ext)

    bpm, _, tracks = k.prepare(score)
    wave, sr = sf.read(file("wav"), always_2d=True)
    assert sr == 44100 and wave.shape[1] == 2 and np.isfinite(wave).all()
    assert 0.001 < np.max(np.abs(wave)) < 0.86
    guests = score.get("ensemble", {})
    layers = [f"{i + 1:02}" for i in range(len(tracks))] + list(guests)
    total = np.zeros_like(wave)
    for key in layers:
        x, rate = sf.read(file(key + ".wav"), always_2d=True)
        assert rate == sr and wave.shape == x.shape and np.isfinite(x).all(), key
        assert np.max(abs(x)) < 0.86
        if key in guests:
            offset = round(guests[key].get("start", 0) * 60 / bpm * sr)
            assert not np.any(x[:offset]) and np.any(x[offset:])
        total += x
    assert np.max(abs(total - wave)) < (1 + len(layers)) * 2**-22
    midi = mido.MidiFile(file("mid"))
    assert len(midi.tracks) >= 1 + len(tracks)
    for i, (layout, events, *_) in enumerate(tracks, 1):
        now = 0
        actual = []
        for msg in midi.tracks[i]:
            now += msg.time
            if msg.type == "note_on" and msg.velocity:
                actual.append((now, msg.note))
        expected = sorted(
            (round(t * midi.ticks_per_beat), layout[a][0]) for t, a, *_ in events
        )
        assert sorted(actual) == expected
    if guests:
        manifest = json.loads(file("manifest.json").read_text(encoding="utf8"))
        assert [r["id"] for r in manifest["parts"]] == layers
        assert manifest["frames"] == len(wave)
        ports = {
            msg.port
            for track in midi.tracks
            for msg in track
            if msg.type == "midi_port"
        }
        assert len(ports) >= len(guests)
    with file("csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.reader(f, delimiter=";"))[1:]
    assert len(rows) == sum(len(t[1]) for t in tracks)
    print("OK", prefix, len(layers), "pistas,", len(rows), "toques de kalimba")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("prefix")
    cli.add_argument("--score", type=Path)
    args = cli.parse_args()
    score_path = args.score or Path(args.prefix + ".json")
    check(args.prefix, json.loads(score_path.read_text(encoding="utf-8-sig")))
