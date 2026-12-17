"""Builds the Kibbly report: HTML, then PDF with Chrome, then fills the page numbers and prints again."""
import json, os, re, subprocess, sys
import doc
from content1 import part1, part1b
from content2 import part2, references, appendices

HERE = os.path.dirname(os.path.abspath(__file__))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "kibbly_final_report.pdf")

CSS = open(os.path.join(HERE, "report.css")).read()

body = part1() + part1b() + part2() + references() + appendices()


def cover():
    return """
<section class="cover">
  <div class="uni">[ University logo and name ]</div>
  <div class="course">ECE-355 Real Time Embedded Systems<br>Final Project Report</div>
  <div class="title">Kibbly</div>
  <div class="subtitle">A Smart Dog Feeder That Knows Every Dog</div>
  <div class="tagline">Design of a distributed real-time embedded system<br>with SysML and the COMET/RTE method</div>
  <table class="team">
    <tr><td>Youssef Bousnina</td><td>Embedded and Hardware Lead</td></tr>
    <tr><td>Hedi Ennaifer</td><td>Hardware and Electrical Lead</td></tr>
    <tr><td>Zaineb Sassi</td><td>AI and Data Lead</td></tr>
    <tr><td>Moetaz El Ouaer</td><td>Web App and Connectivity Lead</td></tr>
  </table>
  <div class="meta">Class: CSE G2<br>Supervised by: [ Professor name ]<br>December 2026</div>
</section>"""


def abstract():
    return """
<section class="front">
<h1 class="fronth">Abstract</h1>
<p>In homes with several dogs, a fast dog often eats the food of a slower one, and the owner cannot know which dog
ate what. Kibbly is a smart dog feeder that recognizes each dog with a camera and serves each one its own portion.
This report presents its design as a distributed real-time embedded system, following the COMET/RTE method with SysML
and UML models: requirements and use cases, structural models of the hardware, state machines, interaction
diagrams, a concurrent task architecture and a performance analysis.</p>
<p>The feeder is built around an STM32F439ZI microcontroller (NUCLEO-F439ZI) that controls a stepper motor driving a
3D printed auger, an HC-SR04 ultrasonic presence sensor and, in the full design, a load cell, a real-time clock, an
audio amplifier and a microSD card. An ESP32-CAM takes photos and forwards them over WiFi to an AI server that
identifies the dog with a DINOv2 based model and decides to serve, block or give a small portion to an unknown dog.</p>
<p>Results: on held-out dogs at simulated feeder camera quality, the model accepts the right dog 91.3 % of the time
and the wrong dog 0.0 % of the time; live tests with the ESP32-CAM reached 12 of 12 correct decisions. The event
sequence analysis gives about 1.0 s from a confirmed presence to the first motor step, within the 2 s requirement,
and a rate monotonic analysis of the target task set estimates a processor utilization of 3.4 %. On 17 December 2026
the complete chain ran on the real hardware: the sensor detected the dog, the camera recognized it and the motor
served it. Six of the ten components, including the calibrated load cell, have passed their individual tests.</p>
<p class="kw"><b>Keywords:</b> real-time embedded systems, STM32, SysML, COMET/RTE, state machine, rate monotonic
scheduling, stepper motor, ESP32-CAM, dog recognition.</p>
</section>"""


def toc(pages):
    rows = []
    for lvl, num, title, anc in doc.TOC:
        p = pages.get(anc, "")
        cls = "t1" if lvl == 1 else "t2"
        label = (f"{num}&nbsp;&nbsp;" if num else "") + title
        if lvl == 1 and num:
            label = f"{num}&nbsp;&nbsp;{title}"
        rows.append(f'<div class="{cls}"><a href="#{anc}">{label}</a><span class="dots"></span><span class="pg">{p}</span></div>')
    figs = "".join(f'<div class="t2"><span>Figure {n}&nbsp;&nbsp;{c.split(". ")[0].rstrip(".")}</span><span class="dots"></span><span class="pg">{pages.get("fig"+n, "")}</span></div>' for n, c in doc.FIGS)
    tabs = "".join(f'<div class="t2"><span>Table {n}&nbsp;&nbsp;{c}</span><span class="dots"></span><span class="pg">{pages.get("tab"+n, "")}</span></div>' for n, c in doc.TABS)
    return (f'<section class="front"><h1 class="fronth">Contents</h1><div class="toc">{"".join(rows)}</div></section>'
            f'<section class="front"><h1 class="fronth">List of Figures</h1><div class="toc lof">{figs}</div></section>'
            f'<section class="front"><h1 class="fronth">List of Tables</h1><div class="toc lof">{tabs}</div></section>')


def html(pages):
    return (f'<!doctype html><html><head><meta charset="utf-8"><title>Kibbly Final Project Report</title>'
            f'<style>{CSS}</style></head><body>{cover()}{abstract()}{toc(pages)}<main>{body}</main></body></html>')


def render(h, pdf):
    path = os.path.join(HERE, "report.html")
    open(path, "w").write(h)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                    f"--print-to-pdf={pdf}", "--virtual-time-budget=10000", "file://" + path],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)


def page_text(pdf):
    out = subprocess.run(["osascript", "-l", "JavaScript", os.path.join(HERE, "books", "pdftext.js"), pdf, "0", "999"],
                         capture_output=True, text=True).stdout
    pages = re.split(r"^=== page (\d+)\n", out, flags=re.M)
    return {int(pages[i]): pages[i + 1] for i in range(1, len(pages) - 1, 2)}


def find_pages(pdf):
    txt = page_text(pdf)
    sq = {k: re.sub(r"\s+", "", v).lower() for k, v in txt.items()}
    def k(t):
        return re.sub(r"\s+", "", t).lower()
    first = 7
    found = {}
    for lvl, num, title, anc in doc.TOC:
        key = k(f"{num} {title}") if lvl == 2 else (k(f"chapter {num}{title}") if num else k(title))
        for p in sorted(sq):
            if p >= first and key in sq[p]:
                found[anc] = p
                break
    for n, c in doc.FIGS:
        for p in sorted(sq):
            if p >= first and k(f"Figure {n}. ") in sq[p]:
                found["fig" + n] = p; break
    for n, c in doc.TABS:
        for p in sorted(sq):
            if p >= first and k(f"Table {n}. ") in sq[p]:
                found["tab" + n] = p; break
    return found, len(txt)


tmp = os.path.join(HERE, "pass1.pdf")
render(html({}), tmp)
pages, n = find_pages(tmp)
render(html(pages), OUT)
pages2, n2 = find_pages(OUT)
missing = [a for _, _, _, a in doc.TOC if a not in pages2] + [n for n, _ in doc.FIGS if "fig"+n not in pages2] + [n for n, _ in doc.TABS if "tab"+n not in pages2]
changed = {k for k in pages2 if pages.get(k) != pages2[k]}
print(json.dumps({"pages": n2, "missing": missing, "changed_after_fill": sorted(changed)[:10], "figs": len(doc.FIGS), "tables": len(doc.TABS)}))
