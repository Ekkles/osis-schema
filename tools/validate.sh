#!/usr/bin/env bash
# Validate the test suite: everything in tests/pass must validate, everything in tests/fail must not.
# Usage: tools/validate.sh [schema]   (default: schema/osisCore.2.1.2.xsd)
set -u
cd "$(dirname "$0")/.."
S=${1:-schema/osisCore.2.1.2.xsd}
# The 2.1.2 schema imports schema/xml.xsd by relative path, so it validates offline as is.
# An older schema that imports xml.xsd from w3.org gets a temporary copy pointing at the local file.
if grep -q 'http://www.w3.org/2001/xml.xsd' "$S"; then
  L=$(mktemp --suffix=.xsd -p "$(dirname "$S")"); trap 'rm -f "$L"' EXIT
  sed 's#http://www.w3.org/2001/xml.xsd#xml.xsd#' "$S" > "$L"
else L=$S; fi
bad=0
for f in tests/pass/*.xml; do [ -e "$f" ] || continue
  xmllint --noout --schema "$L" "$f" >/dev/null 2>&1 && echo "ok   pass  $f" || { echo "FAIL pass  $f"; bad=1; }; done
for f in tests/fail/*.xml; do [ -e "$f" ] || continue
  xmllint --noout --schema "$L" "$f" >/dev/null 2>&1 && { echo "FAIL fail  $f (validated, should not)"; bad=1; } || echo "ok   fail  $f"; done
# Rule tests are XSD-valid documents: the rules check what the XSD cannot.
for f in tests/rules/*/*.xml; do [ -e "$f" ] || continue
  xmllint --noout --schema "$L" "$f" >/dev/null 2>&1 && echo "ok   xsd   $f" || { echo "FAIL xsd   $f"; bad=1; }; done

# Rule file (ISO Schematron): tests/rules/pass must report no errors, tests/rules/fail/rNN-* must report rule RNN.
if python3 -c "import lxml" 2>/dev/null; then
  python3 tools/check-rules.py --tests || bad=1
else
  echo "skip rules (python3-lxml not installed)"
fi
# Versification registry: every file valid against its schema, and the rule file's list of names matches index.xml.
for f in versification/*.xml versification/osis/*.xml; do
  xmllint --noout --schema versification/osisVersification.xsd "$f" >/dev/null 2>&1 && echo "ok   v11n  $f" || { echo "FAIL v11n  $f"; bad=1; }
done
for n in $(grep -o 'system name="[^"]*"' versification/index.xml | cut -d'"' -f2); do
  grep -q "name=\"v11n\" value=\"'.* $n " rules/osisCore.2.1.2.sch || { echo "FAIL v11n  $n is missing from the rule file's list"; bad=1; }
done

# v11n.py: a good file checks clean and builds to the expected entry and header; a bad file fails;
# a .vrs file converts to the expected flat file; every registered system survives export and rebuild unchanged.
python3 tools/v11n.py check tests/v11n/example.v11n >/dev/null && echo "ok   v11n  check example.v11n" || { echo "FAIL v11n  check example.v11n"; bad=1; }
python3 tools/v11n.py check tests/v11n/bad.v11n >/dev/null && { echo "FAIL v11n  bad.v11n passed"; bad=1; } || echo "ok   v11n  bad.v11n rejected"
t=$(mktemp -d)
python3 tools/v11n.py build tests/v11n/example.v11n --namespace example -o "$t" >/dev/null
cmp -s "$t/example/x-Example.xml" tests/v11n/x-Example.expected.xml && cmp -s "$t/example/canon_user_example_x_Example.h" tests/v11n/canon_user_example_x_Example.expected.h \
  && echo "ok   v11n  build example" || { echo "FAIL v11n  build example"; bad=1; }
python3 tools/v11n.py from-vrs tests/v11n/sample.vrs --name x-Sample -o "$t/sample.v11n" >/dev/null
sed -i 's/^# converted from .*/# converted from sample.vrs/' "$t/sample.v11n"
cmp -s "$t/sample.v11n" tests/v11n/sample.expected.v11n && echo "ok   v11n  from-vrs" || { echo "FAIL v11n  from-vrs"; bad=1; }
for f in versification/*.xml; do
  n=$(basename "$f" .xml); [ "$n" = index ] && continue
  python3 tools/v11n.py export "$f" -o "$t/$n.v11n" && python3 tools/v11n.py build "$t/$n.v11n" --namespace roundtrip -o "$t" >/dev/null 2>&1
  python3 - "$f" "$t/roundtrip/$n.xml" <<'P' && echo "ok   v11n  round trip $n" || { echo "FAIL v11n  round trip $n"; bad=1; }
import sys
from xml.etree import ElementTree as ET
Q = "{https://crosswire.org/osis/versification}"
def L(p):
    r = ET.parse(p).getroot()
    return ([(b.get("osisID"), b.get("name"), b.get("testament"), b.get("verses")) for b in r.iter(Q + "book")],
            [(m.get("from"), m.get("to")) for m in r.iter(Q + "map")])
sys.exit(0 if L(sys.argv[1]) == L(sys.argv[2]) else 1)
P
done
rm -rf "$t"

# osis-fix.py: each tests/fix/<case>/ holds input.osis.xml, args and the exact expected output.
if python3 -c "import lxml" 2>/dev/null; then
  for d in tests/fix/*/; do
    out=$(mktemp -d)
    python3 tools/osis-fix.py fix "$d/input.osis.xml" -o "$out" -q $(cat "$d/args") >/dev/null
    if cmp -s "$out/input.fixed.osis.xml" "$d/expected.osis.xml"; then echo "ok   fix   $d"; else echo "FAIL fix   $d"; bad=1; fi
    rm -rf "$out"
  done
fi
# osis-sword-prep.py: every A3 test document, converted, uses no A3 markup and validates against cw-latest.
if python3 -c "import lxml" 2>/dev/null; then
  cw=$(mktemp --suffix=.xsd -p schema); sed 's#http://www.w3.org/2001/xml.xsd#xml.xsd#' schema/osisCore.2.1.1-cw-latest.xsd > "$cw"
  for f in tests/pass/a3-*.xml tests/sword/*.osis.xml; do
    for mode in note variants; do
      o=$(mktemp --suffix=.xml)
      python3 tools/osis-sword-prep.py "$f" -o "$o" --app $mode >/dev/null
      if xmllint --noout --schema "$cw" "$o" >/dev/null 2>&1 && ! grep -qE '<(supplied|gap|unclear|damage|app|lem|witness)[ />]' "$o"; then
        echo "ok   prep  $f ($mode)"; else echo "FAIL prep  $f ($mode)"; bad=1; fi
      rm -f "$o"
    done
  done
  rm -f "$cw"
fi
# Manual: the 2.1.2 manual is rebuilt from the converted 2006 manual exactly, and its marked examples are valid.
if python3 -c "import lxml" 2>/dev/null; then
  python3 tools/manual/build-manual.py --check && echo "ok   manual build" || { echo "FAIL manual build"; bad=1; }
  python3 tools/manual/check-examples.py | sed 's/^/manual /' ; [ "${PIPESTATUS[0]}" -eq 0 ] || bad=1
fi
exit $bad
