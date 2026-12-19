#!/usr/bin/env python3
"""Draw assets/banner.svg and assets/footer.svg for the profile README.

The banner shows nested tokamak flux surfaces and three charged particles,
each drawn with its gyration: a fast ion on a banana orbit, a passing ion and
an electron. Text is converted to outlines with usvg, so the banner looks the
same whatever fonts the viewer has installed.

Needs usvg and resvg (Arch: pacman -S resvg) and the fonts Inter Display and
Fira Code.

    python3 tools/make_banner.py                 # write assets/banner.svg and assets/footer.svg
    python3 tools/make_banner.py --frame 3.5 -o /tmp/x
        # static banner and footer as they look 3.5 s in, for previews with resvg
"""

import argparse
import math
import random
import re
import subprocess
import tempfile
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"

W, H = 1200, 340
PINK, PURPLE, CYAN, GOLD, GREEN = "#ff79c6", "#bd93f9", "#8be9fd", "#ffd166", "#50fa7b"

NAME = "Junyi Xu"
TAGLINE = "Scientific computing for plasma physics"
PHRASES = [
    "Julia · CUDA.jl · Reactant.jl / XLA",
    "Plasma simulation on GPUs and TPUs",
    "linux_recall: screen memory for KDE Plasma",
    "Arch Linux · KDE Plasma 6 · Neovim · kitty",
]
TYPE, DELETE, HOLD, GAP = 0.065, 0.028, 2.2, 0.5  # s per typed / deleted char, pauses

# Tokamak cross-section: Miller-like D shape with a Shafranov shift.
CX, CY = 962, 158
AMAX, KAPPA, DELTA, SHIFT = 76, 1.45, 0.32, 9

# Bottom waves: base y, amplitude, wavelength (divides W), phase, opacity, period (s), direction.
HEADER_WAVES = [
    (298, 9, 600, 0.0, 0.30, 22, 1),
    (310, 7, 400, 1.3, 0.45, 15, -1),
    (322, 5, 300, 2.1, 0.75, 11, 1),
]
FOOTER_H = 120
FOOTER_WAVES = [
    (44, 9, 600, 0.4, 0.30, 24, -1),
    (58, 7, 400, 2.0, 0.45, 16, 1),
    (72, 5, 300, 0.9, 0.75, 12, -1),
]


# --------------------------------------------------------------------------- helpers


def fmt(v, nd=2):
    s = f"{v:.{nd}f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


def poly(points, nd=1):
    return "M" + " L".join(f"{fmt(x, nd)} {fmt(y, nd)}" for x, y in points)


def length(points):
    return sum(math.dist(p, q) for p, q in zip(points, points[1:]))


def point_at(points, frac):
    """Point at fraction `frac` of the arc length of a polyline."""
    target, run = frac * length(points), 0.0
    for p, q in zip(points, points[1:]):
        seg = math.dist(p, q)
        if seg > 0 and run + seg >= target:
            u = (target - run) / seg
            return p[0] + u * (q[0] - p[0]), p[1] + u * (q[1] - p[1])
        run += seg
    return points[-1]


def mix(c1, c2, u):
    a = [int(c1[i : i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + u * (y - x)):02x}" for x, y in zip(a, b))


def outline(text, x, y, family, weight, size):
    """Outline `text` set with its baseline at (x, y). Returns (path data, ink bbox)."""
    esc = text.replace("&", "&amp;").replace("<", "&lt;")
    src = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">'
        f'<text id="t" x="{x}" y="{y}" font-family="{family}" font-weight="{weight}" '
        f'font-size="{size}">{esc}</text></svg>'
    )
    with tempfile.TemporaryDirectory() as tmp:
        src_file, out_file = Path(tmp, "in.svg"), Path(tmp, "out.svg")
        src_file.write_text(src, encoding="utf-8")
        subprocess.run(["usvg", src_file, out_file], check=True, capture_output=True)
        query = subprocess.run(
            ["resvg", src_file, "--query-all"], check=True, capture_output=True, text=True
        ).stdout
        paths = re.findall(r'\sd="([^"]+)"', out_file.read_text(encoding="utf-8"))
    line = next(l for l in query.splitlines() if l.startswith("t,"))
    bbox = tuple(float(v) for v in line.split(",")[1:])
    d = re.sub(r"-?\d+\.\d+", lambda m: fmt(float(m.group())), " ".join(paths))
    return d, bbox


def mono_advance(family, weight, size):
    """Advance width of one character of a monospace font."""
    _, (_, _, w1, _) = outline("x", 0, 100, family, weight, size)
    _, (_, _, w41, _) = outline("x" * 41, 0, 100, family, weight, size)
    return (w41 - w1) / 40


