#!/usr/bin/env python3
"""Convert the OSIS 2.1.1 User's Manual (OpenOffice PDF, 6 March 2006) to Markdown.

One-off conversion tool, kept so the conversion can be repeated and checked.
It relies on the fonts of that PDF: Times New Roman for prose (bold for markup
names and headings), Courier New for examples, OpenSymbol for bullets.

    pdf2md.py OSIS_2.1.1-User_Manual_06March2006.pdf vocab.txt outdir/

Writes outdir/manual-2.1.1-converted.md and outdir/images/*.png.
Needs PyMuPDF.
"""
import re
import sys
from pathlib import Path

import pymupdf as fitz

PDF, VOCAB, OUT = sys.argv[1], sys.argv[2], Path(sys.argv[3])
IMG = OUT / "images"
IMG.mkdir(parents=True, exist_ok=True)
VOC = set(Path(VOCAB).read_text().split())

doc = fitz.open(PDF)

# ---------------------------------------------------------------- outline
import pypdf  # outline with nesting is easier to read through pypdf

outline = []

reader = pypdf.PdfReader(PDF)


def walk2(items, depth=0):
    for it in items:
        if isinstance(it, list):
            walk2(it, depth + 1)
        else:
            outline.append((depth, " ".join(it.title.split()), reader.get_destination_page_number(it) + 1))


walk2(reader.outline)
outline = [o for o in outline if o[1] not in ("Contents",)]


def norm(s):
    return re.sub(r"\s+", "", s)


# ---------------------------------------------------------------- inline formatting
def is_markup(tok):
    t = tok.strip()
    if not t:
        return False
    if t.startswith("<") or "=" in t or t.startswith("@") or "[" in t:
        return True
    if re.fullmatch(r"[\w:.\-/*]+", t) and (t in VOC or t.rstrip(":") in VOC or "." in t.rstrip(".") or ":" in t.rstrip(":") or re.search(r"[a-z][A-Z]", t)):
        return True
    return False


def esc_plain(t):
    # markup in plain text becomes code; other angle brackets and asterisks are escaped
    out = []
    pos = 0
    for m in re.finditer(r"<[?/!]?[A-Za-z][^<>]*?[?/]?>", t):
        out.append(esc_simple(t[pos:m.start()]))
        out.append("`" + m.group(0) + "`")
        pos = m.end()
    out.append(esc_simple(t[pos:]))
    return "".join(out)


def esc_simple(t):
    return t.replace("*", r"\*").replace("<", "&lt;").replace("_", r"\_") if t else t


def wrap(text, kind):
    core = text.strip()
    if not core:
        return text
    lead = text[: len(text) - len(text.lstrip())]
    trail = text[len(text.rstrip()):]
    if kind == "code" and re.fullmatch(r"[\w.\-]+:", core):
        return f"{lead}`{core[:-1]}`:{trail}"
    if kind == "code":
        tick = "``" if "`" in core else "`"
        return f"{lead}{tick}{core}{tick}{trail}"
    if kind == "bold":
        return f"{lead}**{esc_plain(core)}**{trail}"
    if kind == "italic":
        return f"{lead}*{esc_plain(core)}*{trail}"
    return esc_plain(text)


def span_kind(s):
    f = s["font"]
    if "Courier" in f:
        return "mono"
    if "Bold" in f and "Ital" in f:
        return "bold"
    if "Bold" in f:
        return "bold"
    if "Italic" in f:
        return "italic"
    return "plain"


def fmt_spans(spans, force_code=False):
    """spans: list of (kind, text). Merge runs of same kind, then format."""
    runs = []
    for k, t in spans:
        if k == "mono":
            k = "code"
        if runs and runs[-1][0] == k:
            runs[-1][1] += t
        else:
            runs.append([k, t])
    out = []
    for k, t in runs:
        if force_code and t.strip():
            out.append(wrap(t, "code"))
        elif k == "bold":
            out.append(wrap(t, "code" if is_markup(t) else "bold"))
        elif k == "code":
            out.append(wrap(t, "code"))
        else:
            out.append(wrap(t, k))
    s = "".join(out)
    return s


