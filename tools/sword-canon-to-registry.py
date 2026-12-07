#!/usr/bin/env python3
"""Build the OSIS versification registry from SWORD's versification headers.

  sword-canon-to-registry.py SWORD_SOURCE_DIR OUT_DIR

SWORD_SOURCE_DIR is an unpacked SWORD source tree (it needs include/canon*.h and
src/mgr/versificationmgr.cpp, which says which arrays make up each system). One file per
system is written to OUT_DIR as <Name>.xml, plus index.xml.

Each file lists the system's books in order, with the number of verses in each chapter, and
the rules SWORD uses to map the system onto KJVA. See versification/README.md for how the
rules are read.
"""
import os, re, sys
from xml.etree import ElementTree as ET
from xml.sax.saxutils import quoteattr

NS = "https://crosswire.org/osis/versification"
Q = "{" + NS + "}"
# Other names for registered systems, written to index.xml as <alias>. None at present:
# the 2006 manual's "Vugl" (Vulgate) is SWORD's Vulg.
ALIASES = []

def strip_comments(s):
    s = re.sub(r"/\*.*?\*/", " ", s, flags=re.S)
    return re.sub(r"//[^\n]*", " ", s)

def parse_arrays(text):
    """All `struct sbook X[] = {...}`, `int X[] = {...}` and `unsigned char X[] = {...}` arrays."""
    t = strip_comments(text)
    arrays = {}
    for m in re.finditer(r"struct\s+sbook\s+(\w+)\s*\[\s*\]\s*=\s*\{(.*?)\};", t, re.S):
        books = re.findall(r'\{\s*"([^"]*)"\s*,\s*"([^"]*)"\s*,\s*"([^"]*)"\s*,\s*(\d+)\s*\}', m.group(2))
        arrays[m.group(1)] = [(n, o, a, int(c)) for n, o, a, c in books if int(c) > 0]
    for m in re.finditer(r"\bint\s+(\w+)\s*\[\s*\]\s*=\s*\{(.*?)\};", t, re.S):
        arrays[m.group(1)] = [int(x) for x in re.findall(r"-?\d+", m.group(2))]
    for m in re.finditer(r"unsigned\s+char\s+(\w+)\s*\[\s*\]\s*=\s*\{(.*?)\};", t, re.S):
        vals = []
        for tok in re.findall(r"'(?:\\.|[^'])'|\d+", m.group(2)):
            vals.append(ord(tok[1]) if tok.startswith("'") else int(tok))
        arrays[m.group(1)] = vals
    return arrays

def parse_registrations(cpp):
    """registerVersificationSystem("Name", ot, nt, vm[, mappings]) calls, in order."""
    out = []
    for m in re.finditer(r'registerVersificationSystem\(\s*"(\w+)"\s*,\s*(\w+)\s*,\s*(\w+)\s*,\s*(\w+)\s*(?:,\s*(\w+)\s*)?\)', cpp):
        out.append(m.groups())
    return out

def decode_mappings(raw, nbooks):
    """SWORD's mapping array: extra book names (NUL-terminated), an empty name, then 7-byte rules
    (8 bytes when the rule's book number is past the system's own books), ended by 0."""
    i, extra = 0, []
    while raw[i] != 0:
        j = raw.index(0, i); extra.append(bytes(raw[i:j]).decode("ascii")); i = j + 1
    i += 1
    rules = []
    while raw[i] != 0:
        r = raw[i:i + 7]; i += 7
        if r[0] > nbooks:
            r = r + [raw[i]]; i += 1
        rules.append(r)
    return extra, rules

def ref(book, ch, v, vend):
    a = f"{book}.{ch}.{v}"
    return a if vend <= v else f"{a}-{book}.{ch}.{vend}"

def build(src):
    inc = os.path.join(src, "include")
    arrays = {}
    for f in sorted(os.listdir(inc)):
        if f.startswith("canon") and f.endswith(".h"):
            arrays.update({k: (v, f) for k, v in parse_arrays(open(os.path.join(inc, f), encoding="latin-1").read()).items()})
    cpp = open(os.path.join(src, "src", "mgr", "versificationmgr.cpp"), encoding="latin-1").read()
    systems = []
    for name, ot, nt, vm, mp in parse_registrations(cpp):
        books = [(b, "OT") for b in arrays[ot][0]] + [(b, "NT") for b in arrays[nt][0]]
        counts = arrays[vm][0]
        need = sum(b[3] for b, _ in books)
        assert len(counts) >= need, (name, len(counts), need)
        pos, outbooks = 0, []
        for (lname, osis, abbr, chmax), testament in books:
            outbooks.append((osis, lname, abbr, testament, counts[pos:pos + chmax])); pos += chmax
        extra, rules = decode_mappings(arrays[mp][0], len(books)) if mp else ([], [])
        files = sorted({arrays[x][1] for x in (ot, nt, vm) + ((mp,) if mp else ())})
        systems.append(dict(name=name, books=outbooks, extra=extra, rules=rules, files=files))
    return systems

def write_system(s, out, version):
    names = [b[0] for b in s["books"]]
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         f'<versification xmlns="{NS}" name={quoteattr(s["name"])} base="KJVA"',
         f'               source={quoteattr("SWORD " + version + ": " + ", ".join("include/" + f for f in s["files"]))}>']
    for osis, lname, abbr, testament, counts in s["books"]:
        L.append(f'  <book osisID={quoteattr(osis)} name={quoteattr(lname)} abbrev={quoteattr(abbr)} testament="{testament}" verses="{" ".join(map(str, counts))}"/>')
    if s["rules"]:
        L.append('  <mapping to="KJVA">')
        for r in s["rules"]:
            if r[0] > len(names):           # the KJVA book is one this system lacks; r[7] is this system's book
                src_book, dst_book = names[r[7] - 1], s["extra"][r[0] - len(names) - 1]
            else:
                src_book = dst_book = names[r[0] - 1]
            L.append(f'    <map from="{ref(src_book, r[1], r[2], r[3])}" to="{ref(dst_book, r[4], r[5], r[6])}"/>')
        L.append('  </mapping>')
    L.append('</versification>')
    open(os.path.join(out, s["name"] + ".xml"), "w", encoding="utf-8").write("\n".join(L) + "\n")

def main():
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    m = re.search(r"sword-(\d[\w.+~-]*)", os.path.abspath(src))
    version = m.group(1).split("+")[0] if m else "unknown version"
    systems = build(src)
    for s in systems: write_system(s, out, version)
    L = ['<?xml version="1.0" encoding="UTF-8"?>', f'<registry xmlns="{NS}" source="SWORD {version}">']
    for s in systems:
        L.append(f'  <system name="{s["name"]}" file="{s["name"]}.xml" books="{len(s["books"])}" mappingRules="{len(s["rules"])}"/>')
    # Systems the 2006 manual reserved that SWORD lacks, defined in osis/ from .v11n files.
    osis = os.path.join(out, "osis")
    if os.path.isdir(osis):
        for f in sorted(os.listdir(osis)):
            if f.endswith(".xml"):
                r = ET.parse(os.path.join(osis, f)).getroot()
                L.append(f'  <system name="{r.get("name")}" file="osis/{f}" books="{len(r.findall(Q + "book"))}" mappingRules="{len(r.findall(".//" + Q + "map"))}"/>')
    for alias, system in ALIASES:
        L.append(f'  <alias name="{alias}" system="{system}"/>')
    L.append('</registry>')
    open(os.path.join(out, "index.xml"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(f"{len(systems)} systems written to {out}")

if __name__ == "__main__":
    main()
