# 05 — Production Workflow (Lean / Faceless / AI-Assisted Newsroom)

> **Output target with a team of 1–2 people:** 1 long-form video (9 min) + 2 Shorts per working day, or 3–4 long-form + 14 Shorts a week.
> **Rule zero for faceless channels:** AI can do the *labour*. **You** have to do the *thinking*. YouTube's inauthentic/reused content policy targets channels where nothing original is added. Your research, your theory, your take and your editing choices are what keep the channel monetized.

---

## 1. Daily Production SOP

### ⏱ Time-Blocked Day (one long-form + two Shorts)

| Time | Block | Output |
|------|-------|--------|
| 08:00–08:45 | **News scan & topic pick** | 1 long-form topic + 2 Shorts topics, scored ≥ 16/25 |
| 08:45–10:15 | **Research & fact sheet** | Source-linked fact sheet with 3 "doesn't add up" details |
| 10:15–11:30 | **Script** (long-form) | 1,300–1,500 words, timed segments, safety-checked |
| 11:30–12:00 | **Shorts scripts** | 2 × 130–150 words |
| 12:00–12:45 | **Voiceover** | Recorded or AI-generated, cleaned |
| 12:45–13:15 | Break | |
| 13:15–16:00 | **Edit** long-form | Rough cut → retention pass → graphics |
| 16:00–17:00 | **Edit** 2 Shorts | Captions, loop, related-video link |
| 17:00–17:30 | **Thumbnail** (3 variants) + titles (5 options) | Ready for Test & Compare |
| 17:30–18:00 | **QC + safety checklist + schedule** | Uploaded, scheduled, pinned comment drafted |
| Next day +60 min after publish | **Comment sprint** | Reply to everything, pin the debate starter |

### STEP 1 — Spot Breaking Global News Early

**Goal:** be among the first **commentary** videos on a Tier-1 story (6–12 hours after it breaks), *after* credible outlets have confirmed it.

**Tier A: Confirmed news (your factual base)**
- Wire services: **Reuters**, **AP News**, **AFP** (set up alerts by topic)
- **BBC News**, **The Guardian**, **NYT**, **WSJ**, **FT**, **Bloomberg** (headlines; many have free alert newsletters)
- **Google News** with "Full Coverage" views for each story
- Official sources: company investor-relations pages, SEC EDGAR (US filings), UK Companies House, government press rooms, court dockets (CourtListener, PACER)

