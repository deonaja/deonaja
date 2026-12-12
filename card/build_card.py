"""Build neofetch-style profile cards (dark_mode.svg / light_mode.svg) for github.com/deonaja.

Original implementation: renders an ASCII portrait on the left and a
neofetch-like key/value panel on the right. Stats are read from stats.json
so a scheduled GitHub Action can refresh them without touching the layout.
"""
import json
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
ASCII = json.loads((HERE / "ascii.json").read_text(encoding="utf-8"))
STATS = json.loads((HERE / "stats.json").read_text(encoding="utf-8"))

FONT = "ui-monospace, SFMono-Regular, Consolas, 'Liberation Mono', Menlo, monospace"
FONT_SIZE = 14
LINE_H = 18
CHAR_W = 8.4          # approximate advance of a 14px monospace glyph
LEFT_X = 18
ART_SIZE = 6.2
ART_LINE = 6.9
TOP_Y = 34
PANEL_X = 445
DOTS_TO = 26          # column where every value starts (key + dot leader)

THEMES = {
    "dark": {"bg": "#161b22", "border": "#30363d", "ascii": "#c9d1d9", "key": "#ffa657",
             "value": "#a5d6ff", "dots": "#484f58", "title": "#7ee787", "rule": "#8b949e"},
    "light": {"bg": "#f6f8fa", "border": "#d0d7de", "ascii": "#24292f", "key": "#953800",
              "value": "#0a3069", "dots": "#afb8c1", "title": "#116329", "rule": "#57606a"},
}

PANEL = [
    ("title", "naradeon@deonaja"),
    ("rule", None),
    ("kv", "OS", "Windows 11 · Kali & Ubuntu (WSL)"),
    ("kv", "Host", "Telkom University · S1 Info. Technology"),
    ("kv", "Kernel", "GPA 3.85 / 4.00"),
    ("kv", "Uptime", "Open to internships · Jan–Feb 2027"),
    ("gap", None),
    ("kv", "Languages.Programming", "TypeScript, JavaScript, Python, SQL"),
    ("kv", "Languages.Real", "Indonesian, English"),
    ("gap", None),
    ("kv", "Stack.Web", "Vue 3, React, Node.js, MySQL, Redis"),
    ("kv", "Stack.AI", "PyTorch, timm, PanDerm-L, LoRA, Grad-CAM"),
    ("kv", "Stack.Ops", "Docker, GitHub Actions, Playwright"),
    ("gap", None),
    ("kv", "Awards.CTF", "2nd Place (Intl) — C2C-CTF 2026"),
    ("kv", "Research.Paper", "IEEE ICoICT 2026 (2nd Author)"),
    ("gap", None),
    ("section", "Contact"),
    ("kv", "Email", "deonpwa@gmail.com"),
    ("kv", "LinkedIn", "linkedin.com/in/made-naradeon"),
    ("gap", None),
    ("section", "GitHub Stats"),
    ("kv", "Contributions.12mo", "{contributions}  |  PRs: {prs}  |  Reviews: {reviews}"),
    ("kv", "Repos", "{repos} public  |  Contributed to: {contributed}"),
]


def text(x, y, content, fill, weight="normal"):
    return (f'<text x="{x:.1f}" y="{y}" fill="{fill}" font-weight="{weight}" '
            f'xml:space="preserve">{escape(content)}</text>')


def tspan_kv(x, y, key, value, t):
    leader = " " + "." * max(2, DOTS_TO - len(key) - 3) + " "
    return (f'<text x="{x:.1f}" y="{y}" xml:space="preserve">'
            f'<tspan fill="{t["key"]}">{escape(key)}:</tspan>'
            f'<tspan fill="{t["dots"]}">{escape(leader)}</tspan>'
            f'<tspan fill="{t["value"]}">{escape(value)}</tspan></text>')


def build(mode):
    t = THEMES[mode]
    art = ASCII[mode]
    rows = []
    y = TOP_Y
    y = TOP_Y + 4
    for line in art:
        rows.append(f'<text x="{LEFT_X}" y="{y:.1f}" fill="{t["ascii"]}" font-size="{ART_SIZE}px" '
                    f'xml:space="preserve">{escape(line)}</text>')
        y += ART_LINE
    art_bottom = y

    y = TOP_Y
    for item in PANEL:
        kind = item[0]
        if kind == "title":
            rows.append(text(PANEL_X, y, item[1], t["title"], "bold"))
        elif kind == "rule":
            rows.append(text(PANEL_X, y, "—" * 40, t["rule"]))
        elif kind == "section":
            rows.append(text(PANEL_X, y, f"— {item[1]} " + "—" * (36 - len(item[1])), t["rule"]))
        elif kind == "kv":
            rows.append(tspan_kv(PANEL_X, y, item[1], item[2].format(**STATS), t))
        y += LINE_H
    height = max(art_bottom, y) + 6
    width = 1000
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" font-family="{FONT}" font-size="{FONT_SIZE}px">\n'
            f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="12" '
            f'fill="{t["bg"]}" stroke="{t["border"]}"/>\n' + "\n".join(rows) + "\n</svg>\n")


if __name__ == "__main__":
    for mode in ("dark", "light"):
        (HERE.parent / f"{mode}_mode.svg").write_text(build(mode), encoding="utf-8")
    print("built dark_mode.svg, light_mode.svg in", HERE.parent)
