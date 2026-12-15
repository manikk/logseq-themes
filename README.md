# Logseq Themes: Atkinson collection

The six themes from [trillium-themes](https://github.com/manikk/trillium-themes), ported to
Logseq with the same palettes, fonts and heading style. Built for **Logseq 2.x (DB version)** and
tested on 2.0.1 (Linux desktop). Logseq 0.10.x has not been tested.

| Theme | Mode |
|---|---|
| Lumen Paper: warm paper, amber | light |
| Sage Grove: soft green | light |
| Dawn Rose: blush, raspberry | light |
| Inkwell: deep navy, sky blue | dark |
| Ember Night: warm charcoal, orange | dark |
| Nordfjord: cool slate, frost cyan | dark |

## Install

1. Clone this repository, or copy the folder into `~/.logseq/plugins/` and restart Logseq.
   Alternatively, turn on **Settings → Advanced → Developer mode** and use
   **Plugins → Load unpacked plugin**.
2. Open **⋯ → Appearance** (or run **Search themes** from Ctrl+K) and choose a theme.

Logseq remembers one theme for light mode and one for dark, so you can pair them.

To use one without the plugin, paste a file from `themes/` into **Settings → Edit custom.css**.

The Atkinson fonts are embedded, so they work offline. They are licensed under the SIL Open Font
License (Braille Institute). The interface uses Inter, which ships with Logseq.

## Settings

At the top of `base.css` (rebuild afterwards), or override them in your `custom.css`:

```css
--t-reading-width: 760px;   /* max line length */
--t-heading-font: inherit;  /* e.g. Georgia, serif */
--t-content-size: 15px;     /* note text */
```

The themes take precedence over Logseq's **Accent color** setting.

## Build

Edit the palettes in `build-themes.py` or the shared rules in `base.css`, then run:

```sh
python3 build-themes.py
```

The build adjusts muted text, links and syntax colours to at least 4.5:1 contrast, and stops if a
palette's main text or button text falls short.
