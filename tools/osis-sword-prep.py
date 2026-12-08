#!/usr/bin/env python3
"""Prepare an OSIS 2.1.2 document that uses the textual-criticism elements for building a SWORD module.

    tools/osis-sword-prep.py IN.osis.xml -o OUT.osis.xml [--gap TEXT] [--unclear dot|none] [--app note|variants]

An interim tool, for use until SWORD's display filters support the A3 elements. SWORD 1.9.0 keeps those elements
in a module but displays only their words, so supplied text looks like surviving text and the readings of an `app`
run together (reports/sword-tc-display-2026-12-07.md). This tool rewrites them, in a copy for osis2mod, into text
and markup SWORD already shows, following the display guidance of the manual (section 20.5):

  supplied          its text in square brackets: [the way of the LORD]; a milestoned pair becomes [ ... ]
  gap               "[…]" (--gap sets the text, e.g. "…")
  unclear           a dot below each letter (Leiden convention): ṣ; --unclear none leaves the text plain
  damage            plain text
  app               the lem (or, with no lem, the first reading) in the text, and every reading with its witnesses
                    in a note of type "variant", which SWORD shows as a footnote; --app variants writes a unit of
                    exactly two readings as SWORD's own seg type="x-variant" pair instead (SWORD's Textual Variants
                    option chooses between them; witnesses are not shown)
  witness           removed from the header; rdg@wit and @cert removed (the sigla are written into the notes)

The original is never changed. The output uses no A3 element or attribute, so a document valid against
osisCore.2.1.2.xsd that uses no other 2.1.2 addition also validates against osisCore.2.1.1-cw-latest.xsd.
Do not use the output as a source text: it is a build copy, with the editorial marks written into the text.
Needs Python 3 with lxml.
"""
import argparse
import sys
import unicodedata

from lxml import etree

NS = "http://www.bibletechnologies.net/2003/OSIS/namespace"
Q = "{%s}" % NS
DOT_BELOW = "̣"


def add_text(parent, index, text):
    """Put text at child position `index` of parent (after child index-1, or at the start)."""
    if not text:
        return
    if index == 0:
        parent.text = (parent.text or "") + text
    else:
        prev = parent[index - 1]
        prev.tail = (prev.tail or "") + text


def unwrap(el, pre="", post=""):
    """Replace el by pre + its content + post, keeping its children in place."""
    parent = el.getparent()
    i = parent.index(el)
    tail = el.tail or ""
    children = list(el)
    head = pre + (el.text or "")
    parent.remove(el)
    add_text(parent, i, head)
    for c in children:
        parent.insert(i, c)
        i += 1
    add_text(parent, i, post + tail)


def replace_with_text(el, text):
    parent = el.getparent()
    i = parent.index(el)
    tail = el.tail or ""
    parent.remove(el)
    add_text(parent, i, text + tail)


def dot_letters(el):
    """Add a combining dot below to every letter of el's text, but not inside notes."""
    def dot(t):
        return "".join(c + DOT_BELOW if unicodedata.category(c)[0] in "LN" else c for c in t) if t else t

    def walk(e):
        e.text = dot(e.text)
        for c in e:
            if c.tag != Q + "note":
                walk(c)
            c.tail = dot(c.tail)
    walk(el)


def plain(el):
    return "".join(el.itertext()).strip()


def readings(app):
    """The readings of an app in order: (element, label parts)."""
    out = []
    for c in app:
        if c.tag in (Q + "lem", Q + "rdg"):
            out.append(c)
        elif c.tag == Q + "rdgGrp":
            out.extend(r for r in c.iter(Q + "rdg"))
    return out


def label(r, sigla):
    parts = []
    if r.get("type") and r.tag == Q + "rdg":
        parts.append(r.get("type"))
    wit = (r.get("wit") or "").split()
    if wit:
        parts.append(" ".join(sigla.get(w, w) for w in wit))
    if r.get("cert") in ("low", "unknown"):
        parts.append("uncertain")
    return ", ".join(parts)


