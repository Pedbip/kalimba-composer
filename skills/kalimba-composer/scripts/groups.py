"""Playable starters and inspectable tables for the instrument catalog."""

import csv
import json
from pathlib import Path


def player(k, token):
    model, _, voice = token.partition(":")
    if model in k.VOICES and not voice:
        voice, model = model, "c17"
    if model not in k.MODELS or (voice and voice not in k.VOICES):
        raise ValueError(f"Use modelo:timbre, modelo ou timbre. Recebido {token}")
    return model, voice or k.MODELS[model]["voice"]


# Beat, desired semitones relative to C4, touch, gesture. Resolve against each map.
PATTERNS = [
    [
        (0, 4, 0.64, "soft"),
        (0.5, 7, 0.67, "open"),
        (1, 12, 0.77, "open"),
        (1.75, 9, 0.52, "soft"),
        (2.5, 7, 0.6, "nail"),
        (4, 9, 0.72, "open"),
        (4.5, 12, 0.6, "soft"),
        (5.25, 7, 0.63, "open"),
        (6, 4, 0.52, "soft"),
        (7, 0, 0.65, "open"),
    ],
    [
        (0, -12, 0.63, "open"),
        (1.5, -5, 0.51, "soft"),
        (2, -3, 0.60, "open"),
        (3.5, 4, 0.44, "mute"),
        (4, -7, 0.61, "open"),
        (5.5, -3, 0.55, "soft"),
        (6, -5, 0.58, "open"),
        (7, -12, 0.55, "soft"),
    ],
    [
        (1.5, 16, 0.44, "soft"),
        (2, 19, 0.55, "open"),
        (3, 16, 0.51, "open"),
        (3.5, 14, 0.44, "soft"),
        (4.75, 12, 0.55, "open"),
        (5.5, 16, 0.48, "soft"),
        (6.5, 14, 0.52, "open"),
        (7, 12, 0.47, "soft"),
    ],
]


def starter(k, players, bpm=96, a4=440, tonic="C", scale="maior"):
    if len(players) not in (2, 3):
        raise ValueError("Escolha duas ou três kalimbas")
    root = k.root(tonic)
    degrees = k.scale(scale)
    score = dict(
        title="Roda de folhas",
        bpm=bpm,
        a4=a4,
        room=0.12,
        seed=31,
        root=tonic,
        scale=scale,
        tracks=[],
    )
    for i, token in enumerate(players):
        model, voice = player(k, token)
        layout = k.layout({"model": model})
        allowed = [
            (a, n) for a, (n, _, _) in layout.items() if (n - root) % 12 in degrees
        ]
        if not allowed:
            raise ValueError(
                f"{model} não tem notas na escala. Troque a escala ou a afinação."
            )
        positions = sorted(allowed, key=lambda p: p[1])
        events = []
        for t, interval, velocity, stroke in PATTERNS[i]:
            target = 60 + (root + 6) % 12 - 6 + interval

            def cost(pair, target=target, events=events):
                n = pair[1]
                distance = abs((n - target + 6) % 12 - 6)
                repeated = bool(events and events[-1][1] == "@" + pair[0])
                return abs(n - target) * 0.42 + 2.5 * distance + 5 * repeated

            addr, _ = min(positions, key=cost)
            events.append([t, "@" + addr, velocity, stroke])
        pan = [-0.32, 0.32] if len(players) == 2 else [0, -0.48, 0.48]
        score["tracks"].append(
            dict(
                name=["Canto", "Base", "Resposta"][i],
                model=model,
                voice=voice,
                strict=True,
                gain=[1, 0.81, 0.76][i],
                pan=pan[i],
                events=events,
            )
        )
    return score


