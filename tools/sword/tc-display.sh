#!/usr/bin/env bash
# Show how SWORD stores and displays the A3 textual-criticism elements.
# Builds a module from tests/sword/tc-display.osis.xml with osis2mod, then renders it through SWORD's filters.
#   tools/sword/tc-display.sh                  the document as it is
#   tools/sword/tc-display.sh --prep [OPTS]    after tools/osis-sword-prep.py OPTS (the interim conversion)
# Needs osis2mod and libsword-dev (with pkg-config). Prints the results; it does not pass or fail
# (tools/sword/check-sword-prep.sh does).
set -eu
cd "$(dirname "$0")/../.."
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
src=tests/sword/tc-display.osis.xml
if [ "${1:-}" = "--prep" ]; then
  shift
  python3 tools/osis-sword-prep.py "$src" -o "$t/prepared.osis.xml" "$@" >/dev/null
  src="$t/prepared.osis.xml"
fi
mkdir -p "$t/mod/modules/texts/ztext/tctest" "$t/mod/mods.d"
osis2mod "$t/mod/modules/texts/ztext/tctest" "$src" -z -v KJV > "$t/osis2mod.log" 2>&1
cat > "$t/mod/mods.d/tctest.conf" <<CONF
[TCTest]
DataPath=./modules/texts/ztext/tctest/
ModDrv=zText
Encoding=UTF-8
BlockType=BOOK
CompressType=ZIP
SourceType=OSIS
Lang=en
Versification=KJV
GlobalOptionFilter=OSISVariants
Description=Textual criticism display test
CONF
g++ -o "$t/tc-render" tools/sword/tc-render.cpp $(pkg-config --cflags --libs sword)
echo "SWORD $(pkg-config --modversion sword)"
"$t/tc-render" "$t/mod"
