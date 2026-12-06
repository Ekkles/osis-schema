# Corpus survey against cw-latest — 30 November 2026

38 distinct OSIS files (backups, temp copies and duplicates removed) from a local module-building tree (SWORD builds plus files downloaded from eBible.org),
run through `tools/survey.py` against `osisCore.2.1.1-cw-latest.xsd` with libxml2 (lxml). Module texts are not
in this repository.

## Overall
| Result | Files |
| --- | --- |
| Not well-formed XML (cannot be validated) | 7 |
| Well-formed, valid against cw-latest | 19 |
| Well-formed, invalid against cw-latest | 12 |

## What the invalid files trip on
| Cause | Files | Errors | Bearing on 2.1.2 |
| --- | --- | --- | --- |
| Milestoned `div` (paragraph/section) inside `verse` | 4 (eBible.org downloads: LEB and three WEB editions) | ~38,000 | New: proposed **E10**. Schema allows milestoned `div` between verses but not inside `verse`; tested FAIL. Widens #24. |
| `p` where `note`/`div` content model forbids it (commentary notes file) | 1 | 25,233 | Investigate; likely a converter issue, possibly #23 |
| `title type="section"` | 1 | 2,428 | File error (`section` is not an `osisTitles` value; should be `x-section` or a listed value) |
| `chapter` where not expected (apocrypha file) | 1 | 1,362 | Investigate |
| `osisID="Gen.37.1-2"` (range in osisID) | 1 | 13 | File error (osisID cannot hold a range) |
| `l`, `title`, `catchWord`, `reference`, `date`, `osisText` placement | 5 | < 100 each | Investigate case by case |

## Impact of proposed breaking fixes and rules
| Item | Files affected | Detail |
| --- | --- | --- |
| E1 empty `<osis/>` | 0 | — |
| #7–#9 bare `type` on `rdg`/`l`/`lg` | 1 | `l type="acrostic"` ×22 would need `x-acrostic` |
| E2 empty osisRef segment | 0 | — |
| E4 non-milestone `chapter` in `l`/`lg`/`list` | 0 | — |
| R7 empty elements (as drafted) | 13 | 8,033 per KJV edition are empty `<w lemma=… morph=…/>` — **legitimate** (untranslated Greek article). R7 must exempt `w` carrying `lemma`/`morph`. Other hits: empty `title` (66, 54, 54), `l`, `p`, `note`, `reference`. |
| R1 unmatched milestones | 7 | Real pairing errors in converter output (e.g. `q sID` with no `eID`: 5,733 in one file) |
| R3 duplicate `osisID` | 3 | Mostly cross-reference note IDs reused |

## schemaLocation values in use
- `http://www.bibletechnologies.net/osisCore.2.1.1.xsd` (most files)
- `http://www.bibletechnolgologies.net/OSIS/osisCore.2.1.xsd` (2 files) — the manual's misspelling, copied into real modules
- `osisCore.2.1.1.xsd` (relative), `file:../osisCore.2.0_UBS_SIL_BestPractice.xsd`, or none
None point at crosswire.org.

## Re-run against the 2.1.2 working schema (6 December 2026, after the compatible fixes)
| | cw-latest | 2.1.2 (main) |
| --- | --- | --- |
| Valid files (of 31 well-formed) | 19 | 20 |
| XSD errors | 67,359 | 33,896 |
| Files valid before, invalid now | — | 0 |

The paragraph-marker fix (E10) takes LEB and the three WEB editions from about 9,300–10,200 errors each to 1,189. What remains in each is a stray `<chapter eID="…"/>` inside the last verse of every chapter, although the chapters are written as containers: a defect in the files, not the schema. One file became valid through #6 (`work` children in any order).