def discrete_anim(attr, events, total, to_str):
    """SMIL step animation through (time, value) events, looping every `total` seconds."""
    if events[0][0] > 1e-9:
        events = [(0.0, events[0][1])] + events
    keys = ";".join(fmt(t / total, 5) for t, _ in events)
    vals = ";".join(to_str(v) for _, v in events)
    return (
        f'<animate attributeName="{attr}" dur="{fmt(total, 3)}s" repeatCount="indefinite" '
        f'calcMode="discrete" keyTimes="{keys}" values="{vals}"/>'
    )


def value_at(events, t):
    v = events[0][1]
    for when, val in events:
        if when <= t + 1e-9:
            v = val
    return v


# --------------------------------------------------------------------------- pieces


def typing_tracks():
    """For each phrase, (time, characters shown) events; plus the length of one cycle."""
    t, tracks = 0.0, []
    for phrase in PHRASES:
        n = len(phrase)
        events = [(t + k * TYPE, k) for k in range(n + 1)]
        t_del = t + n * TYPE + HOLD
        events += [(t_del + j * DELETE, n - j) for j in range(1, n + 1)]
        tracks.append(events)
        t = t_del + n * DELETE + GAP
    return tracks, t


def typing_line(x_prompt, y, frame):
    family, weight, size = "Fira Code", 500, 21
    adv = mono_advance(family, weight, size)
    prompt, _ = outline("❯", x_prompt, y, family, weight, size)
    x0 = x_prompt + 2 * adv
    tracks, total = typing_tracks()

    def width(k):
        return 0 if k == 0 else k * adv + 2

    defs, body, cursor = [], [f'<path d="{prompt}" fill="{GREEN}"/>'], []
    for i, (phrase, events) in enumerate(zip(PHRASES, tracks)):
        d, _ = outline(phrase, x0, y, family, weight, size)
        if frame is None:  # static fallback: the first phrase in full
            base = width(len(phrase)) if i == 0 else 0
            anim = discrete_anim("width", events, total, lambda k: fmt(width(k)))
        else:
            base, anim = width(value_at(events, frame % total)), ""
        defs.append(
            f'<clipPath id="type{i}"><rect x="{fmt(x0 - 2)}" y="{y - 22}" height="31" '
            f'width="{fmt(base)}">{anim}</rect></clipPath>'
        )
        body.append(f'<path d="{d}" fill="#ece9ff" clip-path="url(#type{i})"/>')
        cursor += events

    cursor.sort(key=lambda e: e[0])
    xs = lambda k: fmt(x0 + k * adv + 1)
    if frame is None:
        cx = xs(len(PHRASES[0]))
        anim = discrete_anim("x", cursor, total, xs) + (
            '<animate attributeName="opacity" values="1;0" dur="1.05s" '
            'calcMode="discrete" repeatCount="indefinite"/>'
        )
    else:
        cx, anim = xs(value_at(cursor, frame % total)), ""
    body.append(f'<rect x="{cx}" y="{y - 17}" width="2.5" height="21" rx="1" fill="{GREEN}">{anim}</rect>')
    return defs, body


def flux_point(a, theta):
    r = a / AMAX
    x = CX + SHIFT * (1 - r * r) + a * math.cos(theta + DELTA * r * math.sin(theta))
    y = CY - KAPPA * a * math.sin(theta)
    return x, y


def closed_curve(a, n=200):
    return [flux_point(a, 2 * math.pi * k / n) for k in range(n + 1)]


def orbit_points(gc, n_gyro, rho, per_gyro, sense):
    """Guiding centre gc(s), s in [0, 2 pi), plus n_gyro gyrations of radius rho."""
    n = n_gyro * per_gyro
    pts = []
    for k in range(n + 1):
        s = 2 * math.pi * k / n
        gx, gy = gc(s)
        phi = sense * n_gyro * s
        pts.append((gx + rho * math.cos(phi), gy + rho * math.sin(phi)))
    return pts


# id, guiding centre, gyrations per transit, gyroradius, samples per gyration,
# colour, period (s), tail length (px), sense of gyration (ions +1, electrons -1)
PARTICLES = [
    ("ion", lambda s: flux_point(50 + 9 * math.cos(s), 1.9 * math.sin(s)), 34, 4.5, 14, GOLD, 13, 130, 1),
    ("pas", lambda s: flux_point(66 + 4 * math.cos(s), s), 60, 3.0, 12, CYAN, 19, 110, 1),
    ("ele", lambda s: flux_point(24, -s), 90, 1.2, 6, PINK, 8, 70, -1),
]


