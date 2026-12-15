#!/usr/bin/env python3
"""Builds the animated SVGs used by the profile README.

Every graphic is generated twice, once for GitHub's light theme and once for
its dark theme, and the README picks the right one with <picture>.

    python3 assets/build.py

GitHub strips scripts and styles from a README, but an SVG shown as an image
keeps its own CSS animations and SMIL, so all motion lives inside the SVGs.
Each animation starts from a hidden state and ends on the element's normal
style, so with reduced motion turned on every graphic still reads correctly.
"""

from pathlib import Path

OUT = Path(__file__).resolve().parent

FONT = ('-apple-system,BlinkMacSystemFont,"SF Pro Display","SF Pro Text",'
        '"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif')
EASE = "cubic-bezier(.22,1,.36,1)"

THEMES = {
    "light": dict(
        bg="#fbfbfd", card="#f5f5f7", panel="#ffffff", text="#1d1d1f",
        sec="#6e6e73", ter="#86868b", line="#d2d2d7", blue="#0071e3",
        stroke="none", shadow=False, orb=0.55, bar="#d2d2d7",
    ),
    "dark": dict(
        bg="#000000", card="#1c1c1e", panel="#2c2c2e", text="#f5f5f7",
        sec="#a1a1a6", ter="#8e8e93", line="#3a3a3c", blue="#2997ff",
        stroke="#2c2c2e", shadow=False, orb=0.75, bar="#48484a",
    ),
}

# The four-color sweep Apple uses for its intelligence features.
SPECTRUM = ["#0894ff", "#c959dd", "#ff2e54", "#ff9004"]

BASE_CSS = f"""
text{{font-family:{FONT};}}
.rise{{animation:rise 1.1s {EASE} backwards;}}
@keyframes rise{{from{{opacity:0;transform:translateY(18px);}}}}
.pop{{transform-box:fill-box;transform-origin:center;animation:pop .7s {EASE} backwards;}}
@keyframes pop{{from{{opacity:0;transform:scale(.4);}}}}
.draw{{stroke-dasharray:1;animation:draw 1.2s {EASE} backwards;}}
@keyframes draw{{from{{stroke-dashoffset:1;}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;}}}}
"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(w, h, title, body, css="", defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-labelledby="title">'
        f'<title id="title">{esc(title)}</title>'
        f"<style>{BASE_CSS}{css}</style>"
        f"<defs>{defs}</defs>{body}</svg>\n"
    )


def spectrum_gradient(gid, width, animate=True):
    stops = "".join(
        f'<stop offset="{i / (len(SPECTRUM) - 1):.3f}" stop-color="{c}"/>'
        for i, c in enumerate(SPECTRUM)
    )
    motion = (
        f'<animateTransform attributeName="gradientTransform" type="translate" '
        f'values="0 0;{width} 0" dur="8s" repeatCount="indefinite"/>'
        if animate else ""
    )
    return (
        f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="0" y1="0" '
        f'x2="{width}" y2="0" spreadMethod="reflect">{stops}{motion}</linearGradient>'
    )


def shadow_filter(t):
    if not t["shadow"]:
        return ""
    return (
        '<filter id="shadow" x="-10%" y="-10%" width="120%" height="130%">'
        '<feDropShadow dx="0" dy="6" stdDeviation="9" flood-color="#000" '
        'flood-opacity=".07"/></filter>'
    )


def card_rect(t, x, y, w, h, r=28):
    filt = ' filter="url(#shadow)"' if t["shadow"] else ""
    stroke = f' stroke="{t["stroke"]}"' if t["stroke"] != "none" else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '
            f'fill="{t["card"]}"{stroke}{filt}/>')


# ---------------------------------------------------------------------------
# Hero
# ---------------------------------------------------------------------------

FOCUS = [
    "Enterprise agentic AI",
    "LLM evaluation",
    "Retrieval and RAG",
    "AI for scientific discovery",
    "Thoughtful desktop apps",
]


def hero(t):
    w, h = 880, 440
    step = 3.2
    cycle = step * len(FOCUS)
    share = step / cycle * 100
    css = f"""
.orb{{animation:drift 22s ease-in-out infinite alternate;}}
.o2{{animation-duration:26s;animation-delay:-9s;}}
.o3{{animation-duration:30s;animation-delay:-17s;}}
@keyframes drift{{
 0%{{transform:translate(0,0) scale(1);}}
 50%{{transform:translate(70px,-40px) scale(1.12);}}
 100%{{transform:translate(-60px,30px) scale(.94);}}}}
.eyebrow{{animation-delay:.05s;}} .name{{animation-delay:.18s;}}
.role{{animation-delay:.34s;}} .focuswrap{{animation-delay:.55s;}}
.word{{opacity:0;animation:word {cycle}s {EASE} infinite backwards;}}
@keyframes word{{
 0%{{opacity:0;transform:translateY(22px);}}
 {share * 0.18:.2f}%{{opacity:1;transform:translateY(0);}}
 {share * 0.86:.2f}%{{opacity:1;transform:translateY(0);}}
 {share:.2f}%{{opacity:0;transform:translateY(-22px);}}
 100%{{opacity:0;transform:translateY(-22px);}}}}
.chev{{animation:chev 2.4s ease-in-out infinite;}}
@keyframes chev{{0%,100%{{transform:translateY(0);opacity:.5;}}50%{{transform:translateY(6px);opacity:1;}}}}
@media (prefers-reduced-motion:reduce){{.word{{opacity:0;}}.w0{{opacity:1;}}}}
"""
    orbs = [("#0894ff", 170, 120), ("#c959dd", 700, 110), ("#ff9004", 520, 430)]
    defs = '<clipPath id="frame"><rect width="880" height="440" rx="32"/></clipPath>'
    for i, (c, _, _) in enumerate(orbs):
        defs += (f'<radialGradient id="orb{i}"><stop offset="0" stop-color="{c}" '
                 f'stop-opacity="{t["orb"]}"/><stop offset="1" stop-color="{c}" '
                 f'stop-opacity="0"/></radialGradient>')
    defs += spectrum_gradient("spec", 620)
    orb_svg = "".join(
        f'<g transform="translate({x} {y})"><circle class="orb o{i + 1}" r="300" '
        f'fill="url(#orb{i})"/></g>'
        for i, (_, x, y) in enumerate(orbs)
    )
    words = "".join(
        f'<text class="word w{i}" x="440" y="330" text-anchor="middle" '
        f'font-size="34" font-weight="600" letter-spacing="-.5" fill="url(#spec)" '
        f'style="animation-delay:{i * step:.1f}s">{esc(word)}</text>'
        for i, word in enumerate(FOCUS)
    )
    body = f"""
<g clip-path="url(#frame)">
 <rect width="880" height="440" fill="{t['bg']}"/>
 {orb_svg}
</g>
<text class="rise eyebrow" x="440" y="116" text-anchor="middle" font-size="13" font-weight="600" letter-spacing="3" fill="{t['sec']}">AI ENABLEMENT · HPE LABS · SINGAPORE</text>
<text class="rise name" x="440" y="196" text-anchor="middle" font-size="64" font-weight="700" letter-spacing="-1.6" fill="{t['text']}">Gayathri Saranathan</text>
<text class="rise role" x="440" y="242" text-anchor="middle" font-size="23" font-weight="400" letter-spacing="-.2" fill="{t['sec']}">Senior/Lead Engineer, building enterprise agentic AI.</text>
<g class="rise focuswrap">{words}</g>
<g class="chev"><path d="M428 392 l12 9 l12 -9" fill="none" stroke="{t['ter']}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></g>
"""
    title = ("Gayathri Saranathan, Senior/Lead Engineer on the AI Enablement team at "
             "HPE Labs in Singapore, building enterprise agentic AI.")
    return svg(w, h, title, body, css, defs)


# ---------------------------------------------------------------------------
# Section headings
# ---------------------------------------------------------------------------


def heading(t, title, sub):
    body = f"""
