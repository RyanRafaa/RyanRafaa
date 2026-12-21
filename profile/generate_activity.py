"""Render the official public GitHub calendar, preserving every date and level."""

import argparse
import json
import math
import os
import re
import urllib.request
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from xml.sax.saxutils import escape

from profile_motion import animate_svg

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "activity-data.json"
USER = os.environ.get("GH_USER", "RyanRafaa")
PANEL, TEXT, MUTED = "#11131B", "#E6EDF3", "#8B98A8"
COLORS = ["#18202C", "#06484E", "#007E87", "#00BFBF", "#7DE9E9"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells, self.tooltips = {}, {}
        self.tip, self.tip_text = None, []
        self.in_total, self.total_text = False, []
        self.start, self.end = None, None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "data-from" in attrs:
            self.start, self.end = attrs["data-from"][:10], attrs["data-to"][:10]
        if attrs.get("id") == "js-contribution-activity-description":
            self.in_total = True
        if tag in ("td", "rect") and attrs.get("data-date"):
            self.cells[attrs["id"]] = {"date": attrs["data-date"], "level": int(attrs["data-level"])}
        if tag == "tool-tip":
            self.tip, self.tip_text = attrs.get("for"), []

    def handle_data(self, value):
        if self.tip:
            self.tip_text.append(value)
        if self.in_total:
            self.total_text.append(value)

    def handle_endtag(self, tag):
        if tag == "h2":
            self.in_total = False
        if tag == "tool-tip" and self.tip:
            self.tooltips[self.tip] = " ".join(self.tip_text).strip()
            self.tip = None

    def calendar(self):
        days = []
        for cell_id, cell in self.cells.items():
            tooltip = self.tooltips.get(cell_id, "")
            match = re.match(r"(No|[\d,]+) contributions? on ", tooltip)
            if not match:
                raise ValueError(f"Missing contribution count for {cell['date']}")
            count = 0 if match[1] == "No" else int(match[1].replace(",", ""))
            days.append({**cell, "contributionCount": count})
        total = re.search(r"([\d,]+)\s+contributions?", " ".join(self.total_text))
        if not total or not self.start or not self.end:
            raise ValueError("Official calendar markup changed; refusing to invent values")
        return {"days": sorted(days, key=lambda day: day["date"]),
                "last_year": int(total[1].replace(",", "")), "start": self.start, "end": self.end}


def request(url, token=None):
    headers = {"User-Agent": "RyanRafaa-Profile", "Accept-Language": "en-US"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=45) as response:
        return response.read().decode("utf-8")


def fetch_data():
    source = f"https://github.com/users/{USER}/contributions"
    parser = CalendarParser()
    parser.feed(request(source))
    data = parser.calendar()
    # The same visibility as the public profile; no authenticated calendar discrepancy.
    user = json.loads(request(f"https://api.github.com/users/{USER}",
                              os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")))
    data.update(username=USER, source=source, fetched_at=datetime.now(timezone.utc).isoformat(),
                repos=user["public_repos"], followers=user["followers"])
    validate(data)
    return data


def validate(data):
    days = data["days"]
    dates = [date.fromisoformat(day["date"]) for day in days]
    if not dates or dates != sorted(set(dates)):
        raise ValueError("Calendar dates must be unique and chronological")
    expected = [date.fromisoformat(data["start"]) + timedelta(days=i)
                for i in range((date.fromisoformat(data["end"]) - date.fromisoformat(data["start"])).days + 1)]
    if dates != expected:
        raise ValueError("Calendar has missing days or includes dates outside its displayed period")
    if sum(day["contributionCount"] for day in days) != data["last_year"]:
        raise ValueError("Daily counts disagree with GitHub's official total")
    for day in days:
        if not 0 <= day["level"] <= 4 or day["contributionCount"] < 0:
            raise ValueError("Invalid GitHub calendar value")
        if (day["contributionCount"] == 0) != (day["level"] == 0):
            raise ValueError("Contribution level disagrees with its daily count")


def grid(data):
    first = date.fromisoformat(data["start"])
    sunday = first - timedelta(days=(first.weekday() + 1) % 7)
    cells = []
    for day in data["days"]:
        current = date.fromisoformat(day["date"])
        offset = (current - sunday).days
        cells.append({**day, "week": offset // 7, "weekday": offset % 7})
    return cells, cells[-1]["week"] + 1


def text(x, y, value, size=12, color=TEXT, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-family="Consolas,monospace" '
            f'font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>')


def shell(height, body, data, title):
    desc = f'{data["start"]} to {data["end"]}: {data["last_year"]} contributions. Source: {data["source"]}'
    return animate_svg(f'<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="{height}" '
                       f'viewBox="0 0 1024 {height}" role="img" aria-labelledby="title desc">'
                       f'<title id="title">{title}</title><desc id="desc">{escape(desc)}</desc>'
                       f'<rect x=".5" y=".5" width="1023" height="{height - 1}" rx="12" fill="{PANEL}" '
                       f'stroke="#263246"/>{body}</svg>')


def summary(data):
    active, longest, streak = 0, 0, 0
    for day in data["days"]:
        if day["contributionCount"]:
            active += 1
            streak += 1
            longest = max(longest, streak)
        else:
            streak = 0
    return active, longest, data["last_year"] / active if active else 0


def write_stats(data):
    active, _, _ = summary(data)
    cards = [("CONTRIBUTIONS", data["last_year"], "last 12 months", "#00BFBF"),
             ("ACTIVE DAYS", active, "days with contributions", "#7DE9E9"),
             ("REPOSITORIES", data["repos"], "public projects", "#B9A1FF"),
             ("FOLLOWERS", data["followers"], "developer network", "#82E4B8")]
    body = ""
    for i, (label, value, caption, color) in enumerate(cards):
        x = 20 + i * 248
        body += f'<rect x="{x}" y="16" width="240" height="124" rx="10" fill="{PANEL}" stroke="#263246"/>'
        body += f'<rect x="{x + 18}" y="30" width="36" height="3" rx="1.5" fill="{color}"/>'
        body += text(x + 18, 79, f"{value:,}", 34, TEXT, 700)
        body += text(x + 18, 105, label, 12, color, 700)
        body += text(x + 18, 125, caption, 10, MUTED)
    (ROOT / "stats.svg").write_text(shell(156, body, data, "GitHub statistics"), encoding="utf-8")


def month_markers(cells):
    markers, previous = [], None
    for cell in cells:
        current = date.fromisoformat(cell["date"])
        key = (current.year, current.month)
        if key != previous:
            markers.append((cell["week"], MONTHS[current.month - 1]))
            previous = key
    # A partial December at each end is valid; avoid overlapping labels in tiny partial weeks.
    return [item for i, item in enumerate(markers) if i == len(markers) - 1 or markers[i + 1][0] - item[0] >= 2]


def write_streak(data):
    _, longest, _ = summary(data)
    recent = list(data["days"])
    # An unfinished day with zero activity does not break yesterday's ongoing streak.
    if recent and recent[-1]["contributionCount"] == 0:
        recent.pop()
    current = 0
    for day in reversed(recent):
        if not day["contributionCount"]:
            break
        current += 1
    body = text(28, 32, "CONTRIBUTION STREAKS", 12, "#00BFBF", 700)
    for x, value, label, caption in [
        (174, data["last_year"], "TOTAL CONTRIBUTIONS", "last year"),
        (512, current, "CURRENT STREAK", "consecutive days"),
        (850, longest, "LONGEST STREAK", "consecutive days"),
    ]:
        body += text(x, 91, f"{value:,}", 35, "#7DE9E9", 700, "middle")
        body += text(x, 119, label, 12, TEXT, 700, "middle")
        body += text(x, 143, caption, 10, MUTED, anchor="middle")
    body += '<path d="M342 57v91M682 57v91" stroke="#263246"/>'
    (ROOT / "streak.svg").write_text(shell(174, body, data, "GitHub contribution streaks"), encoding="utf-8")


def write_heatmap(data):
    cells, weeks = grid(data)
    pitch, left, top = 928 / weeks, 62, 76
    size = min(14, pitch - 4)
    body = text(28, 32, "CONTRIBUTIONS OVER THE LAST YEAR", 12, "#00BFBF", 700)
    body += text(996, 32, f'{data["last_year"]:,} contributions', 12, MUTED, anchor="end")
    for week, month in month_markers(cells):
        body += text(left + week * pitch, 61, month, 10, MUTED)
    for weekday, name in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        body += text(22, top + weekday * 18 + 11, name, 9, MUTED)
    for cell in cells:
        x, y = left + cell["week"] * pitch, top + cell["weekday"] * 18
        value, day = cell["contributionCount"], cell["date"]
        body += (f'<rect data-date="{day}" data-count="{value}" data-level="{cell["level"]}" '
                 f'x="{x:.2f}" y="{y}" width="{size:.2f}" height="14" rx="2" fill="{COLORS[cell["level"]]}">'
                 f'<title>{day}: {value} contributions</title></rect>')
    body += text(28, 237, f'{data["start"]} / {data["end"]}', 10, MUTED)
    body += text(842, 237, "less", 10, MUTED)
    for i, color in enumerate(COLORS):
        body += f'<rect x="{879 + i * 16}" y="226" width="12" height="12" rx="2" fill="{color}"/>'
    body += text(965, 237, "more", 10, MUTED)
    (ROOT / "heatmap.svg").write_text(shell(258, body, data, "GitHub contribution calendar"), encoding="utf-8")


def polygon(points, fill, opacity=1):
    coords = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
    return f'<polygon points="{coords}" fill="{fill}" opacity="{opacity}" stroke="#11131B" stroke-width=".65"/>'


def write_3d(data):
    cells, weeks = grid(data)
    active, longest, average = summary(data)
    body = text(28, 32, "CONTRIBUTIONS OVER THE LAST YEAR / 3D", 12, "#00BFBF", 700)
    body += text(996, 32, f'{data["last_year"]:,} contributions', 12, MUTED, anchor="end")
    for x, value, caption in [(28, active, "active days"), (206, f"{longest} days", "longest streak"),
                              (398, f"{average:.1f}", "per active day")]:
        body += text(x, 73, value, 23, TEXT, 700) + text(x, 94, caption, 10, MUTED)
    step = 886 / weeks
    maximum = max(cell["contributionCount"] for cell in cells)
    # The exact same week/day coordinates as 2D, projected onto an isometric plane.
    def position(cell):
        return 45 + cell["week"] * step + cell["weekday"] * 9, 219 + cell["week"] * 2.1 - cell["weekday"] * 7.8

    for cell in sorted(cells, key=lambda c: position(c)[1]):
        x, y = position(cell)
        count = cell["contributionCount"]
        height = 0 if not count else 3 + 78 * math.sqrt(count / maximum)
        a, b, c, d = (x, y), (x + step - 2, y + 1.85), (x + step + 5, y - 4.4), (x + 7, y - 6.25)
        a1, b1, c1, d1 = [(px, py - height) for px, py in (a, b, c, d)]
        color = COLORS[cell["level"]]
        body += f'<g data-date="{cell["date"]}" data-count="{count}" data-level="{cell["level"]}">'
        body += f'<title>{cell["date"]}: {count} contributions</title>'
        if height:
            body += polygon([a, b, b1, a1], color, .7)
            body += polygon([b, c, c1, b1], color, .45)
        body += polygon([a1, b1, c1, d1], color)
        body += '</g>'
    for week, month in month_markers(cells):
        body += text(45 + week * step, 241 + week * 2.1, month, 10, MUTED)
    body += text(28, 366, "Same dates and counts as the 2D calendar. Height = contributions per day.", 10, MUTED)
    (ROOT / "heatmap-3d.svg").write_text(shell(386, body, data, "3D GitHub contribution calendar"), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Render the last verified calendar")
    args = parser.parse_args()
    activity = json.loads(CACHE.read_text(encoding="utf-8")) if args.offline else fetch_data()
    validate(activity)
    write_stats(activity)
    write_streak(activity)
    write_heatmap(activity)
    write_3d(activity)
    if not args.offline:
        CACHE.write_text(json.dumps(activity, indent=2) + "\n", encoding="utf-8")
    print(f'{len(activity["days"])} verified days; {activity["last_year"]} contributions; '
          f'{activity["start"]} to {activity["end"]}')
