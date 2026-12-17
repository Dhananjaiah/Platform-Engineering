"""Tiny SVG helpers for the workspace diagrams. They use the .dia classes in template/style.css."""
from html import escape as e
import textwrap

def _wrap(txt, width):
    return textwrap.wrap(txt, max(8, int(width / 6.4))) or [""]

def _t(x, y, s, cls="", anchor="middle"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{cls}">{e(s)}</text>'

def row(items, label, caption_w=700):
    """items: list of (title, sub, style) with style in '', 'dk', 'ac', 'hl'. Boxes in one row joined by arrows."""
    n = len(items); gap = 30; bw = (caption_w - gap * (n - 1)) / n
    subs = [[l for s in sub for l in _wrap(s, bw - 16)] for _, sub, _ in items]; bh = 56 + 17 * max(len(x) for x in subs)
    out = [f'<svg viewBox="0 0 {caption_w} {bh + 8}" role="img" aria-label="{e(label)}">',
           '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="ah"/></marker></defs>']
    for i, (t, sub, st) in enumerate(items):
        x = i * (bw + gap); w = "w" if st == "dk" else ""
        out.append(f'<rect class="bx {st}" x="{x:.0f}" y="4" width="{bw:.0f}" height="{bh}" rx="10"/>')
        out.append(_t(f"{x + bw / 2:.0f}", 34, t, f"b {w}"))
        for k, line in enumerate(subs[i]):
            out.append(_t(f"{x + bw / 2:.0f}", 58 + k * 17, line, "s w" if w else "m s"))
        if i < n - 1:
            out.append(f'<line class="ln" x1="{x + bw + 4:.0f}" y1="{4 + bh / 2:.0f}" x2="{x + bw + gap - 5:.0f}" y2="{4 + bh / 2:.0f}" marker-end="url(#ar)"/>')
    return "".join(out) + "</svg>"

def stack(layers, label, w=700):
    """layers: list of (title, sub, style), drawn top to bottom, full width."""
    bh = 62; gap = 12; H = len(layers) * (bh + gap) - gap + 8
    out = [f'<svg viewBox="0 0 {w} {H}" role="img" aria-label="{e(label)}">']
    for i, (t, sub, st) in enumerate(layers):
        y = 4 + i * (bh + gap); wcls = "w" if st == "dk" else ""
        out.append(f'<rect class="bx {st}" x="0" y="{y}" width="{w}" height="{bh}" rx="10"/>')
        out.append(_t(18, y + 27, t, f"b {wcls}", "start"))
        out.append(_t(18, y + 48, sub, "s w" if wcls else "m s", "start"))
    return "".join(out) + "</svg>"

def grid(cells, cols, label, w=700, bh=74):
    """cells: list of (title, sub, style)."""
    n = len(cells); rows = -(-n // cols); gap = 16; bw = (w - gap * (cols - 1)) / cols; H = rows * (bh + gap) - gap + 8
    out = [f'<svg viewBox="0 0 {w} {H}" role="img" aria-label="{e(label)}">']
    for i, (t, sub, st) in enumerate(cells):
        x = (i % cols) * (bw + gap); y = 4 + (i // cols) * (bh + gap); wcls = "w" if st == "dk" else ""
        out.append(f'<rect class="bx {st}" x="{x:.0f}" y="{y}" width="{bw:.0f}" height="{bh}" rx="10"/>')
        out.append(_t(f"{x + bw / 2:.0f}", y + 31, t, f"b {wcls}"))
        for k, line in enumerate(_wrap(sub, bw - 14)[:2]):
            out.append(_t(f"{x + bw / 2:.0f}", y + 51 + k * 15, line, "s w" if wcls else "m s"))
    return "".join(out) + "</svg>"
