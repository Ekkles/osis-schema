#!/usr/bin/env python3
"""Find, and where it is safe, fix problems in OSIS documents before they reach a module build.

  osis-fix.py check FILE...                 list problems; exit 1 if any error remains
  osis-fix.py fix FILE... [-o DIR] [options] write fixed copies and list what changed

Every finding goes to a tab-separated log (default: <file>.osisfix.tsv beside the output):
  file  line  rule  level  element  id  action  detail
where action is "reported" (left for a person to decide) or "fixed" (changed in the copy).

Fixes are opt-in by group, and the original file is never changed:
  --dup-milestones   remove milestones that only repeat their container's osisID: a start with no end
                     (e.g. <div type="book" osisID="Gen"><div osisID="Gen" sID="gen2" type="book"/>), or a
                     start-and-end pair that both sit inside that container
  --dup-notes        make repeated osisIDs on notes unique by adding _2, _3, ... to later copies
  --empty            remove empty title, p, l, note, abbr, q, seg, hi, name, divineName, foreign,
                     transChange, catchWord, rdg, reference, item, speaker, inscription, mentioned
                     (never an element with sID/eID, never a w carrying lemma or morph, never anything
                     in the header; text after the element is kept)
  --x-prefix         prefix bare custom type values on l, lg and rdg with "x-" (OSIS 2.1.2 #7-#9)
  --schema-location URL
                     set the OSIS schemaLocation to URL
  --all              all of the above except --schema-location

What is only reported, because fixing it needs a person: start milestones with no end and ends with no
start (other than the case above), repeated osisIDs on verses, chapters and other elements, verses outside
the chapter their osisID names, and empty elements when --empty is not given.

Needs Python 3 with lxml.
"""
import argparse, collections, csv, os, re, sys
from lxml import etree

NS = "http://www.bibletechnologies.net/2003/OSIS/namespace"
XSI = "http://www.w3.org/2001/XMLSchema-instance"
Q = lambda name: f"{{{NS}}}{name}"
EMPTY_CHECK = ("note abbr q seg title w hi name divineName foreign transChange catchWord rdg reference "
               "l p item speaker inscription mentioned").split()
TYPE_ENUMS = {"l": {"refrain", "doxology", "selah", "attribution"}, "lg": {"doxology"}, "rdg": {"alternate", "variant"}}

def local(el):
    return etree.QName(el).localname if isinstance(el.tag, str) else None

def osis_elements(root):
    return [el for el in root.iter() if isinstance(el.tag, str) and el.tag.startswith("{" + NS + "}")]

class Log:
    def __init__(self, path):
        self.rows, self.path = [], path
    def add(self, el, rule, level, action, detail, name=None):
        self.rows.append([self.path, getattr(el, "sourceline", "") or "", rule, level,
                          name or (local(el) if el is not None else ""),
                          (el.get("osisID") or el.get("sID") or el.get("eID") or "") if el is not None else "",
                          action, detail])

def is_empty(el):
    return len(el) == 0 and not (el.text or "").strip()

def remove_keep_tail(el):
    """Remove el but keep the text that follows it."""
    parent, tail = el.getparent(), el.tail
    if tail:
        prev = el.getprevious()
        if prev is not None:
            prev.tail = (prev.tail or "") + tail
        else:
            parent.text = (parent.text or "") + tail
    parent.remove(el)

def first_id(el):
    v = (el.get("osisID") or "").split()
    if not v: return ""
    t = v[0]
    return t.split(":", 1)[1] if ":" in t else t