<text class="rise" x="6" y="56" font-size="40" font-weight="700" letter-spacing="-1" fill="{t['text']}">{esc(title)}</text>
<text class="rise" style="animation-delay:.12s" x="7" y="90" font-size="19" fill="{t['sec']}">{esc(sub)}</text>
"""
    return svg(880, 108, f"{title} {sub}", body)


# ---------------------------------------------------------------------------
# Expertise tiles
# ---------------------------------------------------------------------------


def tile_agents(t):
    css = """
.orbit{animation:spin 9s linear infinite;transform-origin:0 0;}
.orbit .tool{animation:counter 9s linear infinite;transform-box:fill-box;transform-origin:center;}
@keyframes spin{to{transform:rotate(360deg);}}
@keyframes counter{to{transform:rotate(-360deg);}}
.pulse{transform-box:fill-box;transform-origin:center;animation:pulse 2.6s ease-out infinite;}
@keyframes pulse{0%{transform:scale(.6);opacity:.6;}100%{transform:scale(2.6);opacity:0;}}
"""
    tools = [(0, "#30d158"), (120, "#ff9f0a"), (240, "#64d2ff")]
    import math
    lines, nodes = "", ""
    for a, c in tools:
        x = 46 * math.cos(math.radians(a))
        y = 46 * math.sin(math.radians(a))
        lines += f'<line x1="0" y1="0" x2="{x:.1f}" y2="{y:.1f}" stroke="{t["line"]}" stroke-width="1.5"/>'
        nodes += f'<rect class="tool" x="{x - 9:.1f}" y="{y - 9:.1f}" width="18" height="18" rx="5" fill="{c}"/>'
    g = f"""
<g transform="translate(70 56)">
 <circle class="pulse" r="16" fill="none" stroke="url(#spec)" stroke-width="2"/>
 <g class="orbit">{lines}{nodes}</g>
 <circle r="16" fill="url(#spec)"/>
 <circle r="5" fill="#fff"/>
</g>"""
    return g, css


def tile_eval(t):
    heights = [62, 50, 41, 30, 22]
    css = ".bar{transform-box:fill-box;transform-origin:50% 100%;animation:grow 4.8s " + EASE + " infinite backwards;}\n"
    css += "@keyframes grow{0%{transform:scaleY(0);}22%,82%{transform:scaleY(1);}100%{transform:scaleY(0);}}\n"
    g = '<g transform="translate(22 14)">'
    g += f'<line x1="0" y1="86" x2="112" y2="86" stroke="{t["line"]}" stroke-width="1.5"/>'
    for i, hgt in enumerate(heights):
        x = 4 + i * 22
        g += (f'<rect class="bar" style="animation-delay:{i * 0.12:.2f}s" x="{x}" '
              f'y="{84 - hgt}" width="14" height="{hgt}" rx="4" fill="url(#spec)" '
              f'opacity="{1 - i * 0.13:.2f}"/>')
    # Rank markers stay put while the bars move: the ranking is preserved.
    for i in range(3):
        x = 11 + i * 22
        g += (f'<text x="{x}" y="104" text-anchor="middle" font-size="11" '
              f'font-weight="600" fill="{t["ter"]}">{i + 1}</text>')
    g += "</g>"
    return g, css


def tile_rag(t):
    ys = [6, 36, 66]
    # Third card is the relevant one; it rises to the top, the others step down.
    moves = [30, 30, -60]
    css = ""
    g = '<g transform="translate(22 18)">'
    for i, (y, dy) in enumerate(zip(ys, moves)):
        css += (f".doc{i}{{animation:doc{i} 5.5s {EASE} infinite;}}\n"
                f"@keyframes doc{i}{{0%,22%{{transform:translateY(0);}}"
                f"42%,82%{{transform:translateY({dy}px);}}100%{{transform:translateY(0);}}}}\n")
        hl = i == 2
        fill = "url(#spec)" if hl else t["bar"]
        g += (f'<g class="doc{i}"><rect x="0" y="{y}" width="112" height="24" rx="7" '
              f'fill="{t["panel"]}" stroke="{fill}" stroke-width="{2 if hl else 1.2}"/>'
              f'<rect x="10" y="{y + 9}" width="{62 if hl else 54}" height="6" rx="3" fill="{fill}"/>'
              f'<circle cx="99" cy="{y + 12}" r="4" fill="{fill}"/></g>')
    g += "</g>"
    return g, css


def tile_science(t):
    css = f"""
.gp{{stroke-dasharray:1;animation:gp 6s {EASE} infinite;}}
@keyframes gp{{0%{{stroke-dashoffset:1;}}35%,85%{{stroke-dashoffset:0;}}100%{{stroke-dashoffset:0;opacity:0;}}}}
.band{{transform-box:fill-box;transform-origin:center;animation:band 6s {EASE} infinite;}}
@keyframes band{{0%{{transform:scaleY(1.35);opacity:0;}}20%{{opacity:.3;transform:scaleY(1.35);}}75%{{transform:scaleY(1);opacity:.3;}}100%{{transform:scaleY(1);opacity:0;}}}}
.pt{{transform-box:fill-box;transform-origin:center;animation:pt 6s {EASE} infinite backwards;}}
@keyframes pt{{0%{{transform:scale(0);}}12%,85%{{transform:scale(1);}}100%{{transform:scale(0);}}}}
"""
    curve = "M0 70 C 20 30, 38 30, 56 56 S 92 92, 116 34"
    band = ("M0 58 C 20 18, 38 18, 56 44 S 92 80, 116 22 "
            "L116 46 C 92 104, 76 82, 56 68 S 20 42, 0 82 Z")
    g = f"""
<g transform="translate(20 14)">
 <path class="band" d="{band}" fill="url(#spec)" opacity=".35"/>
 <path class="gp" pathLength="1" d="{curve}" fill="none" stroke="url(#spec)" stroke-width="3" stroke-linecap="round"/>"""
    for i, (x, y) in enumerate([(8, 57), (34, 33), (60, 62), (96, 76), (112, 41)]):
        g += (f'<circle class="pt" style="animation-delay:{0.6 + i * 0.45:.2f}s" cx="{x}" '
              f'cy="{y}" r="4.5" fill="{t["card"]}" stroke="{t["text"]}" stroke-width="2"/>')
    g += "</g>"
    return g, css


EXPERTISE = [
    ("Enterprise agentic AI", tile_agents,
     ["Tool-using agents and copilots, with policy", "guardrails that keep infrastructure safe."]),
    ("LLM evaluation", tile_eval,
     ["Smaller benchmarks that keep model", "rankings, and metrics for generated content."]),
    ("Retrieval and RAG", tile_rag,
     ["Dense and sparse retrieval, reranking,", "and answers grounded in the right sources."]),
    ("AI for science", tile_science,
     ["Active learning and deep kernel learning", "for autonomous experiments."]),
]


def expertise_tile(t, i):
    title, fn, desc = EXPERTISE[i]
    scene, scss = fn(t)
    css = scss + f"""
