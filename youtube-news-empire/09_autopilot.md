# 09 — Autopilot: trends → script → video → schedule → YouTube

One command finds a trending story, researches it, writes the script and Shorts, renders voice and video,
books publish times, and uploads everything to YouTube as **scheduled** videos.

```
python autopilot.py run
```

| Step | What happens | Where it ends up |
|---|---|---|
| 1. Trends | Searches Google News (last 72 h) for the topics in `autopilot_config.json`; the AI picks the 5 best video ideas and flags legal/factual risks | `trends/<date>.md` |
| 2. Research | The AI searches the web for primary sources and current numbers | `scripts/.auto/LF-0X_research.md` |
| 3. Script | The AI writes the long-form script (1,600–1,800 words, so it runs past 8:00 for mid-rolls), 2 Shorts, cards, key points, thumbnails, description, tags, fact-check sheet | `scripts/LF-0X_<slug>.md`, `graphics/jobs/lf-0x.json`, `broll/LF-0X.json` |
| 4. Render | The same engine as `make_episode.py --final`: voice, stock photos, long video, Shorts, thumbnails, captions | `episodes/LF-0X/` |
| 5. Schedule | Next free slots in the audience's time zone (at least 24 h ahead) | `SCHEDULE.md` |
| 6. Upload | Uploads as *private + scheduled*; sets thumbnail and captions; Shorts link to the long video | YouTube Studio → Content |

## One-time setup

```
git pull
pip install -r requirements.txt
```

### AI that writes and researches: Gemini (free) or Claude

**Gemini (Google):** go to **aistudio.google.com** → *Get API key* → *Create API key*. Paste the key into a new
file `gemini_key.txt` in this folder (one line; it's git-ignored; never share it). The free tier is enough for
a few episodes a week. The program picks the newest Gemini Flash model your key can use; to force one, set
`"gemini_model"` in `autopilot_config.json` (e.g. `"pro"` or an exact name).

> A Google key only covers writing. YouTube upload still needs `client_secret.json` (below): YouTube does not
> accept API keys for uploads.

**Claude (alternative):**
1. Easiest: `ant auth login` (opens a browser; sign in to your Claude Console account).
   Or create an API key at console.anthropic.com → API Keys and paste it into a new file
   `anthropic_key.txt` in this folder (it's git-ignored; never share it).
2. Cost: roughly **US$0.50–1.50 per episode** (trend ranking + web research + script).

If both are set up, Gemini is used. To force one, set `"llm"` to `"gemini"` or `"claude"` in `autopilot_config.json`.

### Connect YouTube (optional, for automatic upload)
1. Go to console.cloud.google.com → create a project.
2. *APIs & Services → Library* → enable **YouTube Data API v3**.
3. *OAuth consent screen* → External → add your Google account as a **test user**.
4. *Credentials → Create credentials → OAuth client ID → Desktop app* → download the JSON,
   rename it to `client_secret.json`, and put it in this folder.
5. The first upload opens a browser: sign in with the account that owns the channel. A `token.json` is saved.

> ⚠️ **Important:** Google keeps videos uploaded through a *new, unverified* API project **locked to private**,
> even when they are scheduled. To lift that, submit the free **YouTube API Services audit**
> (search "YouTube API Services Audit and Quota Extension Form"). Until it's approved, either:
> - let autopilot upload (private), then in Studio open each video → Visibility → *Schedule* (the time is in
>   `SCHEDULE.md`), or
> - run `python autopilot.py run --no-upload` and upload the files from `episodes/` by hand with those times.
>
> Quota: each upload costs 1,600 of the default 10,000 units per day, so one episode (1 long + 2 Shorts) is about 5,000.

### Check
```
python autopilot.py check
```

## Commands

```
python autopilot.py trends              # today's 5 best ideas
python autopilot.py write 2             # write idea #2 from the latest report
python autopilot.py write "Why are egg prices so high?"   # or your own topic
python autopilot.py make LF-03          # render everything
python autopilot.py plan LF-03          # book times (SCHEDULE.md)
python autopilot.py upload LF-03        # upload, scheduled
python autopilot.py run                 # everything, best idea
python autopilot.py run --pick 3 --no-upload
python autopilot.py run --topic "Billionaire space race"
```

### Schedule settings (`autopilot_config.json`)
- `audience_timezone`: default `America/New_York` (most Tier-1 viewers). `SCHEDULE.md` also shows Jakarta time.
- `long_slots`: default Tue and Fri 11:30. `short_slots`: 5 per week. `min_lead_hours`: 24.
- `trend_queries`: what to look for in the news. `series_options`: the series names Claude may use.

### Run it automatically every week (Windows)
Task Scheduler → *Create Basic Task* → weekly, Monday and Thursday 09:00 →
*Start a program*: `python`, arguments `autopilot.py run`, *Start in*: `C:\Globe-Explained\youtube-news-empire`.

## Keep a human in the loop

The scheduled time is at least 24 hours away so you can check each video before it goes live. Do it:
- **Facts:** auto-written news about real people and companies is where channels get sued or struck.
  Open the script's *Fact-Check Sheet* and check the big claims against the links.
- **Trend report risks:** don't make ideas whose risk note mentions allegations or lawsuits unless you've read the sources.
- **YouTube's "inauthentic content" policy:** mass-produced, repetitive videos can lose monetization.
  Two thoughtful episodes a week beats daily auto-videos. Change titles/takes when they feel generic.
- **Altered or synthetic content:** answer *No* for an AI narrator alone (autopilot sets this);
  *Yes* only if a video makes a real person appear to say or do something.
- Pinned comments: the API can't pin; the commands print the text to paste.
