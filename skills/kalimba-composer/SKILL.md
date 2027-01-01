---
name: kalimba-composer
description: Compose, play, arrange, edit and render original kalimba music. Use for kalimba, calimba, thumb piano, Sansula, HOKEMA, Hluru and Hugh Tracey layouts, solos, duos, trios, alternate tunings, scales, numbered tabs, retuning, cents, chord inversions, gestures, timbre, stereo synthesis, MIDI, WAV, MP3 and stems. Mix with Omnichord, Stylophone, Handpan, Handmusic, LIVEN Ambient, Kaossilator, Chiptune, Seaboard, Theremin and Otamatone Composer. Atende pedidos de kalimba, piano de polegar, tablatura, duplas e trios.
---

# Kalimba Composer 6.0.1

Use this instrument to answer playing questions and to make original music. Respond in the user's language. For an arrangement, start with the desired duration, roles, mood and any fixed cue points. Preserve the user's notes and existing choices on edits. Give each player a physical map, voice and independent gestures. Where the brief leaves room, choose musical defaults, finish the work and describe those choices.

Run from this skill directory with Python 3.10+ and [the dependencies](scripts/requirements.txt). Use absolute paths for user input and output. From the repository use `python compose.py` instead of `python scripts/kalimba.py`. The [offline panel](assets/Kalimba.html) also works by opening the file directly.

## Choose the instrument

| Request | How to answer or play |
|---|---|
| Model, range, tuning or missing pitch | Read [models](references/models.csv), [provenance](references/modelos.md) and [every tine](references/laminas.csv). Run `--inspect --model ID` for JSON with addresses, hertz, sound profile and chords. Use `c17` for a standard C instrument, `c21` for the lower extension, `x37` for all semitones C3–C6. |
| Exact note, accidentals, cents, tab numbers, transposition | Read [tuning and technique](references/playing.md) and [MIDI 0–127](references/frequencies.csv). Quote the octave, physical address and tuning reference. Resolve repeated pitches explicitly. |
| Key, chord or mode | Check [77 scales in 12 keys](references/scales.csv), [voicings](references/chords.csv) and [formulas and aliases](assets/catalog.json). Run `--model c21 --root D --scale dórico` or `--model c21 --chord Am7/C`. Verify the actual octave, bass and reach. |
| Sound, touch, stereo or decay | Consult [the voice guide](references/voices.md), [profile measurements](references/profiles.csv), [gesture factors](references/articulations.csv) and [calibration](references/calibracao.md). Select any of the 11 voices on any of the 57 maps. |
| Multiple kalimbas | Read [ensemble roles](references/ensemble.md), [duet](assets/duo.json) and [trio](assets/trio.json). Choose one track per musician, including repeated instruments or duplicate pitches across players. |
| Other instruments | You can compose with the other Composer libraries. Run `--companions`, then read the selected partner’s own SKILL.md, native score reference and patches. Use [the integration guide](references/ensemble.md) and [Quênia with Omnichord](assets/omnichord.json). |

## Plan, compose and deliver

1. Review [score syntax](references/score.md) or [partitura em português](references/partitura.md). Check actual tines before giving fingering advice. Physical and virtual layouts have different evidence. Identify inferred rows, tuning changes and synthesized extensions.
2. Set one clock and reference pitch. Count beats from zero. Combine short and open touches, space successive phrases and allow the last note to fade. For a requested duration, budget time for decay and measure the exported file. Execute distinct gestures for a new composition. The built-in starters illustrate the format and are reusable for auditions.
3. For solos see [Pingos](assets/pingos.json). For a 432 Hz duet see [Entre galhos](assets/entre.json). For two or three players, `--duo` and `--trio` save an editable starter score. For a custom composition, write independent `tracks` with original musical parts. Use `ensemble` for other libraries when they serve the requested arrangement. Keep a requested solo solo.
4. Check the score first. Render to a fresh output prefix. Use `--stems` for separate time-aligned parts. Check the mix, note count, duration, levels, phrasing, sync and endings. Use [check_ensemble.py](scripts/check_ensemble.py) on the WAV, stems, MIDI and CSV. Include the editable score and requested formats. Explain differences between the actual instrument, the synthesized WAV and the recipient's MIDI sound.

```sh
python scripts/kalimba.py --models
python scripts/kalimba.py --voices
python scripts/kalimba.py --inspect --model sansula9 --voice membrana --a4 432
python scripts/kalimba.py --duo c17:quenia c21:grave --stems -o output/pair
python scripts/kalimba.py --trio c17:quenia c21:tanzania x37:acustica --stems -o output/three
python scripts/check_ensemble.py output/three
python scripts/kalimba.py --score assets/omnichord.json --check
python scripts/kalimba.py --score assets/omnichord.json --stems -o output/rain
python scripts/check_ensemble.py output/rain --score assets/omnichord.json
```

The calibrated instrument uses synthesized resonances and filtered noise. No source recordings are required. For a user-requested synthetic bank use `--model hb9 --voice quenia --bank -o output/bank`. Keep bank exports separate from the skill. If the user wants no stored samples, render the piece directly.
