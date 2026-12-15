"""Generate the frosted liquid-glass SVG assets used by the profile README.

Run:  python tools/make_glass.py   (from the repo root)

Every asset is written twice, to assets/light and assets/dark, and the README
switches between them with <picture> so the glass matches GitHub's theme.
The look is deliberately colourless: clear frosted panes with a bright rim,
a soft specular highlight and gentle refraction of what sits behind them.
Everything is self-contained (no external fonts, scripts or CSS).
"""
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parent.parent / "assets"
FONT = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Helvetica Neue', Arial, sans-serif"

THEMES = {
    "light": dict(
        bg0="#f4f5f7", bg1="#e6e8ec",          # page behind the glass
        shape="#ffffff", shape2="#c9ced6",     # soft neutral forms the glass refracts
        line="#000000", line_op=0.06,          # faint guide lines that bend through the glass
        tint="#ffffff", tint_op=0.42,          # frost body
        rim_hi=0.95, rim_lo=0.25, rim_dark="#9aa1ab",
        shadow="#1f2328", shadow_op=0.10,
        text="#1f2328", sub="#57606a", chip_bg="#ffffff", chip_op=0.55, chip_stroke="#d0d7de",
    ),
    "dark": dict(
        bg0="#0d1117", bg1="#161b22",
        shape="#3d444d", shape2="#262c35",
        line="#ffffff", line_op=0.05,
        tint="#ffffff", tint_op=0.06,
        rim_hi=0.55, rim_lo=0.06, rim_dark="#000000",
        shadow="#000000", shadow_op=0.45,
        text="#f0f3f6", sub="#9198a1", chip_bg="#ffffff", chip_op=0.07, chip_stroke="#3d444d",
    ),
}


def backdrop(w, h, uid, t):
    """Neutral forms and fine lines: gives the glass something to bend and blur."""
    orbs = [(0.15, 0.35, 0.30, t["shape"], (30, 20)), (0.80, 0.30, 0.26, t["shape2"], (-35, 25)),
            (0.55, 0.95, 0.34, t["shape"], (25, -30)), (0.95, 0.90, 0.22, t["shape2"], (-20, -20))]
    g = []
    for i, (cx, cy, r, col, (dx, dy)) in enumerate(orbs):
        g.append(f'<circle cx="{cx*w:.0f}" cy="{cy*h:.0f}" r="{r*(w+h)*0.35:.0f}" fill="{col}">'
                 f'<animateTransform attributeName="transform" type="translate" values="0 0;{dx} {dy};0 0" '
                 f'dur="{20+i*4}s" repeatCount="indefinite"/></circle>')
    step = 28
    lines = "".join(f'<line x1="{x}" y1="0" x2="{x - h}" y2="{h}"/>' for x in range(0, w + h, step))
    g.append(f'<g stroke="{t["line"]}" stroke-opacity="{t["line_op"]}" stroke-width="1">{lines}</g>')
    return f'<g id="back-{uid}">' + "".join(g) + "</g>"


