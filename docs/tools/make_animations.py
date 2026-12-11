#!/usr/bin/env python3
"""Generate the animated SVGs used in the README.

Run from the repo root:  python3 docs/tools/make_animations.py
Writes docs/assets/how-it-works.svg and docs/assets/session.svg.

Pure SVG + CSS keyframes: no scripts, no external fonts, so GitHub renders them
in an <img>. Every element's resting style is its final state, so with
prefers-reduced-motion the picture is complete and still.
"""
import os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")

INK = "#1C2736"
GRID = "#26344A"
PAPER = "#F2EBDD"
MUTED = "#8C9AAE"
ACCENT = "#E8833A"
OK = "#7FB685"
SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Timeline:
    """Builds one keyframes rule per element so every animation shares one loop."""

    def __init__(self, duration, hold_until=90, reset_at=96):
        self.duration = duration
        self.hold_until = hold_until
        self.reset_at = reset_at
        self.rules = []
        self.n = 0

    def _name(self):
        self.n += 1
        return f"k{self.n}"

    def appear(self, start, fade=4, dim_opacity=0.0):
        """Opacity from dim to 1 at start%, held, then reset at the end of the loop."""
        name = self._name()
        s, e = start, min(start + fade, self.hold_until - 1)
        self.rules.append(
            f"@keyframes {name}{{0%,{s}%{{opacity:{dim_opacity}}}{e}%,{self.hold_until}%{{opacity:1}}"
            f"{self.reset_at}%,100%{{opacity:{dim_opacity}}}}}"
        )
        return f"animation:{name} {self.duration}s linear infinite"

    def draw(self, start, length, span=6):
        """Stroke draws itself from start% over span%."""
        name = self._name()
        s, e = start, min(start + span, self.hold_until - 1)
        self.rules.append(
            f"@keyframes {name}{{0%,{s}%{{stroke-dashoffset:{length}}}{e}%,{self.hold_until}%{{stroke-dashoffset:0}}"
            f"{self.reset_at}%,100%{{stroke-dashoffset:{length}}}}}"
        )
        return f"stroke-dasharray:{length};animation:{name} {self.duration}s linear infinite"

    def type_in(self, start, width, chars):
        """Typewriter: a clip rect grows in character-sized steps."""
        name = self._name()
        dur_pct = max(2, min(chars * 0.35, 12))
        s, e = start, min(start + dur_pct, self.hold_until - 1)
        self.rules.append(
            f"@keyframes {name}{{0%,{s}%{{width:0}}{e}%,{self.hold_until}%{{width:{width}px}}"
            f"{self.reset_at}%,100%{{width:0}}}}"
        )
        return f"animation:{name} {self.duration}s steps({max(chars, 1)}, end) infinite"

    def css(self):
        return "\n".join(self.rules)


def frame(w, h, body, tl, title):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">
<title>{esc(title)}</title>
<style>
{tl.css()}
@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
</style>
<defs>
  <pattern id="g" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="{GRID}" stroke-width="1"/></pattern>
