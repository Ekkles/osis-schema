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
| `versification/` | versification registry and its schema (A2) |
| `tests/` | must-pass and must-fail documents |
| `manual/` | the user manual, converted to Markdown, with errata |
| `tools/` | `validate.sh` (runs all tests), `check-rules.py` (runs the rule file over OSIS files), `survey.py` (runs the schema and checks over a set of existing OSIS files) |
| `reports/` | survey results |

## Checking a document
A document is conformant OSIS 2.1.2 when it is valid against `schema/osisCore.2.1.2.xsd` and the rule file reports no errors:

    xmllint --noout --schema schema/osisCore.2.1.2.xsd MyBible.osis.xml
    tools/check-rules.py MyBible.osis.xml

`check-rules.py` needs Python 3 with lxml. The rule file is ISO Schematron with the XSLT 1.0 query binding, so any Schematron processor can run it. Errors make a document non-conformant; warnings flag likely mistakes. A 25 MB Bible takes about a minute.

## Licence
The same terms as OSIS 2.1.1, carried forward unchanged. The 2.1.1 schema states: "While freely available for all purposes, it is requested that use of the schemas be acknowledged as appropriate and that problems or suggestions for improvements be forwarded to the project." W3C's `xml.xsd` keeps W3C's own terms.