def glass(uid, w, h, x, y, cw, ch, rx, t, inner):
    blur_bg = max(w, h) * 0.035
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
  <defs>
    <linearGradient id="bg-{uid}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{t['bg0']}"/><stop offset="1" stop-color="{t['bg1']}"/>
    </linearGradient>
    <filter id="soft-{uid}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="{blur_bg:.0f}"/></filter>
    <!-- liquid refraction + heavy frost for what is seen through the pane -->
    <filter id="frost-{uid}" x="-10%" y="-10%" width="120%" height="120%">
      <feTurbulence type="fractalNoise" baseFrequency="0.006 0.010" numOctaves="2" seed="3" result="n">
        <animate attributeName="baseFrequency" values="0.006 0.010;0.009 0.007;0.006 0.010" dur="16s" repeatCount="indefinite"/>
      </feTurbulence>
      <feDisplacementMap in="SourceGraphic" in2="n" scale="30" xChannelSelector="R" yChannelSelector="G" result="d"/>
      <feGaussianBlur in="d" stdDeviation="9"/>
    </filter>
    <!-- fine grain so the frost reads as a material, not a flat fill -->
    <filter id="grain-{uid}"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="11"/>
      <feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 0.05 0"/></filter>
    <filter id="drop-{uid}" x="-10%" y="-20%" width="120%" height="150%">
      <feDropShadow dx="0" dy="{ch*0.04:.0f}" stdDeviation="{ch*0.06:.0f}" flood-color="{t['shadow']}" flood-opacity="{t['shadow_op']}"/>
    </filter>
    <clipPath id="pane-{uid}"><rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="{rx}"/></clipPath>
    <linearGradient id="rim-{uid}" x1="0" y1="0" x2="0.35" y2="1">
      <stop offset="0" stop-color="#fff" stop-opacity="{t['rim_hi']}"/>
      <stop offset="0.45" stop-color="#fff" stop-opacity="{t['rim_lo']}"/>
      <stop offset="1" stop-color="#fff" stop-opacity="{t['rim_hi']*0.6:.2f}"/>
    </linearGradient>
    <linearGradient id="spec-{uid}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fff" stop-opacity="{0.55 if t is THEMES['light'] else 0.14}"/>
      <stop offset="0.5" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="caustic-{uid}" cx="0.2" cy="0" r="0.9">
      <stop offset="0" stop-color="#fff" stop-opacity="{0.35 if t is THEMES['light'] else 0.08}"/>
      <stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="glint-{uid}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/>
      <stop offset="0.5" stop-color="#fff" stop-opacity="{0.35 if t is THEMES['light'] else 0.10}"/>
      <stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect width="{w}" height="{h}" rx="{rx+10}" fill="url(#bg-{uid})"/>
  <g filter="url(#soft-{uid})">{backdrop(w, h, uid, t)}</g>
  <rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="{rx}" fill="{t['bg0']}" filter="url(#drop-{uid})" opacity="0.9"/>
  <g clip-path="url(#pane-{uid})">
    <rect x="{x}" y="{y}" width="{cw}" height="{ch}" fill="url(#bg-{uid})"/>
    <g filter="url(#frost-{uid})"><use href="#back-{uid}"/></g>
    <rect x="{x}" y="{y}" width="{cw}" height="{ch}" fill="{t['tint']}" opacity="{t['tint_op']}"/>
    <rect x="{x}" y="{y}" width="{cw}" height="{ch}" filter="url(#grain-{uid})"/>
    <rect x="{x}" y="{y}" width="{cw}" height="{ch}" fill="url(#caustic-{uid})"/>
    <rect x="{x}" y="{y}" width="{cw}" height="{ch*0.5:.0f}" fill="url(#spec-{uid})"/>
    <rect x="{x - cw*0.5:.0f}" y="{y}" width="{cw*0.18:.0f}" height="{ch}" fill="url(#glint-{uid})" transform="skewX(-18)">
      <animate attributeName="x" values="{x - cw*0.5:.0f};{x + cw*1.4:.0f};{x + cw*1.4:.0f}" keyTimes="0;0.55;1" dur="9s" repeatCount="indefinite"/>
    </rect>
  </g>
  <rect x="{x+0.75}" y="{y+0.75}" width="{cw-1.5}" height="{ch-1.5}" rx="{rx}" fill="none" stroke="url(#rim-{uid})" stroke-width="1.5"/>
  <rect x="{x+2.5}" y="{y+2.5}" width="{cw-5}" height="{ch-5}" rx="{rx-2}" fill="none" stroke="{t['rim_dark']}" stroke-opacity="0.12" stroke-width="1"/>
  <g font-family="{FONT}">{inner}</g>
