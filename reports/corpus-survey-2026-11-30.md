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
