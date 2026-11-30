#!/usr/bin/env python3
"""Survey OSIS files: XSD validity against cw-latest plus the extra checks
behind proposed 2.1.2 fixes (#7-#11, E1-E4, R1, R3). One JSON per file."""
import sys, os, re, json, time, collections
from lxml import etree
NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"
schema_path, corpus_root, outdir = sys.argv[1:4]; files = sys.argv[4:]
schema = etree.XMLSchema(etree.parse(schema_path))
# enumerated values (minus xs:string escape hatch) for l, lg, rdg types
sx = etree.parse(schema_path); XS="{http://www.w3.org/2001/XMLSchema}"
def enum(name):
    st = sx.find(f".//{XS}simpleType[@name='{name}']")
    return set() if st is None else {e.get("value") for e in st.iter(f"{XS}enumeration")}
ENUMS = {"l": enum("osisLine"), "lg": enum("osisLineGroup"), "rdg": enum("osisRdg")}
EMPTY_CHECK = "note abbr q seg title w hi name divineName foreign transChange catchWord rdg reference l p item speaker inscription mentioned".split()
badref = re.compile(r"(^|[:\s\-])\.|\.\.|\.($|[\s\-@!])")
deadline = time.time() + 150
for f in files:
    out = os.path.join(outdir, f.strip("./").replace("/", "__") + ".json")
    if os.path.exists(out): continue
    if time.time() > deadline: print("TIMEUP"); break
    r = {"file": f}
    try:
        doc = etree.parse(os.path.join(corpus_root, f), etree.XMLParser(huge_tree=True))
    except Exception as e:
        r["parse_error"] = str(e)[:300]; json.dump(r, open(out, "w")); continue
    root = doc.getroot()
    r["schemaLocation"] = root.get("{http://www.w3.org/2001/XMLSchema-instance}schemaLocation")
    r["valid"] = schema.validate(doc)
    errs = collections.Counter(); ex = {}
    for e in schema.error_log:
        k = re.sub(r"'[^']*'", "'…'", e.message)[:200]; errs[k] += 1; ex.setdefault(k, f"line {e.line}: {e.message[:200]}")
    r["xsd_errors"] = [{"msg": k, "n": n, "example": ex[k]} for k, n in errs.most_common(25)]
    r["xsd_error_total"] = sum(errs.values())
    r["E1_empty_osis"] = root.tag == NS+"osis" and len(root) == 0
    bad_types = {k: collections.Counter() for k in ENUMS}
    empty = collections.Counter(); badrefs = collections.Counter(); e4 = 0
    sids = collections.defaultdict(list); eids = collections.defaultdict(list); ids = collections.Counter()
    for el in root.iter():
        if not isinstance(el.tag, str) or not el.tag.startswith(NS): continue
        t = el.tag[len(NS):]
        if t in ENUMS:
            v = el.get("type")
            if v and not v.startswith("x-") and v not in ENUMS[t]: bad_types[t][v] += 1
        ms = el.get("sID") or el.get("eID")
        if t in EMPTY_CHECK and not ms and len(el) == 0 and not (el.text or "").strip(): empty[t] += 1
        for a in ("osisRef",):
            v = el.get(a)
            if v and badref.search(v): badrefs[v] += 1
        if t == "chapter" and not ms and el.getparent() is not None and el.getparent().tag in (NS+"l", NS+"lg", NS+"list"): e4 += 1
        if el.get("sID"): sids[(t, el.get("sID"))].append(el.sourceline)
        if el.get("eID"): eids[(t, el.get("eID"))].append(el.sourceline)
        if el.get("osisID") and not ms:
            for tok in el.get("osisID").split(): ids[tok] += 1
    r["type_not_enumerated_no_x"] = {k: dict(c.most_common(15)) for k, c in bad_types.items() if c}
    r["type_not_enumerated_no_x_total"] = {k: sum(c.values()) for k, c in bad_types.items() if c}
    r["R7_empty_elements"] = dict(empty)
    r["E2_bad_osisRef"] = {"total": sum(badrefs.values()), "examples": list(badrefs)[:8]}
    r["E4_chapter_in_l_lg_list"] = e4
    unpaired = [k for k in sids if k not in eids]; orphan = [k for k in eids if k not in sids]
    dup = [k for k, v in sids.items() if len(v) > 1]
    r["R1_milestones"] = {"sID": len(sids), "unmatched_sID": len(unpaired), "unmatched_eID": len(orphan), "reused_sID": len(dup),
                          "examples": [f"{t} sID={i} line {sids[(t,i)][0]}" for t, i in unpaired[:5]] + [f"{t} eID={i} line {eids[(t,i)][0]}" for t, i in orphan[:5]]}
    d = [k for k, n in ids.items() if n > 1]
    r["R3_duplicate_osisID"] = {"total": len(d), "examples": d[:8]}
    json.dump(r, open(out, "w"), ensure_ascii=False, indent=1)
    print("done", f, r["valid"], r["xsd_error_total"])
