"""Genera la terminal animada del README (assets/terminal-en.svg y assets/terminal-es.svg).

Uso:  python scripts/build_terminal.py

Es un SVG con animaciones CSS (sin JavaScript, que GitHub no permite en imágenes):
- los comandos se "escriben" con un bloque que tapa el texto y avanza letra por letra;
- las salidas aparecen de golpe, como en una terminal real;
- al final queda un cursor parpadeando, se desvanece todo y el ciclo vuelve a empezar.
Para cambiar el contenido, edita CONTENT y vuelve a correr el script.
"""
from pathlib import Path
from xml.sax.saxutils import escape

# ---------- contenido ----------
PROMPT = [("nicolay@bogota", "user"), (":", "txt"), ("~", "path"), ("$ ", "txt")]

CONTENT = {
    "en": {
        "title": "nicolay@bogota: ~",
        "steps": [
            ("cmd", "whoami"),
            ("out", [("Nicolay Moreno Herrera", "name"), (" · ", "dim"), ("Full Stack Developer", "accent")]),
            ("cmd", "git log --oneline career"),
            ("log", "a1f3c9e", True, "2025", "Full Stack Developer @ NGDS · AI, LLMs & CRM"),
            ("log", "7be21d4", False, "2021", "Freelance full stack developer · React, Node.js, MongoDB"),
            ("log", "3c9a0f1", False, "2017", "Telecommunications Engineer · IT infrastructure @ U. Distrital"),
            ("log", "0e4d7b2", False, "2011", "Telecom technologist @ SENA"),
        ],
    },
    "es": {
        "title": "nicolay@bogota: ~",
        "steps": [
            ("cmd", "whoami"),
            ("out", [("Nicolay Moreno Herrera", "name"), (" · ", "dim"), ("Desarrollador Full Stack", "accent")]),
            ("cmd", "git log --oneline carrera"),
            ("log", "a1f3c9e", True, "2025", "Desarrollador Full Stack @ NGDS · IA, LLM y CRM"),
            ("log", "7be21d4", False, "2021", "Desarrollador full stack freelance · React, Node.js, MongoDB"),
            ("log", "3c9a0f1", False, "2017", "Ingeniero en Telecomunicaciones · infraestructura TI @ U. Distrital"),
            ("log", "0e4d7b2", False, "2011", "Tecnólogo en Telecomunicaciones @ SENA"),
        ],
    },
}

# ---------- diseño ----------
W, FONT, CW, LH = 860, 15, 9.0, 26          # ancho, tamaño de letra, ancho de cada carácter, alto de línea
PAD_X, TITLE_H, PAD_TOP, PAD_BOTTOM = 24, 38, 30, 22
BG, BAR, BORDER = "#0D1117", "#161B22", "#30363D"
COLORS = {"user": "#3FB950", "path": "#58A6FF", "txt": "#E6EDF3", "dim": "#8B949E", "name": "#FFFFFF",
          "accent": "#58A6FF", "hash": "#E3B341", "head": "#39C5CF", "branch": "#3FB950", "year": "#D2A8FF",
          "msg": "#C9D1D9"}
BOLD = {"user", "path", "name", "head", "branch"}
FONT_FAMILY = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

# ---------- tiempos (segundos) ----------
START, TYPE_SPEED, AFTER_PROMPT, AFTER_CMD, AFTER_OUT, LOG_STAGGER, HOLD = 0.5, 0.075, 0.35, 0.35, 0.55, 0.22, 6.0


def tspan(text, kind):
    weight = ' font-weight="700"' if kind in BOLD else ""
    return f'<tspan fill="{COLORS[kind]}"{weight}>{escape(text)}</tspan>'


