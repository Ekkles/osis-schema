# OSIS 2.1.2 (working repository)

Preparation of OSIS 2.1.2, a point release of the Open Scriptural Information Standard. It resolves the change
requests collected on CrossWire's wiki ([OSIS 211 CR](https://wiki.crosswire.org/OSIS_211_CR)), fixes defects found
in testing, and adds a Schematron rule file, a versification registry and optional textual-criticism elements.

This repository is offered to CrossWire, the steward of OSIS, and is meant to move to CrossWire's hosting once agreed.
Released files will be published at `https://crosswire.org/osis/`.

- Namespace (unchanged): `http://www.bibletechnologies.net/2003/OSIS/namespace`
- Baseline: `schema/osisCore.2.1.1-cw-latest.xsd` (CrossWire's interim schema)
- Working schema: `schema/osisCore.2.1.2.xsd`

| Folder | Holds |
| --- | --- |
| `schema/` | baseline and working XSD, local `xml.xsd` for offline validation |
| `rules/` | `osisCore.2.1.2.sch`, the Schematron rule file (A1) for what XSD 1.0 cannot check |
| `versification/` | the versification registry (A2): SWORD's 18 systems, one file each, with their mappings to KJVA |
| `tests/` | must-pass and must-fail documents |
| `manual/` | the user manual: the 2006 manual converted to Markdown, and the 2.1.2 edition with errata corrected and the 2.1.2 changes documented (see `manual/README.md`) |
| `tools/` | `validate.sh` (runs all tests), `osis-fix.py` (finds and fixes common problems), `v11n.py` (defines a versification system from a flat file), `check-rules.py` (runs the rule file over OSIS files), `survey.py` (runs the schema and checks over a set of existing OSIS files), `osis-sword-prep.py` (an interim copy for SWORD of a document with textual-criticism markup), `manual/` (converts and builds the manual) |
| `reports/` | survey results |

## Checking a document
A document is conformant OSIS 2.1.2 when it is valid against `schema/osisCore.2.1.2.xsd` and the rule file reports no errors:

    xmllint --noout --schema schema/osisCore.2.1.2.xsd MyBible.osis.xml
    tools/check-rules.py MyBible.osis.xml

`check-rules.py` needs Python 3 with lxml. The rule file is ISO Schematron with the XSLT 1.0 query binding, so any Schematron processor can run it. Errors make a document non-conformant; warnings flag likely mistakes. A 25 MB Bible takes about a minute.

## Finding and fixing problems before a build
`tools/osis-fix.py` finds the problems the rule file reports, with line numbers, and fixes the ones that are safe to fix. It never changes the original: fixes go to a copy named `<name>.fixed.osis.xml`, and every finding goes to a tab-separated log.

    tools/osis-fix.py check MyBible.osis.xml                 # list problems; exit 1 if errors remain
    tools/osis-fix.py fix MyBible.osis.xml --all -o fixed/   # write fixed copy and log
    tools/osis-fix.py fix *.osis.xml --empty --log all.tsv   # one fix group, one log for many files

| Option | Fixes |
| --- | --- |
| `--dup-milestones` | milestones that only repeat their container's osisID (a start with no end, or a start-and-end pair inside the container) |
| `--dup-notes` | repeated osisIDs on notes: later copies get `_2`, `_3`, ... |
| `--empty` | empty `title`, `p`, `l`, `note` and similar elements (not in the header; never a `w` with `lemma` or `morph`) |
| `--x-prefix` | bare custom `type` values on `l`, `lg`, `rdg` get `x-` (2.1.2 #7–#9) |
| `--schema-location URL` | sets the schemaLocation, e.g. to `https://crosswire.org/osis/osisCore.2.1.2.xsd` |
| `--all` | all of the above except `--schema-location` |

Left for a person, and only reported: unclosed or unmatched milestones, repeated osisIDs on verses and chapters, verses outside their chapter, empty elements in the header, and files that are not well-formed XML.

The copy is the same XML as the original apart from the fixes. Bytes outside the root element and Windows line endings are kept; inside, unchanged markup may be respelled (`<lb />` becomes `<lb/>`, single-quoted attributes become double-quoted). If the repository's schema is present, the tool also checks that the fixed copy has no more schema errors than the original, and logs it if it does.

## Building a SWORD module from a document with textual-criticism markup
SWORD 1.9.0 stores the A3 elements but shows only their words, so supplied text would look like surviving text and
competing readings would run together (`reports/sword-tc-display-2026-12-07.md`). Until SWORD's filters support
them, build the module from a copy made by `tools/osis-sword-prep.py`: supplied text in brackets, gaps as `[…]`,
uncertain letters with a dot below, and other readings with their witnesses in footnotes (manual, section 20.5).

    tools/osis-sword-prep.py MyEdition.osis.xml -o MyEdition.sword.osis.xml

## Licence
The same terms as OSIS 2.1.1, carried forward unchanged. The 2.1.1 schema states: "While freely available for all purposes, it is requested that use of the schemas be acknowledged as appropriate and that problems or suggestions for improvements be forwarded to the project." W3C's `xml.xsd` keeps W3C's own terms.
