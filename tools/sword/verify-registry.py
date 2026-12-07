#!/usr/bin/env python3
"""Check the registry against SWORD itself.

  verify-registry.py REGISTRY_DIR SWORD_DUMP.tsv

SWORD_DUMP.tsv comes from dump-versification.cpp, compiled against libsword:
  g++ -o dump tools/sword/dump-versification.cpp $(pkg-config --cflags --libs sword) && ./dump > sword-dump.tsv

For every system it compares the books, their order and the verses in every chapter, then maps
every verse to KJVA using only the registry's rules (read as SWORD reads them) and compares the
result with what SWORD returns.
"""
import sys, os, re, collections
from xml.etree import ElementTree as ET
NS = "{https://crosswire.org/osis/versification}"

def parse_ref(r):
    a, _, b = r.partition("-")
    bk, ch, v = a.rsplit(".", 2)
    vend = int(b.rsplit(".", 1)[1]) if b else 0
    return bk, int(ch), int(v), vend

def load(path):
    root = ET.parse(path).getroot()
    books = [(b.get("osisID"), [int(x) for x in b.get("verses").split()]) for b in root.iter(NS + "book")]
    rules = [(parse_ref(m.get("from")), parse_ref(m.get("to"))) for m in root.iter(NS + "map")]
    return root.get("name"), books, rules

def to_kjva(name, books, rules, book, ch, v):
    """SWORD 1.9.0 VersificationMgr::System::translateVerse, forward direction (system -> KJVA)."""
    ve = v
    if name in ("KJV", "KJVA") or not rules: return book, ch, v, ve
    mine = [r for r in rules if r[0][0] == book]          # rules for this book, in file order
    for (sb, sc, sv, sve), (db, dc, dv, dve) in reversed(mine):
        if sc < ch: return book, ch, v, ve
        if sc == ch and sv <= v:
            if sv == v or (sve >= v and sv <= v):
                return db, dc, dv, dve
            d = max(dv, dve) - max(sv, sve)
            ve = ve + d if v < ve else v + d
            return db, dc, v + d, ve
    return book, ch, v, ve

def main(reg, dump):
    sword_books, sword_map = collections.defaultdict(list), {}
    cur = None
    for line in open(dump, encoding="utf-8", errors="replace"):
        f = line.rstrip("\n").split("\t")
        if f[0] == "SYSTEM": cur = f[1]
        elif f[0] == "BOOK": sword_books[cur].append((f[1], [int(x) for x in f[4].split()]))
        elif f[0] == "MAP": sword_map[(cur, f[1])] = (f[2], int(f[3]))
    ok = True
    for fn in sorted(os.listdir(reg)):
        if fn == "index.xml" or not fn.endswith(".xml"): continue
        name, books, rules = load(os.path.join(reg, fn))
        bad_books = books != sword_books[name]
        n = bad = 0; first = None
        for bk, verses in books:
            for c, vmax in enumerate(verses, 1):
                for v in range(1, vmax + 1):
                    n += 1
                    db, dc, dv, dve = to_kjva(name, books, rules, bk, c, v)
                    got = (f"{db}.{dc}.{dv}", dve)
                    want = sword_map.get((name, f"{bk}.{c}.{v}"))
                    # SWORD reports verse_end = verse when the result is a single verse; the registry uses 0 for that
                    if want and (got[0] != want[0] or (got[1] not in (0, dv) or want[1] not in (0, dv)) and got[1] != want[1]):
                        bad += 1; first = first or (f"{bk}.{c}.{v}", got, want)
        print(f"{name:12} books {'MATCH' if not bad_books else 'DIFFER'}  verses {n:6}  mappings to KJVA {'MATCH' if not bad else f'{bad} DIFFER, first {first}'}")
        ok &= not bad_books and not bad
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
