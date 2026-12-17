"""Small SVG toolkit for SysML and UML style diagrams, timing diagrams and charts.
Black and grey lines, one accent color, sans text, so the figures print cleanly."""
import math
from html import escape

INK = "#1a1a1a"
GREY = "#6b6b6b"
LIGHT = "#f2f0f3"
ACC = "#4a2352"      # plum accent, used sparingly
ACC_L = "#ece4ee"
FONT = "Helvetica Neue, Helvetica, Arial, sans-serif"


def esc(t):
    return escape(str(t), quote=True)


class D:
    """One diagram: collects SVG elements, returns the svg string."""

    def __init__(self, w, h):
        self.w, self.h, self.e = w, h, []

    def add(self, s):
        self.e.append(s)
        return self

    def svg(self):
        defs = f"""<defs>
<marker id="open" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="11" markerHeight="11" orient="auto-start-reverse" markerUnits="userSpaceOnUse"><path d="M1,1 L11,6 L1,11" fill="none" stroke="{INK}" stroke-width="1.3"/></marker>
<marker id="fill" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="10" markerHeight="10" orient="auto-start-reverse" markerUnits="userSpaceOnUse"><path d="M1,1 L11,6 L1,11 z" fill="{INK}"/></marker>
<marker id="tri" viewBox="0 0 14 14" refX="13" refY="7" markerWidth="14" markerHeight="14" orient="auto-start-reverse" markerUnits="userSpaceOnUse"><path d="M1,1 L13,7 L1,13 z" fill="#fff" stroke="{INK}" stroke-width="1.2"/></marker>
<marker id="dia" viewBox="0 0 16 10" refX="1" refY="5" markerWidth="16" markerHeight="10" orient="auto-start-reverse" markerUnits="userSpaceOnUse"><path d="M1,5 L8,1 L15,5 L8,9 z" fill="{INK}"/></marker>
<marker id="odia" viewBox="0 0 16 10" refX="1" refY="5" markerWidth="16" markerHeight="10" orient="auto-start-reverse" markerUnits="userSpaceOnUse"><path d="M1,5 L8,1 L15,5 L8,9 z" fill="#fff" stroke="{INK}"/></marker>
<marker id="accfill" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="10" markerHeight="10" orient="auto-start-reverse" markerUnits="userSpaceOnUse"><path d="M1,1 L11,6 L1,11 z" fill="{ACC}"/></marker>
</defs>"""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'font-family="{FONT}" font-size="12" fill="{INK}">' + defs + "".join(self.e) + "</svg>")

    # text -----------------------------------------------------------------
    def text(self, x, y, t, size=12, anchor="middle", weight="normal", fill=INK, italic=False, family=None):
        lines = str(t).split("\n")
        st = ' font-style="italic"' if italic else ""
        fam = f' font-family="{family}"' if family else ""
        out = []
        for i, ln in enumerate(lines):
            out.append(f'<text x="{x}" y="{y + i * (size * 1.22):.1f}" font-size="{size}" text-anchor="{anchor}" '
                       f'font-weight="{weight}" fill="{fill}"{st}{fam}>{esc(ln)}</text>')
        return self.add("".join(out))

    # shapes ---------------------------------------------------------------
    def rect(self, x, y, w, h, fill="#fff", stroke=INK, sw=1.2, rx=0, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        return self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def line(self, pts, end="open", start=None, dash=None, stroke=INK, sw=1.2, label=None, lpos=0.5, ldx=0, ldy=-5,
             lsize=10.5, lanchor="middle", lbg=True):
        p = " ".join(f"{x},{y}" for x, y in pts)
        me = f' marker-end="url(#{end})"' if end else ""
        ms = f' marker-start="url(#{start})"' if start else ""
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<polyline points="{p}" fill="none" stroke="{stroke}" stroke-width="{sw}"{me}{ms}{d}/>')
        if label:
            # place label at fraction along the longest segment
            segs = list(zip(pts[:-1], pts[1:]))
            seg = max(segs, key=lambda s: math.hypot(s[1][0] - s[0][0], s[1][1] - s[0][1]))
            lx = seg[0][0] + (seg[1][0] - seg[0][0]) * lpos + ldx
            ly = seg[0][1] + (seg[1][1] - seg[0][1]) * lpos + ldy
            if lbg:
                n = max(len(s) for s in str(label).split("\n"))
                nl = len(str(label).split("\n"))
                bw = n * lsize * 0.56 + 6
                bx = lx - bw / 2 if lanchor == "middle" else (lx - 3 if lanchor == "start" else lx - bw + 3)
                self.add(f'<rect x="{bx:.1f}" y="{ly - lsize + 1:.1f}" width="{bw:.1f}" height="{nl * lsize * 1.22 + 2:.1f}" fill="#fff" opacity="0.92"/>')
            self.text(lx, ly, label, size=lsize, anchor=lanchor)
        return self

    def frame(self, x, y, w, h, label):
        """SysML diagram frame with the name tag in the top left corner."""
        tw = len(label) * 6.4 + 22
        self.rect(x, y, w, h, fill="none", sw=1.3)
        self.add(f'<path d="M{x},{y + 22} L{x + tw},{y + 22} L{x + tw + 10},{y + 12} L{x + tw + 10},{y}" fill="#fff" stroke="{INK}" stroke-width="1.2"/>')
        return self.text(x + 8, y + 15, label, size=11.5, anchor="start")

    def block(self, x, y, w, h, name, stereo="block", comps=None, fill="#fff", bold=True, stroke=INK, namesize=12.5,
              ital_stereo=False, compsize=10.5, dash=None):
        self.rect(x, y, w, h, fill=fill, stroke=stroke, dash=dash)
        cy = y + 16
        if stereo:
            for s in stereo.split("\n"):
                self.text(x + w / 2, cy, f"«{s}»", size=10.5, fill=GREY)
                cy += 13
        for i, nl in enumerate(str(name).split("\n")):
            self.text(x + w / 2, cy + 2 + i * 14, nl, size=namesize, weight="bold" if bold else "normal")
        cy += 2 + 14 * (len(str(name).split("\n")) - 1)
        if comps:
            cy += 9
            for title, items in comps:
                self.add(f'<line x1="{x}" y1="{cy}" x2="{x + w}" y2="{cy}" stroke="{stroke}" stroke-width="1"/>')
                cy += 13
                if title:
                    self.text(x + w / 2, cy, title, size=9.5, fill=GREY, italic=True)
                    cy += 13
                for it in items:
                    self.text(x + 7, cy, it, size=compsize, anchor="start")
                    cy += compsize * 1.32
                cy += 2
        return self

    def actor(self, x, y, name, s=1.0):
        h = 46 * s
        self.add(f'<circle cx="{x}" cy="{y + 8 * s}" r="{8 * s}" fill="#fff" stroke="{INK}" stroke-width="1.3"/>'
                 f'<line x1="{x}" y1="{y + 16 * s}" x2="{x}" y2="{y + 32 * s}" stroke="{INK}" stroke-width="1.3"/>'
                 f'<line x1="{x - 13 * s}" y1="{y + 22 * s}" x2="{x + 13 * s}" y2="{y + 22 * s}" stroke="{INK}" stroke-width="1.3"/>'
                 f'<line x1="{x}" y1="{y + 32 * s}" x2="{x - 11 * s}" y2="{y + h}" stroke="{INK}" stroke-width="1.3"/>'
                 f'<line x1="{x}" y1="{y + 32 * s}" x2="{x + 11 * s}" y2="{y + h}" stroke="{INK}" stroke-width="1.3"/>')
        return self.text(x, y + h + 14, name, size=11)

    def usecase(self, cx, cy, rx, ry, name, fill="#fff", dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{INK}" stroke-width="1.2"{d}/>')
        n = len(str(name).split("\n"))
        return self.text(cx, cy + 4 - (n - 1) * 6.5, name, size=11)

    def state(self, x, y, w, h, name, body=None, fill="#fff", stroke=INK):
        self.rect(x, y, w, h, fill=fill, rx=12, stroke=stroke)
        self.text(x + w / 2, y + 17, name, size=11.5, weight="bold")
        if body:
            self.add(f'<line x1="{x}" y1="{y + 24}" x2="{x + w}" y2="{y + 24}" stroke="{INK}" stroke-width="0.8"/>')
            self.text(x + 7, y + 38, body, size=9.8, anchor="start")
        return self

    def initial(self, x, y):
        return self.add(f'<circle cx="{x}" cy="{y}" r="7" fill="{INK}"/>')

    def final(self, x, y):
        return self.add(f'<circle cx="{x}" cy="{y}" r="9" fill="#fff" stroke="{INK}" stroke-width="1.3"/><circle cx="{x}" cy="{y}" r="5" fill="{INK}"/>')

    def decision(self, cx, cy, s=12):
        return self.add(f'<path d="M{cx},{cy - s} L{cx + s},{cy} L{cx},{cy + s} L{cx - s},{cy} z" fill="#fff" stroke="{INK}" stroke-width="1.2"/>')

    def action(self, x, y, w, h, t, fill="#fff", size=10.5):
        self.rect(x, y, w, h, rx=10, fill=fill)
        n = len(str(t).split("\n"))
        return self.text(x + w / 2, y + h / 2 + 4 - (n - 1) * size * 0.61, t, size=size)

    def port(self, x, y, s=9):
        return self.rect(x - s / 2, y - s / 2, s, s, fill="#fff")

    def note(self, x, y, w, h, t, size=10):
        self.add(f'<path d="M{x},{y} L{x + w - 10},{y} L{x + w},{y + 10} L{x + w},{y + h} L{x},{y + h} z M{x + w - 10},{y} L{x + w - 10},{y + 10} L{x + w},{y + 10}" '
                 f'fill="#fbfaf7" stroke="{GREY}" stroke-width="1"/>')
        return self.text(x + 7, y + 15, t, size=size, anchor="start")


def wrap(svg_str, caption, num, width="100%"):
    return (f'<figure id="fig{num}"><div class="fig" style="width:{width}">{svg_str}</div>'
            f'<figcaption><b>Figure {num}.</b> {caption}</figcaption></figure>')


# ---------------------------------------------------------------- charts
def hbar(rows, w=640, unit="", maxv=None, barh=20, gap=9, labw=210, title=None, fmt="{:g}", accent_idx=()):
    maxv = maxv or max(v for _, v in rows) * 1.12
    top = 26 if title else 8
    h = top + len(rows) * (barh + gap) + 26
    d = D(w, h)
    if title:
        d.text(8, 16, title, size=12, anchor="start", weight="bold")
    pw = w - labw - 70
    for i, (lab, v) in enumerate(rows):
        y = top + i * (barh + gap)
        d.text(labw - 8, y + barh * 0.7, lab, size=11, anchor="end")
        bw = pw * v / maxv
        col = ACC if i in accent_idx else "#8d8d8d"
        d.rect(labw, y, bw, barh, fill=col, stroke="none", sw=0)
        d.text(labw + bw + 6, y + barh * 0.7, fmt.format(v) + unit, size=11, anchor="start")
    # axis
    ya = top + len(rows) * (barh + gap)
    d.add(f'<line x1="{labw}" y1="{top - 4}" x2="{labw}" y2="{ya}" stroke="{INK}"/>')
    return d.svg()


def vbar(groups, series, w=640, h=300, unit="%", maxv=100, ylabel="", ticks=(0, 25, 50, 75, 100), colors=None,
         legend=True, valfmt="{:g}"):
    """groups: list of labels; series: list of (name, [values])"""
    colors = colors or ["#b9b9b9", "#7a7a7a", ACC]
    left, bot, top = 52, 48, 34 if legend else 14
    pw, ph = w - left - 14, h - bot - top
    d = D(w, h)
    for t in ticks:
        y = top + ph - ph * t / maxv
        d.add(f'<line x1="{left}" y1="{y:.1f}" x2="{w - 14}" y2="{y:.1f}" stroke="#e2e2e2"/>')
        d.text(left - 6, y + 4, f"{t}{unit}", size=10, anchor="end", fill=GREY)
    gw = pw / len(groups)
    ns = len(series)
    bw = min(34, gw * 0.7 / ns)
    for gi, g in enumerate(groups):
        cx = left + gw * gi + gw / 2
        for si, (sn, vals) in enumerate(series):
            v = vals[gi]
            if v is None:
                continue
            x = cx - ns * bw / 2 + si * bw
            bh = ph * v / maxv
            d.rect(x + 1, top + ph - bh, bw - 2, bh, fill=colors[si % len(colors)], stroke="none", sw=0)
            d.text(x + bw / 2, top + ph - bh - 4, valfmt.format(v), size=9.5)
        d.text(cx, top + ph + 16, g, size=10.5)
    d.add(f'<line x1="{left}" y1="{top + ph}" x2="{w - 14}" y2="{top + ph}" stroke="{INK}"/>')
    if ylabel:
        d.add(f'<text transform="translate(14,{top + ph / 2}) rotate(-90)" text-anchor="middle" font-size="10.5" fill="{GREY}">{esc(ylabel)}</text>')
    if legend and ns > 1:
        lx = left + 4
        for si, (sn, _) in enumerate(series):
            d.rect(lx, 8, 12, 12, fill=colors[si % len(colors)], stroke="none", sw=0)
            d.text(lx + 17, 18, sn, size=10.5, anchor="start")
            lx += 24 + len(sn) * 6.2
    return d.svg()