</svg>
"""


def pill(x, y, text, t, size=15):
    w = len(text) * size * 0.58 + 28
    return (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{size+16}" rx="{(size+16)/2}" fill="{t["chip_bg"]}" '
            f'fill-opacity="{t["chip_op"]}" stroke="{t["chip_stroke"]}"/>'
            f'<text x="{x + w/2:.0f}" y="{y + size + 5}" font-size="{size}" fill="{t["text"]}" text-anchor="middle">{escape(text)}</text>'), w


def banner(t):
    w, h = 1200, 380
    x, y, cw, ch, rx = 60, 50, 1080, 280, 36
    tags = ["AI / ML", "Computer Vision", "Agentic AI", "Quantum Computing", "Full-Stack"]
    made = [pill(0, 0, s, t) for s in tags]
    start = (w - (sum(p[1] for p in made) + 12 * (len(made) - 1))) / 2
    row = []
    for s, pw in made:
        row.append(f'<g transform="translate({start:.0f},250)">{s}</g>')
        start += pw + 12
    inner = f"""
    <text x="600" y="128" font-size="20" fill="{t['sub']}" text-anchor="middle" letter-spacing="6">HI, I'M</text>
    <text x="600" y="190" font-size="58" font-weight="600" fill="{t['text']}" text-anchor="middle">Datri Saranya Saladi</text>
    <text x="600" y="228" font-size="20" fill="{t['sub']}" text-anchor="middle">B.Tech CSE (AI/ML) @ VIT-AP  ·  building things that see, think and talk</text>
    {''.join(row)}"""
    return glass("hero", w, h, x, y, cw, ch, rx, t, inner)


def card(title, kind, lines, stack, t):
    w, h = 560, 250
    x, y, cw, ch, rx = 16, 16, 528, 218, 26
    body = "".join(f'<text x="44" y="{124 + i*24}" font-size="15" fill="{t["sub"]}">{escape(l)}</text>'
                   for i, l in enumerate(lines))
    chips, cx = [], 44
    for s in stack:
        c, pw = pill(0, 0, s, t, 12)
        chips.append(f'<g transform="translate({cx:.0f},186)">{c}</g>')
        cx += pw + 8
    inner = f"""
    <text x="44" y="62" font-size="12" fill="{t['sub']}" letter-spacing="3">{escape(kind.upper())}</text>
    <text x="44" y="94" font-size="25" font-weight="600" fill="{t['text']}">{escape(title)}</text>
    {body}{''.join(chips)}"""
    return glass("c", w, h, x, y, cw, ch, rx, t, inner)


def header(text, t):
    w, h = 900, 90
    x, y, cw, ch, rx = 10, 12, 880, 66, 33
    inner = (f'<text x="450" y="53" font-size="24" font-weight="600" fill="{t["text"]}" '
             f'text-anchor="middle" letter-spacing="1.5">{escape(text)}</text>')
    return glass("h", w, h, x, y, cw, ch, rx, t, inner)


CARDS = {
    "fatigue": ("Driver Fatigue Detection", "Computer Vision",
                ["Real-time eye-closure and yawn detection with", "per-driver calibration and on-screen + ESP alerts."],
                ["Python", "OpenCV", "MediaPipe"]),
    "chat": ("Multi-Client Chat Room", "Systems & Networking",
             ["Concurrent TCP chat server with live join,", "broadcasting and persistent SQLite history."],
             ["Python", "Sockets", "Threads", "SQLite"]),
    "hck": ("Hirishi Cloud Kitchen", "Freelance · Frontend",
            ["Production ordering site for a food-tech", "startup, live at hck.hirishi.com."],
            ["React", "JavaScript", "CSS"]),
    "rage": ("Rage CAPTCHA", "Hackathon Finalist",
             ["Gamified multi-level CAPTCHA with deceptive UI", "and behaviour-based human checks."],
             ["DUMB-A-THON 2.0", "VIT-AP"]),
}
HEADERS = {"about": "About me", "stack": "Tech stack", "projects": "Featured projects", "agentic": "Agentic AI lab",
           "highlights": "Highlights", "stats": "GitHub activity", "connect": "Let's connect"}

if __name__ == "__main__":
    for name, t in THEMES.items():
        out = ROOT / name
        out.mkdir(parents=True, exist_ok=True)
        (out / "banner.svg").write_text(banner(t), encoding="utf-8")
        for slug, args in CARDS.items():
            (out / f"card-{slug}.svg").write_text(card(*args, t), encoding="utf-8")
        for slug, text in HEADERS.items():
            (out / f"h-{slug}.svg").write_text(header(text, t), encoding="utf-8")
    print("assets written to", ROOT / "light", "and", ROOT / "dark")