def describe(k, key, voice=None, a4=440, transpose=0):
    from acoustics import COLORS, PROFILES

    if key not in k.MODELS:
        raise ValueError("Modelo desconhecido " + key)
    model = k.MODELS[key]
    voice = voice or model["voice"]
    tag, life, metal, noise, body = COLORS[voice]
    notes = k.layout(dict(model=key, transpose=transpose))
    measured = PROFILES[tag]
    return dict(
        model=key,
        name=model["name"],
        source=model["source"],
        tonic=k.N[(k.root(model["root"]) + transpose) % 12],
        voice=voice,
        profile=tag,
        measuredHz=[measured[0]["hz"], measured[-1]["hz"]],
        factors=dict(duration=life, metal=metal, noise=noise, body=body),
        a4=a4,
        keys={
            a: dict(note=k.note(n), midi=n, hz=round(k.hz(n, a4, c), 5))
            for a, (n, c, _) in notes.items()
        },
        playableChords=[
            r + s for r in k.N for s in k.CAT["chords"] if playable(k, r + s, notes)
        ],
    )


def playable(k, symbol, layout):
    try:
        k.chord(symbol, layout)
        return True
    except ValueError:
        return False


def tables(k, out):
    from acoustics import ART, COLORS, PROFILES

    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)

    def table(name, headers, lines):
        with (out / (name + ".csv")).open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f, delimiter=";", lineterminator="\n")
            writer.writerow(headers)
            writer.writerows(lines)

    table(
        "frequencies",
        ["MIDI", "Note", "Solfejo", "Hz_432", "Hz_440", "Hz_442"],
        (
            [
                n,
                k.note(n),
                k.PT[n % 12] + str(n // 12 - 1),
                *[round(k.hz(n, a), 5) for a in [432, 440, 442]],
            ]
            for n in range(128)
        ),
    )
    table(
        "voices",
        [
            "ID",
            "Label",
            "Profile",
            "Duration",
            "Metal",
            "Noise",
            "Body",
            "Low_Hz",
            "High_Hz",
        ],
        (
            [
                v,
                k.VOICES[v][0],
                tag,
                *values,
                PROFILES[tag][0]["hz"],
                PROFILES[tag][-1]["hz"],
            ]
            for v, (tag, *values) in COLORS.items()
        ),
    )
    table(
        "profiles",
        [
            "Profile",
            "Hz",
            "Modes",
            "Noise_bands",
            "Stereo_r",
            "Contact_Hz",
            "Min_cents",
            "Max_cents",
        ],
        (
            [
                tag,
                p["hz"],
                len(p["modes"]),
                len(p["noise"]),
                p["corr"],
                p["brightness"],
                min(p["drift"]),
                max(p["drift"]),
            ]
            for tag, group in PROFILES.items()
            for p in group
        ),
    )
    table(
        "scales",
        ["Root", "Scale", "Semitones", "Pitch_classes"],
        (
            [
                r,
                name,
                ",".join(map(str, ints)),
                " ".join(k.N[(i + n) % 12] for n in ints),
            ]
            for i, r in enumerate(k.N)
            for name, ints in k.SCALES.items()
        ),
    )
    layouts = {name: k.layout(dict(model=name)) for name in k.MODELS}
    table(
        "models",
        [
            "ID",
            "Name",
            "Source",
            "Root",
            "Default_voice",
            "Tines",
            "Low",
            "High",
            "Pitch_classes",
        ],
        (
            [
                key,
                m["name"],
                m["source"],
                m["root"],
                m["voice"],
                len(L),
                k.note(min(L.values())[0]),
                k.note(max(L.values())[0]),
                " ".join(k.N[n] for n in sorted({x[0] % 12 for x in L.values()})),
            ]
            for key, L in layouts.items()
            for m in [k.MODELS[key]]
        ),
    )
    table(
        "chords",
        ["Model", "Chord", "Keys", "Notes"],
        (
            [key, r + s, " ".join(notes), " ".join(k.note(L[a][0]) for a in notes)]
            for key, L in layouts.items()
            for r in k.N
            for s in k.CAT["chords"]
            if playable(k, r + s, L)
            for notes in [k.chord(r + s, L)]
        ),
    )
    table("articulations", ["Stroke", "Contact_factor"], ART.items())
    print("Tabelas em", out)


def save(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf8",
    )