# ---------------------------------------------------------------- page model
def page_lines(pn):
    p = doc[pn - 1]
    lines = []
    for b in p.get_text("dict")["blocks"]:
        if b["type"] != 0:
            continue
        for l in b["lines"]:
            spans = [s for s in l["spans"] if s["text"] != ""]
            if not spans:
                continue
            text = "".join(s["text"] for s in spans)
            if not text.strip():
                continue
            lines.append(
                dict(
                    x=l["bbox"][0],
                    y=l["bbox"][1],
                    y1=l["bbox"][3],
                    spans=spans,
                    text=text,
                    size=max(s["size"] for s in spans),
                    allbold=all("Bold" in s["font"] for s in spans if s["text"].strip()),
                    mono=all("Courier" in s["font"] for s in spans if s["text"].strip()),
                    bullet=text.strip() == "•" and "OpenSymbol" in spans[0]["font"],
                )
            )
    # drop page number at foot
    lines = [l for l in lines if not (l["y"] > 735 and re.fullmatch(r"\s*\d+\s*", l["text"]))]
    return lines


img_count = {}


def page_images(pn):
    p = doc[pn - 1]
    res = []
    for info in p.get_images(full=True):
        xref, smask = info[0], info[1]
        rects = p.get_image_rects(xref)
        if not rects:
            continue
        pix = fitz.Pixmap(doc, xref)
        if smask:
            try:
                pix = fitz.Pixmap(pix, fitz.Pixmap(doc, smask))
            except Exception:
                pass
        if pix.n - pix.alpha >= 4:
            pix = fitz.Pixmap(fitz.csRGB, pix)
        for r in rects:
            img_count[pn] = img_count.get(pn, 0) + 1
            name = f"p{pn:03d}-{img_count[pn]}.png"
            pix.save(IMG / name)
            res.append(dict(y=r.y0, y1=r.y1, name=name))
    res.sort(key=lambda d: d["y"])
    return res


# ---------------------------------------------------------------- column tables
# (first page, y start, last page, y end, column x starts, header)
TABLES = [
    (113, 170, 115, 480, [58, 137, 216, 289], ["Attribute name", "DataType", "Usage", "Description"]),
    (130, 125, 140, 800, [58, 87, 363], ["USFM code", "OSIS code", "USFM notes"]),
]


def in_table(pn, y):
    for i, (p0, y0, p1, y1, cols, hdr, *_) in enumerate(TABLES):
        if (pn > p0 or (pn == p0 and y >= y0)) and (pn < p1 or (pn == p1 and y < y1)):
            return i
    return None


def col_of(x, cols):
    c = 0
    for i, cx in enumerate(cols):
        if x >= cx - 3:
            c = i
    return c


class Table:
    def __init__(self, cols, hdr):
        self.cols, self.hdr, self.rows = cols, hdr, []

    def add_line(self, l):
        for s in l["spans"]:
            if not s["text"].strip():
                continue
            c = col_of(s["bbox"][0], self.cols)
            k = span_kind(s)
            if c == 0 and k == "bold" and (not self.rows or self._newrow(s)):
                self.rows.append([[] for _ in self.cols])
                self.rows[-1].append(s["bbox"][1])
            if not self.rows:
                continue
            cell = self.rows[-1][c]
            if cell and cell[-1][1].endswith("-") is False and not cell[-1][1].endswith(" "):
                cell.append(("plain", " "))
            cell.append((k, s["text"]))

    def _newrow(self, s):
        last = self.rows[-1][-1]
        return abs(s["bbox"][1] - last) > 2 or True

    def md(self):
        out = ["| " + " | ".join(self.hdr) + " |", "|" + "---|" * len(self.hdr)]
        for r in self.rows:
            cells = []
            for i, cell in enumerate(r[: len(self.cols)]):
                raw = re.sub(r"\s+", " ", "".join(t for _, t in cell)).strip()
                xpath = i == 1 and re.fullmatch(r"[\w:.]+(\[[^\]]*\])?(/+[\w:.]+(\[[^\]]*\])?)*", raw)
                if xpath:
                    txt = "`" + raw + "`"
                else:
                    txt = fmt_spans(cell, force_code=(i == 0)) if cell else ""
                txt = re.sub(r"\s+", " ", txt).strip().replace("|", r"\|")
                cells.append(txt)
            out.append("| " + " | ".join(cells) + " |")
        return "\n".join(out)


