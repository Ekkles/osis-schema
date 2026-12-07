#!/usr/bin/env python3
"""Define a versification system in a flat text file, check it, and turn it into an OSIS registry
entry and a SWORD canon header.

  v11n.py check  FILE.v11n                       check the file; exit 1 on errors
  v11n.py build  FILE.v11n --namespace NS [-o DIR]
                 write DIR/NS/<name>.xml (registry entry) and DIR/NS/canon_user_<NS>_<name>.h (SWORD header)
                 DIR defaults to versification/contrib
  v11n.py from-vrs FILE.vrs --name x-NAME [-o OUT.v11n]
                 convert a Paratext .vrs file (books and verse counts; see the note on mappings below)
  v11n.py export REGISTRY.xml [-o OUT.v11n]      write a registered system back as a flat file

The flat file (.v11n), one item per line, # starts a comment:

  # name: x-DSS          required; a contributed system's name starts with x-
  # base: KJVA           optional; the only base supported is KJVA
  [OT]                   optional section lines; without them New Testament books are recognised by name
  Gen: 31 25 24 26 32    one line per book, in order: OSIS book name, then the verses in each chapter
  Ps [Psalms]: 6 12 8    an optional long name goes in square brackets
  1QS [Community Rule]: 26 25 26 26 25 27 25 26 26 25 22
  Num.13.1 = Num.12.16   optional mapping lines: this system's verse = the KJVA verse(s)
  Lev.14.55 = Lev.14.55-56

Without [OT]/[NT] lines, books are Old Testament unless they are New Testament books by OSIS name,
and New Testament books must come after all others. Verse 0 is a psalm title. Mapping lines are read as SWORD reads its own rules: a verse with no rule
in its chapter keeps its number; later verses in a chapter follow the last rule before them,
shifted by the same amount (see versification/README.md).

A .vrs file's mapping lines map to Paratext's "Original" versification, not KJVA, so from-vrs
keeps them as comments for a person to rewrite against KJVA.
"""
import argparse, os, re, sys
from xml.etree import ElementTree as ET
from xml.sax.saxutils import quoteattr

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(HERE, "versification")
NS = "https://crosswire.org/osis/versification"
Q = "{" + NS + "}"
NT_BOOKS = ("Matt Mark Luke John Acts Rom 1Cor 2Cor Gal Eph Phil Col 1Thess 2Thess 1Tim 2Tim Titus Phlm "
            "Heb Jas 1Pet 2Pet 1John 2John 3John Jude Rev EpLao").split()
# Paratext/USFM book codes -> OSIS book names.
USFM = dict(x.split("=") for x in (
    "GEN=Gen EXO=Exod LEV=Lev NUM=Num DEU=Deut JOS=Josh JDG=Judg RUT=Ruth 1SA=1Sam 2SA=2Sam 1KI=1Kgs 2KI=2Kgs "
    "1CH=1Chr 2CH=2Chr EZR=Ezra NEH=Neh EST=Esth JOB=Job PSA=Ps PRO=Prov ECC=Eccl SNG=Song ISA=Isa JER=Jer "
    "LAM=Lam EZK=Ezek DAN=Dan HOS=Hos JOL=Joel AMO=Amos OBA=Obad JON=Jonah MIC=Mic NAM=Nah HAB=Hab ZEP=Zeph "
    "HAG=Hag ZEC=Zech MAL=Mal MAT=Matt MRK=Mark LUK=Luke JHN=John ACT=Acts ROM=Rom 1CO=1Cor 2CO=2Cor GAL=Gal "
    "EPH=Eph PHP=Phil COL=Col 1TH=1Thess 2TH=2Thess 1TI=1Tim 2TI=2Tim TIT=Titus PHM=Phlm HEB=Heb JAS=Jas "
    "1PE=1Pet 2PE=2Pet 1JN=1John 2JN=2John 3JN=3John JUD=Jude REV=Rev TOB=Tob JDT=Jdt ESG=EsthGr WIS=Wis "
    "SIR=Sir BAR=Bar LJE=EpJer S3Y=SgThree SUS=Sus BEL=Bel 1MA=1Macc 2MA=2Macc 3MA=3Macc 4MA=4Macc 1ES=1Esd "
    "2ES=2Esd MAN=PrMan PS2=AddPs ODA=Odes PSS=PssSol ENO=1En LAO=EpLao").split())

class Problems:
    def __init__(self): self.errors, self.warnings = [], []
    def err(self, line, msg): self.errors.append(f"line {line}: {msg}" if line else msg)
    def warn(self, line, msg): self.warnings.append(f"line {line}: {msg}" if line else msg)

