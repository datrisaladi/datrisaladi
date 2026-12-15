"""Generate the liquid-glass SVG assets used by the profile README.

Run:  python tools/make_glass.py   (from the repo root)
GitHub renders these SVGs as images, so everything is self-contained:
no external fonts, scripts or CSS.
"""
from pathlib import Path
from html import escape

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

FONT = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"


def blobs(w, h, uid, palette, dur=18):
    """Soft colour blobs that slowly drift behind the glass."""
    spots = [
        (0.18, 0.30, 0.34, palette[0], (40, 30)),
        (0.72, 0.25, 0.30, palette[1], (-50, 35)),
        (0.50, 0.85, 0.38, palette[2], (35, -40)),
        (0.92, 0.80, 0.26, palette[3], (-30, -25)),
    ]
    out = []
    for i, (cx, cy, r, col, (dx, dy)) in enumerate(spots):
        out.append(
            f'<circle cx="{cx*w:.0f}" cy="{cy*h:.0f}" r="{r*(w+h)*0.4:.0f}" fill="{col}" opacity="0.7">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0 0; {dx} {dy}; 0 0" dur="{dur + i*3}s" repeatCount="indefinite"/></circle>'
        )
    return f'<g id="blobs-{uid}">' + "".join(out) + "</g>"


def defs(uid, w, h, x, y, cw, ch, rx):
    return f"""
  <defs>
    <linearGradient id="bg-{uid}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0b1020"/><stop offset="1" stop-color="#151a33"/>
    </linearGradient>
    <filter id="soft-{uid}" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="{max(w,h)*0.06:.0f}"/>
    </filter>
    <!-- frosted + liquid refraction for what sits behind the glass -->
    <filter id="frost-{uid}" x="-10%" y="-10%" width="120%" height="120%">
      <feTurbulence type="fractalNoise" baseFrequency="0.008 0.012" numOctaves="2" seed="7" result="n">
        <animate attributeName="baseFrequency" values="0.008 0.012;0.011 0.009;0.008 0.012" dur="14s" repeatCount="indefinite"/>
      </feTurbulence>
      <feDisplacementMap in="SourceGraphic" in2="n" scale="38" xChannelSelector="R" yChannelSelector="G" result="d"/>
      <feGaussianBlur in="d" stdDeviation="14"/>
    </filter>
    <filter id="ts-{uid}" x="-5%" y="-30%" width="110%" height="160%">
      <feDropShadow dx="0" dy="1.5" stdDeviation="2.5" flood-color="#0b1020" flood-opacity="0.55"/>
    </filter>
    <clipPath id="card-{uid}"><rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="{rx}"/></clipPath>
    <linearGradient id="rim-{uid}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#fff" stop-opacity="0.85"/>
      <stop offset="0.35" stop-color="#fff" stop-opacity="0.15"/>
      <stop offset="0.7" stop-color="#fff" stop-opacity="0.05"/>
      <stop offset="1" stop-color="#fff" stop-opacity="0.55"/>
    </linearGradient>
    <linearGradient id="sheen-{uid}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fff" stop-opacity="0.32"/>
      <stop offset="0.45" stop-color="#fff" stop-opacity="0.06"/>
      <stop offset="1" stop-color="#fff" stop-opacity="0.02"/>
    </linearGradient>
    <linearGradient id="glint-{uid}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/>
      <stop offset="0.5" stop-color="#fff" stop-opacity="0.22"/>
      <stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
  </defs>"""


def glass(uid, w, h, x, y, cw, ch, rx, palette, inner):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
{defs(uid, w, h, x, y, cw, ch, rx)}
  <rect width="{w}" height="{h}" rx="{rx+8}" fill="url(#bg-{uid})"/>
  <g filter="url(#soft-{uid})">{blobs(w, h, uid, palette)}</g>
  <!-- the glass pane: a refracted, frosted copy of the background, clipped to the card -->
  <g clip-path="url(#card-{uid})">
    <g filter="url(#frost-{uid})"><use href="#blobs-{uid}"/></g>
    <rect x="{x}" y="{y}" width="{cw}" height="{ch}" fill="#0b1020" opacity="0.28"/>
    <rect x="{x}" y="{y}" width="{cw}" height="{ch}" fill="#ffffff" opacity="0.06"/>
    <rect x="{x}" y="{y}" width="{cw}" height="{ch*0.55:.0f}" fill="url(#sheen-{uid})"/>
    <rect x="{x - cw*0.4:.0f}" y="{y}" width="{cw*0.25:.0f}" height="{ch}" fill="url(#glint-{uid})" transform="skewX(-20)">
      <animate attributeName="x" values="{x - cw*0.4:.0f};{x + cw*1.3:.0f}" dur="7s" repeatCount="indefinite"/>
    </rect>
  </g>
  <rect x="{x+0.75}" y="{y+0.75}" width="{cw-1.5}" height="{ch-1.5}" rx="{rx}" fill="none" stroke="url(#rim-{uid})" stroke-width="1.5"/>
  <g font-family="{FONT}" filter="url(#ts-{uid})">{inner}</g>
