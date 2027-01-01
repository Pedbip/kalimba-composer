"""Kalimba Composer • catálogo, tablatura e síntese modal."""

import argparse
import csv
import json
import math
import re
import sys
import unicodedata
from itertools import groupby
from pathlib import Path

from acoustics import pluck, stereo

BASE = Path(__file__).resolve().parents[1]
CAT = json.loads((BASE / "assets/catalog.json").read_text(encoding="utf-8-sig"))
MODELS, SCALES, VOICES = (CAT[k] for k in ("models", "scales", "voices"))
N = "C C# D D# E F F# G G# A A# B".split()
PT = "Dó Dó♯ Ré Mi♭ Mi Fá Fá♯ Sol Lá♭ Lá Si♭ Si".split()
NAMES = dict(zip("do re mi fa sol la si".split(), "CDEFGAB"))


def norm(s):
    return "".join(
        c
        for c in unicodedata.normalize("NFD", s.lower())
        if not unicodedata.combining(c)
    ).strip()


def valid(x, a, b, what):
    if not isinstance(x, (float, int)) or not a <= x <= b:
        raise ValueError(f"{what} deve estar em {a}…{b}, recebido {x}")
    return x


def midi(s):
    if type(s) is int:
        return valid(s, 0, 127, "MIDI")
    m = re.fullmatch(
        r"(sol|do|re|mi|fa|la|si|[a-g])([#b]?)(-?\d+)",
        norm(str(s)).replace("♭", "b").replace("♯", "#"),
    )
    if not m:
        raise ValueError(f"Nota inválida {s}, use C4, Ré4 ou Db4")
    a, b, c = m.groups()
    return valid(
        12 * (int(c) + 1)
        + N.index(NAMES.get(a, a.upper()))
        + {"#": 1, "b": -1, "": 0}[b],
        0,
        127,
        "MIDI",
    )