def particle(pid, pts, color, period, tail_px, frame):
    d = poly(pts)
    total = length(pts)
    trail = (
        f'<use xlink:href="#{pid}" fill="none" stroke="{color}" '
        f'stroke-opacity="0.14" stroke-width="0.8"/>'
    )
    style = f'fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" filter="url(#glow)"'
    dot = f'r="3.4" fill="#fff" stroke="{color}" stroke-width="1.6" filter="url(#glow)"'
    if frame is None:
        # Dash and dot both move at constant speed along the same path; pathLength
        # makes the dash pattern exactly one lap long, so the tail wraps seamlessly.
        tail = 1000 * tail_px / total
        tail_el = (
            f'<path d="{d}" pathLength="1000" {style} stroke-dasharray="{fmt(tail)} {fmt(1000 - tail)}" '
            f'stroke-dashoffset="{fmt(tail)}"><animate attributeName="stroke-dashoffset" '
            f'from="{fmt(tail)}" to="{fmt(tail - 1000)}" dur="{period}s" repeatCount="indefinite"/></path>'
        )
        # Hidden where SMIL does not run, instead of sitting at (0, 0).
        dot_el = (
            f'<circle {dot} opacity="0"><set attributeName="opacity" to="1"/>'
            f'<animateMotion dur="{period}s" repeatCount="indefinite" calcMode="paced">'
            f'<mpath xlink:href="#{pid}"/></animateMotion></circle>'
        )
    else:
        u = (frame % period) / period
        tail_el = (
            f'<path d="{d}" {style} stroke-dasharray="{fmt(tail_px)} {fmt(total - tail_px)}" '
            f'stroke-dashoffset="{fmt(tail_px - u * total)}"/>'
        )
        x, y = point_at(pts, u)
        dot_el = f'<circle cx="{fmt(x)}" cy="{fmt(y)}" {dot}/>'
    return f'<path id="{pid}" d="{d}"/>', trail + tail_el + dot_el


def wave_layer(spec, bottom, frame):
    base, amp, lam, phase, opacity, period, direction = spec
    pts = [(x, base + amp * math.sin(2 * math.pi * x / lam + phase)) for x in range(0, 2 * W + 1, 10)]
    d = poly(pts) + f" L{2 * W} {bottom} L0 {bottom}Z"
    start, end = ("0 0", f"-{W} 0") if direction > 0 else (f"-{W} 0", "0 0")
    if frame is None:
        anim = (
            f'<animateTransform attributeName="transform" type="translate" from="{start}" '
            f'to="{end}" dur="{period}s" repeatCount="indefinite"/>'
        )
        return f'<path d="{d}" fill="url(#wave)" opacity="{opacity}">{anim}</path>'
    u = (frame % period) / period
    x = -W * u if direction > 0 else -W * (1 - u)
    return f'<path d="{d}" fill="url(#wave)" opacity="{opacity}" transform="translate({fmt(x)} 0)"/>'


WAVE_GRADIENT = (
    f'<linearGradient id="wave" x1="0" y1="0" x2="{W}" y2="0" gradientUnits="userSpaceOnUse" '
    f'spreadMethod="repeat"><stop offset="0" stop-color="{PINK}"/><stop offset="0.33" '
    f'stop-color="{PURPLE}"/><stop offset="0.66" stop-color="{CYAN}"/>'
    f'<stop offset="1" stop-color="{PINK}"/></linearGradient>'
)

SVG_OPEN = (
    'xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
    'role="img" aria-labelledby="title desc"'
)


# --------------------------------------------------------------------------- banner


