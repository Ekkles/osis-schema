# Changelog

## 2.1.2 (in preparation)
Baseline: `schema/osisCore.2.1.2.xsd` started as an exact copy of CrossWire's `osisCore.2.1.1-cw-latest.xsd`, which is kept unchanged alongside for diffs. Item numbers follow the 2.1.2 proposal and tracker. Every change below only accepts more, unless marked **breaking**.

### Where elements may appear
- E10: milestoned `div` (paragraph and section markers) allowed inside `verse`. Only the milestone form is intended; the rule file will enforce that.
- #19: `transChange` inside `inscription`.
- #20: `divineName` inside `name`.
- #21: `name` inside `name`.
- #22: `speaker` directly inside `lg`.
- #23: `p` is milestoneable (`sID`/`eID`), and `p` is a valid `milestoneStart` type.
- E8: a nested `note` may appear anywhere in a note, not only before other content.

### New attribute values
- #30: `hi` types `caps`, `dotted-underline`, `dashed-underline`, `drop-caps`.
- #33: calendar `Ethiopian`.
- #34: `q` types `initial`, `medial`, `final`.
- #35, #36: `seg` types `benediction`, `refrain`, `selah`.
- #37: `name` types `ethnic`, `book`, `calendric`. (The proposed `sex` attribute is still to be designed.)

### Reference syntax (osisID, osisRef)
- E2: every segment of an osisRef must be non-empty (`Gen..1` and `Gen.1.` are rejected). None of the 38 surveyed files is affected.
- #5: `/` is accepted as a separator in osisID and osisRef, for modules not keyed by verse (`Mod:Div1/Div2/Div3`).
- #51, #52: a grain `@s[…]` may hold any characters except `]` and whitespace (`Gen.16.14@s[Beer–lahai–roi]`), and may name a span as `@s[first]-[last]`. A grain cannot hold a space, because osisRef is a space-separated list; a multi-word span uses the range form.

### More places elements may appear, and new attributes
- #4: `l` allowed in `div`, `chapter`, `p`, `q` and `speech`, where a milestoned `lg` may leave its lines.
- #6: the children of `work` may appear in any order.
- #32: `hi@type` takes several values at once (`bold italic`).
- #38: `divineName@type` takes `normal` and `added` (custom values still need `x-`).
- #40: `transChange` takes an optional `osisRef`.
- #41: `cell` takes optional `rows` and `cols` for spanning.
- #42: `w` takes an optional `phonetic`. (Declaring the scheme in `work` is still to be designed.)

### Corrections
- E5: `TEIform` on `lb` is now `lb` (was `milestone`), on `speaker` is now `speaker` (was `sp`, TEI's speech element). **Breaking** only for a document that sets these fixed attributes to the old values.
- E6: `a@href` typed as `xs:anyURI` (was `xs:string`).

- E7: `xml.xsd` is imported from a local copy (W3C's 2009 version, shipped beside the schema), so validation works offline.
- The documentation link in the schema points to https://crosswire.org/osis/.

### Versification registry (A2): `versification/`
- One file per system for SWORD 1.9.0's 18 versification systems, plus `index.xml` and the schema `osisVersification.xsd`. Each file lists the books in order, the verses in every chapter, and the rules that map the system to KJVA.
- Generated from SWORD's `include/canon*.h` by `tools/sword-canon-to-registry.py`.
- Checked against the compiled SWORD library by `tools/sword/verify-registry.py`: the books, the verse counts and the KJVA mapping of all 612,000 verses match. GitHub Actions repeats the check on every push.
- `versification/README.md` explains how the mapping rules are read, and lists the open questions (namespace, the GPL terms of SWORD's headers, the 2006 names SWORD lacks, Paratext `.vrs` conversion).

### Reserved versification names
- NA27 (`versification/osis/NA27.xml`): Nestle-Aland 27 numbering from STEPBible TAGNT (CC BY 4.0) references, with whole-verse mappings to KJVA.
- SamPent (`versification/osis/SamPent.xml`): the DT-UCPH Samaritan Pentateuch's numbering, which is MT's.
- Vulgate: SWORD's `Vulg` (the manual's "Vugl" is a misspelling of it).
- Loeb: not encoded; it names classical-literature citation, not a Bible versification.
- All built with `tools/v11n.py` and checked in SWORD by `tools/sword/test-headers.py`.

### Contributed versification systems
- `tools/v11n.py`: define a system in a flat `.v11n` file (one line per book with its verse counts, optional mapping lines), check it, and build both a registry entry (`versification/contrib/<namespace>/`) and a SWORD header (`canon_user_<namespace>_<name>.h`). `from-vrs` converts Paratext `.vrs` books and verse counts; `export` turns a registered system back into a flat file.
- `tools/sword/test-headers.py` compiles generated headers against libsword, registers them at run time and checks every verse's mapping. All 18 registered systems survive export and rebuild unchanged, and their rebuilt headers map identically in SWORD.
- R10 accepts `Bible.x-NAME` for contributed systems.

### Tools
- `tools/osis-fix.py`: lists problems with line numbers in a tab-separated log and, on request, writes a fixed copy: milestones that only repeat their container's osisID, repeated note osisIDs, empty elements, bare `type` values, old schemaLocations. Tested in `tests/fix/` (exact expected output for each case).

### Breaking fixes (branch `breaking-fixes`, awaiting the sword-devel decision)
- #7, #8, #9: custom `type` values on `rdg`, `l` and `lg` must start with `x-`; `lg` regains its one listed value, `doxology`. In the 38-file survey this affects one file (`l type="acrostic"`, 22 times).
- E1: an empty `<osis/>` is no longer valid. No surveyed file is affected.

### Not yet done
- #31: Hebrew small, large and suspended letters need agreed value names.
- #37: the proposed `sex` attribute on `name`, and #42's phonetic-scheme declaration, need a design.

### Rule file (A1): `rules/osisCore.2.1.2.sch`
ISO Schematron, XSLT 1.0 query binding. Run after XSD validation; `tools/check-rules.py` runs it.

| Rule | Checks | Level |
| --- | --- | --- |
| R1 | every `sID` has exactly one matching `eID` on the same element name, later in the document; no `sID` reused; no `eID` without an `sID` (E3) | error |
| R3 | `osisID` values are unique in the document | error |
| R4 | a reference with no work prefix, into a book the document holds, points at an `osisID` that exists (both ends of a range) | warning |
| R5 | book names come from the manual's Appendix C list or the versification registry | warning |
| R6 | a verse lies in the chapter its `osisID` names (container or milestoned chapters) | error |
| R7 | `note`, `abbr`, `q`, `seg`, `title`, `w` and 14 other elements are not empty unless milestoned; a `w` carrying `lemma` or `morph` may be empty (#10, #11) | error |
| R8 | at most one `divineName` in a `w` (#12) | error |
| R9 | `chapter` inside `l`, `lg` or `list` only in milestone form (E4) | error |
| R10 | a `refSystem` of the form `Bible.NAME` names a registered versification system, a name the 2006 manual reserved, or a contributed `x-` system | warning |
| R12 | `div` inside `verse` only in milestone form (E10) | error |

Not yet implemented: R2 (milestone pairs crossing containers needlessly) needs a precise definition; R11 waits for the textual-criticism elements (A3).

Known limits: R3 compares whole `osisID` values, so a duplicate inside a multi-value `osisID` is not caught. R4 skips space-separated lists of references.
