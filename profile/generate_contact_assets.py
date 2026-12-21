"""Generate high-contrast resume buttons and matching animated profile footers."""

from pathlib import Path
from xml.sax.saxutils import escape

from profile_motion import animate_svg

ROOT = Path(__file__).resolve().parent


def resume_button(label):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="210" height="34" viewBox="0 0 210 34" role="img" aria-label="{escape(label)}">
<rect x=".5" y=".5" width="209" height="33" rx="3" fill="#00BFBF" stroke="#7DE9E9" stroke-opacity=".4"/>
<g stroke="#07131F" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" fill="none">
<path d="M18 7h9l4 4v16H18zM27 7v5h4M24 15v8m-3-3 3 3 3-3"/>
</g>
<text x="122" y="21" text-anchor="middle" fill="#07131F" font-family="Arial,sans-serif" font-size="12" font-weight="800" letter-spacing=".8">{escape(label)}</text>
</svg>'''


def footer(portuguese=False):
    title = "Obrigado pela visita." if portuguese else "Thanks for visiting."
    subtitle = "Vamos construir algo que faça a diferença." if portuguese else "Let’s build something meaningful."
    wave = "M30 133 C150 105 235 161 350 133 S550 105 670 133 S850 161 970 133"
    wave_two = "M30 133 C150 161 235 105 350 133 S550 161 670 133 S850 105 970 133"
    return animate_svg(f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="180" viewBox="0 0 1000 180" role="img" aria-labelledby="footer-title footer-desc">
<title id="footer-title">{escape(title)}</title><desc id="footer-desc">{escape(subtitle)}</desc>
<defs>
<linearGradient id="footer-text"><stop stop-color="#E6FFFF"/><stop offset=".5" stop-color="#00BFBF"/><stop offset="1" stop-color="#7DE9E9"/></linearGradient>
<linearGradient id="footer-wave"><stop stop-color="#00BFBF" stop-opacity="0"/><stop offset=".3" stop-color="#00BFBF"/><stop offset=".6" stop-color="#7DE9E9"/><stop offset="1" stop-color="#00BFBF" stop-opacity="0"/></linearGradient>
<radialGradient id="footer-light" cx=".5" cy=".8" r=".7"><stop stop-color="#00BFBF" stop-opacity=".11"/><stop offset="1" stop-color="#00BFBF" stop-opacity="0"/></radialGradient>
<style>@media(prefers-reduced-motion:reduce){{.footer-moving{{display:none}}}}</style>
</defs>
<rect x=".5" y=".5" width="999" height="179" rx="12" fill="#11131B" stroke="#263246"/>
<rect x="1" y="1" width="998" height="178" rx="12" fill="url(#footer-light)"/>
<text x="500" y="58" text-anchor="middle" fill="url(#footer-text)" font-family="Arial,sans-serif" font-size="30" font-weight="700">{escape(title)}</text>
<text x="500" y="87" text-anchor="middle" fill="#B9D5DE" font-family="Arial,sans-serif" font-size="16">{escape(subtitle)}</text>
<path d="{wave}" fill="none" stroke="url(#footer-wave)" stroke-width="1.5" opacity=".2"/>
<g class="footer-moving" fill="none">
<path d="{wave}" stroke="url(#footer-wave)" stroke-width="2">
<animate attributeName="d" values="{wave};{wave_two};{wave}" dur="9s" repeatCount="indefinite"/>
</path>
<path d="{wave}" stroke="#7DE9E9" stroke-width="2.5" stroke-linecap="round" pathLength="100" stroke-dasharray="3 97">
<animate attributeName="d" values="{wave};{wave_two};{wave}" dur="9s" repeatCount="indefinite"/>
<animate attributeName="stroke-dashoffset" values="0;-100" dur="6s" repeatCount="indefinite"/>
</path>
</g>
<circle cx="500" cy="133" r="4" fill="#00BFBF"/>
<circle cx="500" cy="133" r="8" fill="none" stroke="#00BFBF" stroke-opacity=".45" class="footer-moving">
<animate attributeName="r" values="6;17;6" dur="4s" repeatCount="indefinite"/>
<animate attributeName="opacity" values=".6;0;.6" dur="4s" repeatCount="indefinite"/>
</circle>
</svg>''')


if __name__ == "__main__":
    for portuguese, suffix, label in [(False, "", "DOWNLOAD RESUME"), (True, ".pt-BR", "BAIXAR CURRÍCULO")]:
        (ROOT / f"resume-button{suffix}.svg").write_text(resume_button(label) + "\n", encoding="utf-8")
        (ROOT / f"footer{suffix}.svg").write_text(footer(portuguese), encoding="utf-8")
        print(f"Generated contact assets: {suffix or 'en'}")