def load_registry(name):
    root = ET.parse(os.path.join(REG, name + ".xml")).getroot()
    books = [(b.get("osisID"), b.get("name"), b.get("abbrev"), b.get("testament"), [int(x) for x in b.get("verses").split()])
             for b in root.iter(Q + "book")]
    maps = [(m.get("from"), m.get("to")) for m in root.iter(Q + "map")]
    return root.get("name"), books, maps

def known_books():
    names = {}
    for f in os.listdir(REG):
        if f.endswith(".xml") and f != "index.xml":
            for b in ET.parse(os.path.join(REG, f)).getroot().iter(Q + "book"):
                names.setdefault(b.get("osisID"), b.get("name"))
    return names

REF = re.compile(r"^([\w]+)\.(\d+)\.(\d+)(?:-(?:([\w]+)\.(\d+)\.)?(\d+))?$")
def parse_ref(s):
    """Book.c.v, Book.c.v-v2 or Book.c.v-Book.c.v2 -> (book, chapter, verse, verse_end or 0)."""
    m = REF.match(s.strip())
    if not m: return None
    b, c, v, b2, c2, v2 = m.groups()
    if (b2 and b2 != b) or (c2 and int(c2) != int(c)): return "span"
    return b, int(c), int(v), int(v2) if v2 else 0

def parse_flat(path, P):
    meta, books, maps = {}, [], []
    for n, raw in enumerate(open(path, encoding="utf-8"), 1):
        line = raw.strip()
        if not line: continue
        if line.startswith("#"):
            m = re.match(r"#\s*(name|base)\s*:\s*(\S+)", line)
            if m: meta[m.group(1)] = (m.group(2), n)
            continue
        if line in ("[OT]", "[NT]"):
            meta["testament"] = (line[1:3], n); meta["markers"] = True; continue
        if "=" in line:
            a, b = (x.strip() for x in line.split("=", 1))
            maps.append((a, b, n)); continue
        m = re.match(r"^([\w]+)\s*(?:\[([^\]]*)\])?\s*:\s*([\d\s]+)$", line)
        if not m:
            P.err(n, f"cannot read {line!r}: expected 'Book: 31 25 ...' or 'Book.c.v = Book.c.v'"); continue
        books.append((m.group(1), (m.group(2) or "").strip(), [int(x) for x in m.group(3).split()], n, meta.get("testament", (None,))[0]))
    return meta, books, maps

def check(path, P):
    meta, books, maps = parse_flat(path, P)
    name = meta.get("name", (None, 0))[0]
    if not name: P.err(0, "missing '# name: x-NAME'")
    elif not re.fullmatch(r"[\w-]+", name): P.err(meta["name"][1], f"name {name!r} may hold only letters, digits, _ and -")
    elif not name.startswith("x-"): P.warn(meta["name"][1], f"name {name!r} does not start with x-; contributed systems should, so they cannot collide with registered ones")
    base = meta.get("base", ("KJVA", 0))[0]
    if base != "KJVA": P.err(meta["base"][1], f"base {base!r}: only KJVA is supported")
    if not books: P.err(0, "no books")
    known = known_books()
    seen, out_books = {}, []
    markers = meta.get("markers")
    for b, lname, counts, n, testament in books:
        if b in seen: P.err(n, f"book {b} is listed twice (first at line {seen[b]})"); continue
        seen[b] = n
        if b not in known: P.warn(n, f"{b} is not a book in the manual or the registry; check the spelling, or use it as a new book name")
        if not lname and b not in known: P.err(n, f"{b} needs a long name: {b} [Name]: ...")
        if any(c == 0 for c in counts): P.err(n, f"{b}: a chapter has 0 verses")
        if markers and not testament: P.err(n, f"{b} comes before the first [OT] or [NT] line")
        out_books.append((b, lname or known.get(b, b), b, testament if markers else ("NT" if b in NT_BOOKS else "OT"), counts))
    ot = [x for x in out_books if x[3] == "OT"]; nt = [x for x in out_books if x[3] == "NT"]
    if out_books != ot + nt: P.err(0, "New Testament books must come after all other books (or mark the sections with [OT] and [NT] lines)")
    _, kb, _ = load_registry("KJVA")
    kjva = {b[0]: b[4] for b in kb}
    mine = {b[0]: b[4] for b in out_books}
    order = {b[0]: i for i, b in enumerate(out_books)}
    rules = []
    for a, b, n in maps:
        s, t = parse_ref(a), parse_ref(b)
        if s in (None, "span") or t in (None, "span"):
            P.err(n, f"cannot read mapping {a} = {b}: use Book.c.v or Book.c.v-v2 on each side, within one chapter"); continue
        sb, sc, sv, sve = s; tb, tc, tv, tve = t
        if sb not in mine: P.err(n, f"{a}: {sb} is not a book of this system"); continue
        if not (1 <= sc <= len(mine[sb])): P.err(n, f"{a}: {sb} has no chapter {sc}"); continue
        if max(sv, sve) > mine[sb][sc - 1]: P.warn(n, f"{a} runs past the last verse of {sb} {sc} ({mine[sb][sc - 1]})")
        if tb != sb and tb in mine:
            P.err(n, f"{a} = {b}: mapping into another book is only possible when this system lacks {tb}"); continue
        if tb not in kjva: P.warn(n, f"{b}: KJVA has no book {tb}")
        elif not (1 <= tc <= len(kjva[tb])): P.warn(n, f"{b}: KJVA {tb} has no chapter {tc}")
        elif max(tv, tve) > kjva[tb][tc - 1]: P.warn(n, f"{b} runs past the last verse of KJVA {tb} {tc} ({kjva[tb][tc - 1]})")
        if sve and sve < sv or tve and tve < tv: P.err(n, "a range must run forwards"); continue
        rules.append(((order[sb], sc, sv), (sb, sc, sv, sve), (tb, tc, tv, tve), n))
    keys = [r[0] for r in rules]
    if keys != sorted(keys):
        P.warn(0, "mapping lines are not in book, chapter, verse order; SWORD reads the rules for a chapter from the last one back, so check the result")
    for i in range(1, len(rules)):
        if rules[i][0] in [r[0] for r in rules[:i]]:
            P.warn(rules[i][3], f"another mapping line already starts at {rules[i][1][0]}.{rules[i][1][1]}.{rules[i][1][2]}; SWORD uses the later one")
    return name, out_books, [(r[1], r[2]) for r in rules]

