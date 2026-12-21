"""Generate the bilingual stack cards with brand colors and native SVG motion."""

from pathlib import Path
from xml.sax.saxutils import escape

from profile_motion import animate_svg

ROOT = Path(__file__).resolve().parent

# This is a technology inventory, not a proficiency score.
GROUPS = [
    ("LANGUAGES", "LINGUAGENS", "The foundations", "As bases", "#00BFBF", [
        ("TypeScript", "#65B6FF"), ("JavaScript", "#F7DF1E"), ("SQL", "#8BD8FF"),
        ("Python", "#FFD36A"), ("Java", "#FF9C72")]),
    ("FRONTEND / MOBILE", "FRONTEND / MOBILE", "Web, mobile & desktop", "Web, mobile e desktop", "#73DCFF", [
        ("React", "#61DAFB"), ("Next.js", "#E6EDF3"), ("Vue.js", "#66D9A5"),
        ("Angular", "#FF83A4"), ("Vite", "#BEA2FF"), ("Tailwind", "#67E8F9"),
        ("Expo", "#B4C9FF"), ("Electron", "#A8E4ED")]),
    ("BACKEND / ARCHITECTURE", "BACKEND / ARQUITETURA", "APIs, integrations & systems", "APIs, integrações e sistemas", "#B9A1FF", [
        ("Node.js", "#8DDD97"), ("NestJS", "#FF83A4"), ("Express", "#D6E3ED"),
        ("Elysia", "#D4B1FF"), ("REST APIs", "#7DE9E9"), ("OpenAPI/Swagger", "#B1E792"),
        ("WebSockets", "#A1C4FF"), ("BullMQ", "#FFBD86")]),
    ("DATA / CLOUD / SECURITY", "DADOS / CLOUD / SEGURANÇA", "Storage, infrastructure & trust", "Dados, infraestrutura e segurança", "#FFCA80", [
        ("PostgreSQL", "#8FBDEB"), ("MySQL", "#FFCA80"), ("Prisma", "#A4D6E8"),
        ("Redis", "#FF9292"), ("AWS EC2", "#FFBD69"), ("AWS S3", "#FFBD69"),
        ("Docker", "#72C6FF"), ("JWT", "#FF9CE0"), ("Authentication", "#8CE5C1"),
        ("Encryption", "#BEA2FF")]),
    ("TOOLS / PRACTICES", "FERRAMENTAS / PRÁTICAS", "Build, test & deliver", "Construir, testar e entregar", "#82E4B8", [
        ("Git", "#FF9A83"), ("GitHub Actions", "#93BAFF"), ("Jest", "#FF9CAE"),
        ("Playwright", "#9AE6A5"), ("Jira", "#89B4FF"), ("Figma", "#D1A3FF"),
        ("Linux", "#F6D779"), ("WSL", "#81D9EF")]),
]


def text(x, y, value, size=16, fill="#E6EDF3", weight=500, extra=""):
    return (f'<text x="{x}" y="{y}" fill="{fill}" font-family="Consolas,monospace" '
            f'font-size="{size}" font-weight="{weight}" {extra}>{escape(value)}</text>')


def make_stack(portuguese=False):
    lang = "pt-BR" if portuguese else "en"
    title = "Da interface à infraestrutura." if portuguese else "From interface to infrastructure."
    caption = "Uma stack para construir, integrar e entregar." if portuguese else "A stack to build, integrate and ship."
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="724" viewBox="0 0 1000 724" role="img" aria-labelledby="stack-title stack-desc" xml:lang="{lang}">',
           '<title id="stack-title">Technology stack / Ryan Rafael</title>',
           f'<desc id="stack-desc">{escape(caption)} ' + escape("; ".join(", ".join(name for name, _ in group[5]) for group in GROUPS)) + '</desc>',
           '<defs><linearGradient id="stack-heading"><stop stop-color="#E6FFFF"/><stop offset=".5" stop-color="#00BFBF"/><stop offset="1" stop-color="#B9A1FF"/></linearGradient>',
           '<style>@media(prefers-reduced-motion:reduce){.stack-moving{display:none}}</style></defs>',
           '<rect x=".5" y=".5" width="999" height="723" rx="12" fill="#11131B" stroke="#263246"/>',
           text(30, 42, title, 26, "url(#stack-heading)", 700),
           text(30, 69, caption, 13, "#8B98A8"),
           '<path d="M30 88H970" stroke="#263246"/>']
    number = 0
    for row, group in enumerate(GROUPS):
        en, pt, hint_en, hint_pt, color, technologies = group
        y = 105 + row * 120
        heading = pt if portuguese else en
        hint = hint_pt if portuguese else hint_en
        gradient = f"category-{row}"
        out += [f'<defs><linearGradient id="{gradient}"><stop stop-color="{color}"/><stop offset="1" stop-color="#E5FFFF"/></linearGradient></defs>',
                f'<rect x="29" y="{y + 5}" width="3" height="60" rx="1.5" fill="{color}" opacity=".75"/>',
                text(44, y + 17, f"0{row + 1}", 11, color, 700),
                text(44, y + 42, heading, 13, f"url(#{gradient})", 700),
                text(44, y + 64, hint, 10, "#8B98A8")]
        x, line = 285, 0
        for name, brand in technologies:
            display = {"Authentication": "Autenticação", "Encryption": "Criptografia"}.get(name, name) if portuguese else name
            width = round(len(display) * 9.65 + 26)
            if x + width > 970:
                x, line = 285, line + 1
            top = y + line * 38
            shimmer = f"shine-{number}"
            out += [f'<defs><linearGradient id="{shimmer}" gradientUnits="userSpaceOnUse" x1="{x - 80}" x2="{x + 80}">',
                    '<stop stop-color="#FFFFFF" stop-opacity="0"/><stop offset=".5" stop-color="#FFFFFF" stop-opacity=".85"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/>',
                    f'<animateTransform attributeName="gradientTransform" type="translate" values="-260 0;720 0;720 0" keyTimes="0;.65;1" dur="8s" begin="-{number * .19:.2f}s" repeatCount="indefinite"/>',
                    '</linearGradient></defs>',
                    f'<rect x="{x}" y="{top}" width="{width}" height="29" rx="7" fill="{brand}" fill-opacity=".045" stroke="{brand}" stroke-opacity=".25"/>',
                    text(x + 13, top + 20, display, 16, brand, 600),
                    text(x + 13, top + 20, display, 16, f"url(#{shimmer})", 600, 'class="stack-moving"')]
            x += width + 9
            number += 1
        if line > 1:
            raise ValueError(f"Stack row needs more than two lines: {heading}")
        if row < len(GROUPS) - 1:
            out += [f'<path d="M44 {y + 99}H970" stroke="#263246" stroke-opacity=".65"/>',
                    f'<circle cx="44" cy="{y + 99}" r="2" fill="{color}" class="stack-moving">',
                    f'<animate attributeName="cx" values="44;970;970" keyTimes="0;.7;1" dur="10s" begin="-{row * 1.6}s" repeatCount="indefinite"/>',
                    '<animate attributeName="opacity" values="0;.7;0" dur="10s" repeatCount="indefinite"/>',
                    '</circle>']
    out.append('</svg>')
    return animate_svg("\n".join(out))


if __name__ == "__main__":
    for portuguese, name in [(False, "stack.svg"), (True, "stack.pt-BR.svg")]:
        (ROOT / name).write_text(make_stack(portuguese), encoding="utf-8")
        print(f"Generated {name}")