def convert_app(app, sigla, mode):
    rs = readings(app)
    main = next((r for r in rs if r.tag == Q + "lem"), rs[0] if rs else None)
    if main is None:
        replace_with_text(app, "")
        return
    if mode == "variants" and len(rs) == 2:
        first, second = main, next(r for r in rs if r is not main)
        segs = []
        for r, sub in ((first, "x-1"), (second, "x-2")):
            seg = etree.Element(Q + "seg", type="x-variant", subType=sub)
            seg.text = r.text
            for c in list(r):
                seg.append(c)
            segs.append(seg)
        parent = app.getparent()
        i = parent.index(app)
        tail = app.tail
        parent.remove(app)
        # keep the readings apart when SWORD shows both ("All Readings")
        if (segs[0].text or "") and not (segs[1].text or "").startswith(" ") and len(segs[0]) == 0:
            segs[1].text = " " + (segs[1].text or "")
        segs[1].tail = tail
        parent.insert(i, segs[0])
        parent.insert(i + 1, segs[1])
        return
    # the note: every reading with its label, the printed one first
    note = etree.Element(Q + "note", type="variant")
    cw = etree.SubElement(note, Q + "catchWord")
    cw.text = plain(main)
    parts = []
    for r in [main] + [r for r in rs if r is not main]:
        lab = label(r, sigla)
        txt = plain(r) or "omitted"
        parts.append(txt + (f" ({lab})" if lab else ""))
    # write "printed reading (witnesses); other reading (witnesses)" after the catchWord
    first_label = label(main, sigla)
    rest = parts[1:]
    cw.tail = (f" ({first_label})" if first_label else "") + ("; " + "; ".join(rest) if rest else "")
    # the printed reading goes into the text, the note after it
    parent = app.getparent()
    i = parent.index(app)
    tail = app.tail or ""
    parent.remove(app)
    add_text(parent, i, main.text or "")
    for c in list(main):
        parent.insert(i, c)
        i += 1
    parent.insert(i, note)
    note.tail = tail


def convert(tree, gap_text, unclear_mode, app_mode):
    root = tree.getroot()
    counts = {}

    def count(k):
        counts[k] = counts.get(k, 0) + 1

    sigla = {}
    for w in root.iter(Q + "witness"):
        sigla[w.get("ID")] = plain(w)
    # innermost first, so nested elements are converted before the ones that hold them
    for el in reversed(list(root.iter(Q + "supplied", Q + "gap", Q + "unclear", Q + "damage", Q + "app"))):
        tag = etree.QName(el).localname
        count(tag)
        if tag == "gap":
            replace_with_text(el, gap_text)
        elif tag == "supplied":
            if el.get("sID") is not None:
                replace_with_text(el, "[")
            elif el.get("eID") is not None:
                replace_with_text(el, "]")
            else:
                unwrap(el, "[", "]")
        elif tag == "unclear":
            if unclear_mode == "dot":
                dot_letters(el)
            unwrap(el)
        elif tag == "damage":
            unwrap(el)
        elif tag == "app":
            convert_app(el, sigla, app_mode)
    for w in list(root.iter(Q + "witness")):
        count("witness")
        w.getparent().remove(w)
    for r in root.iter(Q + "rdg"):
        for a in ("wit", "cert"):
            if a in r.attrib:
                del r.attrib[a]
    return counts


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("input")
    ap.add_argument("-o", "--output", required=True)
    ap.add_argument("--gap", default="[…]", help='text for each gap (default "[…]")')
    ap.add_argument("--unclear", choices=["dot", "none"], default="dot")
    ap.add_argument("--app", choices=["note", "variants"], default="note")
    a = ap.parse_args(argv)
    tree = etree.parse(a.input, etree.XMLParser(huge_tree=True))
    counts = convert(tree, a.gap, a.unclear, a.app)
    tree.write(a.output, xml_declaration=True, encoding="UTF-8")
    print(f"{a.output}: " + (", ".join(f"{k} {n}" for k, n in sorted(counts.items())) or "nothing to convert"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
