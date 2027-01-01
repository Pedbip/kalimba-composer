"""Fixed Composer entry points. Only the caller can select an executable location."""

import math
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

PLAYERS = {
    "omnichord": "omni.py",
    "handpan": "handpan.py",
    "stylophone": "stylo.py",
    "seaboard": "seaboard.py",
    "handmusic": "handmusic.py",
    "theremin": "theremin.py",
    "liven-ambient": "liven.py",
    "kaossilator": "kaossilator.py",
    "chiptune": "chip.cjs",
    "otamatone": "otamatone.py",
}


def locations(overrides=()):
    roots = {}
    for opt in overrides:
        name, sep, path = opt.partition("=")
        if not sep or not path or name not in PLAYERS or name in roots:
            raise ValueError("Use --composer-dir nome=pasta uma vez por parceiro")
        roots[name] = Path(path).expanduser().resolve()

    def candidates(name):
        slug = name + "-composer"
        if name in roots:
            yield roots[name]
            yield roots[name] / "skills" / slug
            return
        yield Path(__file__).resolve().parents[2] / slug
        for var, home in [("CODEX_HOME", ".codex"), ("CLAUDE_CONFIG_DIR", ".claude")]:
            base = Path(os.getenv(var, Path.home() / home))
            yield base / "skills" / slug
            market = "pedbip-" + ("liven" if name == "liven-ambient" else name)
            cache = base / "plugins/cache" / market / slug
            if cache.is_dir():
                for v in sorted(
                    cache.iterdir(), key=lambda x: x.stat().st_mtime, reverse=True
                ):
                    yield v / "skills" / slug
        yield Path.home() / ".agents/skills" / slug

    return {
        name: next(
            (
                str(p.resolve())
                for p in candidates(name)
                if (p / "scripts" / entry).is_file() and (p / "SKILL.md").is_file()
            ),
            None,
        )
        for name, entry in PLAYERS.items()
    }


def plan(score, overrides):
    data = score.get("ensemble", {})
    if not isinstance(data, dict):
        raise ValueError("ensemble deve ser um objeto de parceiros")
    bpm = score.get("bpm", 88)
    paths = locations(overrides) if data else {}
    for name, part in data.items():
        if (
            name not in PLAYERS
            or not isinstance(part, dict)
            or set(part) - {"score", "gain", "start"}
        ):
            raise ValueError(f"Parceiro inválido {name}. Use nome, score, gain e start")
        if not paths[name]:
            raise ValueError(
                f"Instale {name}-composer ou use --composer-dir {name}=pasta"
            )
        native = part.get("score")
        if not isinstance(native, dict) or not native:
            raise ValueError(f"Forneça a partitura nativa de {name}")
        if (
            native.get("bpm", bpm) != bpm
            or native.get("tempoMap")
            or native.get("speed", 1) != 1
            or "ensemble" in native
        ):
            raise ValueError("Use BPM comum, sem tempoMap ou ensemble aninhado")
        bars = native.get("bars")
        if isinstance(bars, list) and any(
            isinstance(b, dict)
            and (b.get("bpm", bpm) != bpm or b.get("endBpm", bpm) != bpm)
            for b in bars
        ):
            raise ValueError("Mudanças de andamento exigem renderizações separadas")
        gain, start = part.get("gain", 0.65), part.get("start", 0)
        if not 0 <= start * 60 / bpm <= 1800 or not 0 < gain <= 4:
            raise ValueError("Confira start em tempos e gain de 0 a 4")
        yield (
            name,
            Path(paths[name]) / "scripts" / PLAYERS[name],
            dict(native, bpm=bpm),
            gain,
            start,
        )


def invoke(name, script, data, folder):
    from groups import save

    source = folder / (name + "-source.json")
    save(source, data)
    dest = folder / name
    if name == "chiptune":
        node = shutil.which("node")
        if not node:
            raise ValueError("Chiptune precisa de Node.js")
        cmd = [node, script, "render", source, dest]
        wav, mid = dest / "mix.wav", dest / "notas.mid"
    else:
        cmd = [sys.executable, "-B", script, "--score", source, "--out", dest]
        wav, mid = dest.with_suffix(".wav"), dest.with_suffix(".mid")
    result = subprocess.run(
        cmd,
        cwd=folder,
        capture_output=True,
        encoding="utf8",
        errors="replace",
        env=dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1"),
    )
    if result.returncode or not wav.is_file() or not mid.is_file():
        raise ValueError(
            name
            + " falhou. Confira as dependências e a partitura.\n"
            + (result.stdout + result.stderr)[-1200:]
        )
    return wav, mid


