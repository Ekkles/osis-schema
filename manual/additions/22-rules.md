## 22. Checking a document: the rule file and tools

An XML schema can say which elements may appear where, but not everything the manual requires. It cannot check that a verse's start milestone has a matching end, that no two elements share an `osisID`, or that a verse lies in the chapter its `osisID` names. Earlier editions of this manual stated such requirements as "OSIS errors" that "standard XML processors will not detect" (chapter 10). OSIS 2.1.2 ships a rule file, `osisCore.2.1.2.sch`, that checks them (A1).

### 22.1. Conformance

A document is conformant OSIS 2.1.2 when:

1. it is valid against `osisCore.2.1.2.xsd`, and
2. the rule file reports no errors.

The rule file's warnings flag likely mistakes and do not affect conformance. The conformance levels of Appendix L describe how complete and how accurate an encoding is; they are separate from this test, and they are unchanged.

The rule file is written in ISO Schematron with the XSLT 1.0 query binding, so any Schematron processor can run it. The repository's `tools/check-rules.py` runs it with Python and lxml:

```
xmllint --noout --schema osisCore.2.1.2.xsd MyBible.osis.xml
tools/check-rules.py MyBible.osis.xml
```

A whole Bible takes about a minute.

### 22.2. The rules

| Rule | Checks | Level |
|---|---|---|
| R1 | Every `sID` has exactly one matching `eID`, on an element of the same name, later in the document. No `sID` is used twice, and no `eID` lacks its `sID`. | error |
| R3 | No two elements have the same `osisID`. | error |
| R4 | A reference without a work prefix, into a book the document contains, points at an `osisID` that exists. | warning |
| R5 | Book names come from Appendix C or the versification registry. | warning |
| R6 | A verse lies in the chapter its `osisID` names. | error |
| R7 | `note`, `abbr`, `q`, `seg`, `title`, `w` and the other elements that hold text are not empty, unless they are milestones. A `w` with a `lemma` or `morph` may be empty: the KJV marks untranslated words this way. | error |
| R8 | A `w` holds at most one `divineName`. | error |
| R9 | `chapter` appears inside `l`, `lg` or `list` only as a milestone. | error |
| R10 | `refSystem` names a registered versification system, a name reserved in 2006, or a contributed `x-` system. | warning |
| R11 | `wit` and `source` name declared witnesses (error). A reading in a variation unit says whose it is (warning). | error, warning |
| R12 | `div` appears inside `verse` only as a milestone. | error |

R2, which would check that a milestone pair does not cross a boundary it does not need to cross (chapter 10), is not yet defined precisely enough to implement.

### 22.3. Finding and fixing problems before a build

`tools/osis-fix.py` reports the same problems with line numbers, and can fix the ones that are safe to fix mechanically: milestones that only repeat their container's `osisID`, repeated `osisID` values on notes, empty elements, custom `type` values without `x-`, and old schema locations. It never changes the original file; fixes go to a copy, and every finding goes to a log.

```
tools/osis-fix.py check MyBible.osis.xml
tools/osis-fix.py fix MyBible.osis.xml --all -o fixed/
```
