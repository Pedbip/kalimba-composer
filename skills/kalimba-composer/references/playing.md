# From a requested key to a playable part

## Find a note

1. Identify the model, its factory tuning and the player's reference A4. Inspect [model ranges](models.csv) and the actual [tine table](laminas.csv). Each row runs left to right from the player's viewpoint, starting with A for the bottom row. `@A1` is a physical address. `A1` is a pitch.
2. Read pitch letters, Portuguese solfege or MIDI integers. C4 = Dó4 = 60. D♭4 and C♯4 are the same nominal pitch. The renderer spells output with sharps in letter names and mixed accidentals in solfege. Choose the correct spelling for the requested key when explaining harmony.
3. Read [frequencies](frequencies.csv) or calculate `Hz = A4 × 2^((MIDI − 69 + cents/100)/12)`. For a measured pitch use `1200 × log2(measuredHz/targetHz)` to find the signed cents error. A positive error means sharp. To correct it, lower the pitch by that amount. For physical retuning, a longer freely vibrating segment generally lowers pitch. Verify with a tuner after each small change. Check the maker's instructions for that bridge.
4. Use `--inspect --model c17 --transpose -2 --a4 432` to inspect a virtual retuning. `transpose` shifts the map by integer semitones. An address follows the transposition. A letter or MIDI pitch in the score is the desired final pitch. The JSON root and scale must describe the intended final harmony.
5. A nominal pitch can have several physical addresses. `sansula9` maps both @A1 and @A4 to A4. Choose the address to control which tine is damped and how the hand moves. An address-free pitch selects the first match.

## Pick a map

- `c17` places C4 on @A9, D4 on @A8 and E4 on @A10. For an ascending C-major scale alternate center, left, right, then outward. `c21` adds F3 through B3. `low17` shifts the register lower.
- `x17` through `x61` implement selected virtual chromatic layouts. `x37` runs C3–C6 inclusive. A commercial two-row map can have duplicate notes and gaps. On `hl34c` the presence of C♯ in the pitch-class list does not guarantee C♯4.
- Check the exact HOKEMA and Sansula mappings before selecting a pentatonic or minor line. Match the user's actual layout with `rows` when labels differ. Read [model sources and approximations](modelos.md) for factory information and inferred positions.

## Tonality and notation

Use [the scale table](scales.csv) to look up all 77 named interval patterns in the twelve tonics. `--all-scales` enumerates the 2,048 subsets of the twelve pitch classes that contain degree zero. Some are sparse sets. A traditional tuning may require additional frequency offsets outside this equal-tempered representation.

A scale filters playable notes. `--model c17 --root D --scale maior` reports C♯ and F♯ absent. D Dorian uses natural notes on that map. For D major, consider `d17`, a chromatic map or an explicit retuning with the player's consent. Never silently change the key. `strict:true` checks nominal pitch classes. Cents offsets do not change that classification.

Numbered tabs use major degrees relative to the stated tonic in octave 4. The chromatic sequence is 1, ♯1, 2, ♯2, 3, 4, ♯4, 5, ♯5, 6, ♯6, 7. An apostrophe raises the register, a comma lowers it. For C, A3 is `6,`, C4 is `1` and C5 is `1'`. Confirm whether supplied numbers instead refer to labels, left-to-right indexes or another octave convention. Use absolute notes or addresses in JSON.

## Chords, reach and gesture

[Voicings](chords.csv) contains one low playable shape per root and supported suffix on the default maps, including 23 formulas. Use `--model c21 --chord Am7/C` for the requested bass. The algorithm uses pitch classes, so a ninth may be placed near a second. Specify individual pitches for wide voicings and split parts across players if needed. Test the actual fingering. A viable pitch set can still demand an impossible simultaneous reach.

- Start with one attack per thumb. Place isolated melody notes around the center and reserve one hand for a short repeating bass figure. If both keys lie on one side, roll the notes, use an alternate duplicate or reassign one note.
- For a glissando, list neighboring physical addresses in motion order and use a small positive spacing. Alternating diatonic maps do not ascend in pitch from left to right. For a scale run, sort by pitch instead.
- For tremolo repeat an address at measured intervals. Alternate two real duplicates when overlapping resonance is desired. For a stopped note write a gate, for a muted attack use `mute`. Use rests to separate gestures.
- Let a second player answer after the leader's last accented note. Add a third in a distinct register, or assign chord tones to different players. Verify the number of simultaneous attacks per player after expanding chord rolls.
