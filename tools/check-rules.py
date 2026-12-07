#!/usr/bin/env python3
"""Run the OSIS 2.1.2 rule file (ISO Schematron) over OSIS documents.

Usage:
  tools/check-rules.py FILE...            report per file: counts by rule, then the first messages
  tools/check-rules.py --tests            run tests/rules: pass/ must report no errors;
                                          fail/rNN-*.xml must report rule RNN
Exit status 1 if any file has errors (or, with --tests, any test does the wrong thing).
"""
import sys, os, re, collections
from lxml import etree, isoschematron

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCH = os.path.join(ROOT, "rules", "osisCore.2.1.2.sch")
SVRL = "{http://purl.oclc.org/dsdl/svrl}"

def checker():
    return isoschematron.Schematron(etree.parse(SCH), store_report=True)

def run(sch, path):
    doc = etree.parse(path, etree.XMLParser(huge_tree=True))
    sch.validate(doc)
    out = []
    for fa in sch.validation_report.iter(SVRL + "failed-assert"):
        text = " ".join(fa.findtext(SVRL + "text", "").split())
        out.append(((fa.get("id") or "").split("-")[0], fa.get("role") or "error", text, fa.get("location")))
    return out

def main(argv):
    sch = checker()
    if argv[:1] == ["--tests"]:
        bad = 0
        for kind in ("pass", "fail"):
            d = os.path.join(ROOT, "tests", "rules", kind)
            for f in sorted(os.listdir(d)):
                if not f.endswith(".xml"): continue
                res = run(sch, os.path.join(d, f))
                errs = [r for r in res if r[1] == "error"]
                if kind == "pass":
                    ok = not errs
                else:
                    want = "R" + str(int(re.match(r"r(\d+)", f).group(1)))
                    ok = any(r[0] == want for r in res)
                print(("ok  " if ok else "BAD ") + f"rules {kind:4} tests/rules/{kind}/{f}" + ("" if ok else f"  {res[:2]}"))
                bad |= not ok
        return 1 if bad else 0
    status = 0
    for path in argv:
        res = run(sch, path)
        counts = collections.Counter((r[0], r[1]) for r in res)
        print(f"== {path}: " + (", ".join(f"{i} {role} {n}" for (i, role), n in sorted(counts.items())) or "no findings"))
        seen = collections.Counter()
        for i, role, text, loc in res:
            seen[i] += 1
            if seen[i] <= 3: print(f"   {text}")
        if any(r[1] == "error" for r in res): status = 1
    return status

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