.plus{{transform-box:fill-box;transform-origin:center;animation:plus 3.6s {EASE} infinite;}}
@keyframes plus{{0%,70%,100%{{transform:scale(1);}}80%{{transform:scale(1.14);}}}}
.ripple{{transform-box:fill-box;transform-origin:center;animation:ripple 3.6s ease-out infinite;}}
@keyframes ripple{{0%,70%{{transform:scale(1);opacity:0;}}72%{{opacity:.5;}}100%{{transform:scale(1.9);opacity:0;}}}}
"""
    defs = spectrum_gradient("spec", 140, animate=False)
    body = (f'<g class="rise" style="animation-delay:{0.05 + (i % 2) * 0.12:.2f}s">'
            f'<g transform="translate(10 8)">{card_rect(t, 0, 0, 420, 254)}'
            f'<g transform="translate(28 24)">{scene}</g>'
            f'<circle class="ripple" cx="384" cy="36" r="15" fill="none" stroke="{t["sec"]}" stroke-width="1.5"/>'
            f'<g class="plus"><circle cx="384" cy="36" r="15" fill="{t["text"]}"/>'
            f'<path d="M384 29.5 v13 M377.5 36 h13" stroke="{t["card"]}" stroke-width="2.4" stroke-linecap="round"/></g>'
            f'<text x="30" y="178" font-size="23" font-weight="600" letter-spacing="-.4" '
            f'fill="{t["text"]}">{esc(title)}</text>'
            f'<text x="30" y="206" font-size="15.5" fill="{t["sec"]}">{esc(desc[0])}</text>'
            f'<text x="30" y="228" font-size="15.5" fill="{t["sec"]}">{esc(desc[1])}</text>'
            f"</g></g>")
    return svg(440, 270, f"{title}. {' '.join(desc)}", body, css, defs)


# ---------------------------------------------------------------------------
# Google Scholar at a glance, with rolling numbers
# ---------------------------------------------------------------------------

SCHOLAR = [("66", "Citations"), ("4", "h-index"), ("16", "Works listed")]


def odometer(t, x, y, value, size, delay, fill):
    """Digits that roll up into place, like a counter settling."""
    line = size * 1.2
    out, css = "", ""
    cw = size * 0.62
    left = x - cw * len(value) / 2
    for k, ch in enumerate(value):
        d = int(ch)
        seq = list(range(10)) + list(range(d + 1))  # one full turn, then land
        col = "".join(
            f'<text x="{left + cw * (k + .5):.1f}" y="{y + j * line:.1f}" text-anchor="middle" '
            f'font-size="{size}" font-weight="600" letter-spacing="-1" fill="{fill}">{n}</text>'
            for j, n in enumerate(seq))
        shift = (len(seq) - 1) * line
        name = f"roll{abs(hash((x, k))) % 10000}"
        css += (f".{name}{{transform:translateY(-{shift:.1f}px);animation:{name} 2.4s {EASE} "
                f"{delay + k * 0.15:.2f}s backwards;}}\n"
                f"@keyframes {name}{{from{{transform:translateY(0);}}}}\n")
        out += f'<g class="{name}">{col}</g>'
    clip_id = f"clip{abs(hash((x, y))) % 10000}"
    defs = (f'<clipPath id="{clip_id}"><rect x="{left - 4:.1f}" y="{y - size:.1f}" '
            f'width="{cw * len(value) + 8:.1f}" height="{line:.1f}"/></clipPath>')
    return f'<g clip-path="url(#{clip_id})">{out}</g>', css, defs


def scholar_stats(t):
    css, body, defs = "", "", spectrum_gradient("spec", 880)
    body += card_rect(t, 10, 8, 860, 220)
    body += (f'<text class="rise" x="44" y="62" font-size="13" font-weight="600" letter-spacing="2.5" '
             f'fill="{t["sec"]}">GOOGLE SCHOLAR</text>'
             f'<text class="rise" style="animation-delay:.1s" x="44" y="98" font-size="28" font-weight="700" '
             f'letter-spacing="-.6" fill="{t["text"]}">Research at a glance.</text>'
             f'<text class="rise" style="animation-delay:.2s" x="44" y="128" font-size="15.5" fill="{t["sec"]}">'
             f'AI for Science · Foundation Models</text>'
             f'<text class="rise" style="animation-delay:.3s" x="44" y="196" font-size="14" font-weight="500" '
             f'fill="{t["blue"]}">View profile ›</text>')
    for i, (val, label) in enumerate(SCHOLAR):
        cx = 470 + i * 140
        g, c, d = odometer(t, cx, 128, val, 54, 0.3 + i * 0.2, "url(#spec)")
        css += c
        defs += d
        body += g
        body += (f'<text class="rise" style="animation-delay:{0.5 + i * 0.2:.2f}s" x="{cx}" y="166" '
                 f'text-anchor="middle" font-size="14" fill="{t["sec"]}">{label}</text>')
        if i:
            body += f'<line x1="{cx - 70}" y1="78" x2="{cx - 70}" y2="172" stroke="{t["line"]}" stroke-width="1"/>'
    body += (f'<text x="{470 + 140}" y="204" text-anchor="middle" font-size="11.5" fill="{t["ter"]}">'
             f'As of December 2026</text>')
    return svg(880, 236, "Google Scholar: 66 citations, h-index 4, 16 works listed, as of December 2026.",
               body, css, defs)


# ---------------------------------------------------------------------------
# Profile buttons
# ---------------------------------------------------------------------------


def button(t, label, icon):
    css = f"""
.sheen{{animation:sheen 4.5s {EASE} infinite;}}
@keyframes sheen{{0%,55%{{transform:translateX(-120px);}}85%,100%{{transform:translateX(300px);}}}}
"""
    defs = ('<clipPath id="pill"><rect x="4" y="4" width="232" height="52" rx="26"/></clipPath>'
            '<linearGradient id="shine" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset=".5" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>'
            '</linearGradient>')
    fill = t["text"]
    fg = t["card"] if t is THEMES["light"] else "#000"
    body = (f'<g class="rise"><rect x="4" y="4" width="232" height="52" rx="26" fill="{fill}"/>'
            f'<g clip-path="url(#pill)"><rect class="sheen" x="0" y="0" width="70" height="60" '
            f'fill="url(#shine)" transform="skewX(-20)"/></g>'
            f'<g transform="translate(34 30)">{icon(fg, fill)}</g>'
            f'<text x="134" y="36" text-anchor="middle" font-size="16" font-weight="600" fill="{fg}">{esc(label)} ›</text></g>')
    return svg(240, 60, label, body, css, defs)


def icon_scholar(c, bg):
    return (f'<path d="M-11 -2 L0 -10 L11 -2 Z" fill="{c}"/>'
            f'<circle cx="0" cy="4" r="6" fill="{c}"/>')


def icon_linkedin(c, bg):
    return (f'<rect x="-10" y="-10" width="20" height="20" rx="4" fill="{c}"/>'
            f'<text x="0" y="5" text-anchor="middle" font-size="12.5" font-weight="700" fill="{bg}">in</text>')


# ---------------------------------------------------------------------------
# Project and research cards
# ---------------------------------------------------------------------------
# Each card is 440x352 with a 384x180 animated panel at the top.


def scene_olivine(t):
    c = 2 * 3.14159 * 54
    css = f"""