def ref(b, c, v, ve): return f"{b}.{c}.{v}" if ve <= v else f"{b}.{c}.{v}-{b}.{c}.{ve}"

def registry_xml(name, books, rules, source):
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         f'<versification xmlns="{NS}" name={quoteattr(name)} base="KJVA"', f'               source={quoteattr(source)}>']
    for osis, lname, abbr, t, counts in books:
        L.append(f'  <book osisID={quoteattr(osis)} name={quoteattr(lname)} abbrev={quoteattr(abbr)} testament="{t}" verses="{" ".join(map(str, counts))}"/>')
    if rules:
        L.append('  <mapping to="KJVA">')
        for s, t in rules: L.append(f'    <map from="{ref(*s)}" to="{ref(*t)}"/>')
        L.append('  </mapping>')
    L.append('</versification>')
    return "\n".join(L) + "\n"

def c_ident(s): return re.sub(r"\W", "_", s)

def sword_header(name, ns, books, rules):
    """The same system in SWORD's canon_*.h form, for registerVersificationSystem()."""
    ident = c_ident(f"user_{ns}_{name}")
    guard = "CANON_" + ident.upper() + "_H"
    def sbooks(lst):
        return "\n".join(f'  {{"{lname}", "{osis}", "{abbr}", {len(c)}}},' for osis, lname, abbr, _, c in lst) + '\n  {"", "", "", 0}'
    ot = [b for b in books if b[3] == "OT"]; nt = [b for b in books if b[3] == "NT"]
    order = {b[0]: i + 1 for i, b in enumerate(books)}
    extra = []
    for s, t in rules:
        if t[0] != s[0] and t[0] not in extra: extra.append(t[0])
    m = []
    for e in extra: m.append(", ".join(f"'{ch}'" for ch in e) + ", 0,")
    m.append("0,")
    for s, t in rules:
        if t[0] == s[0]:
            m.append(f"{order[s[0]]}, {s[1]}, {s[2]}, {s[3]}, {t[1]}, {t[2]}, {t[3]},")
        else:
            m.append(f"{len(books) + extra.index(t[0]) + 1}, {s[1]}, {s[2]}, {s[3]}, {t[1]}, {t[2]}, {t[3]}, {order[s[0]]},")
    m.append("0")
    vm = ",\n  ".join(" ".join(f"{v}," for v in c).rstrip(",") for _, _, _, _, c in books)
    return f"""/******************************************************************************
 * canon_{ident}.h - Versification data for the {name} system
 *
 * Generated by OSIS tools/v11n.py from a .v11n file. Register it with:
 *   VersificationMgr::getSystemVersificationMgr()->registerVersificationSystem("{name}",
 *       otbooks_{ident}, ntbooks_{ident}, vm_{ident}, {"mappings_" + ident if rules else "NULL"});
 */
#ifndef {guard}
#define {guard}

SWORD_NAMESPACE_START

struct sbook otbooks_{ident}[] = {{
{sbooks(ot)}
}};

struct sbook ntbooks_{ident}[] = {{
{sbooks(nt)}
}};

int vm_{ident}[] = {{
  {vm}
}};
""" + (f"""
unsigned char mappings_{ident}[] = {{
    {chr(10).join("    " + x for x in m).strip()}
}};
""" if rules else "") + """
SWORD_NAMESPACE_END

#endif
"""