**Tier B: Early signals (what's about to blow up)**
- **Google Trends**, "Trending now" (set to US, UK, CA, AU), and Google Trends → YouTube Search filter
- **YouTube Explore/Trending** and the search autocomplete
- **Reddit:** r/worldnews, r/news, r/technology, r/business, r/geopolitics, r/popculturechat, sorted by **Rising**
- **X (Twitter):** a private list of 50–100 journalists, analysts and wire accounts (use X Pro/TweetDeck columns)
- **Hacker News** (tech/AI) and **Techmeme** (tech news aggregator)
- **Exploding Topics** / **Glimpse** (rising-trend tools)

**Tier C: Aggregation workflow**
- **Feedly** (free/Pro) or **Inoreader**: put Tier A RSS feeds in a "Confirmed" folder and Tier B in "Signals". Set keyword alerts (e.g. "layoffs", "AI", "sanctions", "lawsuit", your watch-list of billionaires and brands).
- **Google Alerts** for each name on your watch-list.
- A free **Slack/Discord channel** fed by RSS → you get alerts on your phone.

**The 2-source rule:** don't script a story until **two independent credible outlets** have reported it, or there's a primary document. Viral tweets and TikToks are *leads*, never sources.

### STEP 2 — Rapid Research → Fact Sheet (template)

```
TOPIC:
PILLAR:                       SCORE (/25):
ONE-LINE WHY TIER-1 CARES:

CONFIRMED FACTS (each with link + date):
1.
2.
3.

THE OFFICIAL LINE (quote + link):

WHAT DOESN'T ADD UP (verifiable details only):
1.
2.
3.

THEIR SIDE / DENIALS / RESPONSES:

PAST RECEIPTS (old quotes, past behaviour, precedents):

SCENARIOS:  A (generous) —        B (cynical) —
MY TAKE (one line):
STEELMAN AGAINST MY TAKE:
DEBATE QUESTION (A vs B):

RISK FLAGS: [ ] names a private person [ ] crime/health/sex allegation
            [ ] medical/election claims [ ] graphic footage [ ] minors
```
If any risk flag is ticked → rewrite the angle or drop the story.

**AI-assisted research (with guardrails):** Use an LLM to *summarize* articles you've already read, list counter-arguments, or draft the timeline. **Never** let it supply facts, quotes or numbers you haven't checked against the original source; LLMs make up citations.

### STEP 3 — Rapid Scripting

1. Fill in the template from `03_script_templates.md` using your fact sheet.
2. **Write the hook last.** Once you know the twist, the hook is easy.
3. Read it aloud at speed. Cut every sentence that doesn't (a) give a fact, (b) raise a question, or (c) deliver a take.
4. Mark visuals in brackets on every line: `[MAP]`, `[DOC ZOOM p.47]`, `[CLIP 6s: press conf]`, `[TEXT POP]`.
5. Mark mid-roll points (🟥) at open loops.
6. Run the **Safe-Controversy Checklist (§C.3 in `03`)**. This is non-negotiable.

AI can help: give it your fact sheet + template and ask for a first draft, then rewrite at least the hook, the twist and the take *in your own voice*. Those three sections are the channel.

### STEP 4 — Voiceover

| Option | Quality | Notes |
|--------|---------|-------|
| **Your own voice** (best for trust and YPP review) | ⭐⭐⭐⭐⭐ | A dynamic USB mic (e.g. Shure MV7+ / Samson Q2U), a closet or duvet for sound treatment, record in Audacity/Descript |
| **Hired voice actor** | ⭐⭐⭐⭐⭐ | Fiverr/Voices.com; ~$20–$80 per 1,500 words. Get a contract that grants you commercial rights |
| **AI voice (your own cloned voice)** | ⭐⭐⭐⭐ | ElevenLabs Professional Voice Clone of **your** voice; you only record a script once in a while |
| **AI stock voice** | ⭐⭐⭐ | ElevenLabs / WellSaid / Murf. Fine for Shorts; for long-form it can feel generic and is a weaker signal at review |

**Rules:**
- **Never clone a real public figure's or another creator's voice.** That's impersonation and possibly a right-of-publicity violation.
- Delivery: 150–165 wpm long-form, faster (170–180) for Shorts. Pitch *drops* at the end of claims and *rises* on questions.
- Audio chain: noise reduction → EQ (cut <80 Hz) → compressor → loudness normalize to **-14 LUFS** (YouTube's target).
- Disclose: if AI voices or visuals make something look or sound *realistically like a real person or real event*, YouTube requires the **"altered or synthetic content"** checkbox. A synthetic narrator voice by itself usually doesn't need it, but check the current policy.

### STEP 5 — Visuals & B-Roll (Fair Use–aware)

| Source | Type | Use rules |
|--------|------|-----------|
| **Your own graphics** (maps, timelines, document zooms, data charts) | Safest, most original | Make 50%+ of visuals this way. It's your strongest originality signal |
| **Storyblocks / Envato Elements / Artgrid** (paid) | Stock video | Licensed; generic B-roll (offices, cities, servers) |
| **Pexels / Pixabay** (free) | Stock video/photo | Check each licence; avoid identifiable people in a negative context |
| **Getty / Shutterstock Editorial / AP Images** (paid) | Real news photos of public figures | Correct licence for editorial use |
| **Wikimedia Commons** | CC photos of public figures | Attribution in the description, according to each licence |
| **Official channels** (press conferences, government sources, company keynotes) | Clips for commentary | Fair use judgement: short clips with commentary. US government works are public domain; UK government footage is often under the Open Government Licence |
| **News broadcaster clips** (CNN, Sky, BBC) | Highest Content ID / strike risk | Avoid if possible. If necessary: under ~10 s, commentary over it, transformative purpose, never the climax of their report |
| **AI image/video generators** (Midjourney, Runway, Veo, etc.) | Abstract/symbolic visuals | ✅ "A crumbling bank vault", "server farm at night". ❌ Realistic images of real people or fake "footage" of real events |

**Fair use checklist per clip** (US four factors, simplified):
1. **Purpose:** Am I commenting on/criticizing *this clip*, or just using it as decoration? (It must be commentary.)
2. **Nature:** Factual news content is safer than creative work (films/music).
3. **Amount:** Am I using the minimum needed?
4. **Market effect:** Could my video replace watching the original? (It must not.)

**Content ID dispute protocol:** If you get a claim on a clip that you believe is fair use, dispute it with a specific explanation ("Clip is 7 seconds, used for direct criticism of the statement at 3:12, with voiceover commentary throughout"). If in doubt, trim or replace instead. A strike costs more than one video.

### STEP 6 — Editing Pace & Structure

**Long-form pacing rules:**
- Visual change every **3–6 s** (cut, zoom, graphic, B-roll, text pop).
- **Pattern interrupt every 45–60 s:** a sound hit + a full-screen text card, a full-screen quote or headline card, a map animation, a meme-style freeze frame.
- Zoom-in "punch" (105–115%) on key words.
- Music: low (-25 to -30 dB under voice), switch tracks at each segment change. **Licensed libraries only** (Epidemic Sound, Artlist, YouTube Audio Library).
- Sound design: whooshes, risers before reveals, a subtle "news hit" on FACT/TAKE cards.
- Colour-coded cards: **Cyan = FACT · Yellow = WHAT IF · Red = OUR TAKE** (see `01`).
- Remove every breath and dead pause (Descript/AutoCut "remove silence").

**Retention pass (always do this before graphics):**
1. Watch at 1.5× speed. Wherever you get bored, cut it.
2. The first 30 s: is there a new piece of information every 5–7 s?
3. Every segment opens with a question and closes with a partial answer.

**Shorts editing:**
- Captions on every word, centred in the upper-middle (clear of the UI at the bottom).
- Cuts every 1.5–2.5 s, zooms on emphasis.
- The first frame has to make sense **without sound**.
- Loop check: play it twice in a row. It should feel seamless.

### STEP 7 — Packaging, Upload & QC

**Description template:**
```
[Hook line + main keyword]
[One-line summary of the take]

⏱ CHAPTERS
00:00 The headline
00:30 What's confirmed
02:00 What doesn't add up
04:00 My theory
06:00 My take
08:00 You decide

📚 SOURCES
- [Outlet, Title, Date, URL]
- [Document, page, URL]

ℹ️ This channel is opinion and commentary. Opinions and theories are
clearly labelled as such and are based on the sources above.
Facts can change. Check the sources, then tell me what you think.

🔗 Related: [video link] | [playlist link]
#news #[topic] #[pillar]
```

**Upload QC checklist:**
- [ ] Safe-Controversy Checklist passed (`03` §C.3)
- [ ] Audio at -14 LUFS, no clipping, music not drowning the voice
- [ ] Spellcheck on on-screen text (typos kill credibility)
- [ ] Title (best of 5) + 2–3 thumbnails loaded into Test & Compare
- [ ] Chapters, sources, disclaimer, related links
- [ ] End screen + 1–2 info cards
- [ ] Mid-rolls placed manually at cliffhangers
- [ ] Self-certification of ad suitability answered honestly
- [ ] "Altered or synthetic content" set correctly
- [ ] Playlist assigned; Short(s) linked to the long-form
- [ ] Pinned comment drafted and scheduled

---

## 2. Recommended Tool Stack

| Function | Free option | Paid option | Notes |
|----------|-------------|-------------|-------|
| **News monitoring** | Google News, Google Alerts, Feedly Free, Reddit, Google Trends | Feedly Pro+ (AI feeds), Inoreader Pro, X Premium (for X Pro), Exploding Topics Pro | Feedly Pro+ is the single best upgrade for speed |
| **Research / notes** | Notion Free, Google Docs, Obsidian | Notion Plus | Keep a fact-sheet database by pillar |
| **AI assistant** (drafts, summaries, outlines) | Claude / ChatGPT / Gemini free tiers | Claude Pro / ChatGPT Plus | Verify every fact against the source |
| **YouTube SEO / analytics** | YouTube Studio, vidIQ Free, TubeBuddy Free | vidIQ Boost, TubeBuddy Legend, 1of10 (outlier research) | Use them for keyword and outlier research, not as a replacement for judgement |
| **Voiceover** | **Kokoro TTS via `voice/make_voice.py` (free, commercial use OK)**, Audacity, Descript Free | ElevenLabs Creator/Pro, Descript Creator, Adobe Podcast Enhance | ElevenLabs (your own cloned voice) gives the best speed-to-quality ratio |
| **Editing (long-form)** | DaVinci Resolve (free), CapCut desktop | Premiere Pro, Final Cut Pro, DaVinci Studio | Resolve Free is fully professional |
| **Editing (Shorts)** | CapCut (auto-captions), YouTube Create | CapCut Pro, Submagic, Opus Clip (auto-clip from long-form) | Opus Clip finds Short-worthy moments in long-form, then you tidy them up |
| **Auto-cuts / silence removal** | Descript Free (limited), Auto-Editor (open source) | AutoCut (Premiere plugin), Descript | Saves 30–60 min per video |
| **Graphics / thumbnails** | Canva Free, Photopea, GIMP | Photoshop, Canva Pro (background remover, brand kit) | Canva Pro brand kit = palette + fonts in one click |
| **Maps / data animation** | Datawrapper, Flourish (free tiers), Google Earth Studio | GeoLayers 3 (After Effects), Vizard | Maps make geopolitics advertiser-friendly |
| **Motion graphics** | DaVinci Fusion, Canva animations | After Effects, Motion Array templates | Build cards (FACT/WHAT IF/TAKE) once and reuse them |
| **Stock footage** | Pexels, Pixabay, Mixkit, Wikimedia Commons | Storyblocks, Envato Elements, Artgrid | Envato = unlimited footage + music + templates |
| **Editorial photos** | Wikimedia Commons, official press kits | Getty Editorial, Shutterstock Editorial, AP Images | Required for real faces in thumbnails if you're not relying on fair use |
| **Music & SFX** | YouTube Audio Library, Pixabay Music | Epidemic Sound, Artlist | Use only libraries that whitelist your channel against Content ID claims |
| **AI visuals (abstract)** | Ideogram / Leonardo free tiers | Midjourney, Runway, Veo, Kling | Never realistic images of real people |
| **Scheduling / social** | YouTube Studio scheduler, Buffer Free | Metricool, Buffer Pro | Cross-post Shorts to TikTok/IG Reels for extra reach |
| **Project management** | Trello / Notion Free | ClickUp, Notion Plus | Kanban: Idea → Fact sheet → Script → VO → Edit → QC → Scheduled → Live |
| **Comment moderation** | YouTube Studio filters + blocked words | — | Set up on Day 1 |

### Lean Budget Presets

| Budget | Stack |
|--------|-------|
| **$0/mo** | Feedly Free + Google Alerts · Claude/ChatGPT free · Audacity or your own voice · DaVinci Resolve · CapCut · Canva Free · Pexels/Pixabay · YouTube Audio Library · vidIQ Free |
| **~$80–$120/mo** | + Feedly Pro · ElevenLabs Creator · Canva Pro · Envato Elements · vidIQ Boost or TubeBuddy |
| **~$250–$400/mo (scale)** | + Storyblocks or Artgrid · Epidemic Sound · Descript · Opus Clip · Getty/Shutterstock editorial credits · a freelance editor for Shorts (~$10–$25 per Short) |

---

## 3. Scaling to a 2–4 Person Newsroom (after monetization)

| Role | Owns | Hire from |
|------|------|-----------|
| **Producer/Host (you)** | Topic choice, takes, final script, safety sign-off | — |
| **Researcher/Writer** | Fact sheets, first drafts, source checks | Upwork/LinkedIn: ex-journalism grads |
| **Long-form editor** | Edits + graphics | YouTube-specific editors (YT Jobs, Discord editor communities) |
| **Shorts editor** | 2–3 Shorts/day from long-form + trending | Fiverr/Upwork, a paid test edit first |

**Non-negotiable as you scale:** the takes and the final safety sign-off stay with **one** accountable person. That's your brand consistency *and* your legal protection.