def analyse_and_fix(tree, log, opts):
    root = tree.getroot()
    els = osis_elements(root)

    # --- milestones (R1) and start milestones that repeat their container (R3) ---
    starts, ends = collections.defaultdict(list), collections.defaultdict(list)
    for el in els:
        if el.get("sID") is not None: starts[(local(el), el.get("sID"))].append(el)
        if el.get("eID") is not None: ends[(local(el), el.get("eID"))].append(el)
    for key, group in list(starts.items()):
        el = group[0]
        parent = el.getparent()
        same_as_container = (parent is not None and local(parent) == local(el) and el.get("osisID")
                             and parent.get("osisID") == el.get("osisID") and parent.get("sID") is None
                             and is_empty(el) and len(group) == 1)
        if same_as_container and key not in ends:
            if opts.dup_milestones:
                remove_keep_tail(el)
                log.add(el, "R1/R3", "error", "fixed", f"removed start milestone that repeats its container's osisID {el.get('osisID')!r} and has no end")
            else:
                log.add(el, "R1/R3", "error", "reported", f"start milestone repeats its container's osisID {el.get('osisID')!r} and has no end (fix: --dup-milestones)")
            continue
        if same_as_container and len(ends[key]) == 1 and is_empty(ends[key][0]) and parent in ends[key][0].iterancestors():
            if opts.dup_milestones:
                end_el = ends[key][0]
                remove_keep_tail(end_el); remove_keep_tail(el)
                log.add(el, "R3", "error", "fixed", f"removed milestone pair inside a container with the same osisID {el.get('osisID')!r} (end at line {end_el.sourceline})")
            else:
                log.add(el, "R3", "error", "reported", f"milestone pair repeats its container's osisID {el.get('osisID')!r} (fix: --dup-milestones)")
            del ends[key]; starts[key] = []
            continue
        if key not in ends:
            log.add(el, "R1", "error", "reported", f"start milestone sID={key[1]!r} has no matching eID")
        if len(group) > 1:
            for dup in group[1:]:
                log.add(dup, "R1", "error", "reported", f"sID={key[1]!r} is used more than once")
    for key, el_list in ends.items():
        if not starts.get(key):
            log.add(el_list[0], "R1", "error", "reported", f"end milestone eID={key[1]!r} has no matching sID")

    # --- duplicate osisIDs (R3) ---
    els = osis_elements(root)
    seen = collections.defaultdict(list)
    for el in els:
        if el.get("osisID") and el.get("eID") is None:
            seen[" ".join(el.get("osisID").split())].append(el)
    for value, group in seen.items():
        if len(group) < 2: continue
        if all(local(e) == "note" for e in group) and opts.dup_notes:
            taken = set(seen)
            for n, e in enumerate(group[1:], start=2):
                new = f"{value}_{n}"
                while new in taken: n += 1; new = f"{value}_{n}"
                taken.add(new); e.set("osisID", new)
                log.add(e, "R3", "error", "fixed", f"note osisID {value!r} repeated; renamed this copy to {new!r}")
        else:
            hint = " (fix: --dup-notes)" if all(local(e) == "note" for e in group) else ""
            for e in group[1:]:
                log.add(e, "R3", "error", "reported", f"osisID {value!r} also used at line {group[0].sourceline}{hint}")

    # --- verses outside their chapter (R6), container chapters only ---
    for el in osis_elements(root):
        if local(el) == "verse" and el.get("osisID") and el.get("eID") is None:
            ch = next((a for a in el.iterancestors() if local(a) == "chapter" and a.get("osisID") and a.get("sID") is None and a.get("eID") is None), None)
            if ch is not None and not first_id(el).startswith(first_id(ch) + "."):
                log.add(el, "R6", "error", "reported", f"verse {first_id(el)!r} is inside chapter {first_id(ch)!r}")

    # --- empty elements (R7) ---
    for el in list(osis_elements(root)):
        name = local(el)
        if name not in EMPTY_CHECK or not is_empty(el): continue
        if el.get("sID") is not None or el.get("eID") is not None: continue
        if name == "w" and (el.get("lemma") or el.get("morph")): continue
        in_header = any(local(a) == "header" for a in el.iterancestors())
        if opts.empty and name != "w" and not in_header:
            log.add(el, "R7", "error", "fixed", f"removed empty <{name}>")
            remove_keep_tail(el)
        else:
            hint = "" if name == "w" else (" (in the header: the schema may require it, so fill it in by hand)" if in_header else " (fix: --empty)")
            log.add(el, "R7", "error", "reported", f"empty <{name}>" + hint)

    # --- bare custom type values (2.1.2 #7-#9) ---
    for el in osis_elements(root):
        name = local(el)
        if name in TYPE_ENUMS:
            t = el.get("type")
            if t and not t.startswith("x-") and t not in TYPE_ENUMS[name]:
                if opts.x_prefix:
                    el.set("type", "x-" + t)
                    log.add(el, "#7-#9", "error", "fixed", f"type {t!r} changed to 'x-{t}'")
                else:
                    log.add(el, "#7-#9", "error", "reported", f"type {t!r} is not a listed value and lacks the x- prefix (fix: --x-prefix)")

    # --- schemaLocation ---
    sl = root.get(f"{{{XSI}}}schemaLocation")
    dead = re.compile(r"https?://(www\.)?bib\w*techn\w*\.(net|org)/(?!2003/OSIS/namespace)")  # the closed BTG site, any spelling
    if sl and dead.search(sl):
        if opts.schema_location:
            root.set(f"{{{XSI}}}schemaLocation", f"{NS} {opts.schema_location}")
            log.add(root, "URL", "warning", "fixed", f"schemaLocation {sl!r} replaced", name="osis")
        else:
            log.add(root, "URL", "warning", "reported", f"schemaLocation points at a dead or misspelled address: {sl!r} (fix: --schema-location URL)", name="osis")
    elif opts.schema_location and sl != f"{NS} {opts.schema_location}":
        root.set(f"{{{XSI}}}schemaLocation", f"{NS} {opts.schema_location}")
        log.add(root, "URL", "warning", "fixed", f"schemaLocation set to {opts.schema_location!r}", name="osis")