def report(P):
    for w in P.warnings: print("warning:", w)
    for e in P.errors: print("error:", e)

def cmd_check(a):
    P = Problems(); name, books, rules = check(a.file, P); report(P)
    print(f"{a.file}: {name}, {len(books)} books, {sum(len(b[4]) for b in books)} chapters, {sum(sum(b[4]) for b in books)} verses, {len(rules)} mapping rules; {len(P.errors)} errors, {len(P.warnings)} warnings")
    return 1 if P.errors else 0

def cmd_build(a):
    P = Problems(); name, books, rules = check(a.file, P); report(P)
    if P.errors:
        print(f"{a.file}: {len(P.errors)} errors; nothing written"); return 1
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", a.namespace): sys.exit("namespace: lower-case letters, digits and -")
    out = os.path.join(a.out_dir or os.path.join(REG, "contrib"), a.namespace); os.makedirs(out, exist_ok=True)
    x = os.path.join(out, name + ".xml"); h = os.path.join(out, f"canon_{c_ident('user_' + a.namespace + '_' + name)}.h")
    open(x, "w", encoding="utf-8").write(registry_xml(name, books, rules, f"{a.namespace}: {os.path.basename(a.file)}"))
    open(h, "w", encoding="utf-8").write(sword_header(name, a.namespace, books, rules))
    print(f"wrote {x}\nwrote {h}"); return 0

def cmd_export(a):
    name, books, maps = load_registry(os.path.splitext(os.path.basename(a.file))[0]) if os.path.dirname(os.path.abspath(a.file)) == REG else _load(a.file)
    L = [f"# name: {name}", "# base: KJVA"]
    cur = None
    for osis, lname, abbr, t, counts in books:
        if t != cur: L.append(f"[{t}]"); cur = t
        L.append(f"{osis} [{lname}]: {' '.join(map(str, counts))}")
    for f, t in maps:
        L.append(f"{f} = {t}")
    text = "\n".join(L) + "\n"
    if a.output: open(a.output, "w", encoding="utf-8").write(text)
    else: sys.stdout.write(text)
    return 0

def _load(path):
    root = ET.parse(path).getroot()
    books = [(b.get("osisID"), b.get("name"), b.get("abbrev"), b.get("testament"), [int(x) for x in b.get("verses").split()]) for b in root.iter(Q + "book")]
    return root.get("name"), books, [(m.get("from"), m.get("to")) for m in root.iter(Q + "map")]

def cmd_from_vrs(a):
    L = [f"# name: {a.name}", "# base: KJVA", f"# converted from {os.path.basename(a.file)}"]
    pending, unknown, nbooks = [], [], 0
    for raw in open(a.file, encoding="utf-8-sig"):
        line = raw.split("#")[0].strip()
        if not line: continue
        if "=" in line:
            pending.append(line); continue
        parts = line.split()
        code, chapters = parts[0], parts[1:]
        if code not in USFM:
            unknown.append(code); L.append(f"# unknown book code {code}: {line}"); continue
        counts = []
        for p in chapters:
            c, v = p.split(":"); counts.append(int(v))
            if int(c) != len(counts): sys.exit(f"{code}: chapters out of order at {p}")
        L.append(f"{USFM[code]}: {' '.join(map(str, counts))}"); nbooks += 1
    if pending:
        L.append("# The .vrs mapping lines below map to Paratext's Original versification, not KJVA.")
        L.append("# Rewrite each as 'Book.c.v = Book.c.v' against KJVA, then remove the leading #.")
        L += ["# " + p for p in pending]
    text = "\n".join(L) + "\n"
    out = a.output or os.path.splitext(a.file)[0] + ".v11n"
    open(out, "w", encoding="utf-8").write(text)
    print(f"wrote {out}: {nbooks} books, {len(pending)} mapping lines kept as comments" + (f", unknown codes: {' '.join(unknown)}" if unknown else ""))
    return 0

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check"); c.add_argument("file")
    b = sub.add_parser("build"); b.add_argument("file"); b.add_argument("--namespace", required=True); b.add_argument("-o", "--out-dir")
    v = sub.add_parser("from-vrs"); v.add_argument("file"); v.add_argument("--name", required=True); v.add_argument("-o", "--output")
    e = sub.add_parser("export"); e.add_argument("file"); e.add_argument("-o", "--output")
    a = ap.parse_args()
    return {"check": cmd_check, "build": cmd_build, "from-vrs": cmd_from_vrs, "export": cmd_export}[a.cmd](a)

if __name__ == "__main__":
    sys.exit(main())
