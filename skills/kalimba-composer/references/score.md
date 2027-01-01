# Editable performance score

Use UTF-8 JSON. [Pingos](../assets/pingos.json) is a solo, [Entre galhos](../assets/entre.json) is a two-player example and [Roda de folhas](../assets/trio.json) is a three-player example. [Português](partitura.md) covers the same core format.

```json
{
  "bpm": 96, "a4": 440, "root": "C", "scale": "maior", "strict": true,
  "room": 0.1, "seed": 17,
  "tracks": [
    {"model":"c17","voice":"quenia","gain":1,"pan":-0.25,
     "events":[[0,"@A9",0.68,"soft"],[0.5,"E4"],[1,"G4",0.7,"open",0.8]]},
    {"model":"c21","voice":"tanzania","gain":0.72,"pan":0.25,
     "events":[[0,"G3",0.6,"mute"],[1,{"chord":"Am7/C"},0.52,"open",null,0.15]]}
  ]
}
```

## Fields

- Put `events` at the root for a solo. For multiple players use a nonempty `tracks` array and write events per track. The renderer overlays each track on the global settings. Replacing a nested field replaces the whole field. Use one fixed `bpm` (20–360, default 88), `a4` (390–490 Hz, default 440), `seed` (nonnegative integer, default 17) and `room` (0–1, default 0.23) for the kalimba session.
- Choose `model` (default c17), `voice` (defaults to that map's voice), `gain` (0–4), `pan` (−1 left to 1 right), `sustain` (0.6–1.5, natural 1). Name tracks for readers with `name`. Track numbers identify files and tablature.
- Set `root`, `scale` (catalog name or interval list such as [0,2,4,7,9]) and `strict`. Use `rows` for one to 26 rows of custom notes, `transpose` for an integer map shift, and e.g. `"cents":{"A9":-8}` for a per-address offset of −100 to +100 cents. See [pitch and map rules](playing.md).
- An event is `[beat, note, force, stroke, gate, spacing]`. Only beat and note are required. Beat counts quarter notes from zero, including fractional beats. Use `[1.5,"C4"]` for a C4 after 1½ beats. A note can be a pitch, MIDI integer, address, list or `{"chord":"Cmaj7"}`. A gap between attacks leaves the preceding note free to ring.
- Force is 0.01–1, default 0.76. Stroke defaults to `open`. See [gestures](voices.md). Gate in beats limits ringing or use null for a natural tail. Spacing in beats separates successive notes in a list or chord, default 0. No repeated physical key at the same instant on one track. Use rolling or another track when necessary.
- The optional [ensemble object](ensemble.md) runs other installed synthesizers. The web panel edits only its own panel JSON, containing a grid per part. Use scripted JSON for external engines, sub-grid beats, gestures, explicit gates and custom detuning.

## Timing and export

Seconds = beat × 60 / BPM. At 96 BPM, 16 quarter notes take 10 seconds before the final release. For a 3/4 bar advance 3 beats. For 6/8 count dotted-quarter accents at 0 and 1.5 and advance 3. Change tempo by splitting the cue into sections outside this fixed-clock engine. Include the release and 0.52 s of ending allowance in measured deliverables. Check the rendered duration, especially after rests. The maximum render budget is 30 minutes including reserved tail space.

Use `--check` for note and configuration checks, then export. The defaults are WAV stereo 44.1 kHz 24-bit, MP3, standard MIDI and semicolon-delimited CSV. `--formats wav,tabs,stems` selects a subset. `--voice` and `--sustain` override all kalimba tracks. `--stems` adds aligned files with a common gain so that their sum reconstructs the WAV within quantization. Test `python scripts/check_ensemble.py output/name --score score.json` with the complete export.

MIDI uses GM 109 (zero-based program 108), one channel per track and independent bend value, up to 15 melodic channels with ±2 semitones of pitch bend. For simultaneous unisons use separate tracks. Extreme A4 plus cents can exceed the bend range. Export WAV and tabs if that occurs. MIDI represents note timing and an approximate gate. Rendering it on a general synthesizer cannot preserve the calibrated sound, room or all articulations.

The offline panel exports 16-bit stereo WAV, MIDI and tablature. It saves a small project with the model, voice, tuning, grid, sustain and level of each part. Loading a saved panel file restores its editor state. The script consumes the filled tracks and ignores empty panel slots. The editor uses up to three tracks with 8, 16, 32 or 64 eighth-note slots per track. The script can handle additional tracks subject to MIDI and memory limits.