.ring{{stroke-dasharray:{c:.1f};animation:ring 5s ease-in-out infinite alternate;}}
@keyframes ring{{from{{stroke-dashoffset:{c:.1f};}}to{{stroke-dashoffset:{c * 0.04:.1f};}}}}
.glow{{transform-box:fill-box;transform-origin:center;animation:glow 5s ease-in-out infinite alternate;}}
@keyframes glow{{from{{opacity:.15;transform:scale(.9);}}to{{opacity:.45;transform:scale(1.08);}}}}
.mark{{animation:mark 2.6s ease-in-out infinite;}}
@keyframes mark{{0%,100%{{opacity:.45;}}50%{{opacity:1;}}}}
"""
    defs = ('<linearGradient id="brass" x1="0" y1="0" x2="1" y2="1">'
            '<stop offset="0" stop-color="#f1d58a"/><stop offset="1" stop-color="#b8892b"/></linearGradient>'
            '<radialGradient id="olive"><stop offset="0" stop-color="#c9a74a" stop-opacity=".6"/>'
            '<stop offset="1" stop-color="#c9a74a" stop-opacity="0"/></radialGradient>')
    g = f"""
<rect width="384" height="180" fill="#121311"/>
<circle class="glow" cx="192" cy="100" r="86" fill="url(#olive)"/>
<rect x="142" y="-10" width="100" height="28" rx="12" fill="#000"/>
<rect class="mark" x="178" y="24" width="28" height="3" rx="1.5" fill="url(#brass)"/>
<circle cx="192" cy="102" r="54" fill="none" stroke="#2c3320" stroke-width="7"/>
<circle class="ring" cx="192" cy="102" r="54" fill="none" stroke="url(#brass)" stroke-width="7" stroke-linecap="round" transform="rotate(-90 192 102)"/>
<text x="192" y="108" text-anchor="middle" font-size="28" font-weight="300" letter-spacing="1" fill="#f3e7c6">25:00</text>
<text x="192" y="128" text-anchor="middle" font-size="10" font-weight="600" letter-spacing="2.5" fill="#97a66a">FOCUS</text>
"""
    return g, css, defs


def scene_pet(t):
    rows = [("#bf5af2", 150), ("#bf5af2", 188), ("#ff9f0a", 120), ("#ff9f0a", 166),
            ("#30d158", 140), ("#30d158", 96)]
    css = f"""
.row{{animation:row 6s {EASE} infinite backwards;}}
.row .b{{transform-box:fill-box;transform-origin:0 50%;animation:rowbar 6s {EASE} infinite backwards;}}
@keyframes row{{0%{{opacity:0;}}6%,80%{{opacity:1;}}92%,100%{{opacity:0;}}}}
@keyframes rowbar{{0%{{transform:scaleX(0);}}12%,100%{{transform:scaleX(1);}}}}
.bob{{animation:bob 2.6s ease-in-out infinite;}}
@keyframes bob{{0%,100%{{transform:translateY(0);}}50%{{transform:translateY(-8px);}}}}
.shade{{transform-box:fill-box;transform-origin:center;animation:shade 2.6s ease-in-out infinite;}}
@keyframes shade{{0%,100%{{transform:scaleX(1);opacity:.25;}}50%{{transform:scaleX(.78);opacity:.14;}}}}
.eyes{{transform-box:fill-box;transform-origin:center;animation:blink 4.2s infinite;}}
@keyframes blink{{0%,92%,100%{{transform:scaleY(1);}}95%{{transform:scaleY(.1);}}}}
.tw{{transform-box:fill-box;transform-origin:center;animation:tw 2.2s ease-in-out infinite;}}
@keyframes tw{{0%,100%{{transform:scale(.5) rotate(0);opacity:.3;}}50%{{transform:scale(1) rotate(45deg);opacity:1;}}}}
"""
    defs = ('<linearGradient id="robe" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#9d8cff"/><stop offset="1" stop-color="#5e5ce6"/></linearGradient>')
    g = f'<rect width="384" height="180" fill="{t["panel"]}"/>'
    g += f'<rect x="18" y="18" width="220" height="146" rx="14" fill="{t["card"]}"/>'
    g += "".join(f'<circle cx="{32 + i * 10}" cy="31" r="3" fill="{t["line"]}"/>' for i in range(3))
    for i, (c, wdt) in enumerate(rows):
        y = 52 + i * 18
        g += (f'<g class="row" style="animation-delay:{i * 0.45:.2f}s"><circle cx="34" cy="{y}" r="3.5" fill="{c}"/>'
              f'<rect class="b" style="animation-delay:{i * 0.45:.2f}s" x="44" y="{y - 3.5}" width="{wdt * 0.95:.0f}" height="7" rx="3.5" fill="{t["bar"]}"/></g>')
    g += f"""
<ellipse class="shade" cx="308" cy="150" rx="30" ry="5" fill="{t['text']}"/>
<g class="bob">
 <path d="M282 140 q26 -64 52 0 z" fill="url(#robe)"/>
 <circle cx="308" cy="92" r="22" fill="#ffd9b8"/>
 <path d="M282 84 L308 30 L334 84 Z" fill="#3a2d8f"/>
 <rect x="278" y="80" width="60" height="8" rx="4" fill="#2a2070"/>
 <path d="M306 52 l2 -5 l2 5 l5 2 l-5 2 l-2 5 l-2 -5 l-5 -2 z" fill="#ffd60a"/>
 <g class="eyes"><circle cx="300" cy="96" r="2.6" fill="#1d1d1f"/><circle cx="316" cy="96" r="2.6" fill="#1d1d1f"/></g>
 <path d="M302 104 q6 4 12 0" fill="none" stroke="#1d1d1f" stroke-width="1.6" stroke-linecap="round"/>
</g>
<path class="tw" d="M352 46 l2 -6 l2 6 l6 2 l-6 2 l-2 6 l-2 -6 l-6 -2 z" fill="#ffd60a"/>
<path class="tw" style="animation-delay:-1.1s" d="M262 40 l1.5 -4 l1.5 4 l4 1.5 l-4 1.5 l-1.5 4 l-1.5 -4 l-4 -1.5 z" fill="#bf5af2"/>
"""
    return g, css, defs


def scene_graph(t):
    nodes = [(192, 90, 11, "#0a84ff"), (104, 50, 8, "#bf5af2"), (96, 132, 8, "#bf5af2"),
             (286, 46, 8, "#bf5af2"), (296, 130, 8, "#bf5af2"), (40, 92, 6, "#30d158"),
             (350, 88, 6, "#30d158"), (192, 26, 6, "#30d158"), (192, 156, 6, "#30d158"),
             (150, 140, 5, "#30d158"), (240, 26, 5, "#30d158")]
    edges = [(0, 1), (0, 2), (0, 3), (0, 4), (1, 5), (2, 5), (3, 6), (4, 6), (0, 7),
             (0, 8), (1, 7), (4, 8), (2, 9), (3, 10), (7, 10)]
    css = ".pulse{transform-box:fill-box;transform-origin:center;animation:np 3s ease-in-out infinite;}\n"
    css += "@keyframes np{0%,100%{transform:scale(1);}50%{transform:scale(1.25);}}\n"
    g = f'<rect width="384" height="180" fill="{t["panel"]}"/>'
    for i, (a, b) in enumerate(edges):
        (x1, y1, *_), (x2, y2, *_) = nodes[a], nodes[b]
        g += (f'<path id="e{i}" class="draw" style="animation-delay:{0.2 + i * 0.07:.2f}s" pathLength="1" '
              f'd="M{x1} {y1} L{x2} {y2}" stroke="{t["line"]}" stroke-width="1.6" fill="none"/>')
    for i, (x, y, r, c) in enumerate(nodes):
        cls = "pulse" if i == 0 else "pop"
        g += (f'<circle class="{cls}" style="animation-delay:{0.1 + i * 0.06:.2f}s" cx="{x}" cy="{y}" '
              f'r="{r}" fill="{c}"/>')
    # Signals travel along a few edges: a call graph being walked.
    for k, (e, dur, begin) in enumerate([(0, 2.2, 1.6), (3, 2.6, 2.3), (6, 2.0, 2.9), (11, 2.4, 3.4)]):
        g += (f'<circle r="3.2" fill="{t["text"]}" opacity="0"><animateMotion dur="{dur}s" '
              f'begin="{begin}s" repeatCount="indefinite" keyPoints="0;1" keyTimes="0;1" calcMode="spline" '
              f'keySplines=".4 0 .2 1"><mpath xlink:href="#e{e}"/></animateMotion>'
              f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.15;.85;1" dur="{dur}s" '
              f'begin="{begin}s" repeatCount="indefinite"/></circle>')
    return g, css, ""


def scene_tracker(t):
    css = f"""