# ---------------------------------------------------------------- main pass
out = []  # list of blocks: ("h", level, text) ("p", indent, text) ("li", indent, marker, text) ("code", lines) ("img", name) ("table", md)
cur = None  # current open block (dict)
oi = 0  # outline pointer
pending_heading = None
tables_done = set()
list_open = False
LEFT = 57


def join(a, b):
    """append span list b to span list a as a continued line"""
    if a:
        k, t = a[-1]
        t = t.rstrip()
        if not t.endswith("-"):
            t += " "
        a[-1] = (k, t)
    b = list(b)
    if b:
        b[0] = (b[0][0], b[0][1].lstrip())
    a.extend(b)


def close():
    global cur
    if cur:
        out.append(cur)
    cur = None


def heading_match(text):
    global oi, pending_heading
    if oi >= len(outline):
        return None
    t = norm(text)
    probe = (pending_heading or "") + t
    for j in range(oi, min(oi + 4, len(outline))):
        target = norm(outline[j][1])
        if probe == target:
            if j > oi:
                print("skipped headings:", outline[oi:j], file=sys.stderr)
            pending_heading = None
            oi = j + 1
            return (outline[j][0], outline[j][1])
        if target.startswith(probe) and len(probe) >= 4 and j == oi:
            pending_heading = probe
            return "partial"
    return None


SKIP_PAGES = set(range(5, 10))  # table of contents, regenerated

for pn in range(1, doc.page_count + 1):
    if pn in SKIP_PAGES:
        continue
    if pn == 1:
        continue  # title page written by hand below
    lines = page_lines(pn)
    imgs = page_images(pn)
    last_y = None
    bullet_next = False
    for li, l in enumerate(lines):
        while imgs and imgs[0]["y"] <= l["y"]:
            close()
            out.append({"k": "img", "name": imgs.pop(0)["name"]})
            last_y = None
        ti = in_table(pn, l["y"])
        if ti is not None:
            if ti not in tables_done:
                close()
                tables_done.add(ti)
                tab = Table(TABLES[ti][4], TABLES[ti][5])
                out.append({"k": "table", "t": tab})
                TABLES[ti] = TABLES[ti] + (tab,)
            TABLES[ti][-1].add_line(l)
            continue
        if l["bullet"]:
            bullet_next = True
            continue
        # headings
        if l["allbold"] and l["size"] >= 10:
            h = heading_match(l["text"])
            if h == "partial":
                continue
            if h:
                close()
                list_open = False
                out.append({"k": "h", "lvl": h[0], "text": h[1]})
                last_y = l["y1"]
                continue
        x = l["x"]
        gap = (l["y"] - last_y) if last_y is not None else 0
        spans = [(span_kind(s), s["text"]) for s in l["spans"]]
        # code
        if l["mono"]:
            if cur and cur["k"] == "code" and (gap < 14 or last_y is None):
                if gap > 13:
                    cur["lines"].append(("", 0))
            else:
                close()
                cur = {"k": "code", "lines": []}
            cur["lines"].append((l["text"].rstrip(), x))
            last_y = l["y1"]
            continue
        txt = spans
        m = re.match(r"\s*(\d{1,2})\.\s*(\S.*)$", l["text"]) if x > LEFT + 10 and not bullet_next else None
        if bullet_next or m:
            close()
            if m:
                cur = {"k": "li", "ind": 0, "mark": m.group(1) + ".", "text": [("plain", m.group(2))]}
            else:
                txt = list(txt)
                # a list item led by a bold code or name (Appendix C, D, B.2) shows it as code
                if txt and txt[0][0] == "bold" and re.fullmatch(r"\s*[\w.:\-]+\s*", txt[0][1]):
                    txt[0] = ("code", txt[0][1])
                cur = {"k": "li", "ind": 0 if x < 100 else 1, "mark": "-", "text": txt}
            bullet_next = False
            list_open = True
            cur["lastlen"] = len(l["text"].rstrip())
            last_y = l["y1"]
            continue
        cont = cur and cur["k"] in ("p", "li") and (
            (last_y is not None and gap < 6 and abs(x - cur.get("x", x)) < 40)
            or (last_y is None and cur["k"] == "p" and cur.get("lastlen", 0) >= 90 and abs(x - cur.get("x", x)) < 5
                and not re.search(r"[.:!?)]\s*$", "".join(t for _, t in cur["text"])))
        )
        if cur and cur["k"] == "li" and last_y is not None and gap < 6 and x > LEFT + 20:
            cont = True
        if cont:
            join(cur["text"], txt)
        else:
            close()
            ind = 1 if (x > LEFT + 20 and list_open) else 0
            cur = {"k": "p", "ind": ind, "text": list(txt), "x": x}
        cur.setdefault("x", x)
        cur["lastlen"] = len(l["text"].rstrip())
        if x < LEFT + 10:
            list_open = False
        last_y = l["y1"]
    for im in imgs:
        close()
        out.append({"k": "img", "name": im["name"]})
    # a code block or paragraph may continue on the next page
    if cur and cur["k"] == "li":
        pass