</defs>
<rect width="{w}" height="{h}" rx="16" fill="{INK}"/>
<rect width="{w}" height="{h}" rx="16" fill="url(#g)"/>
{body}
</svg>
"""


# ---------------------------------------------------------------- how it works
def how_it_works():
    W, H = 960, 470
    tl = Timeline(14)
    parts = []

    def node(x, y, w, label, sub, start, accent=False):
        style = tl.appear(start, dim_opacity=0.18)
        fill = ACCENT if accent else PAPER
        txt = INK
        parts.append(
            f'<g style="{style}"><rect x="{x}" y="{y}" width="{w}" height="54" rx="10" fill="{fill}"/>'
            f'<text x="{x + w / 2}" y="{y + 24}" text-anchor="middle" font-family="{SANS}" font-size="16" font-weight="700" fill="{txt}">{esc(label)}</text>'
            f'<text x="{x + w / 2}" y="{y + 43}" text-anchor="middle" font-family="{SANS}" font-size="12" fill="{txt}" opacity="0.75">{esc(sub)}</text></g>'
        )

    def line(d, length, start, dashed=False):
        parts.append(f'<path d="{d}" fill="none" stroke="{MUTED}" stroke-width="2.5" opacity="0.35"/>')
        parts.append(f'<path d="{d}" fill="none" stroke="{PAPER}" stroke-width="2.5" style="{tl.draw(start, length)}"/>')

    def gate(x, y, start, text="you decide"):
        style = tl.appear(start, dim_opacity=0.0)
        parts.append(
            f'<g style="{style}"><rect x="{x - 8}" y="{y - 8}" width="16" height="16" transform="rotate(45 {x} {y})" fill="{ACCENT}" stroke="{INK}" stroke-width="3"/>'
            + (f'<text x="{x}" y="{y - 16}" text-anchor="middle" font-family="{SANS}" font-size="11" fill="{ACCENT}">{esc(text)}</text>' if text else "")
            + '</g>'
        )

    def label(x, y, text, size=13, color=MUTED, anchor="start", weight="400"):
        parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{SANS}" font-size="{size}" font-weight="{weight}" fill="{color}">{esc(text)}</text>')

    # heading
    label(32, 40, "How Squadwright works", 18, PAPER, weight="700")
    label(32, 62, "A Senior Architect runs the sprints, hires specialist agents and asks you at every key decision.", 13)

    # kickoff
    node(32, 150, 130, "Kickoff", "new or existing?", 2)
    # lanes
    label(210, 94, "NEW PRODUCT", 11, MUTED, weight="700")
    label(210, 268, "EXISTING PROJECT", 11, MUTED, weight="700")
    line("M162 165 C185 165 185 130 210 130", 60, 7)
    line("M162 190 C185 190 185 225 210 225", 60, 7)
    node(210, 103, 134, "Discover", "research + PRD", 11)
    line("M344 130 L408 130", 64, 15)
    gate(376, 130, 15, "")
    node(408, 103, 134, "Architect", "stack + security", 19)
    line("M542 130 L606 130", 64, 23)
    gate(574, 130, 23, "")
    node(606, 103, 134, "Design", "2-3 directions", 27)
    node(210, 198, 530, "Onboard", "audits code, security, UX and costs as they are: nothing changes", 11)
    # merge into build, with the decision points before the build loop
    line("M740 130 C765 130 765 165 790 165", 70, 31)
    line("M740 225 C765 225 765 190 790 190", 70, 31)
    gate(764, 148, 31, "")
    gate(764, 207, 31, "")
    # legend
    parts.append(f'<g><rect x="{908 - 9}" y="{40 - 9}" width="18" height="18" transform="rotate(45 908 40)" fill="{ACCENT}"/></g>')
    label(888, 44, "decision point: the Architect recommends, you choose", 12, ACCENT, anchor="end")
    node(790, 150, 138, "Build sprints", "repeat", 36, accent=True)

    # build sprint panel
    parts.append(f'<rect x="32" y="318" width="896" height="124" rx="12" fill="none" stroke="{GRID}" stroke-width="2"/>')
    label(52, 344, "EVERY BUILD SPRINT", 11, MUTED, weight="700")
    steps = [
        ("Plan", "PM stories", True),
        ("Build", "frontend + backend", False),
        ("Code review", "reviewer", False),
        ("Security", "authN + authZ tests", False),
        ("UX gate", "clicks, scrolls, focus", False),
        ("Check guard", "no weakened tests", False),
        ("Commit", "you approve", True),
    ]
    x0, wstep, gap = 52, 112, 12
    start = 42
    for i, (name, sub, is_gate) in enumerate(steps):
        x = x0 + i * (wstep + gap)
        s = start + i * 6
        parts.append(f'<g style="{tl.appear(s, dim_opacity=0.2)}">'
                     f'<rect x="{x}" y="358" width="{wstep}" height="62" rx="9" fill="none" stroke="{ACCENT if is_gate else PAPER}" stroke-width="2"/>'
                     f'<text x="{x + wstep / 2}" y="384" text-anchor="middle" font-family="{SANS}" font-size="14" font-weight="700" fill="{PAPER}">{esc(name)}</text>'
                     f'<text x="{x + wstep / 2}" y="404" text-anchor="middle" font-family="{SANS}" font-size="11" fill="{MUTED}">{esc(sub)}</text></g>')
        cx, cy = x + wstep - 2, 358
        parts.append(f'<g style="{tl.appear(s + 3)}"><circle cx="{cx}" cy="{cy}" r="10" fill="{OK}" stroke="{INK}" stroke-width="3"/>'
                     f'<path d="M{cx - 4} {cy} l3 3 l5 -6" fill="none" stroke="{INK}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g>')
    label(908, 344, "blocked until every check passes", 11, ACCENT, anchor="end")

    return frame(W, H, "\n".join(parts), tl, "How Squadwright works: kickoff, new or existing project, then build sprints with review, security, UX and check gates")


# ---------------------------------------------------------------- session
def session():
    W, H = 960, 580
    tl = Timeline(24, hold_until=92, reset_at=97)
    parts = []
    # window chrome
    parts.append(f'<rect x="0" y="0" width="{W}" height="40" rx="16" fill="#151E2A"/><rect x="0" y="24" width="{W}" height="16" fill="#151E2A"/>')
    for i, c in enumerate(["#E5675B", "#E8B23A", "#7FB685"]):
        parts.append(f'<circle cx="{24 + i * 20}" cy="20" r="6" fill="{c}"/>')
    parts.append(f'<text x="{W / 2}" y="25" text-anchor="middle" font-family="{SANS}" font-size="12" fill="{MUTED}">claude: example session (existing project)</text>')

    y = 76
    t = 2
    clip_id = 0
    CH = 8.6  # approx monospace char width at 14px

    def cmd(text):
        nonlocal y, t, clip_id
        clip_id += 1
        width = int((len(text) + 2) * CH) + 6
        parts.append(f'<clipPath id="c{clip_id}"><rect x="40" y="{y - 16}" height="22" style="{tl.type_in(t, width, len(text) + 2)}" width="{width}"/></clipPath>')
        parts.append(f'<g style="{tl.appear(t, fade=1)}"><text x="40" y="{y}" font-family="{MONO}" font-size="14" fill="{ACCENT}" clip-path="url(#c{clip_id})">&gt; <tspan fill="{PAPER}">{esc(text)}</tspan></text></g>')
        t += max(2, min((len(text) + 2) * 0.35, 12)) + 2
        y += 28

    def out(text, color=MUTED, indent=2, bold=False, gap=24, step=2.2):
        nonlocal y, t
        weight = ' font-weight="700"' if bold else ""
        parts.append(f'<text x="{40 + indent * CH}" y="{y}" font-family="{MONO}" font-size="14" fill="{color}"{weight} style="{tl.appear(t, fade=1)}" xml:space="preserve">{text}</text>')
        t += step
        y += gap

    def span(text, color):
        return f'<tspan fill="{color}">{esc(text)}</tspan>'

    cmd("/plugin marketplace add lunar-lantern-781/squadwright")
    out(span("✓ added marketplace squadwright-marketplace", OK), gap=30)
    cmd("/plugin install squadwright@squadwright-marketplace")
    out(span("✓ installed squadwright: 12 agents, 2 skills", OK), gap=34)
    cmd("/squadwright:kickoff")
    out(esc("Found: TypeScript app · 50 files · 1 commit · tests in tests/"))
    out(span("? ", ACCENT) + span("New product or existing project?", PAPER))
    out(span("  ● Existing, partly built project (Recommended)", PAPER), gap=34)
    cmd("/squadwright:sprint")
    out(esc("Onboard sprint · 7 audits in parallel · nothing in your code changes"))
    out(span("! security baseline  ", ACCENT) + esc("2 High: forgeable owner login, booking spam"))
    out(span("! UX baseline        ", ACCENT) + esc("booking takes 5 clicks (budget 3)"))
    out(span("? ", ACCENT) + span("Plan: ● fix security first, then UX (Recommended)", PAPER), gap=34)
    cmd("/squadwright:sprint")
    out(esc("sprint-01 · backend-dev, frontend-dev · 3 stories"))
    out(span("✓ ", OK) + esc("code review  ") + span("✓ ", OK) + esc("security: Pass  ") + span("✓ ", OK) + esc("UX gate: 3 clicks  ") + span("✓ ", OK) + esc("check guard"))
    out(span("✓ committed  ", OK) + span("squadwright: sprint-01 — fail-closed config, booking hardening", PAPER))

    return frame(W, H, "\n".join(parts), tl, "Example session: install, kickoff detects an existing project, onboarding finds security and UX issues, sprint-01 fixes them and commits")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, fn in [("how-it-works.svg", how_it_works), ("session.svg", session)]:
        with open(os.path.join(OUT, name), "w") as f:
            f.write(fn())
        print("wrote", os.path.join("docs/assets", name))
