"""Helpers that number sections, figures and tables, and collect the table of contents."""
import figures as F
from svg import wrap

TOC = []      # (level, number, title, anchor)
FIGS = []     # (number, caption)
TABS = []     # (number, caption)
_ch = [0]
_sec = [0]
_sub = [0]


def chapter(title, newpage=True):
    _ch[0] += 1
    _sec[0] = 0
    num = f"{_ch[0]}"
    anc = f"c{num}"
    TOC.append((1, num, title, anc))
    cls = ' class="newpage"' if newpage else ""
    return f'<h1 id="{anc}"{cls}><span class="num">Chapter {num}</span>{title}</h1>'


def section(title):
    _sec[0] += 1
    _sub[0] = 0
    num = f"{_ch[0]}.{_sec[0]}"
    anc = "s" + num.replace(".", "_")
    TOC.append((2, num, title, anc))
    return f'<h2 id="{anc}">{num} {title}</h2>'


def sub(title):
    _sub[0] += 1
    num = f"{_ch[0]}.{_sec[0]}.{_sub[0]}"
    return f'<h3>{num} {title}</h3>'


def unnumbered(title, anc):
    TOC.append((1, "", title, anc))
    return f'<h1 id="{anc}" class="newpage">{title}</h1>'


def fig(svg_or_img, caption, width="100%"):
    n = f"{_ch[0]}.{sum(1 for f in FIGS if f[0].startswith(str(_ch[0]) + '.')) + 1}"
    FIGS.append((n, caption))
    return wrap(svg_or_img, caption, n, width)


def img(path, caption, width="100%", border=False):
    b = ' style="border:0.6pt solid #999"' if border else ""
    return fig(f'<img src="file://{path}"{b}>', caption, width)


def next_fig():
    return f"{_ch[0]}.{sum(1 for f in FIGS if f[0].startswith(str(_ch[0]) + '.')) + 1}"


def next_tab():
    return f"{_ch[0]}.{sum(1 for t in TABS if t[0].startswith(str(_ch[0]) + '.')) + 1}"


def table(caption, head, rows, widths=None, small=False, cls=""):
    n = next_tab()
    TABS.append((n, caption))
    cg = ""
    if widths:
        cg = "<colgroup>" + "".join(f'<col style="width:{w}">' for w in widths) + "</colgroup>"
    th = "".join(f"<th>{h}</th>" for h in head)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    k = "small " if small else ""
    return (f'<table class="{k}{cls}"><caption><b>Table {n}.</b> {caption}</caption>{cg}'
            f'<thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>')


def usecase_box(rows):
    """Gomaa style use case description."""
    out = '<div class="uc">'
    for k, v in rows:
        if isinstance(v, list):
            items = "".join(f"<li>{i}</li>" for i in v)
            out += f'<p class="uck"><b>{k}:</b></p><ol>{items}</ol>'
        else:
            out += f'<p class="uck"><b>{k}:</b> {v}</p>'
    return out + "</div>"


def code(text):
    from html import escape
    return f'<pre class="code">{escape(text.strip(chr(10)))}</pre>'
