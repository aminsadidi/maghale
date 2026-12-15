# -*- coding: utf-8 -*-
"""PDF edition of chapter 4: the same text as build_ch4.py, laid out as HTML and printed by Chromium,
whose bidi and line breaking keep brackets, units and Latin terms in correct right-to-left order.
usage: python build_ch4_html.py <data_dir> <fig_dir> <out.html>"""
import base64
import html
import os
import sys

sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2], "-", sys.argv[3]]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_ch4 as B  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx_helpers import FA_DIGITS, add_runs_mixed  # noqa: E402

W = qn("w:t")


def runs_html(text, size=None, bold=False):
    """Text -> HTML using the same run splitting as the Word file; Latin runs become LTR isolates."""
    p = OxmlElement("w:p")
    # half-spaces become spaces; in the PDF a no-break space, so "می شود" or "نقشه ی" never splits at a line end
    add_runs_mixed(p, text.replace("\u200c", "\u00a0"))
    import re
    out, ltr = [], []

    def flush():
        if ltr:
            body = "".join(ltr)
            plain = re.sub(r"<[^>]+>", "", body)
            cls = "l n" if len(plain) <= 40 else "l"   # short Latin/number group never splits across lines
            out.append(f'<span class="{cls}">' + body + "</span>")
            ltr.clear()

    import re
    pieces = []          # (is_ltr, text, vertAlign)
    for r in p.iter(qn("w:r")):
        raw = "".join(x.text or "" for x in r.iter(W)).replace("‏", "")
        if not raw:
            continue
        rpr = r.find(qn("w:rPr"))
        rtl = rpr is not None and rpr.find(qn("w:rtl")) is not None
        va = rpr.find(qn("w:vertAlign")) if rpr is not None else None
        va = None if va is None else va.get(qn("w:val"))
        if rtl and "‎" in raw:      # "... ‎۴٫۵ " : a number that belongs to the following Latin unit
            head, _, tail = raw.rpartition("‎")
            head = head.replace("‎", "")
            if head:
                pieces.append((False, head, va))
            pieces.append((True, tail, va))
            continue
        raw = raw.replace("‎", "")
        if rtl and pieces and pieces[-1][0] and re.fullmatch(r"[۰-۹٫×−  ]+", raw):
            pieces.append((True, raw, va))      # superscript digits of a number already in an LTR group
            continue
        if raw:
            pieces.append((not rtl, raw, va))
    # an LTR number group that is not followed by Latin text goes back to the Persian flow
    for i, (is_ltr, t, va) in enumerate(pieces):
        h = html.escape(t)
        if va:
            tag = "sup" if va == "superscript" else "sub"
            h = f"<{tag}>{h}</{tag}>"
        if is_ltr:
            ltr.append(h)
        else:
            flush()
            out.append(h)
    flush()
    return "".join(out)


def latin_html(text):
    """Equation text (LTR) with ^{} / _{} markup; numbers in Persian digits like the Word file."""
    import re
    out = []
    for part in re.split(r"(\^\{[^}]*\}|_\{[^}]*\})", text):
        if not part:
            continue
        if part.startswith("^{"):
            out.append("<sup>" + html.escape(re.sub(r"\d", lambda m: m.group(0).translate(FA_DIGITS), part[2:-1])) + "</sup>")
        elif part.startswith("_{"):
            out.append("<sub>" + html.escape(part[2:-1]) + "</sub>")
        else:
            part = re.sub(r"(?<![A-Za-z])\d+(?:\.\d+)?", lambda m: m.group(0).replace(".", "٫").translate(FA_DIGITS), part)
            out.append(html.escape(part))
    return "".join(out)


class HtmlWriter:
    def __init__(self):
        self.h = []
        self.fig_n = self.tab_n = self.eq_n = 0
        self.chapter = 4

    def para(self, text, jc="both", size=12, bold=False, after=120, before=0, keep_next=False, first_line=None):
        cls = "p" + (" c" if jc == "center" else "")
        self.h.append(f'<p class="{cls}">{runs_html(text)}</p>')

    def page_break(self):
        self.h.append('<div class="pb"></div>')

    def chapter_title(self, number_text, title):
        self.h.append(f'<section class="ct"><div class="ct1">{html.escape(number_text)}</div>'
                      f'<div class="ct2">{html.escape(title.replace(chr(0x200c), " ").replace(chr(0xa0), " "))}</div></section>')

    def h1(self, num, text):
        self.h.append(f'<h1>{num.translate(FA_DIGITS)}- {runs_html(text)}</h1>')

    def h2(self, num, text):
        self.h.append(f'<h2>{num.translate(FA_DIGITS)}- {runs_html(text)}</h2>')

    def equation(self, text, key=None):
        self.eq_n += 1
        n = f"({self.chapter}-{self.eq_n})".translate(FA_DIGITS)
        self.h.append(f'<div class="eq"><span class="eqn">{n}</span><span class="eqt">{latin_html(text)}</span></div>')

    def figure(self, path, caption, key=None, width_cm=16.0):
        self.fig_n += 1
        data = base64.b64encode(open(path, "rb").read()).decode()
        lab = f"شکل {self.chapter}-{self.fig_n}- ".translate(FA_DIGITS)
        self.h.append(f'<figure><img src="data:image/png;base64,{data}" style="width:{min(width_cm, 15.5)}cm">'
                      f'<figcaption><b>{lab}</b>{runs_html(caption)}</figcaption></figure>')

    def table(self, caption, header, rows, key=None, col_widths=None, highlight_row=None, font_size=10):
        self.tab_n += 1
        lab = f"جدول {self.chapter}-{self.tab_n}- ".translate(FA_DIGITS)
        t = [f'<div class="tw"><div class="tc"><b>{lab}{runs_html(caption)}</b></div>'
             f'<table style="font-size:{font_size}pt"><thead><tr>']
        t += [f"<th>{runs_html(str(c))}</th>" for c in header]
        t.append("</tr></thead><tbody>")
        for i, r in enumerate(rows):
            cls = ' class="hl"' if highlight_row is not None and i == highlight_row else ""
            t.append(f"<tr{cls}>" + "".join(f"<td>{runs_html(str(c))}</td>" for c in r) + "</tr>")
        t.append("</tbody></table></div>")
        self.h.append("".join(t))

    def refs(self):
        for i, k in enumerate(B.CITE, 1):
            self.h.append(f'<p class="ref">[{i}] {html.escape(B.REFS[k])}</p>')