.chk{{stroke-dasharray:1;}}
.c0{{animation:c0 7s {EASE} infinite backwards;}}
.c1{{animation:c1 7s {EASE} infinite backwards;}}
.c2{{animation:c2 7s {EASE} infinite backwards;}}
@keyframes c0{{0%,12%{{stroke-dashoffset:1;}}20%,92%{{stroke-dashoffset:0;}}100%{{stroke-dashoffset:1;}}}}
@keyframes c1{{0%,37%{{stroke-dashoffset:1;}}45%,92%{{stroke-dashoffset:0;}}100%{{stroke-dashoffset:1;}}}}
@keyframes c2{{0%,62%{{stroke-dashoffset:1;}}70%,92%{{stroke-dashoffset:0;}}100%{{stroke-dashoffset:1;}}}}
.f0{{animation:f0 7s {EASE} infinite backwards;}} .f1{{animation:f1 7s {EASE} infinite backwards;}} .f2{{animation:f2 7s {EASE} infinite backwards;}}
@keyframes f0{{0%,12%{{opacity:0;}}20%,92%{{opacity:1;}}100%{{opacity:0;}}}}
@keyframes f1{{0%,37%{{opacity:0;}}45%,92%{{opacity:1;}}100%{{opacity:0;}}}}
@keyframes f2{{0%,62%{{opacity:0;}}70%,92%{{opacity:1;}}100%{{opacity:0;}}}}
.prog{{transform-box:fill-box;transform-origin:0 50%;animation:prog 7s {EASE} infinite backwards;}}
@keyframes prog{{0%,12%{{transform:scaleX(.02);}}20%,37%{{transform:scaleX(.333);}}45%,62%{{transform:scaleX(.666);}}70%,92%{{transform:scaleX(1);}}100%{{transform:scaleX(.02);}}}}
"""
    g = f'<rect width="384" height="180" fill="{t["panel"]}"/>'
    g += f'<rect x="24" y="16" width="336" height="148" rx="14" fill="{t["card"]}"/>'
    g += (f'<rect x="270" y="30" width="74" height="22" rx="11" fill="none" stroke="{t["line"]}"/>'
          f'<text x="307" y="45" text-anchor="middle" font-size="11" font-weight="600" fill="{t["sec"]}">Due Fri</text>')
    widths = [150, 120, 170]
    for i, wdt in enumerate(widths):
        y = 44 + i * 32
        g += (f'<circle cx="52" cy="{y}" r="10" fill="none" stroke="{t["line"]}" stroke-width="1.6"/>'
              f'<circle class="f{i}" cx="52" cy="{y}" r="10" fill="#30d158"/>'
              f'<path class="chk c{i}" pathLength="1" d="M47 {y} l3.5 3.5 l6.5 -7" fill="none" stroke="#fff" '
              f'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
              f'<rect x="74" y="{y - 4}" width="{wdt}" height="8" rx="4" fill="{t["bar"]}"/>')
    g += (f'<rect x="40" y="138" width="304" height="8" rx="4" fill="{t["panel"]}"/>'
          f'<rect class="prog" x="40" y="138" width="304" height="8" rx="4" fill="#30d158"/>')
    return g, css, ""


def scene_chapters(t):
    marks = [62, 140, 226, 300]
    css = f"""
.head{{animation:head 8s linear infinite;}}
@keyframes head{{from{{transform:translateX(0);}}to{{transform:translateX(336px);}}}}
.fill{{transform-box:fill-box;transform-origin:0 50%;animation:fillx 8s linear infinite;}}
@keyframes fillx{{from{{transform:scaleX(0);}}to{{transform:scaleX(1);}}}}
.play{{transform-box:fill-box;transform-origin:center;animation:play 2.4s ease-in-out infinite;}}
@keyframes play{{0%,100%{{transform:scale(1);opacity:.85;}}50%{{transform:scale(1.12);opacity:1;}}}}
.meter{{transform-box:fill-box;transform-origin:0 50%;animation:meter 8s {EASE} infinite backwards;}}
@keyframes meter{{0%,8%{{transform:scaleX(0);}}30%,90%{{transform:scaleX(1);}}100%{{transform:scaleX(0);}}}}
"""
    for i, m in enumerate(marks):
        p = (m - 24) / 336 * 100
        css += (f".m{i}{{transform-box:fill-box;transform-origin:50% 100%;animation:m{i} 8s {EASE} infinite backwards;}}\n"
                f"@keyframes m{i}{{0%,{p:.1f}%{{transform:scaleY(0);opacity:0;}}{p + 4:.1f}%,97%{{transform:scaleY(1);opacity:1;}}100%{{opacity:0;}}}}\n")
    defs = ('<linearGradient id="vid" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1d1d1f"/>'
            '<stop offset="1" stop-color="#3a3a3c"/></linearGradient>')
    g = f'<rect width="384" height="180" fill="{t["panel"]}"/>'
    g += ('<rect x="24" y="14" width="336" height="88" rx="12" fill="url(#vid)"/>'
          '<g class="play"><circle cx="192" cy="58" r="20" fill="#ffffff" fill-opacity=".16"/>'
          '<path d="M186 48 L202 58 L186 68 Z" fill="#fff"/></g>')
    g += f'<rect x="24" y="118" width="336" height="4" rx="2" fill="{t["line"]}"/>'
    g += f'<rect class="fill" x="24" y="118" width="336" height="4" rx="2" fill="url(#spec)"/>'
    for i, m in enumerate(marks):
        g += f'<rect class="m{i}" x="{m - 1.5}" y="108" width="3" height="12" rx="1.5" fill="{t["text"]}"/>'
    g += f'<g class="head"><circle cx="24" cy="120" r="6" fill="{t["card"]}" stroke="{t["text"]}" stroke-width="2"/></g>'
    for i, (label, val) in enumerate([("BERTScore", .82), ("ROUGE", .64), ("LLM judge", .9)]):
        x = 24 + i * 118
        g += (f'<text x="{x}" y="148" font-size="10.5" font-weight="600" fill="{t["ter"]}">{label}</text>'
              f'<rect x="{x}" y="156" width="100" height="6" rx="3" fill="{t["line"]}"/>'
              f'<rect class="meter" style="animation-delay:{i * 0.25:.2f}s" x="{x}" y="156" width="{100 * val:.0f}" height="6" rx="3" fill="url(#spec)"/>')
    return g, css, defs


def scene_rag(t):
    ys = [20, 58, 96, 134]
    scores = [".71", ".58", ".94", ".42"]
    after = [58, 96, 20, 134]
    css = ".flow{stroke-dasharray:4 6;animation:flow 1s linear infinite;}\n@keyframes flow{to{stroke-dashoffset:-10;}}\n"
    css += ".q{transform-box:fill-box;transform-origin:center;animation:q 7s " + EASE + " infinite;}\n"
    css += "@keyframes q{0%,100%{transform:scale(1);}6%{transform:scale(1.08);}12%{transform:scale(1);}}\n"
    g = f'<rect width="384" height="180" fill="{t["panel"]}"/>'
    g += (f'<g class="q"><rect x="22" y="68" width="92" height="42" rx="21" fill="{t["blue"]}"/>'
          '<circle cx="54" cy="87" r="7" fill="none" stroke="#fff" stroke-width="2.4"/>'
          '<path d="M59 92 l6 6" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>'
          '<rect x="72" y="85" width="26" height="4" rx="2" fill="#fff" fill-opacity=".8"/></g>')
    g += f'<path class="flow" d="M122 89 L170 89" stroke="{t["ter"]}" stroke-width="2" stroke-linecap="round"/>'
    for i, (y, s, ya) in enumerate(zip(ys, scores, after)):
        dy = ya - y
        a = i * 4
        css += (f".k{i}{{animation:k{i} 7s {EASE} infinite backwards;}}\n"
                f"@keyframes k{i}{{0%,{a + 4}%{{opacity:0;transform:translate(36px,0);}}"
                f"{a + 16}%,42%{{opacity:1;transform:translate(0,0);}}"
                f"58%,90%{{opacity:1;transform:translate(0,{dy}px);}}"
                f"100%{{opacity:0;transform:translate(0,{dy}px);}}}}\n")
        hl = i == 2
        stroke = "url(#spec)" if hl else t["line"]
        g += (f'<g class="k{i}"><rect x="182" y="{y}" width="180" height="28" rx="9" fill="{t["card"]}" '
              f'stroke="{stroke}" stroke-width="{2 if hl else 1}"/>'
              f'<rect x="194" y="{y + 11}" width="{96 if hl else 84}" height="6" rx="3" fill="{"url(#spec)" if hl else t["bar"]}"/>'
              f'<text x="350" y="{y + 18}" text-anchor="end" font-size="11" font-weight="600" '
              f'fill="{t["text"] if hl else t["ter"]}">{s}</text></g>')
    return g, css, ""


def scene_sublime(t):
    import random
    rnd = random.Random(7)
    keep = {1, 4, 8, 11, 14}
    css = f"""
