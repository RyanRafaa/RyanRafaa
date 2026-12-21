"""Restyle the trophy service's earned ranks without inventing scores or ranks."""

import argparse
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape
from profile_motion import animate_svg

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "trophies-data.json"
NS = {"s": "http://www.w3.org/2000/svg"}
SOURCE = "https://github-trophies.vercel.app/"


def fetch_trophies(username):
    url = SOURCE + "?" + urllib.parse.urlencode({"username": username, "theme": "darkhub", "column": 6})
    request = urllib.request.Request(url, headers={"User-Agent": "GitHub-Profile-Trophies"})
    with urllib.request.urlopen(request, timeout=45) as response:
        root = ET.fromstring(response.read())
    trophies = []
    for card in root.findall("s:svg", NS):
        labels = {node.get("y"): "".join(node.itertext()).strip() for node in card.findall("s:text", NS)}
        name, subtitle, value = (labels.get(y, "") for y in ("18", "85", "97"))
        rank_node = card.find("s:defs/s:linearGradient", NS)
        rank = rank_node.get("id") if rank_node is not None else "?"
        if not name or rank == "?" or subtitle == "Unknown":
            continue
        # This is the provider's progress to the next rank, expressed on an 80px bar.
        styles = " ".join(node.text or "" for node in card.findall("s:style", NS))
        progress = re.search(r"to\s*\{\s*width:\s*([\d.]+)px", styles)
        if progress is None:
            raise ValueError(f"Missing provider progress for {name}")
        trophies.append({"name": name, "rank": rank, "subtitle": subtitle, "value": value,
                         "progress": min(1.0, max(0.0, float(progress.group(1)) / 80))})
    if not trophies:
        raise ValueError("The trophy provider returned no earned trophies")
    return {"username": username, "source": url,
            "fetched_at": datetime.now(timezone.utc).isoformat(), "trophies": trophies}


def label(x, y, value, size=14, color="#E6EDF3", weight=400, anchor="middle", mono=False):
    family = "monospace" if mono else "Arial, sans-serif"
    return (f'<text x="{x}" y="{y}" fill="{color}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>')


def render(data):
    trophies = data["trophies"]
    columns = min(4, len(trophies))
    rows = (len(trophies) + columns - 1) // columns
    height = rows * 242 + 38
    # Icons are original SVG paths. All text, ranks and progress come from the provider.
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}" role="img" aria-labelledby="title desc">',
             '<title id="title">GitHub trophies</title>',
             '<desc id="desc">Earned ranks and scores from GitHub Profile Trophy, rendered in a custom blue theme.</desc>',
             '<defs><linearGradient id="blue" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#7DE9E9"/><stop offset=".5" stop-color="#00BFBF"/><stop offset="1" stop-color="#007F91"/></linearGradient>',
             '<radialGradient id="light" cx=".5" cy=".3" r=".65"><stop stop-color="#00BFBF" stop-opacity=".18"/><stop offset="1" stop-color="#00BFBF" stop-opacity="0"/></radialGradient></defs>']
    names = {"MultiLanguage": "Multi-language", "LongTimeUser": "Long-time user",
             "NewUser": "New user", "PullRequest": "Pull requests"}
    for index, trophy in enumerate(trophies):
        row, col = divmod(index, columns)
        row_size = min(columns, len(trophies) - row * columns)
        x = (1000 - row_size * 250) / 2 + col * 250 + 7
        y = row * 242 + 3
        rank = trophy["rank"]
        badge = "SECRET" if rank == "SECRET" else f"RANK {rank}"
        value = re.sub(r"(\d)pt$", r"\1", trophy["value"])
        value = re.sub(r"(\d)years$", r"\1 years", value)
        parts += [f'<g transform="translate({x} {y})">',
                  '<rect x=".5" y=".5" width="235" height="228" rx="12" fill="#11131B" stroke="#263246"/>',
                  '<rect x="1" y="1" width="234" height="226" rx="12" fill="url(#light)"/>',
                  '<rect x="20" y="17" width="36" height="3" rx="1.5" fill="url(#blue)"/>',
                  label(20, 43, names.get(trophy["name"], trophy["name"]), 15, weight=700, anchor="start"),
                  '<circle cx="117" cy="92" r="31" fill="#00BFBF" fill-opacity=".07" stroke="#00BFBF" stroke-opacity=".22"/>',
                  '<g transform="translate(96 70)" fill="none" stroke="url(#blue)" stroke-width="2.5" stroke-linejoin="round">',
                  '<path d="M9 3h24v15c0 9-5 14-12 14S9 27 9 18V3z"/>',
                  '<path d="M9 7H3v7c0 7 4 10 10 10M33 7h6v7c0 7-4 10-10 10M21 32v8M12 43h18M16 40h10"/>',
                  '</g>',
                  '<rect x="75" y="133" width="84" height="21" rx="10.5" fill="#00BFBF" fill-opacity=".12" stroke="#00BFBF" stroke-opacity=".35"/>',
                  label(117, 147, badge, 10, "#7DE9E9", 700, mono=True),
                  label(117, 175, trophy["subtitle"], 12, "#BCCBD6"),
                  label(117, 199, value, 17, "#E6EDF3", 700),
                  '<rect x="20" y="214" width="195" height="3" rx="1.5" fill="#202B3B"/>',
                  f'<rect x="20" y="214" width="{195 * trophy["progress"]:.2f}" height="3" rx="1.5" fill="url(#blue)"/>',
                  '</g>']
    parts += [label(500, height - 10, "GitHub Profile Trophy / earned ranks", 10, "#8B98A8", mono=True), '</svg>']
    return animate_svg("\n".join(parts))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Render the last verified provider data")
    args = parser.parse_args()
    if args.offline:
        data = json.loads(CACHE.read_text(encoding="utf-8"))
    else:
        try:
            data = fetch_trophies(os.environ.get("GH_USER", "RyanRafaa"))
        except (urllib.error.URLError, ET.ParseError, ValueError) as error:
            if not CACHE.exists():
                raise
            print(f"Provider unavailable; keeping last verified trophies: {error}")
            data = json.loads(CACHE.read_text(encoding="utf-8"))
        else:
            CACHE.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    (ROOT / "trophies.svg").write_text(render(data), encoding="utf-8")
    print(f'Rendered {len(data["trophies"])} verified trophies')


if __name__ == "__main__":
    main()
