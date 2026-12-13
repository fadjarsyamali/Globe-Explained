# Red Ticker — Free Voiceover (Kokoro TTS)

Turns any Red Ticker script into narration WAV files, **free and offline**, with an AI voice you can legally use on a **monetized** channel.

- **Engine:** [Kokoro-82M](https://github.com/hexgrad/kokoro) (Apache-2.0 licence: free for commercial use), run through [`kokoro-onnx`](https://github.com/thewh1teagle/kokoro-onnx) (MIT).
- **Runs on a normal laptop CPU**, no GPU needed. Speed is roughly 3× real time (a 9-minute video takes ~3 minutes).
- **Reads only the narration.** It skips `[G:]`, `[V:]`, `[S:]`, `[T:]` cues, `[VERIFY]` tags, fact-check tables and so on.
- **Fixes pronunciation:** acronyms (I-M-F, W-E-F, I-R-S), years ("twenty fourteen"), names, and "Comment A or B" (says the letter, not "uh"). Edit `pronunciation.json` to add more.

> **Why not ElevenLabs Free or other free web TTS?** ElevenLabs' free plan requires attribution and has **no commercial licence**, and a monetized YouTube channel is commercial use. Many free TTS websites have the same restriction or unclear terms. Kokoro's licence clearly allows commercial use.

## Install (once)

Needs **Python 3.10–3.13, 64-bit** (python.org → Download → during install tick **"Add python.exe to PATH"**).

```bash
cd youtube-news-empire\voice
```
```bash
pip install -r requirements.txt
```

On the first run it downloads the voice model (~340 MB) from GitHub into `voice\models\`. Only once.

## 1. Pick your narrator voice (once)

```bash
python make_voice.py --samples
```
Listen to the files in `out\samples\` and pick one. **Use that same voice for every video**: on a faceless channel the voice *is* the brand.

| Voice | Style |
|-------|-------|
| `am_michael` (default) | American male, calm, authoritative: classic explainer |
| `am_fenrir` | American male, deeper, more dramatic |
| `am_onyx` | American male, low and serious |
| `am_eric` | American male, brighter |
| `bm_george` | British male, BBC-documentary feel |
| `bm_daniel` | British male, lighter |
| `af_heart` | American female, warm, very natural |
| `bf_emma` | British female, crisp |

## 2. Make an episode's voiceover

```bash
python make_voice.py ..\scripts\LF-01_buy_borrow_die.md --voice am_michael
```

Output in `out\LF-01\`:
```
LF-01_01_cold-hook.wav            ← one file per script segment
LF-01_02_context-blitz.wav
…
LF-01_FULL.wav                    ← the whole long-form narration, with pauses
S-01.wav, S-02.wav                ← each Short (slightly faster pace)
```

Useful options:
- `--speed 1.0` slower / `--speed 1.1` faster (default 1.05). Shorts use `--shorts-speed` (default 1.12).
- `--text-only` prints exactly what will be read, so you can check it before rendering.

## 3. In CapCut
1. Put `LF-01_FULL.wav` (or the segment files) on the audio track.
2. Select the clip → **Audio → Normalize loudness** (target around -14 LUFS). Kokoro's output is a little quiet.
3. Optional, for a "broadcast" sound: add **Voice enhance** and a slight bass boost.
4. If one sentence sounds wrong, change the wording in the script (or add the word to `pronunciation.json`) and render again. It's free, so re-render as often as you like.

## Fixing a mispronounced word
Open `pronunciation.json` and add a line, e.g.
```json
"Krishna": "Krish-na",
"Nvidia": "En-vid-ia"
```
Write it the way it *sounds*. Whole words only, case-sensitive.

## YouTube rules for AI narration
- An AI narrator voice is allowed on monetized channels. What gets channels rejected is **unoriginal** content (see `07_faceless_production.md`). Original scripts and graphics are what matter.
- You don't need the "altered or synthetic content" label just for an AI narrator. You **do** need it if AI makes a **real person** appear to say or do something.
- Never make Kokoro imitate a real person's voice.

## Troubleshooting (Windows)
| Problem | Fix |
|---------|-----|
| `'python' is not recognized` | Reinstall Python and tick "Add python.exe to PATH", then open a new Command Prompt |
| `pip install` fails on `onnxruntime` | Your Python is too new or 32-bit. Install Python **3.12 (64-bit)** and try again |
| Download of the model fails | Download `kokoro-v1.0.onnx` and `voices-v1.0.bin` manually from the kokoro-onnx GitHub "model-files-v1.0" release and put them in `voice\models\` |
| A word is read strangely | Add it to `pronunciation.json` |