.fade{{animation:fade 7s {EASE} infinite;}}
@keyframes fade{{0%,22%{{opacity:1;}}36%,88%{{opacity:.14;}}100%{{opacity:1;}}}}
.keep{{animation:keep 7s {EASE} infinite;}}
@keyframes keep{{0%,22%{{fill:{t['bar']};}}36%,88%{{fill:{t['blue']};}}100%{{fill:{t['bar']};}}}}
.ok{{transform-box:fill-box;transform-origin:center;animation:ok 7s {EASE} infinite backwards;}}
@keyframes ok{{0%,40%{{transform:scale(0);}}48%,88%{{transform:scale(1);}}100%{{transform:scale(0);}}}}
"""
    g = f'<rect width="384" height="180" fill="{t["panel"]}"/>'
    g += f'<line x1="24" y1="146" x2="232" y2="146" stroke="{t["line"]}" stroke-width="1.4"/>'
    for i in range(16):
        hgt = rnd.randint(34, 100)
        x = 26 + i * 13
        if i in keep:
            g += f'<rect class="keep" x="{x}" y="{144 - hgt}" width="8" height="{hgt}" rx="3" fill="{t["blue"]}"/>'
        else:
            g += f'<rect class="fade" x="{x}" y="{144 - hgt}" width="8" height="{hgt}" rx="3" fill="{t["bar"]}" opacity=".14"/>'
    g += f'<text x="24" y="166" font-size="10.5" font-weight="600" fill="{t["ter"]}">Benchmark items</text>'
    for i, name in enumerate(["Model A", "Model B", "Model C"]):
        y = 50 + i * 38
        g += (f'<rect x="254" y="{y - 16}" width="110" height="30" rx="9" fill="{t["card"]}"/>'
              f'<text x="268" y="{y + 4}" font-size="12" font-weight="700" fill="{t["text"]}">{i + 1}</text>'
              f'<text x="282" y="{y + 4}" font-size="12" fill="{t["sec"]}">{name}</text>'
              f'<g class="ok" style="animation-delay:{i * 0.12:.2f}s"><circle cx="350" cy="{y - 1}" r="7" fill="#30d158"/>'
              f'<path d="M346.5 {y - 1} l2.5 2.5 l4.5 -5" fill="none" stroke="#fff" stroke-width="1.8" '
              f'stroke-linecap="round" stroke-linejoin="round"/></g>')
    g += f'<text x="254" y="166" font-size="10.5" font-weight="600" fill="{t["ter"]}">Ranking kept</text>'
    return g, css, ""


def scene_loop(t):
    import math
    cx, cy, r = 192, 92, 60
    labels = [(-90, "Model"), (30, "Experiment"), (150, "Data")]
    css = ".spin{transform-origin:192px 92px;animation:spin 6s linear infinite;}\n@keyframes spin{to{transform:rotate(360deg);}}\n"
    g = f'<rect width="384" height="180" fill="{t["panel"]}"/>'
    g += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["line"]}" stroke-width="2"/>'
    # A bright arc sweeps the loop: model, then experiment, then data, then back.
    arc = 2 * math.pi * r
    g += (f'<g class="spin"><circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#spec)" stroke-width="3" '
          f'stroke-linecap="round" stroke-dasharray="{arc * 0.22:.1f} {arc:.1f}" transform="rotate(-90 {cx} {cy})"/>'
          f'<circle cx="{cx}" cy="{cy - r}" r="5" fill="{t["text"]}" transform="rotate({0.22 * 360:.1f} {cx} {cy})"/></g>')
    for k, (a, lab) in enumerate(labels):
        x = cx + r * math.cos(math.radians(a))
        y = cy + r * math.sin(math.radians(a))
        css += (f".n{k}{{transform-box:fill-box;transform-origin:center;animation:n{k} 6s ease-out infinite;}}\n"
                f"@keyframes n{k}{{0%,{k * 33.3:.1f}%,{k * 33.3 + 16:.1f}%,100%{{transform:scale(1);}}"
                f"{k * 33.3 + 21:.1f}%{{transform:scale(1.35);}}}}\n")
        g += (f'<circle class="n{k}" cx="{x:.1f}" cy="{y:.1f}" r="9" fill="{t["card"]}" stroke="{t["text"]}" stroke-width="2.2"/>')
        tx = x + (16 if a == 30 else -16 if a == 150 else 0)
        ty = y + (5 if a != -90 else -16)
        anchor = "start" if a == 30 else "end" if a == 150 else "middle"
        if a == -90:
            tx, ty, anchor = x + 16, y + 5, "start"
        g += (f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anchor}" font-size="12" '
              f'font-weight="600" fill="{t["sec"]}">{lab}</text>')
    return g, css, ""


def scene_sentinel(t):
    """Agent calls flow toward infrastructure; a policy gate lets most through and stops one."""
    css = f"""
