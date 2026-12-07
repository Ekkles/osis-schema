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
for f in versification/*.xml; do
  xmllint --noout --schema versification/osisVersification.xsd "$f" >/dev/null 2>&1 && echo "ok   v11n  $f" || { echo "FAIL v11n  $f"; bad=1; }
done
for n in $(grep -o 'system name="[^"]*"' versification/index.xml | cut -d'"' -f2); do
  grep -q "name=\"v11n\" value=\"'.* $n " rules/osisCore.2.1.2.sch || { echo "FAIL v11n  $n is missing from the rule file's list"; bad=1; }
done

# osis-fix.py: each tests/fix/<case>/ holds input.osis.xml, args and the exact expected output.
if python3 -c "import lxml" 2>/dev/null; then
  for d in tests/fix/*/; do
    out=$(mktemp -d)
    python3 tools/osis-fix.py fix "$d/input.osis.xml" -o "$out" -q $(cat "$d/args") >/dev/null
    if cmp -s "$out/input.fixed.osis.xml" "$d/expected.osis.xml"; then echo "ok   fix   $d"; else echo "FAIL fix   $d"; bad=1; fi
    rm -rf "$out"
  done
fi
exit $bad
