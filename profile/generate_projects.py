"""Generate all eight project cards; then run localize_profile.py."""

from pathlib import Path
from xml.sax.saxutils import escape

from localize_profile import translate
from profile_motion import animate_svg

ROOT = Path(__file__).resolve().parent
PROJECTS = [
    {
        "file": "project-payments", "title": "Payment Platform", "height": 430,
        "lines": [
            "Banco do Brasil and Asaas integrations.",
            "Extensible payment provider architecture.",
            "Next.js frontend and webhook processing.",
            "Redis / BullMQ for background queues.",
            "Idempotency and concurrency handling.",
            "Graylog logging and operational metrics.",
        ],
        "label": "PAYMENT INTEGRATIONS / RELIABILITY",
        "tags": ["Next.js", "Redis", "BullMQ", "Webhooks", "Graylog", "Metrics", "Idempotency", "Concurrency"],
        "color": "#00BFBF",
        "description": "Payment platform integrated with Banco do Brasil and Asaas, designed for additional providers, with a Next.js frontend, webhooks, Redis and BullMQ queues, Graylog logging, metrics, idempotency and concurrency handling.",
    },
    {
        "file": "project-streamer", "title": "Streamer Platform", "height": 430,
        "lines": [
            "Points shop, rewards and point-based draws.",
            "Python Twitch bot for points and activity.",
            "Admin panel for viewer and entry tracking.",
            "Point economy and participation controls.",
            "3D animations and PostgreSQL storage.",
        ],
        "label": "POINT ECONOMY / ADMIN PANEL",
        "tags": ["Python", "Next.js", "NestJS", "Tailwind", "3D", "PostgreSQL", "WebSockets"],
        "color": "#0077B5",
        "description": "Streamer platform with a points shop, reward redemption and point-based draws; a Python Twitch bot calculates points and tracks activity, while an admin panel manages viewer tracking, participation and the points economy. Built with Next.js, NestJS, Tailwind, 3D animations, PostgreSQL and WebSockets.",
    },
    {
        "file": "project-mobile", "title": "Customer Mobile App", "height": 430,
        "lines": [
            "Customer SIM and paid streaming services.",
            "Expo / React Native app for Android/iOS.",
            "Owned builds and app store submissions.",
            "Prepared Apple and Google store forms.",
            "Published and maintained the mobile app.",
        ],
        "label": "BUILDS / STORE PUBLICATION",
        "tags": ["Expo", "React Native", "Android", "iOS", "App builds", "Store submission"],
        "color": "#4ADE80",
        "description": "Customer app for SIM-related services and paid streaming subscriptions, built with Expo and React Native for Android and iOS. Responsible for app builds, developer-account forms, store submissions, publication and maintenance.",
    },
    {
        "file": "project-extension", "title": "Chrome Extensions", "height": 430,
        "lines": [
            "Two extensions: streamer sites and Amazon.",
            "Streamer workflows and product lookups.",
            "Real-time updates via WebSockets.",
            "PostgreSQL and MongoDB data storage.",
            "Owned publication of one extension.",
        ],
        "label": "TWO EXTENSIONS / ONE PUBLICATION",
        "tags": ["Vite", "TypeScript", "WebSockets", "Tailwind", "Chrome API", "PostgreSQL", "MongoDB"],
        "color": "#F472B6",
        "description": "Two Chrome extension projects: one for a streamer website and one for Amazon product lookups, built with Vite, TypeScript, WebSockets, Tailwind, Chrome API, PostgreSQL and MongoDB. Responsible for publishing one of the extensions.",
    },
    {
        "file": "project-obs",
        "title": "Counter-Strike OBS Overlay",
        "lines": ["HLTV match data collected with Python.", "React overlay with live socket updates.",
                  "URL-based collection for OBS broadcasts."],
        "label": "REAL-TIME MATCH DATA",
        "tags": ["Python", "React", "Sockets", "HLTV", "OBS", "Cloudflare"],
        "color": "#00BFBF",
        "description": "Counter-Strike match overlay for OBS: Python collects data from Cloudflare-protected HLTV pages, React renders the overlay, and sockets deliver live updates.",
    },
    {
        "file": "project-cs-cases",
        "title": "CS Case-Opening Lab",
        "lines": ["Casino-style case-opening simulation.", "Probability models and payout logic.",
                  "House edge and player-win scenarios."],
        "label": "PERSONAL STUDY",
        "tags": ["Probabilities", "Payout logic", "House edge", "Simulation"],
        "color": "#B9A1FF",
        "description": "Personal study project exploring Counter-Strike case openings, probability models, payout logic, house edge and player-win scenarios.",
    },
    {
        "file": "project-raffles",
        "title": "Raffles & E-commerce",
        "lines": ["Contributed to raffles and online sales.", "Payment gateway and randomized draws.",
                  "Steam API with 3D item previews."],
        "label": "CONTRIBUTOR",
        "tags": ["NestJS", "Next.js", "Vue.js", "Node.js", "Elysia", "Bun", "Steam API", "3D"],
        "color": "#FFCA80",
        "description": "Contributed to raffles and e-commerce with NestJS, Next.js, Vue.js, plain Node.js, Elysia and Bun, including payment gateway integration, randomized draws and 3D item previews through the Steam API.",
    },
    {
        "file": "project-mvno",
        "title": "MVNO Telecom Platform",
        "lines": ["Telecom and streaming product management.", "Multiple SIM providers for licensees.",
                  "Provider integrations for B2B and B2C."],
        "label": "B2B / B2C TELECOM",
        "tags": ["NestJS", "Next.js", "Tailwind", "Prisma", "Redis", "Queues"],
        "color": "#82E4B8",
        "description": "MVNO platform for B2B and B2C: telecom and streaming product management, multiple SIM providers for licensees, provider integrations, NestJS, Next.js, Tailwind, Prisma and Redis-backed queues.",
    },
]