.req{{animation:req 4s {EASE} infinite backwards;}}
@keyframes req{{0%{{transform:translateX(0);opacity:0;}}8%{{opacity:1;}}45%,100%{{transform:translateX(250px);opacity:1;}}}}
.bad{{animation:bad 4s {EASE} infinite backwards;}}
@keyframes bad{{0%{{transform:translateX(0);opacity:0;}}8%{{opacity:1;}}30%{{transform:translateX(118px);}}42%{{transform:translateX(96px);opacity:1;}}60%,100%{{transform:translateX(96px);opacity:0;}}}}
.gate{{animation:gate 4s ease-in-out infinite;}}
@keyframes gate{{0%,26%,48%,100%{{stroke:{t['line']};}}32%,40%{{stroke:#ff453a;}}}}
.shield{{transform-box:fill-box;transform-origin:center;animation:shield 4s {EASE} infinite;}}
@keyframes shield{{0%,28%,46%,100%{{transform:scale(1);}}34%{{transform:scale(1.12);}}}}
"""
    g = f'<rect width="384" height="180" fill="{t["panel"]}"/>'
    # Agent on the left.
    g += (f'<rect x="20" y="60" width="60" height="60" rx="16" fill="url(#spec)"/>'
          f'<circle cx="41" cy="86" r="4" fill="#fff"/><circle cx="59" cy="86" r="4" fill="#fff"/>'
          f'<rect x="40" y="98" width="20" height="4" rx="2" fill="#fff" fill-opacity=".85"/>'
          f'<text x="50" y="140" text-anchor="middle" font-size="10.5" font-weight="600" fill="{t["ter"]}">Agent</text>')
    # Policy gate in the middle.
    g += (f'<line class="gate" x1="196" y1="30" x2="196" y2="150" stroke="{t["line"]}" stroke-width="3" '
          f'stroke-linecap="round" stroke-dasharray="2 9"/>'
          f'<g class="shield"><path d="M196 62 l20 8 v16 c0 14 -9 22 -20 27 c-11 -5 -20 -13 -20 -27 v-16 z" '
          f'fill="{t["card"]}" stroke="{t["text"]}" stroke-width="2"/>'
          f'<path d="M188 86 l6 6 l10 -11" fill="none" stroke="#30d158" stroke-width="2.6" '
          f'stroke-linecap="round" stroke-linejoin="round"/></g>'
          f'<text x="196" y="140" text-anchor="middle" font-size="10.5" font-weight="600" fill="{t["ter"]}">Policy</text>')
    # Infrastructure on the right: a small rack.
    for k in range(3):
        y = 56 + k * 24
        g += (f'<rect x="318" y="{y}" width="48" height="18" rx="5" fill="{t["card"]}" stroke="{t["line"]}"/>'
              f'<circle cx="328" cy="{y + 9}" r="2.5" fill="#30d158"/>'
              f'<rect x="336" y="{y + 7.5}" width="22" height="3" rx="1.5" fill="{t["bar"]}"/>')
    g += f'<text x="342" y="140" text-anchor="middle" font-size="10.5" font-weight="600" fill="{t["ter"]}">MCP tools</text>'
    # Requests: three pass, one is stopped at the gate.
    for k, (y, delay) in enumerate([(74, 0), (96, 1.0), (118, 2.6)]):
        g += (f'<rect class="req" style="animation-delay:{delay}s" x="74" y="{y - 5}" width="22" height="10" '
              f'rx="5" fill="{t["blue"]}"/>')
    g += '<rect class="bad" style="animation-delay:1.6s" x="74" y="81" width="22" height="10" rx="5" fill="#ff453a"/>'
    return g, css, ""


def scene_patent(t):
    """Raw text turns into structured features."""
    css = f"""
.src{{transform-box:fill-box;transform-origin:0 50%;animation:src 6s {EASE} infinite backwards;}}
@keyframes src{{0%{{transform:scaleX(0);}}14%,86%{{transform:scaleX(1);}}100%{{transform:scaleX(0);}}}}
.chip{{transform-box:fill-box;transform-origin:center;animation:chip 6s {EASE} infinite backwards;}}
@keyframes chip{{0%,30%{{transform:scale(0);opacity:0;}}40%,86%{{transform:scale(1);opacity:1;}}100%{{transform:scale(0);opacity:0;}}}}
.beam{{stroke-dasharray:4 6;animation:beam 1s linear infinite;}}
@keyframes beam{{to{{stroke-dashoffset:-10;}}}}
"""
    g = f'<rect width="384" height="180" fill="{t["panel"]}"/>'
    g += f'<rect x="22" y="22" width="150" height="136" rx="12" fill="{t["card"]}"/>'
    for k, wdt in enumerate([118, 104, 122, 90, 112, 70]):
        g += (f'<rect class="src" style="animation-delay:{k * 0.12:.2f}s" x="36" y="{40 + k * 18}" '
              f'width="{wdt}" height="6" rx="3" fill="{t["bar"]}"/>')
    g += f'<path class="beam" d="M182 90 L214 90" stroke="{t["ter"]}" stroke-width="2" stroke-linecap="round"/>'
    chips = [("entity", 0), ("date", 1), ("topic", 2), ("intent", 3), ("score", 4)]
    pos = [(226, 34, 70), (304, 34, 56), (226, 74, 62), (296, 74, 64), (226, 114, 60)]
    for (label, k), (x, y, w) in zip(chips, pos):
        hl = k == 2
        g += (f'<g class="chip" style="animation-delay:{0.1 + k * 0.12:.2f}s">'
              f'<rect x="{x}" y="{y}" width="{w}" height="28" rx="14" fill="{t["card"]}" '
              f'stroke="{"url(#spec)" if hl else t["line"]}" stroke-width="{2 if hl else 1}"/>'
              f'<rect x="{x + 12}" y="{y + 11}" width="{w - 24}" height="6" rx="3" '
              f'fill="{"url(#spec)" if hl else t["bar"]}"/></g>')
    return g, css, ""


CARDS = [
    ("olivine", scene_olivine, "Olivine",
     ["A Pomodoro timer for the Mac menu bar and", "notch, made for staying in flow."], "Swift · macOS", "View project"),
    ("opencode-pet", scene_pet, "OpenCode Scrybe Pet",
     ["A little wizard that sits on your screen and", "narrates an OpenCode session live."], "JavaScript · Electron", "View project"),
    ("repographs", scene_graph, "RepoGraphs",
     ["Popular open-source AI repositories,", "mapped as code graphs with FalkorDB."], "Code graphs", "View project"),
    ("assignment-tracker", scene_tracker, "Smart Assignment Tracker",
     ["An agent that reads an assignment, pulls out", "the questions and tracks what's left."], "TypeScript · React · Gemini", "View project"),
    ("chapter-eval", scene_chapters, "Video Chapter Evaluation",
     ["A framework for scoring LLM-generated", "video chapters, automatic and by hand."], "Python · LLM evaluation", "View project"),
    ("advanced-rag", scene_rag, "Advanced RAG",
     ["A hands-on tutorial on retrieval", "and reranking for better answers."], "LangChain · Qdrant · Cohere", "View project"),
    ("sentinel", scene_sentinel, "InfrastructureSentinel · AAAI 2026",
     ["Policy-enforced guardrails for secure,", "MCP-driven infrastructure agents."], "Paper · Co-author", "Read paper"),
    ("sublime", scene_sublime, "SubLIME · ACL 2025",
     ["Evaluating LLMs on smaller benchmarks", "while preserving model rankings."], "Paper · First author", "Read paper"),
    ("sc24", scene_loop, "Autonomous experiments",
     ["Active learning and meta-learning to steer", "electron microscopy, at SC23 and SC24."], "Papers · Talks", "See talks"),
    ("patent", scene_patent, "Generating textual features",
     ["A US patent application on methods and", "systems for generating textual features."], "Patent application · 2025", "View on Scholar"),
]


def card(t, scene_fn, title, desc, tags, cta):
    scene, scss, sdefs = scene_fn(t)
    defs = (shadow_filter(t) + spectrum_gradient("spec", 384, animate=False) + sdefs +
            '<clipPath id="panel"><rect width="384" height="180" rx="18"/></clipPath>')
    body = f"""
<g class="rise">
{card_rect(t, 12, 8, 416, 328)}
<g transform="translate(28 24)" clip-path="url(#panel)">{scene}</g>
<text x="36" y="240" font-size="{22 if len(title) <= 26 else 19.5}" font-weight="600" letter-spacing="-.4" fill="{t['text']}">{esc(title)}</text>
<text x="36" y="266" font-size="15" fill="{t['sec']}">{esc(desc[0])}</text>
<text x="36" y="286" font-size="15" fill="{t['sec']}">{esc(desc[1])}</text>
<text x="36" y="316" font-size="13" fill="{t['ter']}">{esc(tags)}</text>
<text x="404" y="316" text-anchor="end" font-size="14" font-weight="500" fill="{t['blue']}">{esc(cta)} ›</text>
</g>"""
    return svg(440, 352, f"{title}. {' '.join(desc)}", body, scss, defs)


# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------


def footer(t):
    defs = spectrum_gradient("spec", 880)
    body = f"""
<rect x="140" y="20" width="600" height="2" rx="1" fill="url(#spec)" opacity=".8"/>
<text class="rise" x="440" y="66" text-anchor="middle" font-size="15" fill="{t['sec']}">Designed with care in Singapore. Thanks for stopping by.</text>
"""
    return svg(880, 90, "Designed with care in Singapore. Thanks for stopping by.", body, "", defs)


# ---------------------------------------------------------------------------
# Featured work: an auto-advancing spotlight
# ---------------------------------------------------------------------------

FEATURED = [
    ("ACL 2025 · FIRST AUTHOR", "SubLIME",
     ["Data-efficient LLM evaluation: a small", "subset of a benchmark that keeps rankings."],
     "26 citations, my most cited work", scene_sublime),
    ("AAAI 2026", "InfrastructureSentinel",
     ["Policy-enforced guardrails for secure,", "MCP-driven infrastructure agents."],
     "Safe agentic AI for real infrastructure", scene_sentinel),
    ("SC23 · SC24 · SUPERCOMPUTING ASIA 2025", "Autonomous microscopy",
     ["Active learning and AI agents that steer", "electron microscopy experiments."],
     "4 papers and talks across three conferences", scene_loop),
]


def featured(t):
    step = 6.0
    n = len(FEATURED)
    cycle = step * n
    share = 100 / n
    css = f"""
.slide{{opacity:0;animation:slide {cycle}s {EASE} infinite backwards;}}
@keyframes slide{{
 0%{{opacity:0;transform:translateX(28px);}}
 {share * .12:.2f}%{{opacity:1;transform:translateX(0);}}
 {share * .9:.2f}%{{opacity:1;transform:translateX(0);}}
 {share:.2f}%{{opacity:0;transform:translateX(-28px);}}
 100%{{opacity:0;transform:translateX(-28px);}}}}
.dot{{transform-box:fill-box;transform-origin:0 50%;animation:dot {cycle}s linear infinite backwards;}}
@keyframes dot{{0%{{transform:scaleX(0);}}{share:.2f}%{{transform:scaleX(1);}}{share + .01:.2f}%,100%{{transform:scaleX(0);}}}}
@media (prefers-reduced-motion:reduce){{.slide{{opacity:0;}}.s0{{opacity:1;}}}}
"""
    defs = (spectrum_gradient("spec", 384, animate=False) + spectrum_gradient("specT", 880) +
            '<clipPath id="panel"><rect width="384" height="180" rx="20"/></clipPath>')
    body = card_rect(t, 10, 8, 860, 384, r=32)
    for i, (eyebrow, title, desc, stat, scene_fn) in enumerate(FEATURED):
        scene, scss, sdefs = scene_fn(t)
        css += scss
        defs += sdefs
        body += (f'<g class="slide s{i}" style="animation-delay:{i * step:.1f}s">'
                 f'<text x="56" y="112" font-size="12.5" font-weight="600" letter-spacing="2.2" fill="url(#specT)">{esc(eyebrow)}</text>'
                 f'<text x="54" y="166" font-size="{44 if len(title) < 16 else 36}" font-weight="700" letter-spacing="-1.2" fill="{t["text"]}">{esc(title)}</text>'
                 f'<text x="56" y="210" font-size="18" fill="{t["sec"]}">{esc(desc[0])}</text>'
                 f'<text x="56" y="236" font-size="18" fill="{t["sec"]}">{esc(desc[1])}</text>'
                 f'<text x="56" y="290" font-size="15" font-weight="600" fill="{t["text"]}">{esc(stat)}</text>'
                 f'<g transform="translate(454 112)" clip-path="url(#panel)">{scene}</g></g>')
    for i in range(n):
        x = 56 + i * 46
        body += (f'<rect x="{x}" y="340" width="36" height="4" rx="2" fill="{t["line"]}"/>'
                 f'<rect class="dot" style="animation-delay:{i * step:.1f}s" x="{x}" y="340" width="36" height="4" rx="2" fill="{t["text"]}"/>')
    body += f'<text x="824" y="346" text-anchor="end" font-size="14" font-weight="500" fill="{t["blue"]}">All research on Scholar ›</text>'
    title = ("Featured work: SubLIME (ACL 2025, first author, 26 citations); InfrastructureSentinel (AAAI 2026); "
             "autonomous microscopy (SC23, SC24, Supercomputing Asia 2025).")
    return svg(880, 400, title, body, css, defs)


def main():
    for name, t in THEMES.items():
        files = {
            "hero": hero(t),
            "section-expertise": heading(t, "What I work on.", "Where I spend my days, and the problems I keep coming back to."),
            "scholar": scholar_stats(t),
            "button-scholar": button(t, "Google Scholar", icon_scholar),
            "button-linkedin": button(t, "LinkedIn", icon_linkedin),
            "section-featured": heading(t, "Featured work.", "The research I'm proudest of, one at a time."),
            "featured": featured(t),
            "section-work": heading(t, "Selected work.", "Things I've built, from Mac apps to agent tooling."),
            "section-research": heading(t, "Research and talks.", "Papers, talks and a patent application."),
            "footer": footer(t),
        }
        for i in range(len(EXPERTISE)):
            files[f"tile-{i + 1}"] = expertise_tile(t, i)
        for slug, fn, *rest in CARDS:
            files[f"card-{slug}"] = card(t, fn, *rest)
        for stem, content in files.items():
            (OUT / f"{stem}-{name}.svg").write_text(content, encoding="utf-8")
    print(f"wrote {len(list(OUT.glob('*.svg')))} files to {OUT}")


if __name__ == "__main__":
    main()
