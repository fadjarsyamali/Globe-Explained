"""Plan shots from the narration timings, render helper PNGs, and assemble the MP4 with ffmpeg."""
import hashlib
import json
import os
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GRAPHICS = ROOT / "graphics"
FPS = 30
# Templates that render with a transparent background (they need something underneath).
TRANSPARENT = {"card", "data-card", "lower-third", "source-tag", "text-pop", "ticker-crawl",
               "headline-card", "quote-card", "shorts-caption", "shorts-safezone"}
GLOWS = ["25% 45%", "70% 35%", "40% 70%", "80% 60%", "55% 30%"]
ACCENT = re.compile(r"\b(zero|never|legal|illegal|billions?|millions?|percent|untaxed|taxed|free|first rung|bottom rung|"
                    r"AI|gone|nobody|everyone|exposed|replaced|thirteen|seventy-eight|three hundred)\b", re.I)


def ffmpeg_exe():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        exe = shutil.which("ffmpeg")
        if not exe:
            raise SystemExit("ffmpeg not found. Run: pip install -r requirements.txt")
        return exe


def accent(text, limit=2):
    n = 0

    def sub(m):
        nonlocal n
        n += 1
        return f"*{m.group(0)}*" if n <= limit else m.group(0)
    return ACCENT.sub(sub, text)


class Shot:
    def __init__(self, start, end, bg, overlays=None):
        self.start, self.end, self.bg, self.overlays = start, end, bg, overlays or []
        self.prev = None  # previous photo, dissolved out over the first moments of this shot

    @property
    def dur(self):
        return self.end - self.start


class Assets:
    """Collects helper graphics (kinetic text, captions, backgrounds), renders them in one batch."""

    def __init__(self, slug):
        self.slug, self.items, self.seen = slug, [], set()

    def _add(self, template, props, prefix):
        h = hashlib.sha1(json.dumps([template, props], sort_keys=True).encode()).hexdigest()[:12]
        rel = f"_auto/{self.slug}/{prefix}_{h}.png"
        if rel not in self.seen:
            self.seen.add(rel)
            self.items.append({"template": template, "out": rel, "props": props})
        return GRAPHICS / "out" / rel

    def kinetic(self, text, kicker, glow):
        return self._add("kinetic", {"text": accent(text), "kicker": kicker, "glow": glow}, "k")

    def textpop(self, text):
        t = text.upper()
        if len(t) > 18:  # long pops become a stacked list instead of one tiny line
            t = re.sub(r"\s*[·|•]\s*", "\n", t)
        return self._add("text-pop", {"text": accent(t, 1), "size": 140}, "pop")

    def photo_frame(self, kicker):
        return self._add("photo-frame", {"kicker": kicker}, "frame")

    def subtitle(self, text):
        return self._add("subtitle", {"text": text}, "sub")

    def point(self, text, i, n):
        t = re.sub(r"([$€£]?\d[\d,.]*\s*(?:%|billion|million|[MBK]\b)?\+?)", r"*\1*", text)
        return self._add("point", {"text": t, "i": i, "n": n, "v": 2}, "pt")

    def bg(self, glow):
        return self._add("bg", {"glow": glow}, "bg")

    def shorts_bg(self):
        return self._add("shorts-bg", {}, "sbg")

    def caption(self, words):
        return self._add("shorts-caption", {"lines": [accent(words.upper(), 1)]}, "cap")

    def render(self, log=print):
        todo = [i for i in self.items if not (GRAPHICS / "out" / i["out"]).exists()]
        if not todo:
            return
        job = GRAPHICS / ".build" / f"auto_{self.slug}.json"
        job.parent.mkdir(parents=True, exist_ok=True)
        job.write_text(json.dumps({"items": todo}), encoding="utf-8")
        log(f"  rendering {len(todo)} helper graphics…")
        node = shutil.which("node") or "node"
        run([node, "render.js", str(job), "--no-overview", "--quiet"], tries=2, cwd=GRAPHICS)


# ------------------------------------------------------------------ planning

def job_templates(job_file):
    """Map rendered file name -> template name, plus whether any card still needs VERIFY."""
    if not job_file.exists():
        return {}, False
    j = json.loads(job_file.read_text(encoding="utf-8"))
    m = {Path(i["out"]).name: i["template"] for i in j["items"]}
    verify = any(i.get("props", {}).get("verify") for i in j["items"])
    return m, verify


