#!/usr/bin/env python3
"""Validate the examples in the OSIS 2.1.2 manual that are marked for checking.

    tools/manual/check-examples.py [manual/OSIS-2.1.2-User-Manual.md]

An XML code block preceded by one of these comments is checked:
  <!-- check: document -->   a whole OSIS document
  <!-- check: fragment -->   verses, wrapped in a document whose header declares the witnesses MT, Q1QIsaa and
                             Q4QIsab and whose text is Isaiah 40

Each must be valid against schema/osisCore.2.1.2.xsd and give no errors from the rule file. The examples of the
2006 manual are fragments written for 2.1.1 and are not checked.
Needs Python 3 with lxml.
"""
import os
import re
import sys

from lxml import etree

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import importlib.util

spec = importlib.util.spec_from_file_location("check_rules", os.path.join(ROOT, "tools", "check-rules.py"))
cr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cr)

WRAP = """<?xml version="1.0" encoding="UTF-8"?>
<osis xmlns="http://www.bibletechnologies.net/2003/OSIS/namespace">
  <osisText osisIDWork="Test" xml:lang="en">
    <header><work osisWork="Test"><witness ID="MT">MT</witness><witness ID="Q1QIsaa">1QIsa<hi type="super">a</hi></witness><witness ID="Q4QIsab">4QIsa<hi type="super">b</hi></witness></work></header>
    <div type="book" osisID="Isa"><chapter osisID="Isa.40">
%s
    </chapter></div>
  </osisText>
</osis>
"""


def main(argv):
    path = argv[0] if argv else os.path.join(ROOT, "manual", "OSIS-2.1.2-User-Manual.md")
    text = open(path, encoding="utf-8").read()
    schema = etree.XMLSchema(etree.parse(os.path.join(ROOT, "schema", "osisCore.2.1.2.xsd")))
    sch = cr.checker()
    blocks = re.findall(r"<!-- check: (document|fragment) -->\n```xml\n(.*?)```", text, re.S)
    if not blocks:
        print("no examples marked for checking")
        return 1
    bad = 0
    for i, (kind, code) in enumerate(blocks, 1):
        src = code if kind == "document" else WRAP % code
        line = text[: text.find(code)].count("\n") + 1
        try:
            doc = etree.fromstring(src.encode("utf-8"), etree.XMLParser(huge_tree=True)).getroottree()
        except etree.XMLSyntaxError as e:
            print(f"FAIL example {i} (line {line}): not well-formed: {e}")
            bad = 1
            continue
        if not schema.validate(doc):
            print(f"FAIL example {i} (line {line}): {schema.error_log.last_error}")
            bad = 1
            continue
        sch.validate(doc)
        errs = []
        for fa in sch.validation_report.iter(cr.SVRL + "failed-assert"):
            if (fa.get("role") or "error") == "error":
                errs.append((fa.get("id"), " ".join(fa.findtext(cr.SVRL + "text", "").split())))
        if errs:
            print(f"FAIL example {i} (line {line}): rule {errs[0][0]}: {errs[0][1]}")
            bad = 1
        else:
            print(f"ok   example {i} (line {line}, {kind})")
    return bad


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