close()

if oi < len(outline):
    print("unmatched headings from:", outline[oi:], file=sys.stderr)

# ---------------------------------------------------------------- render
md = []
md.append("# OSIS Users Manual (OSIS Schema 2.1.1)\n")
md.append("By Patrick Durusau, on behalf of the American Bible Society\n")
md.append("© American Bible Society, 2006\n")


def render_code(lines):
    xs = [x for t, x in lines if t.strip()]
    base = min(xs) if xs else 0
    res = []
    for t, x in lines:
        if not t.strip():
            res.append("")
            continue
        ind = int(round((x - base) / 6.0))
        res.append(" " * ind + t)
    while res and not res[-1].strip():
        res.pop()
    return "```xml\n" + "\n".join(res) + "\n```"


def inline_bullets(t):
    # "• `a` • `abbr` •" lists of names become comma lists
    if t.count("•") >= 2:
        parts = [p.strip() for p in t.split("•") if p.strip()]
        return ", ".join(parts)
    return t


prev = None
for b in out:
    k = b["k"]
    if prev == "li" and k != "li":
        md.append("")
    if k == "h":
        md.append("#" * (b["lvl"] + 2) + " " + b["text"] + "\n")
    elif k == "p":
        t = inline_bullets(fmt_spans(b["text"]).strip())
        md.append(("   " * b["ind"]) + t + "\n" if b["ind"] else t + "\n")
    elif k == "li":
        t = inline_bullets(fmt_spans(b["text"]).strip())
        pad = "   " * b["ind"]
        if prev != "li":
            md.append("")
        md.append(f"{pad}{b['mark']} {t}")
    elif k == "code":
        md.append(render_code(b["lines"]) + "\n")
    elif k == "img":
        md.append(f"![Rendered example](images/{b['name']})\n")
    elif k == "table":
        md.append(b["t"].md() + "\n")
    prev = k

text = "\n".join(md)
text = re.sub(r"\n{3,}", "\n\n", text)
(OUT / "manual-2.1.1-converted.md").write_text(text)
print("blocks", len(out), "images", sum(img_count.values()))