def write_preserving(src_path, tree, out):
    """Write the tree back keeping the original's bytes outside the root element (byte-order mark,
    XML declaration, comments, blank lines, trailing newline) and its line endings."""
    raw = open(src_path, "rb").read()
    root = tree.getroot()
    name = root.prefix + ":" + etree.QName(root).localname if root.prefix else etree.QName(root).localname
    m = re.search(rb"<" + re.escape(name.encode()) + rb"[\s>/]", raw)
    prolog = raw[:m.start()] if m else b""
    end = raw.rfind(b"</" + name.encode())
    epilogue = raw[raw.index(b">", end) + 1:] if end != -1 else b""
    body = etree.tostring(root, encoding="UTF-8", with_tail=False)
    if raw.count(b"\r\n") > raw.count(b"\n") // 2:          # the file uses Windows line endings
        body = body.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    with open(out, "wb") as f:
        f.write(prolog + body + epilogue)

SCHEMA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "schema", "osisCore.2.1.2.xsd")
_schema = None
def xsd_regression(src, out):
    """Safety net: if the repository's schema is present, the fixed copy must not have more XSD errors than the original."""
    global _schema
    if not os.path.exists(SCHEMA): return None
    if _schema is None: _schema = etree.XMLSchema(etree.parse(SCHEMA))
    p = etree.XMLParser(huge_tree=True)
    _schema.validate(etree.parse(src, p)); before = len(_schema.error_log)
    _schema.validate(etree.parse(out, p)); after = [str(e) for e in _schema.error_log]
    if len(after) > before:
        return f"the fixed copy has {len(after)} schema errors against osisCore.2.1.2.xsd, the original {before}; check it before use. First: {after[0][:200]}"
    return None

def write_log(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["file", "line", "rule", "level", "element", "id", "action", "detail"])
        w.writerows(rows)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["check", "fix"])
    ap.add_argument("files", nargs="+")
    ap.add_argument("-o", "--out-dir", help="where fixed copies and logs go (default: beside each file)")
    ap.add_argument("--log", help="one log file for all inputs instead of one per file")
    ap.add_argument("--dup-milestones", action="store_true")
    ap.add_argument("--dup-notes", action="store_true")
    ap.add_argument("--empty", action="store_true")
    ap.add_argument("--x-prefix", action="store_true")
    ap.add_argument("--schema-location")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("-q", "--quiet", action="store_true", help="print only the summary line per file")
    opts = ap.parse_args()
    if opts.mode == "check":
        opts.dup_milestones = opts.dup_notes = opts.empty = opts.x_prefix = False; opts.schema_location = None
    elif opts.all:
        opts.dup_milestones = opts.dup_notes = opts.empty = opts.x_prefix = True

    all_rows, status = [], 0
    for path in opts.files:
        log = Log(path)
        try:
            tree = etree.parse(path, etree.XMLParser(huge_tree=True, remove_blank_text=False))
        except etree.XMLSyntaxError as e:
            log.rows.append([path, e.lineno or "", "XML", "error", "", "", "reported", f"not well-formed: {e.msg}"])
            tree = None
        if tree is not None:
            analyse_and_fix(tree, log, opts)
        base = os.path.basename(path)
        outdir = opts.out_dir or os.path.dirname(os.path.abspath(path))
        if opts.mode == "fix" and tree is not None:
            os.makedirs(outdir, exist_ok=True)
            stem = base[:-len(".osis.xml")] if base.endswith(".osis.xml") else os.path.splitext(base)[0]
            out = os.path.join(outdir, stem + ".fixed.osis.xml")
            if os.path.abspath(out) == os.path.abspath(path):
                sys.exit("refusing to overwrite the input file")
            write_preserving(path, tree, out)
            worse = xsd_regression(path, out)
            if worse:
                log.rows.append([path, "", "XSD", "error", "", "", "reported", worse])
        if not opts.log:
            os.makedirs(outdir, exist_ok=True)
            write_log(log.rows, os.path.join(outdir, base + ".osisfix.tsv"))
        all_rows += log.rows
        c = collections.Counter((r[6], r[3]) for r in log.rows)
        left = c[("reported", "error")]
        print(f"{path}: {c[('fixed','error')] + c[('fixed','warning')]} fixed, {left} errors and {c[('reported','warning')]} warnings left")
        if not opts.quiet:
            shown = collections.Counter()
            for r in log.rows:
                shown[r[2]] += 1
                if shown[r[2]] <= 3: print(f"  line {r[1]}: {r[2]} {r[6]}: {r[7]}")
        status |= left > 0
    if opts.log:
        write_log(all_rows, opts.log)
    return 1 if status else 0

if __name__ == "__main__":
    sys.exit(main())
