#!/usr/bin/env python3
"""Generate the Logseq themes in ./themes from the palettes below and base.css.

Usage: python3 build-themes.py [output folder]
"""
import base64, colorsys, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "themes")

# slug, name, mode, bg, surface, surface2, text, muted, accent, border   (same values as trillium-themes)
PALETTES = [
    ("lumen-paper", "Lumen Paper", "light", "#fbf8f2", "#f1ece2", "#e9e2d5", "#2b2620", "#6f665a", "#9a5b13", "#ddd4c3"),
    ("sage-grove",  "Sage Grove",  "light", "#f7f9f4", "#ebf0e6", "#e1e8da", "#1f2a1f", "#5d6b5b", "#3e7a4a", "#d2dccb"),
    ("dawn-rose",   "Dawn Rose",   "light", "#fdf8f8", "#f6ebec", "#eee0e1", "#2e2326", "#7a6468", "#b3476a", "#e8d5d7"),
    ("inkwell",     "Inkwell",     "dark",  "#151b27", "#10151f", "#0c1018", "#e3e8f1", "#8e9ab0", "#7fb2ff", "#263044"),
    ("ember-night", "Ember Night", "dark",  "#1d1815", "#17130f", "#120f0c", "#efe6dc", "#a8988a", "#f0a35e", "#342a20"),
    ("nordfjord",   "Nordfjord",   "dark",  "#2b303b", "#242933", "#1f232b", "#e5e9f0", "#9aa3b5", "#88c0d0", "#3b4252"),
]

# Named colours for code, priorities and admonitions (same as obsidian-themes).
HUES = {
    "light": dict(red="#b8383d", orange="#b0590f", yellow="#8a6a00", green="#3f7a35",
                  cyan="#1f7a7a", blue="#2f67ad", purple="#7650a8", pink="#ad3f78"),
    "dark":  dict(red="#ec7f82", orange="#eba36c", yellow="#e3c878", green="#9cc98a",
                  cyan="#82cdc9", blue="#82b1f0", purple="#bb9df0", pink="#eb9cc4"),
}


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def mix(a, b, t):
    """t of a over b, as hex."""
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02x}" for x, y in zip(rgb(a), rgb(b)))


def hsl(h):
    """'H S% L%', the bare form Logseq's component library wraps in hsl()."""
    hue, light, sat = colorsys.rgb_to_hls(*(c / 255 for c in rgb(h)))
    return f"{hue * 360:.1f} {sat * 100:.1f}% {light * 100:.1f}%"


def contrast(a, b):
    """WCAG contrast ratio."""
    def lum(h):
        return sum(w * (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
                   for w, c in zip((.2126, .7152, .0722), (v / 255 for v in rgb(h))))
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + .05) / (lo + .05)


def readable(colour, towards, backgrounds, ratio):
    """Move `colour` towards `towards` in small steps until it reaches `ratio` on every background."""
    for step in range(51):
        c = mix(towards, colour, step / 50)
        if all(contrast(c, b) >= ratio for b in backgrounds):
            return c
    raise SystemExit(f"{colour} cannot reach {ratio}:1 on {backgrounds}")


def font_face(filename, family, style):
    with open(os.path.join(HERE, "fonts", filename), "rb") as f:
        data = base64.b64encode(f.read()).decode()
    return (f'@font-face {{\n  font-family: "{family}";\n  font-style: {style}; font-weight: 200 800; font-display: swap;\n'
            f'  src: url("data:font/woff2;base64,{data}") format("woff2");\n}}\n')


