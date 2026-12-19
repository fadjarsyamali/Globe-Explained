"""Publishing calendar: picks the next free slots in the audience's time zone and keeps SCHEDULE.md up to date."""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
except ImportError:  # Python < 3.9
    ZoneInfo = None

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "schedule.json"
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def load():
    return json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {"items": []}


def save(state, cfg):
    state["items"].sort(key=lambda x: x["publish_at"])
    STATE.write_text(json.dumps(state, indent=1, ensure_ascii=False), encoding="utf-8")
    write_calendar(state, cfg)


def tz(cfg):
    try:
        return ZoneInfo(cfg.get("audience_timezone", "America/New_York"))
    except Exception as e:
        raise SystemExit(f"Time zone problem ({e}). On Windows run: pip install tzdata")


def next_slot(cfg, slots, after, taken):
    """First slot (from cfg slots like {"weekday":"Tue","time":"11:30"}) later than `after` (aware) and not taken."""
    z = tz(cfg)
    start = after.astimezone(z)
    for day in range(0, 60):
        d = (start + timedelta(days=day)).date()
        for s in sorted(slots, key=lambda s: s["time"]):
            if DAYS[d.weekday()] != s["weekday"][:3].title():
                continue
            hh, mm = map(int, s["time"].split(":"))
            when = datetime(d.year, d.month, d.day, hh, mm, tzinfo=z)
            iso = when.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            if when > after and iso not in taken:
                return when, iso
    raise SystemExit("No free slot in the next 60 days: check long_slots / short_slots in autopilot_config.json")


def plan(cfg, ep_id, title, shorts):
    """Book a long-form slot (at least min_lead_hours from now) and Shorts slots after it. Returns the entries."""
    state = load()
    state["items"] = [x for x in state["items"] if x.get("episode") != ep_id or x.get("video_id")]
    booked = {x["id"] for x in state["items"]}
    taken = {x["publish_at"] for x in state["items"]}
    after = datetime.now(timezone.utc) + timedelta(hours=cfg.get("min_lead_hours", 24))
    new = []
    if ep_id not in booked:
        when, iso = next_slot(cfg, cfg["long_slots"], after, taken)
        taken.add(iso)
        new.append({"id": ep_id, "episode": ep_id, "kind": "long", "title": title, "publish_at": iso})
        after = when
    else:
        after = max(after, datetime.fromisoformat(next(x["publish_at"] for x in state["items"]
                                                         if x["id"] == ep_id).replace("Z", "+00:00")))
    for sid, stitle in shorts:
        if sid in booked:
            continue
        when, iso = next_slot(cfg, cfg["short_slots"], after + timedelta(hours=2), taken)
        taken.add(iso)
        new.append({"id": sid, "episode": ep_id, "kind": "short", "title": stitle, "publish_at": iso})
        after = when
    state["items"] += new
    save(state, cfg)
    return [x for x in state["items"] if x["episode"] == ep_id]


def mark(cfg, item_id, **fields):
    state = load()
    for x in state["items"]:
        if x["id"] == item_id:
            x.update(fields)
    save(state, cfg)


def local(cfg, iso):
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(tz(cfg))


def write_calendar(state, cfg):
    z = cfg.get("audience_timezone", "America/New_York")
    rows = ["# Publishing schedule", "",
            f"Times are in **{z}** (the audience's time zone). Jakarta time (WIB) is shown too.", "",
            "| When (audience) | WIB | Type | ID | Title | Status |", "|---|---|---|---|---|---|"]
    try:
        wib = ZoneInfo("Asia/Jakarta")
    except Exception:
        wib = None
    for x in state["items"]:
        w = local(cfg, x["publish_at"])
        j = w.astimezone(wib).strftime("%a %d %b %H:%M") if wib else ""
        status = f"uploaded ({x['video_id']})" if x.get("video_id") else "waiting for upload"
        rows.append(f"| {w.strftime('%a %d %b %Y %H:%M')} | {j} | {x['kind']} | {x['id']} | {x['title']} | {status} |")
    rows += ["", "Uploaded videos stay **private** until their time, then YouTube publishes them automatically.",
             "Not uploaded yet? Upload in YouTube Studio and pick *Schedule* with the time above."]
    (ROOT / "SCHEDULE.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
