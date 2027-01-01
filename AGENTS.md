# Composing with Kalimba Composer

For kalimba questions or original music, read [the skill](skills/kalimba-composer/SKILL.md) first. Keep source files in `skills/kalimba-composer`. Copies in agent installation folders are for discovery. The GitHub repository is `Pedbip/kalmiba-composer`. The installed skill is `kalimba-composer`.

## From a request to an arrangement

1. Identify players, key, tuning, meter, tempo, duration, scene changes and space for dialogue. Use sensible defaults where unspecified. Preserve the supplied score on edits. Choose separate roles and registers for each musician.
2. Use `python setup.py` to prepare the local environment. Inspect each layout with `python compose.py --inspect --model c17` and consult [the playing guide](skills/kalimba-composer/references/playing.md) and [voice guide](skills/kalimba-composer/references/voices.md). Check actual tines and hand motion before recommending a passage.
3. Use [the score reference](skills/kalimba-composer/references/score.md). Save original events in an editable JSON under a fresh output prefix. For duets and trios, write one track per kalimba. `--duo` and `--trio` provide audible starter arrangements on any supported combination.
4. You may compose with other Composer libraries. Follow the [ensemble guide](skills/kalimba-composer/references/ensemble.md). Run `python compose.py --companions`. Read the chosen partner's skill and native catalog. Choose instruments that fit the brief. Render the actual guest parts, with one tempo and a common ending. Keep requested solos as solos.
5. Run `python compose.py --score output/cue.json --check`, then `python compose.py --score output/cue.json --out output/cue --stems`. Verify with `python skills/kalimba-composer/scripts/check_ensemble.py output/cue` using the project environment. Include the editable score, measured duration, requested audio, MIDI, tablature and stems. Explain relevant synthesis limitations.

## Maintaining the package

Run `python setup.py --test`. Regenerate lookup tables with `python compose.py --tables --out skills/kalimba-composer/references` after catalog changes. Keep the panel's embedded catalog and acoustics consistent with the script. Check example outputs and both agent manifests before release. Keep recordings, credentials and personal project files out of the source tree. The listening examples are original synthesized performances.
