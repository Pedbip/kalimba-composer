# Kalimba Composer 6.0.0

An AI agent skill and offline instrument for **kalimba solos, duets and trios**. Choose from 57 tine layouts and 11 synthesized voices. Write independent parts, play them together, and export stereo WAV, MP3, MIDI, numbered tablature and separate tracks.

[Hear the trio](https://raw.githubusercontent.com/Pedbip/kalmiba-composer/main/previews/trio.mp3) · [Compare all 11 voices](https://raw.githubusercontent.com/Pedbip/kalmiba-composer/main/previews/voices.mp3) · [Download the offline instrument](https://raw.githubusercontent.com/Pedbip/kalmiba-composer/main/skills/kalimba-composer/assets/Kalimba.html) · [Português](docs/primeiros-passos.md)

![Three parts in the offline Kalimba Composer editor](docs/trio.png)

> Write a short trio for Quênia, Tanzânia and Acústica. Give the first player a clear melody, the second an answering bass and the third a high response. Let the final note ring. Export a score I can edit, the mix and all three stems.

## Play or listen

Download [Kalimba.html](skills/kalimba-composer/assets/Kalimba.html) and open the saved file locally. No server, account or sample pack is required. Use **Exemplo** for a phrase, **+ Kalimba** to add a second or third instrument and **Tocar** to hear every filled track. Each part has its own model, sound, scale, volume, sustain and grid. The panel is in Portuguese. A4 and BPM are shared. Save a panel JSON to return to the editor.

| Performance | Listen | Editable score |
|---|---|---|
| Pingos no quintal · solo | [MP3](previews/pingos.mp3) · [MIDI](previews/pingos.mid) | [Solo](skills/kalimba-composer/assets/pingos.json) |
| Sansula and low kalimba at 432 Hz | [MP3](previews/duo.mp3) · [MIDI](previews/duo.mid) | [Duo](skills/kalimba-composer/assets/duo.json) |
| Quênia, Tanzânia and Acústica | [MP3](previews/trio.mp3) · [MIDI](previews/trio.mid) | [Trio](skills/kalimba-composer/assets/trio.json) |
| Fim da garoa · kalimba and Omnichord | [MP3](previews/omnichord.mp3) · [MIDI](previews/omnichord.mid) | [Mixed session](skills/kalimba-composer/assets/omnichord.json) |

## Install for an AI agent

Choose one method per client. The repository is spelled **kalmiba-composer** and the skill and plugin are spelled **kalimba-composer**. The repository hosts its own Codex and Claude Code marketplace manifests. The Python renderer needs Python 3.10+ with [these dependencies](skills/kalimba-composer/scripts/requirements.txt). After installation, the kalimba engine runs locally.

### Codex marketplace

```sh
codex plugin marketplace add Pedbip/kalmiba-composer
codex plugin add kalimba-composer@pedbip-kalimba
codex plugin list --marketplace pedbip-kalimba
```

### Claude Code marketplace

```text
/plugin marketplace add Pedbip/kalmiba-composer
/plugin install kalimba-composer@pedbip-kalimba
```

### Skills CLI or manual ZIP

```sh
npx skills add Pedbip/kalmiba-composer --skill kalimba-composer
```

Or download [the repository ZIP](https://github.com/Pedbip/kalmiba-composer/archive/refs/heads/main.zip) and copy only `skills/kalimba-composer` into your agent's skills directory. For these methods, install dependencies from the skill directory with `python -m pip install -r scripts/requirements.txt`. Start a new agent session after installation.

### Git and Python

```sh
git clone https://github.com/Pedbip/kalmiba-composer.git
cd kalmiba-composer
python setup.py --test
python compose.py --demo --stems --out output/first
```

The installer prepares `.venv-kalimba` and runs checks when given `--test`. To register a project copy use `python setup.py --agent codex` or `--agent claude`. Add `--user` for a user-wide installation. The installer recognizes the stock v5 skill and preserves existing customizations by stopping on mismatched copies. From a standalone skill use `python scripts/kalimba.py` in place of `python compose.py`.

## Two or three players

```sh
python compose.py --duo c17:quenia c21:grave --stems --out output/pair
python compose.py --trio quenia tanzania acustica --stems --out output/three
python compose.py --trio hb7:placa c21:quenia x37:feltro --scale 0,2,4,7,9 --out output/wood
python compose.py --score output/three.json --check
python compose.py --score output/three.json --out output/revision --stems
```

Each token accepts a model, a voice on c17, or `model:voice`. Players may share a layout or sound. The starters fit an eight-beat phrase to each player's available tines. Edit the generated JSON for your own performance. Use [the score guide](skills/kalimba-composer/references/score.md) for free timing, gestures, damping, detuning and longer arrangements. The web panel reopens panel projects. The script accepts panel projects and full performance scores.

## Choose a key, instrument and touch

```sh
python compose.py --models
python compose.py --inspect --model c21 --voice quenia --a4 432
python compose.py --model c17 --root D --scale dórico
python compose.py --model c21 --chord Am7/C
python compose.py --voices
python compose.py --tables --out output/tables
```

- [57 layouts](skills/kalimba-composer/references/models.csv) and [1,160 tine positions](skills/kalimba-composer/references/laminas.csv), including HOKEMA, Sansula, Hluru, Hugh Tracey and virtual chromatic maps. Read the [layout sources](skills/kalimba-composer/references/modelos.md) before assuming a factory fingering.
- [77 named scale patterns in 12 keys](skills/kalimba-composer/references/scales.csv), [5,645 chord positions](skills/kalimba-composer/references/chords.csv), [MIDI and frequencies](skills/kalimba-composer/references/frequencies.csv), [playing and tuning](skills/kalimba-composer/references/playing.md). `--all-scales` enumerates all 2,048 tonic-containing pitch-class sets in 12-tone equal temperament.
- [11 timbres, six strokes and decay controls](skills/kalimba-composer/references/voices.md). Hear C4, E4 and G4 once per voice in [the comparison](previews/voices.mp3). The sound changes every four seconds.
- [Measured profiles](skills/kalimba-composer/references/profiles.csv) and [calibration results](skills/kalimba-composer/references/calibracao.md). FreePats and VCSL CC0 isolated notes informed the three acoustic bases. Eight additional timbres vary these bases. Oscillators and filtered noise generate every attack. The repository contains no reference recordings. MIDI uses the destination's sound generator.

## Compose with other libraries

```sh
python compose.py --companions
python compose.py --score skills/kalimba-composer/assets/omnichord.json --stems --out output/rain
```

[Use other Composer engines](skills/kalimba-composer/references/ensemble.md) for Omnichord, Handpan, Handmusic, Stylophone, LIVEN Ambient, Kaossilator, Seaboard, Chiptune, Theremin and Otamatone. Install only the partners you want and their native dependencies in the project environment. Chiptune also uses Node.js. Mixed sessions use a constant quarter-note BPM. Each engine renders its own native score. The mixer aligns stems and writes the timing manifest, a combined MIDI with separate ports and a stereo mix.

The agent can locate partners with `--companions` or an explicit `--composer-dir name=path`. See [SKILL.md](skills/kalimba-composer/SKILL.md) for the complete agent workflow.