</svg>
"""


def pill(x, y, text, size=15):
    w = len(text) * size * 0.58 + 28
    return (
        f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{size+16}" rx="{(size+16)/2}" fill="#fff" fill-opacity="0.10" '
        f'stroke="#fff" stroke-opacity="0.35"/>'
        f'<text x="{x + w/2:.0f}" y="{y + size + 5}" font-size="{size}" fill="#eef2ff" text-anchor="middle">{escape(text)}</text>'
    ), w


AURORA = ["#7c3aed", "#06b6d4", "#ec4899", "#22c55e"]


def banner():
    w, h = 1200, 380
    x, y, cw, ch, rx = 60, 50, 1080, 280, 32
    tags = ["AI / ML", "Computer Vision", "Agentic AI", "Quantum Computing", "Full-Stack"]
    pills, px = [], 0
    for t in tags:
        s, pw = pill(0, 0, t)
        pills.append((s, pw))
        px += pw + 12
    start = (w - (px - 12)) / 2
    row = []
    for s, pw in pills:
        row.append(f'<g transform="translate({start:.0f},250)">{s}</g>')
        start += pw + 12
    inner = f"""
    <text x="600" y="128" font-size="22" fill="#c7d2fe" text-anchor="middle" letter-spacing="6">HI, I'M</text>
    <text x="600" y="190" font-size="58" font-weight="700" fill="#ffffff" text-anchor="middle">Datri Saranya Saladi</text>
    <text x="600" y="228" font-size="20" fill="#e0e7ff" text-anchor="middle" opacity="0.9">B.Tech CSE (AI/ML) @ VIT-AP  ·  building things that see, think and talk</text>
    {''.join(row)}"""
    (OUT / "banner.svg").write_text(glass("hero", w, h, x, y, cw, ch, rx, AURORA, inner), encoding="utf-8")


def card(slug, title, kind, lines, stack, palette):
    w, h = 560, 250
    x, y, cw, ch, rx = 16, 16, 528, 218, 24
    body = "".join(
        f'<text x="44" y="{124 + i*24}" font-size="15" fill="#e0e7ff" opacity="0.92">{escape(l)}</text>'
        for i, l in enumerate(lines)
    )
    chips, cx = [], 44
    for s in stack:
        c, pw = pill(0, 0, s, 12)
        chips.append(f'<g transform="translate({cx:.0f},186)">{c}</g>')
        cx += pw + 8
    inner = f"""
    <text x="44" y="62" font-size="13" fill="#c7d2fe" letter-spacing="3">{escape(kind.upper())}</text>
    <text x="44" y="94" font-size="25" font-weight="700" fill="#ffffff">{escape(title)}</text>
    {body}{''.join(chips)}"""
    (OUT / f"card-{slug}.svg").write_text(glass(slug, w, h, x, y, cw, ch, rx, palette, inner), encoding="utf-8")


def header(slug, text, palette):
    w, h = 900, 90
    x, y, cw, ch, rx = 10, 10, 880, 70, 35
    inner = f'<text x="450" y="55" font-size="26" font-weight="600" fill="#fff" text-anchor="middle" letter-spacing="2">{escape(text)}</text>'
    (OUT / f"h-{slug}.svg").write_text(glass("h" + slug, w, h, x, y, cw, ch, rx, palette, inner), encoding="utf-8")


if __name__ == "__main__":
    banner()
    P1 = ["#7c3aed", "#06b6d4", "#ec4899", "#3b82f6"]
    P2 = ["#06b6d4", "#22c55e", "#3b82f6", "#a855f7"]
    P3 = ["#f43f5e", "#f59e0b", "#8b5cf6", "#06b6d4"]
    P4 = ["#22c55e", "#3b82f6", "#ec4899", "#f59e0b"]
    card("fatigue", "Driver Fatigue Detection", "Computer Vision",
         ["Real-time eye-closure and yawn detection with", "per-driver calibration and on-screen + ESP alerts."],
         ["Python", "OpenCV", "MediaPipe"], P1)
    card("chat", "Multi-Client Chat Room", "Systems & Networking",
         ["Concurrent TCP chat server with live join,", "broadcasting and persistent SQLite history."],
         ["Python", "Sockets", "Threads", "SQLite"], P2)
    card("hck", "Hirishi Cloud Kitchen", "Freelance · Frontend",
         ["Production ordering site for a food-tech", "startup, live at hck.hirishi.com."],
         ["React", "JavaScript", "CSS"], P3)
    card("rage", "Rage CAPTCHA", "Hackathon Finalist",
         ["Gamified multi-level CAPTCHA with deceptive UI", "and behaviour-based human checks."],
         ["DUMB-A-THON 2.0", "VIT-AP"], P4)
    for slug, text, pal in [
        ("about", "About me", P1), ("stack", "Tech stack", P2), ("projects", "Featured projects", P3),
        ("agentic", "Agentic AI lab", P4), ("highlights", "Highlights", P1), ("stats", "GitHub activity", P2),
        ("connect", "Let's connect", P3),
    ]:
        header(slug, text, pal)
    print("assets written to", OUT)
