# Kalimba duos, trios and other Composer instruments

Use any combination of the 57 layouts and 11 voices. Models and timbres can repeat. Each musician owns the addresses on that instrument. A second player's C4 can ring while the first player repeats C4.

```sh
python scripts/kalimba.py --duo sansula9:membrana c21:grave --root A --scale menor --a4 432 --bpm 88 --stems -o output/duo
python scripts/kalimba.py --trio quenia tanzania acustica --stems -o output/trio
python scripts/kalimba.py --trio hb7:placa c21:quenia x37:feltro --root C --scale 0,2,4,7,9 --stems -o output/wood
python scripts/check_ensemble.py output/wood
```

A token can be `model:voice`, a model using its default voice or a voice using c17. These commands adapt an eight-beat starter to the selected instruments. The first part sings, the second supports the low register and the third answers above. Candidate pitches are filtered by scale and ranked by register, pitch class and repetition. A very sparse map may repeat notes. If no allowed tine exists, choose another map, tuning or musical solution with the user. Review each attack before giving fingering advice.

For a new cue, write original material directly in [tracks](score.md). Try the second player at 70–85% of the lead and place parts modestly left and right. An additional high voice can enter only in the second phrase. To sound a chord with three players, write one event with the same beat in each track. For unison write the same note only if all three maps have it. Check the endings of all stems.

## Other libraries are available

Run `python scripts/kalimba.py --companions`. Read each chosen partner's own SKILL.md and score examples to select valid patches, gestures, register and supported timing. A null entry means no installation was found. Use `--composer-dir omnichord=/trusted/path` for a trusted standalone skill or repository. Repeat for other partners. The search also checks sibling skills, user-level Codex, Claude and agent skills, and the corresponding Pedbip plugin caches. Score files cannot set executable paths.

| Partner ID | Use in the arrangement | Native detail to verify |
|---|---|---|
| `omnichord` | Held harmony or a delayed strum | Model, panel limits, chord, sweep indices and span. See [an original example](../assets/omnichord.json). |
| `handpan` | Low anchors and metallic replies | Instrument tuning, field index, gesture and bar length. |
| `stylophone` | Short lead answers or synth bass | Register, pitch slides and native track type. |
| `liven-ambient` | A slow pad under separated plucks | Layer patch, first step and step duration. |
| `kaossilator` | A gesture between phrases | Program, key, scale, gate and XY motion. |
| `chiptune` | Staccato counterpoint | Patch ID, bar count, bends and Node.js runtime. |
| `handmusic` | A quiet body-percussion pulse | Instrument IDs and repeated bars. |
| `seaboard` | Expressive sustained melody | Tone, per-note MPE curves and pitch range. |
| `theremin` | Continuous transitions above the kalimba | Phrase pitch, breath, vibrato and amplitude curves. |
| `otamatone` | A contrasting vocal response | Native model, mouth positions, register and tone. |

## Mixed session

Place a partner at `ensemble.<id>` in the same JSON as the kalimba events or tracks. The partner object accepts `score` (required native JSON), `start` (offset in quarter notes, default 0) and `gain` (greater than 0 and up to 4, default 0.65). Use each ID once. Write multiple guest parts inside its native score when supported.

```json
{
  "bpm": 96, "model": "c17", "voice": "quenia",
  "events": [[0,"E4"], [1,"G4"], [2,"C5"]],
  "ensemble": {
    "omnichord": {
      "start": 0.5, "gain": 0.45,
      "score": {"model":"om84","mode":"manual","output":"line",
                "bars":[{"chord":"C","sweeps":[[0,0,4,0.55,0.6]]}]}
    }
  }
}
```

Install the chosen engine's native dependencies in the same Python environment. Chiptune uses Node.js 18+. For each part, set a consistent key, meter, quarter-note BPM, pitch reference and end. Only BPM is filled into guest scores automatically. Partners may have their own ranges or tuning limits. Use a constant clock, unit speed and no nested ensembles. Native timing automation and independent meters need separate planning. `--check` verifies partner availability and wrapper fields. A real render checks the native score.

Each selected engine runs offline in a separate process. The mixer converts native audio to stereo 44.1 kHz, offsets each part, preserves tails and applies a common peak adjustment. Kalimba stems end in `.01.wav`, `.02.wav` and so on. Partner stems have the ID as suffix. The manifest records frame offsets and the final mix gain. The CSV describes the kalimbas. Guest MIDI notes and controllers use distinct MIDI ports to preserve channel independence. A player that ignores port metadata can merge channels. Use the WAV as the sound reference.

```sh
python scripts/kalimba.py --score assets/omnichord.json --out output/rain --stems
python scripts/check_ensemble.py output/rain --score assets/omnichord.json
```

Keep the combined JSON and any credits required by the chosen libraries. Report a missing partner clearly and retain the editable part. Avoid substituting another engine or adding unrequested players to a named group.