def build(lang):
    spec = CONTENT[lang]
    prompt_len = sum(len(t) for t, _ in PROMPT)
    cmd_x = PAD_X + prompt_len * CW
    max_chars = int((W - 2 * PAD_X) / CW)

    # 1) convertir los pasos en líneas con su momento de aparición
    lines, t = [], START
    for step in spec["steps"]:
        if step[0] == "cmd":
            cmd = step[1]
            type_start = t + AFTER_PROMPT
            type_end = type_start + len(cmd) * TYPE_SPEED
            lines.append({"kind": "cmd", "segs": PROMPT + [(cmd, "txt")], "show": t,
                          "type": (type_start, type_end, len(cmd))})
            t = type_end + AFTER_CMD
        elif step[0] == "out":
            lines.append({"kind": "out", "segs": step[1], "show": t})
            t += AFTER_OUT
        else:  # log
            _, h, head, year, msg = step
            segs = [(h, "hash"), (" ", "txt")]
            if head:
                segs += [("(", "hash"), ("HEAD -> ", "head"), ("main", "branch"), (")", "hash"), (" ", "txt")]
            segs += [(year, "year"), (" ", "txt"), (msg, "msg")]
            lines.append({"kind": "log", "segs": segs, "show": t})
            t += LOG_STAGGER
    t += AFTER_OUT - LOG_STAGGER
    lines.append({"kind": "final", "segs": PROMPT, "show": t})
    total = round(t + HOLD, 2)
    fade_start, fade_end = total - 0.8, total - 0.35

    H = TITLE_H + PAD_TOP + (len(lines) - 1) * LH + PAD_BOTTOM + 8
    pct = lambda s: f"{s / total * 100:.3f}%"
    css, body = [], []

    for i, ln in enumerate(lines):
        n_chars = sum(len(s) for s, _ in ln["segs"])
        assert n_chars <= max_chars, f"línea {i} demasiado larga ({n_chars} > {max_chars}): {ln['segs']}"
        y = TITLE_H + PAD_TOP + i * LH
        show = ln["show"]
        css.append(f"@keyframes k{i}{{0%,{pct(show)}{{opacity:0}}{pct(show + 0.01)},{pct(fade_start)}{{opacity:1}}"
                   f"{pct(fade_end)},100%{{opacity:0}}}}.e{i}{{animation:k{i} {total}s linear infinite}}")
        text = "".join(tspan(s, k) for s, k in ln["segs"])
        group = [f'<text x="{PAD_X}" y="{y}" textLength="{n_chars * CW:.1f}" lengthAdjust="spacing" '
                 f'xml:space="preserve">{text}</text>']

        if ln["kind"] == "cmd":  # bloque que tapa el comando y avanza letra por letra
            ts, te, n = ln["type"]
            dx = n * CW
            css.append(f"@keyframes m{i}{{0%,{pct(ts)}{{transform:translateX(0px);animation-timing-function:steps({n},end)}}"
                       f"{pct(te)},100%{{transform:translateX({dx:.1f}px)}}}}"
                       f".ty{i}{{animation:m{i} {total}s linear infinite}}"
                       f"@keyframes c{i}{{0%,{pct(te + 0.25)}{{opacity:1}}{pct(te + 0.26)},100%{{opacity:0}}}}"
                       f".cu{i}{{animation:c{i} {total}s linear infinite}}")
            top = y - FONT + 1
            group.append(f'<g class="ty ty{i}"><rect class="cu{i}" x="{cmd_x:.1f}" y="{top}" width="{CW:.1f}" '
                         f'height="{FONT + 4}" fill="{COLORS["txt"]}"/>'
                         f'<rect x="{cmd_x + CW:.1f}" y="{top - 2}" width="{W - cmd_x:.1f}" height="{FONT + 8}" fill="{BG}"/></g>')
        if ln["kind"] == "final":  # cursor que parpadea
            group.append(f'<rect class="blink" x="{cmd_x:.1f}" y="{y - FONT + 1}" width="{CW:.1f}" height="{FONT + 4}" '
                         f'fill="{COLORS["txt"]}"/>')
        body.append(f'<g class="e{i}">{"".join(group)}</g>')

    plain = " | ".join("".join(s for s, _ in ln["segs"]) for ln in lines[:-1])
    css.append(".blink{animation:blink 1.1s steps(1,end) infinite}@keyframes blink{0%{opacity:1}50%{opacity:0}}"
               "@media (prefers-reduced-motion:reduce){[class^=e],.blink{animation:none!important;opacity:1!important}.ty{display:none}}")

    dots = "".join(f'<circle cx="{22 + k * 20}" cy="{TITLE_H / 2}" r="6" fill="{c}"/>'
                   for k, c in enumerate(("#FF5F56", "#FFBD2E", "#27C93F")))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">Terminal: {escape(spec["title"])}</title>
<desc id="d">{escape(plain)}</desc>
<style>{"".join(css)}</style>
<defs><clipPath id="win"><rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10"/></clipPath></defs>
<g clip-path="url(#win)">
<rect width="{W}" height="{H}" fill="{BG}"/>
<rect width="{W}" height="{TITLE_H}" fill="{BAR}"/>
<line x1="0" y1="{TITLE_H}" x2="{W}" y2="{TITLE_H}" stroke="{BORDER}"/>
{dots}
<text x="{W / 2}" y="{TITLE_H / 2 + 4.5}" text-anchor="middle" font-family="{FONT_FAMILY}" font-size="13" fill="{COLORS["dim"]}">{escape(spec["title"])}</text>
<g font-family="{FONT_FAMILY}" font-size="{FONT}">
{chr(10).join(body)}
</g>
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="none" stroke="{BORDER}"/>
</svg>
"""


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets"
    out.mkdir(exist_ok=True)
    for lang in CONTENT:
        path = out / f"terminal-{lang}.svg"
        path.write_text(build(lang), encoding="utf-8", newline="\n")
        print("OK", path)
