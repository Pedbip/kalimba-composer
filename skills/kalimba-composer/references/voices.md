# Choosing and shaping the sound

Model selects the notes and tine locations. Voice selects the resonator. Gesture changes a single strike. An acoustic profile describes measured notes from one source. Keep these decisions separate. Every voice works on every map.

## All 11 voices

Listen to [the 44-second comparison](https://github.com/Pedbip/kalimba-composer/blob/main/previews/voices.mp3). Every four seconds the next instrument plays C4, E4 and G4 with the same open touch. The table gives design suggestions. [Exact factors](voices.csv) and [measured anchors](profiles.csv) give the implemented settings.

| Start | Voice | Sound and useful role | What to control |
|---|---|---|---|
| 0 s | `acustica` | Central, clearly pitched source. A useful lead or reference. | Start at natural sustain. Release varies considerably across the source takes. |
| 4 s | `quenia` | Distinct finger contact and stereo movement. Use as a foreground phrase. | Leave air around the release. Try soft answers to open notes before adding reverb. |
| 8 s | `tanzania` | Wide measured register with different ring times across tines. | Try as bass or high counterline. Damp close repeated pitches individually. |
| 12 s | `caixa` | An Acústica variation with more body, reduced metal and noise. | Put low chords under a brighter answer. Reduce sustain in a dense mix. |
| 16 s | `placa` | Longer, restrained metal and body. | Leave room between broken chords. |
| 20 s | `cristal` | Shorter bright attack with more upper mode energy. | Use sparingly for high punctuation, soften with `soft`. |
| 24 s | `membrana` | Longer, softer upper modes and a 4.8 Hz amplitude undulation. | Suits exposed Sansula responses. A `wah` stroke uses the same modulation once. |
| 28 s | `grave` | Tanzânia foundation with extended duration and softer upper modes. | Pair with `c21`, `low17` or `x37` to access lower notes. The patch itself preserves pitch. |
| 32 s | `eletrica` | Lower body and noise with slightly stronger metal. | Try a narrow, rhythmically precise part. The pickup is a software approximation. |
| 36 s | `buzz` | Quênia source with an additional decaying, periodic rattle. | Use accents against a clean part. Extra `buzz` articulation changes the attack without doubling the rattle circuit. |
| 40 s | `feltro` | Strongly attenuated upper modes and short duration. | Use for pulse or muted doubles. A separate `mute` stroke shortens the note further. |

## How a strike develops

Use the [acoustic engine](../scripts/acoustics.py) and [parameters](../assets/acustica.json) for exact values. The three bases contain 8 Acústica, 14 Quênia and 23 Tanzânia anchors. At an intermediate pitch the nearest anchor supplies mode ratios and pressure measurements. The level curve interpolates between adjacent pitches on a log-frequency axis. Duration scales outside the measured range. A high note on a virtual 61-tine layout can be far outside a measured register.

- **Contact.** The initial upper-band balance follows a 9 ms spectral measurement. Corrections use 2 ms blocks for the first 30 ms, 5 ms blocks through 75 ms and a slower energy contour. Strength influences both output level and the balance of metal and filtered noise. Each strike uses varying phases and noise.
- **Ring.** Up to 19 resonances decay on independent curves alongside 14 filtered noise bands. The fundamental has a small measured drift. `cents` sets nominal tuning independently of the drift. `sustain` stretches the profile after its first 75 ms. Actual time also depends on the register, voice and damping.
- **Stereo.** The measured channel correlation guides a synthesized side signal in Quênia and Tanzânia. Acústica starts centered. The Python renderer also positions tines across the instrument and applies track pan. Room adds short reflections. Check in mono as well as on headphones.
- **Mute and repetition.** `mute` multiplies profile duration by 0.14. A gate applies a rapid release at a specified beat. Repeating the same address on the same track ends its earlier vibration. Other addresses and other tracks can keep ringing.

## Touch vocabulary

| Stroke | Contact factor | Musical use |
|---|---:|---|
| `open` | 1 | Let the tine ring naturally. |
| `soft` | 0.51 | Pad of the thumb, gentle answers. |
| `nail` | 1.38 | Sharper, more prominent upper frequencies. |
| `mute` | 0.58 | Short, controlled attacks. |
| `wah` | 0.89 | Pulsing amplitude suggesting a moving hand at a resonator. |
| `buzz` | 1.10 | A brief rattle tied to the fundamental. |

Use force 0.01–1 per note. A practical first pass uses 0.45–0.60 for an answer and 0.65–0.80 for a lead. Adjust by ear and measure the pair at matched loudness. `gain` adjusts the part after synthesis. `sustain` changes release length. `room` acts on the whole kalimba mix. Each control solves a different problem.

The [calibration report](calibracao.md) documents sources, error measurements and limitations of the 5.0 acoustic engine retained in 6.0. These profiles are approximations. The catalog does not claim a separate physical recording for each brand or construction.