def palette_css(name, mode, bg, s1, s2, tx, mu, ac, bd):
    dark = mode == "dark"
    ink = "#ffffff" if dark else "#000000"
    on_accent = s2 if dark else "#ffffff"
    shadow = "0, 0, 0, .45" if dark else "40, 30, 20, .12"
    hover = mix(ink, bg, .07)
    grounds = (bg, s1, mix(ink, bg, .04))
    mu = readable(mu, tx, grounds, 4.5)
    link = readable(ac, tx, grounds, 4.5)
    hues = {k: readable(v, tx, grounds, 4.5) for k, v in HUES[mode].items()}
    for label, fg, back in (("text", tx, bg), ("on-accent", on_accent, ac)):
        if contrast(fg, back) < 4.5:
            raise SystemExit(f"{name}: {label} is only {contrast(fg, back):.2f}:1")

    # Logseq's 12-step scales: 1-2 backgrounds, 3-5 fills, 6-8 lines, 9-10 solids, 11-12 text.
    gray = [bg, s1, mix(ink, bg, .04), hover, bd, mix(mu, bd, .15), mix(mu, bd, .3), mix(mu, bd, .5),
            mix(mu, bd, .7), mix(mu, bd, .85), mu, tx]
    accent = [mix(ac, bg, t) for t in (.03, .06, .11, .16, .23, .32, .45, .65)] + [ac, mix(tx, ac, .12), link, mix(tx, link, .3)]
    gray_alpha = (1, 2, 4, 7, 11, 15, 20, 28, 45, 55, 65, 90)
    accent_alpha = (3, 6, 11, 16, 23, 32, 45, 65, 100, 100, 100, 100)
    scales = []
    for i in range(12):
        n = f"{i + 1:02d}"
        scales += [f"  --lx-gray-{n}: {gray[i]};",
                   f"  --lx-gray-{n}-alpha: color-mix(in srgb, var(--t-ink) {gray_alpha[i]}%, transparent);",
                   f"  --lx-accent-{n}: {accent[i]};",
                   f"  --lx-accent-{n}-alpha: color-mix(in srgb, {accent[i] if i > 8 else ac} {accent_alpha[i]}%, transparent);"]
    components = {
        "background": bg, "foreground": tx, "card": bg, "card-foreground": tx, "popover": bg, "popover-foreground": tx,
        "primary": ac, "primary-foreground": on_accent, "secondary": hover, "secondary-foreground": tx,
        "muted": hover, "muted-foreground": mu, "accent": hover, "accent-foreground": tx,
        "border": bd, "input": bd, "ring": ac, "destructive": hues["red"], "destructive-foreground": s2 if dark else "#ffffff",
    }
    nl = "\n"
    return f'''/* ---------- Palette: {name} ({mode}) ---------- */
/* The doubled attribute outranks Logseq's own accent-colour setting. */
html[data-theme][data-theme][data-theme],
html[data-theme][data-theme][data-theme] :is(body, .light-theme, .white-theme, .dark-theme) {{
  color-scheme: {mode};
  --t-bg: {bg};          /* page */
  --t-surface: {s1};     /* sidebars */
  --t-surface-2: {s2};
  --t-text: {tx};
  --t-muted: {mu};
  --t-accent: {ac};
  --t-link: {link};
  --t-accent-fg: {on_accent};
  --t-border: {bd};
  --t-ink: {ink};         /* overlay ink for hovers */
  --t-shadow: rgba({shadow});
  --t-mark: {"rgba(245, 184, 41, .34)" if dark else "rgba(255, 208, 40, .45)"};
{nl.join(f"  --t-{k}: {v};" for k, v in hues.items())}

  /* Logseq's grey and accent scales */
{nl.join(scales)}

  /* Component library (bare HSL) */
{nl.join(f"  --{k}: {hsl(v)};" for k, v in components.items())}
}}
'''


with open(os.path.join(HERE, "base.css"), encoding="utf-8") as f:
    BASE = f.read()
FONTS = "".join([
    "/* ---------- Fonts, embedded so they work offline (SIL Open Font License, Braille Institute) ---------- */\n",
    font_face("AtkinsonHyperlegibleNext.woff2", "Atkinson Hyperlegible Next", "normal"),
    font_face("AtkinsonHyperlegibleNext-Italic.woff2", "Atkinson Hyperlegible Next", "italic"),
    font_face("AtkinsonHyperlegibleMono.woff2", "Atkinson Hyperlegible Mono", "normal"),
])

os.makedirs(OUT, exist_ok=True)
for slug, name, *palette in PALETTES:
    header = (f"/*\n * {name}: Logseq theme ({palette[0]})\n"
              f" * Generated by build-themes.py; edit that or base.css, not this file.\n */\n")
    path = os.path.join(OUT, slug + ".css")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join([header, palette_css(name, *palette), BASE, FONTS]))
    print("wrote", path)
