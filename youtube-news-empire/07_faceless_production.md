# 07 — Faceless Production Playbook

> **Red Ticker is 100% faceless.** No camera, no host, no face in the videos or thumbnails. What's on screen is **graphics + B-roll + documents + maps + text**, carried by **one consistent narrator voice**.
> This file replaces every "host on camera" idea in the earlier docs. The scripts already contain the cues: `[G: …]` = a rendered graphic from `graphics/out/`, `[V: …]` = B-roll or an animation you source, `[S: …]` = a source tag, `[T: …]` = an on-screen text pop, `[P: point | point]` = short on-screen key points for that paragraph (2–6 words each, max 5; typed in, centred, as they're spoken).
>
> ⚡ **Shortcut:** `python make_episode.py LF-01` does this whole playbook automatically (voice, B-roll, edit, Shorts, subtitles, description). See `08_auto_episode.md`. The manual steps below are for when you want to polish by hand.

---

## 1. Faceless Is Fine for Monetization, If It's Original

YouTube doesn't penalise faceless channels. It penalises **reused** and **inauthentic** content: clips with little commentary, or mass-produced, near-identical, low-effort videos (a policy YouTube tightened in July 2025, and the human YPP reviewer checks for exactly this). Faceless news channels get rejected for that, not for having no face.

**How Red Ticker passes the review:**
| Reviewer question | Our answer |
|-------------------|------------|
| Is the script original? | Yes: researched, sourced, with a labelled opinion in every video |
| Is there a consistent human editorial voice? | Yes: one narrator, one style, same series formats |
| Are the visuals original? | 50%+ are our own rendered graphics (cards, data, maps, thumbnails) |
| Is third-party footage transformed? | Short clips only, always with commentary over them |
| Are videos varied, not template spam? | Different topics, structures, data and takes each time |
| Any realistic AI fakes of real people? | Never |

---

## 2. The Voice (your most important brand asset)

On a faceless channel, **the voice is the face**. Pick one option and keep it for every video.

| Option | Quality | Cost | Notes |
|--------|---------|------|-------|
| **★ FREE: Kokoro AI voice** (chosen for Red Ticker) | ⭐⭐⭐⭐ | **$0** | Open-source, Apache-2.0 (commercial use allowed), runs offline on your laptop. One command turns a script into WAV files: see `voice/README.md`. Default voice `am_michael` |
| **A. Your own voice** | ⭐⭐⭐⭐⭐ for trust | Mic ~$50–$100 | Strongest originality signal for YPP review. A non-native accent is fine if you speak **clearly, confidently and at an even pace**; that matters more to Tier-1 viewers than accent. Record in a wardrobe or under a blanket to kill echo |
| **B. Professional AI voice** (ElevenLabs, licensed stock voice) | ⭐⭐⭐⭐ | ~$5–$22/mo | Fastest. Choose a voice in the *Voice Library* with commercial rights. Lock that one voice: switching voices kills brand recognition |
| **C. Your own voice, cloned** (ElevenLabs Professional Voice Clone) | ⭐⭐⭐⭐½ | ~$22/mo | Record ~30 min of your voice once, then generate every script. Your voice, no daily recording |
| **D. Hired voice actor** | ⭐⭐⭐⭐⭐ | ~$20–$80 per script | Fiverr/Voices.com. Get a contract with full commercial rights; use the same actor every time |

**Rules (any option):**
- **Never** clone or imitate a real public figure, journalist or other creator. That's impersonation.
- AI narrator voices **don't** need YouTube's "altered or synthetic content" label on their own. The label **is** required if AI makes something look or sound like a **real person said or did something**, or like a real event that didn't happen. Re-check YouTube's current disclosure policy whenever you change tools.
- Pace: 155–165 wpm long-form, 170–180 wpm Shorts. ElevenLabs settings that work for news: Stability ~45%, Similarity ~80%, Style ~15%.
- Loudness: normalise the final mix to **-14 LUFS**.

**Free workflow (Kokoro):** `python voice/make_voice.py scripts/<episode>.md --voice am_michael` → `voice/out/<episode>/`. Details in `voice/README.md`.

> ⚠️ **Not free for monetized channels:** ElevenLabs' free plan (requires attribution, no commercial licence) and many free TTS websites. Check a tool's licence for *commercial use* before using it.

**ElevenLabs workflow (Option B/C, paid):**
1. Paste one script segment at a time (hook, context, etc.), not the whole script. Each segment is easier to regenerate.
2. Put a short pause before big reveals with an ellipsis or a line break.
3. Write numbers as words ("thirteen point six billion"). The scripts already do this.
4. Regenerate any line that sounds flat. Two or three takes per segment is normal.
5. Export WAV/MP3 per segment and name them `LF-01_01_hook.mp3`, `LF-01_02_context.mp3`… so they drop into the editor in order.

---

## 3. The Visual Formula (what fills the screen)

**Target per minute of video:** 12–15 visual changes. Never hold one visual for more than **6 seconds** (except a deliberate 3-second "breath" beat before a big take).

| Share of screen time | Visual type | Where it comes from |
|----------------------|-------------|---------------------|
| ~40% | **Red Ticker graphics:** FACT/WHAT IF/TAKE cards, data cards, step cards, scenarios, text pops | `graphics/out/<episode>/` (already rendered) |
| ~30% | **Stock B-roll:** cities, offices, servers, money, people at work (no identifiable people in negative contexts) | Pexels/Pixabay (free), Storyblocks/Envato (paid). Search terms in §6 |
| ~15% | **Documents, headlines and quotes:** our `headline-card` and `quote-card` templates, plus zooms into real PDFs (filings, reports) | Our templates + screen recordings of public documents |
| ~10% | **Maps and data animation:** charts, maps, counters | Flourish/Datawrapper (free), Google Earth Studio, or our data cards with a zoom |
| ~5% | **Short third-party clips** (press conferences, keynotes), always with commentary | Official channels; under ~10 s each (fair use, see `05`) |

**Why headline cards instead of website screenshots:** our card shows the outlet's name and the exact headline in our own design. It's cleaner, it's readable on phones, and it avoids copying the outlet's page design. **The headline must be copied word for word from the real article**, and the source goes in the description.

**Every graphic should move.** Static images look cheap. Apply one of these to everything:
- **Slow zoom (Ken Burns):** 100% → 108% over the clip length. Default for B-roll and documents.
- **Card in:** slide up 40 px + fade in over 6 frames, with a short whoosh. For FACT/TAKE/WHAT IF cards.
- **Punch:** scale 100 → 110% in 3 frames on a key word. For text pops.
- **Pan:** move the ticker crawl from X = 0 to X = −1920 over ~10 s.

---

## 4. Editor Track Layout (CapCut desktop / DaVinci Resolve, both free)

```
V5  Logo watermark / ticker crawl ............ brand layer (optional)
V4  Source tags (source-tag.png) ............. bottom-left, 4–6 s each
V3  Text pops & captions ..................... text-pop.png, Shorts captions
V2  Cards (FACT / WHAT IF / TAKE / data) ..... transparent PNGs over B-roll
V1  B-roll, documents, full-screen cards ..... the base picture, never empty
A1  Narration (segment files in order)
A2  Music (-25 to -30 dB under the voice; change track at each segment)
A3  SFX (whoosh, riser, "news hit")
```

## 5. Step by Step: One Long-Form Video in CapCut Desktop (~3–4 hours)

1. **New project, 1920×1080, 30 fps.**
2. **Drop the narration** (A1) segment by segment. Cut silences ("Auto cut" / remove silences).
3. **Markers:** play it through and add a marker at every `[G:]`, `[V:]`, `[S:]` and `[T:]` cue in the script.
4. **Graphics first:** drag each `[G: file]` from `graphics/out/<episode>/` to its marker. Full-screen cards (step, scenario, you-decide) go on V1. Transparent cards go on V2 over B-roll.
5. **Fill V1** with B-roll for every `[V:]` cue, using the pull list in §6. Never leave V1 black under a transparent card.
6. **Source tags** on V4 every time a fact is stated (4–6 s).
7. **Motion pass:** Ken Burns on all B-roll/docs, card-in animation on all cards (copy and paste the animation).
8. **Sound pass:** music on A2, whooshes on card entries, risers before reveals, a low drone during "breath" beats.
9. **Retention pass:** watch at 1.5×. Anything boring gets cut or gets a new visual. Check: the first 30 s has a new visual every 2–3 s.
10. **Logo sting** after the cold hook (around 0:25), never at 0:00.
11. **End screen:** last 20 s, `library/end-screen.png` on V1.
12. **Export:** 1080p (or 4K if your PC handles it), 30 fps, H.264, high bitrate. Loudness -14 LUFS.
13. **Upload checklist** from `05` Step 7, including the safety checklist from `03`.

### Shorts (CapCut, ~45 min each)
1. 1080×1920. Put `S-xx-hook.png` as the first 1.5 s **and** as the last 1 s (loop).
2. Narration on A1, then **auto-captions** in the Red Ticker style (Montserrat Black, white, thick black outline, key word yellow; see `library/shorts-caption-style.png`). Turn on `library/shorts-safezone-GUIDE.png` as a top layer while placing them, then delete it.
3. B-roll + cards underneath, changing every 1.5–2.5 s.
4. `S-xx-ab.png` for the debate prompt at the end.
5. Link the parent long-form video in the "related video" field when uploading.

---

## 6. B-Roll Pull Lists (search terms)

Search these on Pexels/Pixabay/Storyblocks. Download 2–3 clips per line so you have options. Avoid clips where an identifiable person appears in a negative context (e.g. "greedy businessman").

### LF-01 "Buy, Borrow, Die"
| Script cue | Search terms |
|------------|--------------|
| Cold hook, montage | "stock market screen", "financial district night", "money counting machine" |
| Wealth growing / shares | "stock chart rising", "stock exchange board", "trading screens close up" |
| Salary vs shares | "payslip", "office worker laptop night", "commuters city morning" |
| Borrowing / banks | "bank vault door", "bank building exterior", "signing loan documents hands" |
| Yacht / lifestyle (generic) | "luxury yacht aerial", "private jet runway" (no faces) |
| Step 3: inheritance | "old documents desk", "family estate aerial", "lawyer documents hands" |
| Tax code | "tax forms close up", "law books library", "US Capitol building" |
| "Breath" beat before the take | "city skyline night timelapse", "financial district night" |
| UK note | "London skyline", "HMRC building" (or "Westminster") |

### LF-02 "Which Jobs Is AI Actually Replacing?"
| Script cue | Search terms |
|------------|--------------|
| Cold hook | "AI abstract", "robot arm factory", "people typing office" |
| Exposure explainer | "paralegal documents", "customer service headset", "data entry typing" |
| WEF forecast | "world map digital", "busy city crowd timelapse" (wide, no close faces) |
| Declining jobs | "supermarket checkout", "office filing", "receptionist desk" |
| Companies | "server room", "corporate office lobby", "phone app customer chat" |
| Young workers | "graduation caps thrown", "young office workers laptops", "job interview waiting room" |
| The first rung | "ladder climbing", "empty office night", "job board laptop scrolling" |
| ATMs / history | "ATM withdrawal hands", "bank teller counter" |
| Advice section | "person learning laptop", "handshake meeting", "portfolio laptop design" |

---

## 7. Faceless Thumbnails

- Default layouts: **Layout 6 Compare** (`thumb-compare`), **Layout 4 Arrow & Detail** (`thumb-detail`), **Steps** (`thumb-steps`) and **Layout 3 Map** (`thumb-map`). None need a face.
- When a story is about a specific public figure, use a **licensed editorial photo** of them in Layout 1 or 5 (Getty/Shutterstock Editorial, or Wikimedia Commons with attribution). Never an AI image of a real person.
- See the Visual Subject Library in `02_content_pillars_and_packaging.md`.

---

## 8. Faceless YPP Safety Checklist (every upload)

- [ ] The script is ours, with sources and a labelled opinion.
- [ ] The narrator voice is the same as every other video.
- [ ] At least half the visuals are Red Ticker graphics or our own document/map work.
- [ ] No third-party clip is longer than ~10 s, and each has commentary over or around it.
- [ ] No realistic AI image, video or voice of a real person.
- [ ] "Altered or synthetic content" answered correctly in YouTube Studio.
- [ ] The video isn't a near-copy of a previous one (new topic, new data, new take).
- [ ] The Safe-Controversy Checklist (`03` §C.3) is passed.