def join_midi(local, guests, path, bpm):
    """Keep native channels on distinct ports, and preserve elapsed event times."""
    import mido

    m = mido.MidiFile(local)
    port = 1
    for name, mid, offset in guests:
        src = mido.MidiFile(mid)
        ports = {}
        for track in src.tracks:
            new = mido.MidiTrack()
            new.append(mido.MetaMessage("track_name", name=name))
            tick = last = 0
            selected = None
            used = None
            for msg in track:
                tick += msg.time
                if msg.type == "midi_port":
                    selected = msg.port
                if (
                    msg.type == "set_tempo"
                    and abs(mido.tempo2bpm(msg.tempo) - bpm) > 0.01
                ):
                    raise ValueError(name + " usa andamento diferente do BPM da sessão")
                if msg.is_meta or msg.type == "sysex":
                    continue
                if selected not in ports:
                    if port > 127:
                        raise ValueError("Limite de portas MIDI")
                    ports[selected] = port
                    port += 1
                dest = round((offset + tick / src.ticks_per_beat) * m.ticks_per_beat)
                if used != ports[selected]:
                    used = ports[selected]
                    new.append(
                        mido.MetaMessage("midi_port", port=used, time=dest - last)
                    )
                    last = dest
                new.append(msg.copy(time=dest - last))
                last = dest
            if len(new) > 1:
                m.tracks.append(new)
    m.save(path)


def mix(k, score, out, formats, overrides):
    import numpy as np
    import soundfile as sf
    from groups import save
    from scipy.signal import resample_poly

    bpm, _, tracks = k.prepare(score)
    jobs = list(plan(score, overrides))
    out = Path(out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    def dest(suffix):
        return Path(str(out) + "." + suffix)

    with TemporaryDirectory() as temp:
        folder = Path(temp).resolve()
        local = folder / "local"
        k.render(
            {key: val for key, val in score.items() if key != "ensemble"},
            local,
            {"wav", "tabs", "stems"} | ({"mid"} if "mid" in formats else set()),
        )
        layers = []
        for i, track in enumerate(tracks, 1):
            layers.append((f"{i:02}", folder / f"local.{i:02}.wav", 0.0, 1.0, track[2]))
        midi = []
        for name, script, data, gain, start in jobs:
            wav, mid = invoke(name, script, data, folder)
            layers.append((name, wav, start, gain, name))
            midi.append((name, mid, start))
        sr = 44100
        frames = max(
            round(start * 60 / bpm * sr) + math.ceil(sf.info(wav).duration * sr)
            for _, wav, start, _, _ in layers
        )
        if frames > 1800 * sr:
            raise ValueError("Sessão maior que 30 minutos")

        def read(wav, start, gain):
            x, rate = sf.read(wav, always_2d=True, dtype="float32")
            if x.shape[1] == 1:
                x = np.repeat(x, 2, axis=1)
            if rate != sr:
                x = resample_poly(x, sr, rate, axis=0)
            if x.shape[1] != 2 or not np.isfinite(x).all():
                raise ValueError(f"Áudio inválido em {wav.name}")
            off = round(start * 60 / bpm * sr)
            return off, x[: frames - off] * gain

        total = np.zeros((frames, 2), dtype="float32")
        peak = 0.0
        manifest = []
        for key, wav, start, gain, voice in layers:
            off, sound = read(wav, start, gain)
            total[off : off + len(sound)] += sound
            peak = max(peak, float(abs(sound).max()))
            manifest.append(
                dict(
                    id=key,
                    voice=voice,
                    startBeat=start,
                    startFrame=off,
                    frames=len(sound),
                    gain=gain,
                )
            )
        trim = 0.82 / max(peak, float(abs(total).max()), 1e-8)
        if "mid" in formats:
            join_midi(local.with_suffix(".mid"), midi, dest("mid"), bpm)
        if "tabs" in formats:
            shutil.copyfile(local.with_suffix(".csv"), dest("csv"))
        if "wav" in formats:
            sf.write(dest("wav"), total * trim, sr, subtype="PCM_24")
        if "mp3" in formats:
            sf.write(dest("mp3"), total * trim, sr)
        if "stems" in formats:
            for key, wav, start, gain, _ in layers:
                stem = np.zeros_like(total)
                off, sound = read(wav, start, gain)
                stem[off : off + len(sound)] = sound * trim
                sf.write(dest(key + ".wav"), stem, sr, subtype="PCM_24")
        save(
            dest("manifest.json"),
            dict(bpm=bpm, sampleRate=sr, frames=frames, trim=trim, parts=manifest),
        )
        print(f"{len(layers)} pistas · {frames / sr:.2f} s · {out}")
