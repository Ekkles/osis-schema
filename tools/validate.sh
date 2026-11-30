#!/usr/bin/env bash
# Validate the test suite: everything in tests/pass must validate, everything in tests/fail must not.
# Usage: tools/validate.sh [schema]   (default: schema/osisCore.2.1.2.xsd)
set -u
cd "$(dirname "$0")/.."
S=${1:-schema/osisCore.2.1.2.xsd}
L=$(mktemp --suffix=.xsd); trap 'rm -f "$L"' EXIT
sed "s#http://www.w3.org/2001/xml.xsd#file://$PWD/schema/xml.xsd#" "$S" > "$L"   # validate offline against schema/xml.xsd
bad=0
for f in tests/pass/*.xml; do [ -e "$f" ] || continue
  xmllint --noout --schema "$L" "$f" >/dev/null 2>&1 && echo "ok   pass  $f" || { echo "FAIL pass  $f"; bad=1; }; done
for f in tests/fail/*.xml; do [ -e "$f" ] || continue
  xmllint --noout --schema "$L" "$f" >/dev/null 2>&1 && { echo "FAIL fail  $f (validated, should not)"; bad=1; } || echo "ok   fail  $f"; done
exit $bad
