#!/usr/bin/env bash
# Check, in SWORD itself, that tools/osis-sword-prep.py output displays as the manual's section 20.5 asks:
# supplied text in brackets, gaps shown, readings never run together.
# Needs osis2mod, libsword-dev, g++, pkg-config and python3-lxml.
set -u
cd "$(dirname "$0")/../.."
bad=0
want() { if grep -qF -- "$2" <<<"$1"; then echo "ok   sword  $3"; else echo "FAIL sword  $3"; bad=1; fi; }
never() { if grep -qF -- "$2" <<<"$1"; then echo "FAIL sword  $3"; bad=1; else echo "ok   sword  $3"; fi; }

out=$(tools/sword/tc-display.sh --prep)
shown=$(sed -n '/^===== plain/,$p' <<<"$out" | grep -E '^[1-7]: ')
want  "$shown" "Comfort [ye, comfort ye] my people." "supplied text is in brackets"
want  "$shown" "[Every valley" "a milestoned reconstruction opens with a bracket"
want  "$shown" "shall be exalted]." "and closes with one"
want  "$shown" "Speak […] to Jerusalem." "a gap is shown"
want  "$shown" "ṣtraight" "unclear letters carry a dot below"
want  "$out"   "6: A voice says: and he said [and he said (MT); and I said (1QIsaa)]" "the other reading and the witnesses are in a note"
never "$shown" "saidand" "readings are never run together"
never "$shown" "wʾmrwʾmrh" "ketiv and qere are never run together"

out=$(tools/sword/tc-display.sh --prep --app variants)
want  "$out" "variants=Primary Reading 6: A voice says: and he said, What" "--app variants: the printed reading by default"
want  "$out" "variants=Secondary Reading 6: A voice says:  and I said, What" "--app variants: the other reading on request"
want  "$out" "variants=All Readings 6: A voice says: and he said and I said, What" "--app variants: both readings kept apart"
exit $bad