def text(x, y, value, size=14, color="#C1D9DF", weight=400, mono=False, anchor="start"):
    family = "Consolas,monospace" if mono else "Arial,sans-serif"
    return (f'<text x="{x}" y="{y}" fill="{color}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(value)}</text>')


def render(project):
    color = project["color"]
    height = project.get("height", 330)
    extended = height > 330
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="430" height="{height}" viewBox="0 0 430 {height}" role="img" aria-labelledby="project-title project-desc">',
           f'<title id="project-title">{escape(project["title"])}</title>',
           f'<desc id="project-desc">{escape(project["description"])}</desc>',
           f'<defs><linearGradient id="t"><stop stop-color="{color}" stop-opacity="0"/><stop offset=".5" stop-color="{color}"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient>',
           f'<radialGradient id="g" cx="1" cy="0" r=".9"><stop stop-color="{color}" stop-opacity=".14"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient></defs>',
           f'<rect x=".5" y=".5" width="429" height="{height - 1}" rx="12" fill="#11131B" stroke="#263246"/>',
           f'<rect x="1" y="1" width="428" height="{height - 2}" rx="12" fill="url(#g)"/>',
           '<rect x="24" y="22" width="382" height="2" fill="url(#t)"/>',
           text(24, 59, project["title"], 20, "#E6F7F7", 700)]
    for i, line in enumerate(project["lines"]):
        out.append(text(24, 90 + i * (24 if extended else 25), line))
    divider, label_y, tag_y = (230, 256, 290) if extended else (161, 187, 224)
    out += [f'<path d="M24 {divider}H406" stroke="#263246"/>',
            text(24, label_y, project["label"], 11, color, 700, True)]
    x, y = 24, tag_y
    for tag in project["tags"]:
        width = max(len(tag), len(translate(tag))) * 7 + 26
        if x + width > 406:
            x, y = 24, y + 34
        if y + 25 > height - 24:
            raise ValueError(f"Tags exceed the card height: {project['file']}")
        out += [f'<rect x="{x}" y="{y}" width="{width}" height="25" rx="12.5" fill="{color}" fill-opacity=".08" stroke="{color}" stroke-opacity=".4"/>',
                text(x + width / 2, y + 17, tag, 11, color, 500, True, "middle")]
        x += width + 9
    out.append("</svg>")
    return animate_svg("\n".join(out))


if __name__ == "__main__":
    for project in PROJECTS:
        (ROOT / (project["file"] + ".svg")).write_text(render(project), encoding="utf-8")
        print(f'Generated {project["file"]}')