def note(n):
    return N[n % 12] + str(n // 12 - 1)


def degree(n, tonic):
    octaves, pc = divmod(n - 60 - root(tonic), 12)
    return "1 ♯1 2 ♯2 3 4 ♯4 5 ♯5 6 ♯6 7".split()[pc] + (
        "," if octaves < 0 else "'"
    ) * abs(octaves)


def hz(n, a4=440, c=0):
    return a4 * 2 ** ((n - 69 + c / 100) / 12)


def scale(s):
    if isinstance(s, str):
        if re.fullmatch(r"\d+(,\s*\d+)*", s):
            s = list(map(int, s.split(",")))
        else:
            names = {**dict(zip(SCALES, SCALES)), **CAT["aliases"]}
            for k, v in names.items():
                if norm(s) in (norm(k), *norm(k).split(" · ")):
                    return SCALES[v]
            raise ValueError(f"Escala desconhecida {s}")
    if (
        not isinstance(s, list)
        or not all(type(i) is int and 0 <= i <= 11 for i in s)
        or 0 not in s
    ):
        raise ValueError("Use intervalos inteiros 0…11 incluindo 0")
    return sorted(set(s))


def root(s):
    return midi(s + "4") % 12


def pitches(o):
    return [(root(o.get("root", "C")) + i) % 12 for i in scale(o.get("scale", "maior"))]


def layout(o):
    key = o.get("model", "c17")
    if key not in MODELS and "rows" not in o:
        raise ValueError(f"Modelo desconhecido {key}")
    rows = o["rows"] if "rows" in o else MODELS[key]["rows"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= 26:
        raise ValueError("Forneça 1 a 26 fileiras")
    trans = o.get("transpose", 0)
    if type(trans) != int:
        raise ValueError("Transposição em semitons inteiros")
    result = {}
    for ri, row in enumerate(rows):
        if not isinstance(row, list) or not row:
            raise ValueError("Fileira sem lâminas")
        for j, p in enumerate(row):
            addr = chr(65 + ri) + str(j + 1)
            n = midi(midi(p) + trans)
            c = valid(o.get("cents", {}).get(addr, 0), -100, 100, "cents")
            result[addr] = (n, c, (2 * j - len(row) + 1) / max(1, len(row) - 1))
    if set(o.get("cents", {})) - result.keys():
        raise ValueError("Lâmina inválida em cents")
    return result


def chord(symbol, L):
    m = re.fullmatch(r"([A-G][#b♯♭]?)([^/]*)(?:/([A-G][#b♯♭]?))?", symbol)
    if not m or m[2] not in CAT["chords"]:
        raise ValueError("Acorde desconhecido " + symbol)
    pcs = [(root(m[1]) + i) % 12 for i in CAT["chords"][m[2]]]
    bass = root(m[3] or m[1])
    if bass not in pcs:
        pcs.append(bass)
    ordered = sorted(L, key=lambda a: L[a][0])
    for addr in ordered:
        if L[addr][0] % 12 != bass:
            continue
        ans = [addr]
        for pc in pcs:
            if pc != bass:
                match = next(
                    (
                        a
                        for a in ordered
                        if L[a][0] >= L[addr][0] and L[a][0] % 12 == pc
                    ),
                    None,
                )
                if match:
                    ans.append(match)
        if len(ans) == len(pcs):
            return sorted(ans, key=lambda a: L[a][0])
    raise ValueError(
        "Sem posição para "
        + symbol
        + " com esse baixo. Confira a inversão e a tessitura."
    )


STROKES = {
    "open": 1,
    "nail": 1.65,
    "soft": 0.38,
    "mute": 0.65,
    "wah": 0.9,
    "buzz": 1.12,
}


def resolve(x, L):
    if isinstance(x, str) and x.startswith("@"):
        if x[1:] in L:
            return x[1:]
    else:
        pitch = midi(x)
        for a, (n, c, pan) in L.items():
            if n == pitch:
                return a
    raise ValueError(f"{x} não existe nesta afinação")


def events(o, L):
    result = []
    for e in o["events"]:
        if not isinstance(e, list) or not 2 <= len(e) <= 6:
            raise ValueError(f"Evento inválido {e}")
        t, x, v, stroke, gate, roll = e + [0.76, "open", None, 0][len(e) - 2 :]
        valid(t, 0, 100000, "tempo")
        valid(v, 0.01, 1, "força")
        valid(roll, 0, 32, "arpejo")
        if gate is not None:
            valid(gate, 0.001, 10000, "duração")
        if stroke not in STROKES:
            raise ValueError("Articulação desconhecida " + stroke)
        if isinstance(x, dict):
            keys = chord(x["chord"], L)
        else:
            keys = [resolve(k, L) for k in (x if isinstance(x, list) else [x])]
        for j, a in enumerate(keys):
            if o.get("strict") and L[a][0] % 12 not in pitches(o):
                raise ValueError(f"{a} fora da escala")
            result.append((t + roll * j, a, v, stroke, gate))
    if not result:
        raise ValueError("Partitura vazia")
    return sorted(result, key=lambda e: e[0])


def prepare(score):
    if not isinstance(score, dict) or not isinstance(score.get("tracks", []), list):
        raise ValueError("Partitura e pistas inválidas")
    if "tempoMap" in score:
        raise ValueError("Escolha um BPM fixo")
    if type(score.get("seed", 17)) is not int or score.get("seed", 17) < 0:
        raise ValueError("Use uma semente inteira não negativa")
    valid(score.get("room", 0.23), 0, 1, "sala")
    bpm = valid(score.get("bpm", 88), 20, 360, "BPM")
    a4 = valid(score.get("a4", 440), 390, 490, "Lá4")
    tracks = []
    for part in score.get("tracks", [{}]):
        if not isinstance(part, dict) or not isinstance(
            part.get("events", score.get("events")), list
        ):
            raise ValueError("Cada pista precisa de eventos")
        if part.get("bpm", bpm) != bpm or part.get("a4", a4) != a4:
            raise ValueError("Use BPM e Lá4 comuns às pistas")
        o = {**score, **part}
        valid(o.get("sustain", 1), 0.6, 1.5, "Sustentação")
        L = layout(o)
        o.setdefault("root", MODELS.get(o.get("model", "c17"), {}).get("root", "C"))
        if "scale" in o or o.get("strict"):
            pitches(o)
        voice = o.get(
            "voice", MODELS.get(o.get("model", "c17"), {}).get("voice", "placa")
        )
        if voice not in VOICES:
            raise ValueError("Timbre inválido " + voice)
        E = events(o, L)
        for t, g in groupby(E, key=lambda e: e[0]):
            hits = [e[1] for e in g]
            if len(set(hits)) < len(hits):
                raise ValueError(f"Lâmina repetida no tempo {t}")
            if len(hits) > 2:
                print(
                    f"Aviso no tempo {t} • {len(hits)} ataques. Considere glissando ou arpejo.",
                    file=sys.stderr,
                )
        if E[-1][0] * 60 / bpm + 8.6 > 1800:
            raise ValueError("Duração maior que 30 minutos")
        tracks.append(
            (
                L,
                E,
                voice,
                valid(o.get("gain", 1), 0, 4, "ganho"),
                valid(o.get("pan", 0), -1, 1, "pan"),
            )
        )
    if not tracks:
        raise ValueError("Sem pistas")
    return bpm, a4, tracks


def make_midi(dst, bpm, a4, tracks):
    import mido

    mid = mido.MidiFile(ticks_per_beat=960)
    meta = mido.MidiTrack()
    mid.tracks.append(meta)
    meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm)))
    channels = [i for i in range(16) if i != 9]
    for L, E, voice, gain, pan in tracks:
        tr = mido.MidiTrack()
        mid.tracks.append(tr)
        tr.append(mido.MetaMessage("track_name", name=voice))
        msg = []
        used = {}
        end = {}
        for t, a, v, s, g in reversed(E):
            n, c, _ = L[a]
            bend = round((12 * math.log2(a4 / 440) + c / 100) * 4096)
            if not -8192 <= bend <= 8191:
                raise ValueError("Desvio MIDI maior que ±2 semitons")
            if bend not in used:
                if not channels:
                    raise ValueError(
                        "Mais de 15 canais MIDI com afinações independentes"
                    )
                ch = channels.pop(0)
                used[bend] = ch
                tr.append(mido.Message("program_change", channel=ch, program=108))
                tr.append(mido.Message("pitchwheel", channel=ch, pitch=bend))
            ch = used[bend]
            start = round(t * 960)
            stop = min(
                end.get((ch, n), 10**10),
                start
                + max(1, round(960 * (g if g else (0.13 if s == "mute" else 1.6)))),
            )
            if stop <= start:
                raise ValueError("Duas teclas MIDI iguais no mesmo instante e canal")
            end[ch, n] = start
            msg.extend(
                [
                    (
                        start,
                        1,
                        mido.Message(
                            "note_on",
                            channel=ch,
                            note=n,
                            velocity=max(1, min(127, round(120 * v * gain))),
                        ),
                    ),
                    (stop, 0, mido.Message("note_off", channel=ch, note=n, velocity=0)),
                ]
            )
        prev = 0
        for t, _, m in sorted(msg, key=lambda x: x[:2]):
            tr.append(m.copy(time=t - prev))
            prev = t
    mid.save(str(dst))


