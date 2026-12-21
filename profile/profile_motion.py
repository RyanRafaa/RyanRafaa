"""Native SVG motion shared by static cards and daily generated graphics."""

from pathlib import Path
import xml.etree.ElementTree as ET

NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)


def element(tag, **attrs):
    return ET.Element(f"{{{NS}}}{tag}", {key.replace("_", "-"): str(value) for key, value in attrs.items()})


def animate(parent, attribute, values, duration, offset=0):
    parent.append(element("animate", attributeName=attribute, values=values, dur=f"{duration}s",
                          begin=f"-{offset}s", repeatCount="indefinite"))


def decorate(surface, defs, width, height, index, x=0, y=0):
    suffix = str(index)
    clip_id = "motion-clip-" + suffix
    clip = element("clipPath", id=clip_id)
    clip.append(element("rect", x=x + 1, y=y + 1, width=width - 2, height=height - 2, rx=11))
    defs.append(clip)
    layer = element("g", id="profile-motion-" + suffix, **{"class": "profile-motion", "pointer-events": "none"})
    clipped = element("g", clip_path=f"url(#{clip_id})")
    # The luminous line travels across the top edge, as in the reference projects.
    runner_width = min(170, width * .3)
    runner = element("rect", x=x - runner_width, y=y + 1, width=runner_width, height=2,
                     fill="url(#motion-trail)")
    animate(runner, "x", f"{x - runner_width};{x + width};{x + width}", 5 + index % 3, index * .65)
    clipped.append(runner)
    layer.append(clipped)
    # One short arc follows the rounded border; it never covers the text.
    border = element("rect", x=x + 1, y=y + 1, width=width - 2, height=height - 2, rx=11,
                     fill="none", stroke="#00BFBF", stroke_width=1.1, stroke_opacity=".5",
                     pathLength=100, stroke_dasharray="8 92")
    animate(border, "stroke-dashoffset", "0;-100", 12 + index % 4, index * .8)
    layer.append(border)
    surface.append(layer)


def animate_svg(svg):
    root = ET.fromstring(svg)
    # Already decorated static assets must remain byte-stable on repeated runs.
    if root.get("data-profile-motion") == "1":
        return svg
    root.set("data-profile-motion", "1")
    defs = element("defs", id="profile-motion-defs")
    trail = element("linearGradient", id="motion-trail")
    for offset, color, opacity in [("0", "#00BFBF", 0), (".55", "#00BFBF", .55),
                                   (".85", "#7DE9E9", 1), ("1", "#00BFBF", 0)]:
        trail.append(element("stop", offset=offset, stop_color=color, stop_opacity=opacity))
    defs.append(trail)
    style = element("style")
    style.text = "@media (prefers-reduced-motion: reduce) { .profile-motion { display: none; } }"
    defs.append(style)
    root.insert(0, defs)

    # Existing gradients breathe and drift without changing the dark base color.
    for gradient in list(root.iter(f"{{{NS}}}radialGradient")):
        if gradient.get("id", "").startswith("motion-"):
            continue
        motion = element("animate", attributeName="cx", values=".2;.85;.2", dur="12s", repeatCount="indefinite")
        gradient.append(motion)
        animate(gradient, "cy", ".15;.65;.15", 16)
    for gradient in list(root.iter(f"{{{NS}}}linearGradient")):
        if gradient.get("id") in ("blue", "name", "line", "t"):
            animate(gradient, "x1", "0;.65;0", 8)
            animate(gradient, "x2", "1;.25;1", 8)

    width, height = (float(v) for v in root.get("viewBox").split()[2:])
    decorate(root, defs, width, height, 0)

    # Trophies get their own moving edges and orbit, rather than a giant enclosing card.
    if root.find(f"{{{NS}}}title") is not None and root.find(f"{{{NS}}}title").text == "GitHub trophies":
        root.remove(root.find(f"{{{NS}}}g[@id='profile-motion-0']"))
        cards = [g for g in root.findall(f"{{{NS}}}g") if g.get("transform", "").startswith("translate")]
        for index, card in enumerate(cards, start=1):
            decorate(card, defs, 236, 229, index)
            orbit = element("circle", cx=117, cy=92, r=35, fill="none", stroke="#00BFBF",
                            stroke_opacity=".4", stroke_width=1, stroke_dasharray="3 9", **{"class": "profile-motion"})
            orbit.append(element("animateTransform", attributeName="transform", type="rotate",
                                 **{"from": "0 117 92", "to": "360 117 92"},
                                 dur=f"{22 + index}s", repeatCount="indefinite"))
            card.append(orbit)
    return ET.tostring(root, encoding="unicode") + "\n"


if __name__ == "__main__":
    for path in Path(__file__).resolve().parent.glob("*.svg"):
        if path.name == "footer.svg":
            continue
        current = path.read_text(encoding="utf-8")
        updated = animate_svg(current)
        if current != updated:
            path.write_text(updated, encoding="utf-8")
            print(f"Animated {path.name}")