CSS = """
@page { size: 8.5in 11in; margin: 3cm 3cm 3cm 3cm;
  @bottom-center { content: counter(page); font-family: 'Liberation Serif'; font-size: 11pt; } }
html { counter-reset: page PAGE0; }
html { direction: rtl; }
body { font-family: 'Noto Naskh Arabic', serif; font-size: 12pt; line-height: 1.75; margin: 0; color: #000;
  text-rendering: geometricPrecision; }
.l { unicode-bidi: isolate; direction: ltr; font-family: 'Liberation Serif', 'Noto Naskh Arabic', serif; font-size: 0.96em;
  white-space: normal; }
.n { white-space: nowrap; }
sub, sup { font-size: 70%; line-height: 0; }
p.p { text-align: justify; text-align-last: right; margin: 0 0 6pt 0; }
p.c { text-align: center; text-align-last: center; }
h1 { font-size: 15pt; font-weight: 700; margin: 14pt 0 6pt 0; break-after: avoid; line-height: 1.6; }
h2 { font-size: 13pt; font-weight: 700; margin: 10pt 0 5pt 0; break-after: avoid; line-height: 1.6; }
.ct { height: 21cm; display: flex; flex-direction: column; justify-content: center; align-items: center; break-after: page; }
.ct1 { font-size: 30pt; font-weight: 700; margin-bottom: 18pt; }
.ct2 { font-size: 22pt; font-weight: 700; }
.pb { break-after: page; }
.eq { direction: ltr; display: flex; align-items: center; margin: 4pt 0; break-inside: avoid; }
.eqt { flex: 1; text-align: center; font-family: 'Liberation Serif', serif; font-size: 12pt; }
.eqn { order: 2; width: 2.2cm; text-align: right; font-family: 'Noto Naskh Arabic'; }
figure { margin: 8pt 0 10pt 0; text-align: center; break-inside: avoid; }
figure img { display: block; margin: 0 auto 2pt auto; }
figcaption { font-size: 11pt; line-height: 1.6; text-align: center; }
.tw { break-inside: avoid; margin: 8pt 0 10pt 0; }
.tc { text-align: center; font-size: 11pt; line-height: 1.6; margin-bottom: 3pt; }
table { border-collapse: collapse; margin: 0 auto; width: 100%; direction: rtl; line-height: 1.35; }
thead tr { border-top: 1.5pt solid #000; border-bottom: 1pt solid #000; }
tbody tr { border-bottom: 0.5pt solid #000; }
tbody tr:last-child { border-bottom: 1.5pt solid #000; }
th, td { padding: 2pt 6pt; text-align: center; vertical-align: middle; }
tbody tr:nth-child(even) { background: #F2F2F2; }
tbody tr.hl { background: #E2EFDA; }
p.ref { direction: ltr; text-align: left; font-family: 'Liberation Serif', serif; font-size: 10.5pt; line-height: 1.35;
  margin: 0 0 4pt 0; padding-left: 0.6cm; text-indent: -0.6cm; }
"""


def main():
    G = dict(vars(B))
    B.build(B.Dry(), G)
    B.CITE.clear()
    w = HtmlWriter()
    G = dict(vars(B))
    B.build(w, G)
    out = sys.argv[4]
    with open(out, "w", encoding="utf-8") as fh:
        css = CSS.replace("PAGE0", str(int(os.environ.get("CH4_FIRST_PAGE", "1")) - 1))
        fh.write('<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><style>' + css +
                 "</style></head><body>" + "\n".join(w.h) + "</body></html>")
    print("wrote", out, w.fig_n, w.tab_n, w.eq_n, len(B.CITE))


if __name__ == "__main__":
    main()