def render(score, dst, formats):
    import numpy as np
    import soundfile as sf

    bpm, a4, tracks = prepare(score)
    unit = 60 / bpm
    sr = 44100
    dur = max(E[-1][0] for L, E, *_ in tracks) * unit + 8.6
    valid(dur, 0, 1800, "duração em segundos")
    room = valid(score.get("room", 0.23), 0, 1, "sala")
    base = Path(dst)
    base.parent.mkdir(parents=True, exist_ok=True)
    path = lambda ext: str(base) + "." + ext
    if "mid" in formats:
        make_midi(path("mid"), bpm, a4, tracks)
    mix = np.zeros((math.ceil(dur * sr), 2), np.float32)
    rng = np.random.default_rng(score.get("seed", 17))
    rows = []
    stems = []
    last = 0
    for i, (L, E, voice, gain, pan) in enumerate(tracks, 1):
        cfg = {**score, **score.get("tracks", [{}])[i - 1]}
        tonic = cfg.get(
            "root", MODELS.get(cfg.get("model", "c17"), {}).get("root", "C")
        )
        out = np.zeros_like(mix)
        upcoming = {}
        for t, a, v, s, g in reversed(E):
            n, c, x = L[a]
            f = hz(n, a4, c)
            start = round(t * unit * sr)
            gate = min(g * unit if g else 10, upcoming.get(a, 1e9) - t * unit)
            upcoming[a] = t * unit
            wave = pluck(f, v, voice, s, sr, rng, gate, cfg.get("sustain", 1))
            k = start + len(wave)
            last = max(k, last)
            angle = (1 + np.clip(pan + 0.46 * x, -1, 1)) * math.pi / 4
            out[start:k] += stereo(wave, sr, voice, f) * (
                gain * np.array([math.cos(angle), math.sin(angle)])
            )
            rows.append(
                (
                    round(t, 6),
                    i,
                    round(t * unit, 5),
                    a,
                    note(n),
                    PT[n % 12] + str(n // 12 - 1),
                    degree(n, tonic),
                    round(f, 3),
                    s,
                    v,
                )
            )
        if room:
            for dt, level in [
                (0.041, 0.44),
                (0.068, 0.37),
                (0.117, 0.24),
                (0.179, 0.16),
                (0.247, 0.11),
            ]:
                delay = round(sr * dt)
                out[delay:] += room * level * out[:-delay, ::-1]
        mix += out
        if "stems" in formats:
            stems.append(out)
    stop = min(last + int(sr * 0.52), len(mix))
    peak = max(float(abs(x).max()) for x in [mix] + stems)
    if not peak:
        raise ValueError("Saída silenciosa")
    for i, wav in enumerate([mix] + stems):
        w = wav[:stop] * (0.84 / peak)
        if i:
            sf.write(path(f"{i:02}.wav"), w, sr, subtype="PCM_24")
        else:
            if "wav" in formats:
                sf.write(path("wav"), w, sr, subtype="PCM_24")
            if "mp3" in formats:
                sf.write(path("mp3"), w, sr)
    if "tabs" in formats:
        with open(path("csv"), "w", encoding="utf-8-sig", newline="") as f:
            wr = csv.writer(f, delimiter=";")
            wr.writerow(
                "Tempo Pista Segundos Lâmina Nota Solfejo Grau Hz Toque Força".split()
            )
            wr.writerows(sorted(rows))
    print(f"{len(rows)} toques · {stop / sr:.2f} s · {base}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    import groups
    import partners

    k = sys.modules[__name__]
    p.add_argument("score", nargs="?")
    p.add_argument("-o", "--out", default="kalimba")
    choice = p.add_mutually_exclusive_group()
    choice.add_argument("--score", dest="src")
    choice.add_argument("--duo", nargs=2, metavar="MODELO:TIMBRE")
    choice.add_argument("--trio", nargs=3, metavar="MODELO:TIMBRE")
    choice.add_argument("--demo", action="store_true")
    choice.add_argument("--companions", action="store_true")
    choice.add_argument("--inspect", action="store_true")
    choice.add_argument("--tables", action="store_true")
    p.add_argument("--bpm", type=float, help="BPM da sessão ou do exemplo")
    p.add_argument("--mp3", action="store_true")
    p.add_argument("--stems", action="store_true")
    p.add_argument("--composer-dir", action="append", default=[], metavar="NAME=PATH")
    p.add_argument("--formats", default="wav,mp3,mid,tabs")
    for flag in (
        "models",
        "scales",
        "voices",
        "check",
        "chords",
        "bank",
        "layout",
        "all-scales",
    ):
        p.add_argument("--" + flag, action="store_true")
    p.add_argument("--sustain", type=float, help="Duração após a pinçada, de 0.6 a 1.5")
    p.add_argument(
        "--voice", choices=list(VOICES), help="Timbre da renderização ou do banco"
    )
    p.add_argument("--model", default="c17")
    p.add_argument("--root")
    p.add_argument("--scale")
    p.add_argument("--chord")
    p.add_argument("--a4", type=float)
    p.add_argument("--transpose", type=int, default=0)
    a = p.parse_args()
    tuning_override = a.a4
    if a.a4 is None:
        a.a4 = 440
    if a.score and any(
        [a.src, a.duo, a.trio, a.demo, a.inspect, a.tables, a.companions]
    ):
        p.error("Selecione uma fonte por vez")
    if a.companions:
        print(
            json.dumps(partners.locations(a.composer_dir), indent=2, ensure_ascii=False)
        )
        return
    if a.tables:
        return groups.tables(k, a.out)
    if a.inspect:
        valid(a.a4, 390, 490, "Lá4")
        print(
            json.dumps(
                groups.describe(k, a.model, a.voice, a.a4, a.transpose),
                indent=2,
                ensure_ascii=False,
            )
        )
        return
    if a.models:
        for k, v in MODELS.items():
            print(k, v["name"], sum(map(len, v["rows"])), v["source"])
        return
    if a.voices:
        for k, v in VOICES.items():
            print(k, v[0])
        return
    if a.scales:
        for k, v in SCALES.items():
            print(k, ",".join(map(str, v)))
        return
    if a.all_scales:
        for mask in range(2048):
            print(",".join(map(str, [0] + [i + 1 for i in range(11) if mask >> i & 1])))
        return
    a.score = a.score or a.src
    players = a.duo or a.trio
    if a.demo:
        a.score = BASE / "assets/trio.json"
    if a.score or players:
        if players:
            score = groups.starter(
                k,
                players,
                96 if a.bpm is None else a.bpm,
                a.a4,
                a.root or "C",
                a.scale or "maior",
            )
        else:
            score = json.loads(Path(a.score).read_text(encoding="utf-8-sig"))
        if tuning_override is not None:
            score["a4"] = tuning_override
        if a.bpm is not None:
            score["bpm"] = a.bpm
        if a.sustain is not None:
            score["sustain"] = a.sustain
            for track in score.get("tracks", []):
                track["sustain"] = a.sustain
        if a.voice:
            score["voice"] = a.voice
            for track in score.get("tracks", []):
                track["voice"] = a.voice
        if not isinstance(score, dict):
            raise ValueError("Esperado objeto JSON")
        if a.check:
            for L, E, voice, *_ in prepare(score)[2]:
                print(voice, "·", len(L), "lâminas ·", len(E), "toques")
            for name, *_ in partners.plan(score, a.composer_dir):
                print("Parceiro localizado", name)
            return
        formats = set(a.formats.split(","))
        if a.stems:
            formats.add("stems")
        if a.mp3:
            formats.add("mp3")
        if formats - {"wav", "mp3", "mid", "tabs", "stems"}:
            raise ValueError("Use wav,mp3,mid,tabs,stems")
        prepare(score)
        if "ensemble" in score and not isinstance(score["ensemble"], dict):
            raise ValueError("ensemble deve ser objeto")
        if score.get("ensemble"):
            partners.mix(k, score, a.out, formats, a.composer_dir)
        else:
            render(score, a.out, formats)
        if (players or a.demo) and (
            not a.score
            or Path(a.score).resolve() != Path(str(a.out) + ".json").resolve()
        ):
            groups.save(str(a.out) + ".json", score)
        return
    L = layout(vars(a))
    valid(a.a4, 390, 490, "Lá4")
    if a.model not in MODELS:
        raise ValueError(a.model)
    if a.scale:
        pcs = pitches(dict(root=a.root or MODELS[a.model]["root"], scale=a.scale))
        print("Escala", *[N[i] for i in pcs])
        print(
            "Ausentes",
            *[N[i] for i in pcs if not any(n % 12 == i for n, c, x in L.values())],
        )
        L = {k: v for k, v in L.items() if v[0] % 12 in pcs}
    if a.chords or a.chord:
        for sym in [a.chord] if a.chord else [r + s for r in N for s in CAT["chords"]]:
            try:
                keys = chord(sym, L)
            except ValueError:
                if a.chord:
                    raise
                continue
            print(sym, *[f"@{k}={note(L[k][0])}" for k in keys])
        return
    if a.bank:
        import numpy as np
        import soundfile as sf

        folder = Path(a.out)
        folder.mkdir(exist_ok=True, parents=True)
        rng = np.random.default_rng(7)
        for k, (n, c, x) in L.items():
            w = pluck(
                hz(n, a.a4, c),
                0.65,
                a.voice or MODELS[a.model]["voice"],
                "open",
                44100,
                rng,
                sustain=1 if a.sustain is None else a.sustain,
            )
            w = stereo(w, 44100, a.voice or MODELS[a.model]["voice"], hz(n, a.a4, c))
            sf.write(
                folder / f"{k}-{note(n)}.wav",
                w * (0.82 / max(1e-6, float(abs(w).max()))),
                44100,
                subtype="PCM_24",
            )
        return
    for k, (n, c, x) in L.items():
        print(
            "@" + k,
            note(n),
            PT[n % 12] + str(n // 12 - 1),
            "grau",
            degree(n, a.root or MODELS[a.model]["root"]),
            n,
            f"{hz(n, a.a4, c):.2f} Hz",
        )


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, AttributeError) as e:
        sys.exit("Kalimba • " + str(e))
