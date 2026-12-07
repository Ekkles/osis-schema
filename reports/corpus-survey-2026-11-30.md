# Corpus survey against cw-latest — 30 November 2026

34 distinct OSIS files (backups, temporary copies and duplicates removed) from a local SWORD module-building tree,
run through `tools/survey.py` against `osisCore.2.1.1-cw-latest.xsd` with libxml2 (lxml). Module texts are not
in this repository.

## Overall
| Result | Files |
| --- | --- |
| Not well-formed XML (cannot be validated) | 7 |
| Well-formed, valid against cw-latest | 19 |
| Well-formed, invalid against cw-latest | 8 |

## What the invalid files trip on
| Cause | Files | Errors | Bearing on 2.1.2 |
| --- | --- | --- | --- |
| `p` where the `note`/`div` content model forbids it (a commentary notes file) | 1 | 25,233 | Investigate; likely a converter issue |
| `title type="section"` (plus a few misplaced `l` and `catchWord`) | 1 | 2,459 | File error: `section` is not an `osisTitles` value |
| `chapter` where not expected (an apocrypha file) | 1 | 1,362 | Investigate |
| `osisID="Gen.37.1-2"` (a range in an osisID) | 1 | 26 | File error: an osisID cannot hold a range |
| `reference`, `title`, `lg` text, `osisText`, `date` placement | 4 | < 100 each | Case by case; the `date` case is #6 |

## Impact of proposed breaking fixes and rules
| Item | Files affected | Detail |
| --- | --- | --- |
| E1 empty `<osis/>` | 0 | — |
| #7–#9 bare `type` on `rdg`/`l`/`lg` | 1 | `l type="acrostic"` ×22 would need `x-acrostic` |
| E2 empty osisRef segment | 0 | — |
| E4 non-milestone `chapter` in `l`/`lg`/`list` | 0 | — |
| R7 empty elements (as first drafted) | 12 | 8,033 per KJV edition are empty `<w lemma=… morph=…/>` — **legitimate** (untranslated Greek article). R7 must exempt `w` carrying `lemma`/`morph`. Other hits: empty `title`, `l`, `p`, `note`, `reference`. |
| R1 unmatched milestones | 3 | Real pairing errors in converter output (e.g. `q sID` with no `eID`: 5,733 in one file) |
| R3 duplicate `osisID` | 3 | Mostly cross-reference note IDs reused |

## schemaLocation values in use
- `http://www.bibletechnologies.net/osisCore.2.1.1.xsd` (most files)
- `http://www.bibletechnolgologies.net/OSIS/osisCore.2.1.xsd` (2 files) — the manual's misspelling, copied into real modules
- `osisCore.2.1.1.xsd` (relative), `file:../osisCore.2.0_UBS_SIL_BestPractice.xsd`, or none
None point at crosswire.org.

## Re-run against the 2.1.2 working schema (6 December 2026, after the compatible fixes)
| | cw-latest | 2.1.2 (main) |
| --- | --- | --- |
| Valid files (of 27 well-formed) | 19 | 20 |
| XSD errors | 29,170 | 29,140 |
| Files valid before, invalid now | — | 0 |

One file became valid through #6 (`work` children in any order).

## Rule file run (7 December 2026)
`tools/check-rules.py` with `rules/osisCore.2.1.2.sch` over the 27 well-formed files.

| | Files |
| --- | --- |
| No findings | 10 |
| No errors (warnings only) | 4 |
| With errors | 13 |

| Rule | Level | Files | Findings | What it found |
| --- | --- | --- | --- | --- |
| R1 | error | 3 | 11,045 | `q` start milestones never closed (10,975 in one file); unclosed `div` book milestones; a malformed verse `sID` |
| R3 | error | 5 | 6,744 | the same `osisID` on a book `div` and on a start milestone inside it; reused cross-reference note IDs; a few repeated verses |
| R4 | warning | 7 | 4,646 | references to verses a passage collection or cross-reference work does not itself hold; some genuine bad references |
| R5 | warning | 2 | 115 | SWORD book names outside Appendix C (`EsthGr`, `Ps151`) |
| R7 | error | 9 | 190 | empty `title`, `p`, `l` and `note` |

R6, R8, R9 and R12 found nothing. With the exemption for `w` carrying `lemma` or `morph`, R7 no longer flags the KJV's 8,033 empty `w` elements per edition. The slowest file, a 28 MB cross-reference work, took about two minutes.

## osis-fix.py run (7 December 2026)
`osis-fix.py fix --all` over the 34 files (27 well-formed).

| Finding | Fixed | Left for a person |
| --- | --- | --- |
| Milestones repeating their container's osisID (R1/R3) | 1,508 in 2 files | — |
| Repeated note osisIDs (R3) | 1,908 in 2 files | — |
| Repeated osisIDs on verses and other elements (R3) | — | 15 in 2 files |
| Empty elements (R7) | 187 in 7 files | 3 in the header |
| Bare `l type` value (#8) | 22 in 1 file | — |
| Unclosed or unmatched milestones (R1) | — | 9,936 in 3 files |
| Old or misspelled schemaLocation | (not requested) | 24 files |
| Not well-formed XML | — | 7 files |

No fixed copy has more schema errors than its original. With no fixes requested, all 27 copies are the same XML as their originals (12 byte-for-byte; the rest differ only in how unchanged tags are spelled).

## Versification names in use (7 December 2026)
`refSystem` values in the 34 files: `Bible.KJV` (42 occurrences), `Bible` (9), `Bible.NRSVA` (3), `Bible.LXX` (2), and one each of `Bible.ISV`, `Bible.LXXEBREN` and `Bible.Tanach`. The last three name no registered system, so R10 warns on them. With the registry's books added to R5, the KJV edition that uses SWORD's `EsthGr` no longer draws 106 book-name warnings; `Ps151` (SWORD's name is `AddPs`) still does.