def subtitle_chunks(sents, max_chars=84):
    """Sentence timings -> short subtitle events (max two lines), timed by character share."""
    ev = []
    for se in sents:
        words = se["display"].split()
        n = max(1, -(-len(se["display"]) // max_chars))  # chunks needed
        target, chunks, cur = len(se["display"]) / n, [], ""
        for w in words:  # balanced split, preferring to break after punctuation
            if cur and len(chunks) < n - 1 and (len(cur) + len(w) > target or
                                                (len(cur) > target * 0.6 and cur[-1] in ",;:")):
                chunks.append(cur); cur = w
            else:
                cur = f"{cur} {w}".strip()
        if cur:
            chunks.append(cur)
        total, cum, dur = sum(len(c) for c in chunks) or 1, 0, se["end"] - se["start"]
        for c in chunks:
            a = se["start"] + dur * cum / total
            cum += len(c)
            ev.append([c, a, se["start"] + dur * cum / total])
    for i in range(len(ev) - 1):  # hold each subtitle until the next one (no flicker in short pauses)
        if ev[i + 1][1] - ev[i][2] < 0.6:
            ev[i][2] = ev[i + 1][1]
    return ev


WORD = re.compile(r"[a-z0-9]{3,}")


def type_step(nchars):
    """Seconds per character for the typing effect (whole line typed in at most ~1.1 s)."""
    return min(0.045, 1.1 / max(1, nchars))
STOP = {"the", "and", "that", "this", "for", "you", "your", "are", "was", "with", "not", "but", "its", "it's"}


def align_points(points, sent_ids, sents):
    """Time each point to when its key word is spoken: best-matching sentence (in order), then the
    position of the first matching word inside it. Falls back to even spacing."""
    out, last, last_t, m = [], 0, -1.0, len(sent_ids)
    for j, pt in enumerate(points):
        words = set(WORD.findall(pt.lower())) - STOP
        best, score = None, 0
        for k in range(last, m):
            sc = len(words & set(WORD.findall(sents[sent_ids[k]]["display"].lower())))
            if sc > score:
                best, score = k, sc
        if best is None:
            k = min(m - 1, max(last, (j * m) // max(1, len(points))))
            t = sents[sent_ids[k]]["start"]
            if k == last and t <= last_t:  # same sentence as the previous point: a bit later
                se = sents[sent_ids[k]]
                t = last_t + (se["end"] - last_t) * 0.5
        else:
            k = best
            se = sents[sent_ids[k]]
            txt = se["display"].lower()
            pos = min((m_.start() for w in words for m_ in [re.search(r"\b" + re.escape(w), txt)] if m_), default=0)
            t = se["start"] + (se["end"] - se["start"]) * pos / max(1, len(txt)) - 0.15
        out.append(max(t, sents[sent_ids[k]]["start"]))
        last, last_t = k, out[-1]
    return out


def plan_long(man, gdir, tmap, assets, photos, kicker, end_screen):
    """Full-screen stock photos (slow zoom, dissolves), cards on top, and an animated point list
    that builds up bullet by bullet as the narrator says each point."""
    shots, paras, sents, total = [], man["paragraphs"], man["sentences"], man["duration"]
    frame = assets.photo_frame(kicker)
    state = {"p": 0, "g": 0}
    point_events = []  # (png, start, end)

    def photo():
        if photos:
            v = photos[state["p"] % len(photos)]; state["p"] += 1
            return ("photo", v)
        state["g"] += 1
        return ("photo", assets.bg(GLOWS[state["g"] % len(GLOWS)]))

    for i, p in enumerate(paras):
        a = 0.0 if i == 0 else p["start"]
        b = paras[i + 1]["start"] if i + 1 < len(paras) else total
        t = a
        for g in [g for g in p["cues"]["g"] if (gdir / g).exists()]:
            rem = b - t
            if rem < 1.0:
                break
            full = tmap.get(g) not in TRANSPARENT
            d = min(rem, 3.5 if full else 4.5)
            if rem - d < 1.2:
                d = rem
            shots.append(Shot(t, t + d, ("image", gdir / g)) if full
                         else Shot(t, t + d, photo(), [(frame, 0.0, d), (gdir / g, 0.0, d)]))
            t += d
        for pop in p["cues"]["t"]:
            if b - t >= 3.0:
                shots.append(Shot(t, t + 2.2, photo(), [(frame, 0.0, 2.2), (assets.textpop(pop), 0.0, 2.2)]))
                t += 2.2
        # points: appear one by one when spoken (never under a card), all leave together at paragraph end
        pts = p["cues"].get("p", [])[:5]
        if pts:
            starts, free = align_points(pts, p["sentences"], sents), -1.0
            for j, (pt, st) in enumerate(zip(pts, starts)):
                st = max(st, t + 0.15, free)
                if b - st < 0.8:
                    break
                point_events.append((assets.point(pt, j, len(pts)), st, b))
                free = st + type_step(len(pt)) * len(pt) + 0.15  # next line waits until this one is typed
        # the rest of the paragraph: a new photo every ~3.5-5 s, cut on sentence ends
        ends = [sents[k]["end"] for k in p["sentences"]]
        cur = t
        for e in ends:
            if e - cur >= 3.5 and b - e >= 2.0:
                shots.append(Shot(cur, e, photo(), [(frame, 0.0, e - cur)])); cur = e
        while b - cur > 6.5:
            shots.append(Shot(cur, cur + 4.5, photo(), [(frame, 0.0, 4.5)])); cur += 4.5
        if b - cur > 0.05:
            if b - cur < 1.5 and shots and shots[-1].end == cur and shots[-1].bg[0] == "photo":
                shots[-1].end = b
                shots[-1].overlays[0] = (frame, 0.0, shots[-1].dur)
            else:
                shots.append(Shot(cur, b, photo(), [(frame, 0.0, b - cur)]))
    # points into the shots they overlap; animate only where they actually start/end
    for png, s0, s1 in point_events:
        for sh in shots:
            if sh.bg[0] != "photo":
                continue
            a, b = max(s0, sh.start), min(s1, sh.end)
            if b - a > 0.04:
                sh.overlays.append((png, a - sh.start, b - sh.start,
                                    {"in": s0 >= sh.start - 1e-6, "out": s1 <= sh.end + 1e-6, "type": True}))
    for k in range(1, len(shots)):
        if shots[k].bg[0] == "photo" and shots[k - 1].bg[0] == "photo":
            shots[k].prev = shots[k - 1].bg[1]
    if end_screen.exists():
        shots.append(Shot(total, total + 15.0, ("image", end_screen)))
    return shots


def is_debate(text):
    return bool(re.search(r"\b(Comment (eigh|A)|eigh or B|A or B|Yes or no|or B\b)", text))


def plan_short(sm, sid, gdir, assets, broll):
    shots, lines, total = [], sm["lines"], sm["duration"]
    hook, ab = gdir / f"{sid}-hook.png", gdir / f"{sid}-ab.png"
    k = 0
    for i, ln in enumerate(lines):
        a = 0.0 if i == 0 else ln["start"]
        b = lines[i + 1]["start"] if i + 1 < len(lines) else total
        if (i == 0 or i == len(lines) - 1) and hook.exists():
            shots.append(Shot(a, b, ("image", hook))); continue
        if is_debate(ln["text"]) and ab.exists():
            shots.append(Shot(a, b, ("image", ab))); continue
        if broll:
            bg = ("photo", broll[k % len(broll)]); k += 1
        else:
            bg = ("image", assets.shorts_bg())
        words = ln["display"].split()
        chunks, n = [], 3 if len(words) > 5 else 2
        for j in range(0, len(words), n):
            chunks.append(" ".join(words[j:j + n]))
        total_chars = sum(len(c) for c in chunks) or 1
        speech = ln["end"] - ln["start"]
        overlays, cum = [], 0
        for c in chunks:
            s0 = (ln["start"] - a) + speech * cum / total_chars
            cum += len(c)
            s1 = (ln["start"] - a) + speech * cum / total_chars
            overlays.append((assets.caption(c), s0, s1 if c != chunks[-1] else b - a))
        shots.append(Shot(a, b, bg, overlays))
    return shots


# ------------------------------------------------------------------ rendering

def run(args, tries=5, **kw):
    """subprocess.run with retries: on Windows, antivirus scanning ffmpeg.exe can briefly
    make CreateProcess fail with 'Access is denied' (WinError 5)."""
    import time
    for i in range(tries):
        try:
            return subprocess.run(args, check=True, **kw)
        except (PermissionError, OSError, subprocess.CalledProcessError) as e:
            if i == tries - 1:
                raise
            print(f"\n  ! {type(e).__name__}: {e}. Retrying in {2 * (i + 1)} s…")
            time.sleep(2 * (i + 1))


def _encode(ff, shot, W, H, out, idx):
    d = max(shot.dur, 1.0 / FPS)
    frames = max(1, round(shot.end * FPS) - round(shot.start * FPS))
    args = [ff, "-y", "-loglevel", "error"]
    kind, src = shot.bg
    base = "v0"
    if kind == "video":
        args += ["-ss", "1", "-stream_loop", "-1", "-t", f"{d + 1:.3f}", "-i", str(src)]
        chain = f"[0:v]fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[v0]"
    elif kind == "photo":  # slow, smooth zoom: alternate in / out, computed at 2x then scaled down
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{d + 1:.3f}", "-i", str(src)]
        Z = 0.10
        z = f"1+{Z}*on/{frames}" if idx % 2 == 0 else f"{1 + Z}-{Z}*on/{frames}"
        chain = (f"[0:v]scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2},"
                 f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},setsar=1[v0]")
        if shot.prev is not None and d > 1.0:  # dissolve: previous photo (at its last zoom) fades out
            pz = (1 + Z) if (idx - 1) % 2 == 0 else 1.0
            args += ["-loop", "1", "-framerate", str(FPS), "-t", "0.6", "-i", str(shot.prev)]
            chain += (f";[1:v]scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2},"
                      f"crop=iw/{pz}:ih/{pz},scale={W}:{H},setsar=1,format=rgba,fade=out:st=0:d=0.5:alpha=1[pv];"
                      f"[v0][pv]overlay=0:0:eof_action=pass[v0d]")
            base = "v0d"
    else:
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{d + 1:.3f}", "-i", str(src)]
        dx = f"(t/{d:.3f})" if idx % 2 else f"(1-t/{d:.3f})"
        chain = (f"[0:v]scale={int(W * 1.06) // 2 * 2}:{int(H * 1.06) // 2 * 2},"
                 f"crop={W}:{H}:x='(iw-ow)*{dx}':y='(ih-oh)/2',setsar=1[v0]")
    cur = base
    first = 2 if cur == "v0d" else 1  # input index of the first overlay
    for k, ov in enumerate(shot.overlays):
        png, a, b = ov[:3]
        opt = ov[3] if len(ov) > 3 else None
        n = first + k
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{d + 1:.3f}", "-i", str(png)]
        x = "0"
        meas = Path(png).with_suffix(".json")
        if opt is not None and opt.get("type") and opt["in"] and meas.exists():
            # typing: a mask reveals the line character by character (edges measured in the browser)
            m = json.loads(meas.read_text(encoding="utf-8"))
            xs = m["edges"] + [m["right"]]
            step = type_step(len(xs))
            X, XC = str(xs[-1]), str(xs[-2] if len(xs) > 1 else xs[-1])  # mask ends at the box edge, cursor at the last letter
            for j in range(len(xs) - 2, -1, -1):
                X = f"if(lt(t,{a + (j + 1) * step:.3f}),{xs[j]},{X})"
                if j < len(xs) - 2:
                    XC = f"if(lt(t,{a + (j + 1) * step:.3f}),{xs[j]},{XC})"
            dd = f"{d + 1:.3f}"
            fo = f",fade=out:st={max(a, b - 0.3):.3f}:d=0.3:alpha=1" if opt["out"] else ""
            chain += (f";[{n}:v]format=rgba,split=2[c{n}][q{n}];[q{n}]alphaextract[al{n}]"
                      f";color=c=black:s={W}x{H}:r={FPS}:d={dd}[mb{n}];color=c=white:s={W}x{H}:r={FPS}:d={dd}[mw{n}]"
                      f";[mb{n}][mw{n}]overlay=x='{X}-{W}':y=0:eval=frame,format=rgb24,extractplanes=r[mr{n}]"
                      f";[al{n}][mr{n}]blend=all_mode=multiply[ak{n}];[c{n}][ak{n}]alphamerge{fo}[o{n}]"
                      f";[{cur}][o{n}]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[v{n}]")
            cur = f"v{n}"
            ch = m["bottom"] - m["top"] - 24
            cend = a + len(xs) * step + 0.35
            chain += (f";color=c=white:s=6x{ch}:r={FPS}:d={dd}[cu{n}]"
                      f";[{cur}][cu{n}]overlay=x='{XC}+4':y={m['top'] + 12}:eval=frame:enable='between(t,{a:.3f},{cend:.3f})'[w{n}]")
            cur = f"w{n}"
            continue
        if opt is not None:  # point already on screen from the previous shot: just keep it, dissolve out at the end
            fx = "format=rgba"
            if opt["in"]:
                fx += f",fade=in:st={a:.3f}:d=0.35:alpha=1"
            if opt["out"]:
                fx += f",fade=out:st={max(a, b - 0.3):.3f}:d=0.3:alpha=1"
        elif b - a < 1.5 or Path(png).name.split("_")[0] in ("frame", "sub", "cap"):
            fx = "format=rgba"  # frame and caption chunks: hard cut, fully opaque
        else:
            fo = max(a, b - 0.18)
            fx = f"format=rgba,fade=in:st={a:.3f}:d=0.2:alpha=1,fade=out:st={fo:.3f}:d=0.18:alpha=1"
        chain += (f";[{n}:v]{fx}[o{n}]"
                  f";[{cur}][o{n}]overlay=x={x}:y=0:enable='between(t,{a:.3f},{b:.3f})'[v{n}]")
        cur = f"v{n}"
    chain += f";[{cur}]format=yuv420p[out]"
    args += ["-filter_complex", chain, "-map", "[out]", "-frames:v", str(frames), "-r", str(FPS),
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an"]
    key = hashlib.sha1(json.dumps([str(a) for a in args[1:]] +
                                  [os.path.getmtime(a) for a in args if isinstance(a, str) and os.path.isfile(a)]
                                  ).encode()).hexdigest()[:16]
    cached = out.parent / "cache" / f"{key}.mp4"
    if not cached.exists():
        cached.parent.mkdir(exist_ok=True)
        tmp = cached.with_suffix(".part.mp4")
        run(args + [str(tmp)])
        os.replace(tmp, cached)
    shutil.copyfile(cached, out)


def assemble(shots, W, H, narration, out_mp4, work, music=None, log=print, tail_pad=0.0):
    ff = ffmpeg_exe()
    work.mkdir(parents=True, exist_ok=True)
    for f in work.glob("shot_*.mp4"):
        f.unlink()
    paths = [work / f"shot_{i:04d}.mp4" for i in range(len(shots))]
    done = [0]

    def job(i):
        _encode(ff, shots[i], W, H, paths[i], i)
        done[0] += 1
        print(f"\r  video {done[0]}/{len(shots)} shots", end="", flush=True)
    workers = max(1, (os.cpu_count() or 2) - 1)
    if os.name == "nt":  # fewer parallel ffmpeg launches = fewer antivirus hiccups
        workers = max(1, min(workers, 4))
    with ThreadPoolExecutor(max_workers=workers) as ex:
        list(ex.map(job, range(len(shots))))
    print()
    lst = work / "list.txt"
    lst.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in paths), encoding="utf-8")
    args = [ff, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(narration)]
    if music:
        args += ["-stream_loop", "-1", "-i", str(music)]
        af = (f"[1:a]apad=pad_dur={tail_pad + 1:.1f}[n];[2:a]volume=0.10[m];"
              f"[n][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,apad[a]")
    else:
        af = "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,apad[a]"
    args += ["-filter_complex", af, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
             "-ar", "48000", "-shortest", "-movflags", "+faststart", str(out_mp4)]
    run(args)
    log(f"  ✓ {out_mp4.name}")


def srt(man, path):
    def ts(x):
        ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    cues = []
    for s in man["sentences"]:
        text = s["display"]
        words = text.split()
        parts = [text] if len(text) <= 84 else [" ".join(words[:len(words) // 2]), " ".join(words[len(words) // 2:])]
        dur, t0, tot = s["end"] - s["start"], s["start"], sum(len(p) for p in parts)
        for p in parts:
            t1 = t0 + dur * len(p) / tot
            cues.append((t0, t1, p)); t0 = t1
    path.write_text("".join(f"{i}\n{ts(a)} --> {ts(b)}\n{t}\n\n" for i, (a, b, t) in enumerate(cues, 1)), encoding="utf-8")
