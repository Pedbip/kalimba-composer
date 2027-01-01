"""Conferência offline do catálogo e das exportações."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

import kalimba as k
import mido
import numpy as np
import soundfile as sf


def check():
    assert all(k.midi(k.note(n)) == n for n in range(128))
    assert k.midi("Ré♭4") == 61 and k.midi("Si3") == 59
    assert k.degree(57, "C") == "6," and k.degree(72, "C") == "1'"
    assert len(set(tuple(v) for v in k.SCALES.values())) == len(k.SCALES)
    for i in range(2048):
        s = [0] + [j + 1 for j in range(11) if i >> j & 1]
        assert k.scale(s) == s
    nkeys = 0
    for model, obj in k.MODELS.items():
        L = k.layout(dict(model=model))
        assert len(L) == sum(map(len, obj["rows"]))
        nkeys += len(L)
        if model.startswith("x"):
            assert len(set(x[0] for x in L.values())) == int(model[1:])
            assert (
                max(x[0] for x in L.values()) - min(x[0] for x in L.values())
                == len(L) - 1
            )
        assert obj["voice"] in k.VOICES
        for scale in k.SCALES:
            pcs = k.pitches(dict(scale=scale, root=obj["root"]))
            assert len(set(pcs)) == len(k.SCALES[scale])
    L = k.layout(dict(model="c21"))
    assert L["A11"][0] == 53 and L["A13"][0] == 60
    assert [L[a][0] for a in k.chord("Am7/C", L)] == [60, 64, 67, 69]
    L = k.layout(dict(model="sansula9"))
    assert [a for a, v in L.items() if v[0] == 69] == ["A1", "A4"]
    try:
        k.chord("Dm", L)
    except ValueError:
        pass
    else:
        raise AssertionError("Dm")
    from acoustics import COLORS, DATA, PROFILES, stereo

    assert set(k.VOICES) == set(COLORS)
    assert [len(PROFILES[p]) for p in ("acustica", "quenia", "tanzania")] == [8, 14, 23]
    for voice in k.VOICES:
        for f in (174.61, 432, 1318.5):
            a = k.pluck(f, 0.7, voice, "open", 44100, np.random.default_rng(27))
            assert (
                np.isfinite(a).all() and 0.01 < abs(a).max() < 10 and abs(a[-1]) < 1e-5
            )
    for voice in PROFILES:
        for row in PROFILES[voice]:
            assert row["modes"][0][0] == 1 and 1 <= len(row["modes"]) <= 19
            assert len(row["noise"]) == 14
            assert len(row["drift"]) == len(DATA["times"])
            assert len(row["contact"]) == len(row["attack"]) == 15
            assert 0 < row["focus"] <= 1 and row["brightness"] > 0
            assert 0 < row["corr"] <= 1
            f = row["hz"]
            sig = k.pluck(f, 0.75, voice, "open", 48000, np.random.default_rng(41))
            pair = stereo(sig, 48000, voice, f)
            assert pair.shape == (len(sig), 2) and np.isfinite(pair).all()
            assert np.allclose(
                pair.mean(1), sig * np.sqrt(0.5 * (1 + row["corr"])), atol=1e-6
            )
            assert abs(np.corrcoef(pair[:16000].T)[0, 1] - row["corr"]) < 0.003
            assert 9 <= len(row["level"]) <= 54 and np.isfinite(row["level"]).all()
            assert all(2 <= len(env) <= 16 for _, env in row["modes"])
        w = k.pluck(432, 0.7, voice, "open", 44100, np.random.default_rng(17))
        power = abs(np.fft.rfft(w[:22050] * np.hanning(22050), 88200))
        assert abs(np.argmax(power) / 2 - 432) < 1.5
    for voice in PROFILES:
        waves = [
            k.pluck(
                261.626, 0.75, voice, "open", 44100, np.random.default_rng(7), sustain=s
            )
            for s in (0.6, 1, 1.5)
        ]
        decay = []
        for x in waves:
            r = np.mean(x[: len(x) // 882 * 882].reshape(-1, 882) ** 2, axis=1)
            decay.append(np.flatnonzero(r > 0.001 * max(r))[-1])
            assert np.isfinite(x).all()
        assert decay[0] < decay[1] < decay[2], (voice, decay)
        damp = k.pluck(
            261.626,
            0.75,
            voice,
            "open",
            44100,
            np.random.default_rng(7),
            gate=0.14,
            sustain=1.5,
        )
        assert len(damp) <= 0.2 * 44100 and abs(damp[-1]) < 1e-6
    from check_ensemble import check as check_files
    from groups import describe, starter
    from partners import plan

    for model in k.MODELS:
        assert len(describe(k, model)["keys"]) == len(k.layout(dict(model=model)))
        for voice in k.VOICES:
            token = model + ":" + voice
            for selected in (
                [token, "c17"],
                ["c21", token, "hb5"],
                ["c17", "c21", token],
            ):
                test = starter(k, selected)
                _, _, parts = k.prepare(test)
                assert len(parts) == len(selected)
                assert parts[selected.index(token)][2] == voice
    for bad in [
        {"bpm": 90, "tracks": [{"bpm": 96, "events": [[0, "C4"]]}]},
        {"events": [[0, "C4"], [0, "C4"]]},
        {"voice": "none", "events": [[0, "C4"]]},
        {"events": [[0, "C#4"]], "model": "c17"},
        {"ensemble": {"unknown": {"score": {}}}},
        {"tracks": []},
    ]:
        try:
            if "ensemble" in bad:
                list(plan(bad, []))
            else:
                k.prepare(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(bad)
    with TemporaryDirectory() as tmp:
        for name in ["pingos", "entre", "duo", "trio"]:
            s = json.loads((k.BASE / f"assets/{name}.json").read_text(encoding="utf8"))
            k.render(s, Path(tmp) / name, ["wav", "mp3", "tabs", "mid", "stems"])
            check_files(Path(tmp) / name, s)
            main, sr = sf.read(Path(tmp) / (name + ".wav"))
            assert (
                sr == 44100 and main.shape[1] == 2 and 0 < np.max(np.abs(main)) < 0.85
            )
            # All files share one gain. Phase cancellation can leave a stem louder than the sum.
            peak = max(
                np.max(abs(sf.read(f)[0])) for f in Path(tmp).glob(name + "*.wav")
            )
            assert 0.83999 < peak < 0.84001
            mix = sum(sf.read(f)[0] for f in Path(tmp).glob(name + ".*.wav"))
            assert np.max(np.abs(main - mix)) < 0.000001
            assert sf.info(Path(tmp) / (name + ".mp3")).frames > sr
            n = sum(
                m.type == "note_on"
                for m in mido.MidiFile(str(Path(tmp) / (name + ".mid")))
            )
            assert (
                n
                == len(
                    (Path(tmp) / (name + ".csv"))
                    .read_text(encoding="utf-8-sig")
                    .splitlines()
                )
                - 1
            )
    print(
        "OK",
        len(k.MODELS),
        "modelos,",
        nkeys,
        "lâminas,",
        len(k.SCALES),
        "escalas nomeadas.",
    )


if __name__ == "__main__":
    check()