def banner(frame=None):
    name, (nx, _, nw, _) = outline(NAME, 70, 132, "Inter Display", 800, 82)
    tagline, _ = outline(TAGLINE, 73, 180, "Inter Display", 500, 27)
    type_defs, type_body = typing_line(74, 234, frame)

    rnd = random.Random(2027)
    stars = []
    for i in range(90):
        x, y = rnd.uniform(8, W - 8), rnd.uniform(8, H - 50)
        r, o = rnd.choice((0.6, 0.8, 1.0, 1.3)), rnd.uniform(0.15, 0.55)
        dur, begin = rnd.uniform(2.5, 6), rnd.uniform(0, 6)
        if math.hypot((x - CX) / 105, (y - CY) / 140) < 1:
            continue  # keep the plasma clear
        tw = ""
        if i % 5 == 0 and frame is None:
            tw = (
                f'<animate attributeName="opacity" values="{fmt(o)};0.95;{fmt(o)}" '
                f'dur="{fmt(dur)}s" begin="{fmt(begin)}s" repeatCount="indefinite"/>'
            )
        stars.append(f'<circle cx="{fmt(x, 1)}" cy="{fmt(y, 1)}" r="{r}" fill="#fff" opacity="{fmt(o)}">{tw}</circle>')

    surfaces = []
    radii = (15, 30, 45, 60, AMAX)
    for i, a in enumerate(radii):
        u = i / (len(radii) - 1)
        color = mix(PINK, PURPLE, 2 * u) if u <= 0.5 else mix(PURPLE, CYAN, 2 * u - 1)
        sw, so = (1.8, 0.85) if a == AMAX else (1.2, 0.5)
        surfaces.append(
            f'<path d="{poly(closed_curve(a))}Z" fill="none" stroke="{color}" '
            f'stroke-width="{sw}" stroke-opacity="{so}"/>'
        )
    wall = (
        f'<path d="{poly(closed_curve(AMAX + 11))}Z" fill="none" stroke="#c9c3ff" '
        f'stroke-opacity="0.22" stroke-width="3"/>'
    )

    orbit_defs, orbits = [], []
    for pid, gc, n_gyro, rho, per, color, period, tail, sense in PARTICLES:
        dd, body = particle(pid, orbit_points(gc, n_gyro, rho, per, sense), color, period, tail, frame)
        orbit_defs.append(dd)
        orbits.append(body)

    waves = [wave_layer(spec, H + 2, frame) for spec in HEADER_WAVES]

    return f"""<svg {SVG_OPEN} width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<title id="title">Junyi Xu · Scientific computing for plasma physics</title>
<desc id="desc">Nested tokamak flux surfaces with a fast ion on a banana orbit, a passing ion and an electron, each drawn with its gyration.</desc>
<defs>
<clipPath id="card"><rect width="{W}" height="{H}" rx="22"/></clipPath>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d0b1e"/><stop offset="0.55" stop-color="#151033"/><stop offset="1" stop-color="#0a1a2c"/></linearGradient>
<radialGradient id="glowText" cx="250" cy="150" r="380" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#3b2a7a" stop-opacity="0.35"/><stop offset="1" stop-color="#3b2a7a" stop-opacity="0"/></radialGradient>
<radialGradient id="glowPlasma" cx="{CX + SHIFT}" cy="{CY}" r="175" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{PURPLE}" stop-opacity="0.40"/><stop offset="0.55" stop-color="{PINK}" stop-opacity="0.10"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></radialGradient>
<linearGradient id="nameGrad" x1="{fmt(nx)}" y1="0" x2="{fmt(nx + nw)}" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{PINK}"/><stop offset="0.5" stop-color="{PURPLE}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
{WAVE_GRADIENT}
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
{"".join(orbit_defs)}
{"".join(type_defs)}
</defs>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<rect width="{W}" height="{H}" fill="url(#glowText)"/>
<circle cx="{CX + SHIFT}" cy="{CY}" r="175" fill="url(#glowPlasma)"/>
{"".join(stars)}
{wall}
{"".join(surfaces)}
<circle cx="{CX + SHIFT}" cy="{CY}" r="2.6" fill="#fff" opacity="0.85" filter="url(#glow)"/>
{"".join(orbits)}
{"".join(waves)}
<path d="{name}" fill="url(#nameGrad)"/>
<path d="{tagline}" fill="#d9d6f2"/>
{"".join(type_body)}
</g>
<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="22" fill="none" stroke="#fff" stroke-opacity="0.08" stroke-width="1.5"/>
</svg>
"""


def footer(frame=None):
    waves = [wave_layer(spec, FOOTER_H + 2, frame) for spec in FOOTER_WAVES]
    return f"""<svg {SVG_OPEN} width="{W}" height="{FOOTER_H}" viewBox="0 0 {W} {FOOTER_H}">
<title id="title">Waves</title>
<desc id="desc">Animated pink, purple and cyan waves.</desc>
<defs>{WAVE_GRADIENT}</defs>
{"".join(waves)}
</svg>
"""


def main():
    ap = argparse.ArgumentParser(description="Draw the README banner and footer.")
    ap.add_argument("--frame", type=float, help="write static frames at this time (s) instead")
    ap.add_argument("-o", "--out", type=Path, default=ASSETS, help="output directory")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    suffix = "" if args.frame is None else f"-{fmt(args.frame)}"
    (args.out / f"banner{suffix}.svg").write_text(banner(args.frame), encoding="utf-8")
    (args.out / f"footer{suffix}.svg").write_text(footer(args.frame), encoding="utf-8")


if __name__ == "__main__":
    main()
