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

### Textual-criticism elements (A3)
Optional elements with TEI's names and meanings. No document valid before is affected.

| Element | Marks | Main attributes |
| --- | --- | --- |
| `gap` (empty) | text that is lost, illegible or left out, with nothing supplied | `reason` (lost, illegible, omitted, damage, or `x-`), `extent`, `unit` (characters, words, lines, columns, verses, or `x-`), `cert` |
| `supplied` | text the editor has reconstructed or restored; milestoneable, so a reconstruction can cross verses | `reason`, `source` (declared witnesses), `cert` |
| `unclear` | text that is legible but uncertain | `reason`, `cert` |
| `damage` | physical damage to the surviving text | `agent` (hole, tear, fading, rubbing, water, fire, or `x-`), `degree`, `extent`, `unit` |
| `app` | a variation unit, usable inline: an optional `lem`, then one or more `rdg` or `rdgGrp` | — |
| `lem` | the reading the edition prints | `wit`, `cert`, `type` |
| `witness` (in `work`) | declares a witness; its content is the siglum as printed (e.g. `1QIsa<hi type="super">a</hi>`) | `ID` (required), `osisRef` |

- `gap`, `supplied`, `unclear`, `damage` and `app` may appear in `verse`, `p`, `l`, `q`, `note`, `seg`, `inscription` and `rdg`; all but `app` also inside `w`, for part of a word.
- `rdg` gains `wit` (declared witnesses) and `cert`. Its old `witness` attribute stays but is deprecated: it takes a reference, so a siglum such as 4QIsa^b cannot be written in it. `rdgGrp` inside `note` stays valid.
- `rdg type` gains `ketiv` and `qere` (#43); more than two variants are simply more `rdg` elements in one `app` (#44).
- `cert` is high, medium, low or unknown.
- Rule R11: `wit` and `source` must name declared witnesses (error; libxml2 does not check ID references itself); a reading in a variation unit should say whose it is (warning). R7 now also covers empty `supplied`, `unclear`, `damage` and `lem`.
- SWORD 1.9.0 check (`tools/sword/tc-display.sh`, `reports/sword-tc-display-2026-12-07.md`): `osis2mod` keeps the elements, but SWORD's display filters drop the tags and keep the words, so supplied text shows unmarked, gaps vanish and readings run together. SWORD's variants option acts only on `seg type="x-variant"`. The elements are not safe in SWORD modules until the filters support them.
- `tools/osis-sword-prep.py` (interim, until SWORD's filters support A3): writes a build copy in which supplied text is bracketed, gaps are `[…]`, unclear letters carry a dot below, and an `app` keeps its printed reading in the text with every reading and its witnesses in a `note type="variant"` (or, with `--app variants`, SWORD's `x-variant` pair). The copy validates against cw-latest. `tools/sword/check-sword-prep.sh` checks the display in SWORD itself, in CI.
- Display guidance is in the manual, section 20.5: supplied text in square brackets, a gap as an ellipsis, readings other than the printed one kept apart from the text.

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

### User's manual (stage 4): `manual/`
- The 2006 OSIS 2.1.1 User's Manual converted from PDF to Markdown (`manual/OSIS-2.1.1-User-Manual.md`, unchanged apart from format), and an OSIS 2.1.2 edition generated from it (`manual/OSIS-2.1.2-User-Manual.md`) by `tools/manual/build-manual.py`.
- Errata corrected in place and listed in Appendix P (#61): #25 (`title`, not `head`, in `div`), #24 (`div` in the list of milestoneable elements), #39 (`x-chapterLabel`, `x-chapterDescription`), #53 (string grain occurrence number), #54 (one `!` per extension), #55 (curly quotation marks in examples), #56 (English Bibles after 2006), #57 (`pb`, not `page`), #58 (`w`, not `word`), #59 (Psalm 7 `divineName`), #64 (`divineName` is not `\nd`), the Vulgate's name (`Vulg`), the misspelled schemaLocation, and dead links. Errors found while converting it, added to the tracker as E11–E15: grain parameters in round brackets (section 16.1, E11), misspelled tags in two examples (E12), `chatperLabel` in Appendix F (E13), `subtype` for `subType` (E14), and chapter 16's heading level (E15). #56 adds ten English translations published after 2006, including the ENCV.
- New chapters 19–22: the changes in 2.1.2, the textual-criticism elements with display guidance (supplied text in square brackets, a gap as an ellipsis, readings never merged into the text), the versification registry, and the rule file. Appendix A.1 lists the new elements.
- The examples in the new chapters are validated by `tools/manual/check-examples.py`; the markup errata have pass and fail tests (`tests/*/manual-*`). `tools/validate.sh` checks both, and that the generated manual is up to date.
- Open: the manual's copyright terms (© American Bible Society 2006, no licence stated), for CrossWire to confirm.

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
| R11 | `wit` and `source` name declared witnesses (error); a reading in a variation unit says whose it is (warning) (A3) | error / warning |
| R12 | `div` inside `verse` only in milestone form (E10) | error |

Not yet implemented: R2 (milestone pairs crossing containers needlessly) needs a precise definition.

Known limits: R3 compares whole `osisID` values, so a duplicate inside a multi-value `osisID` is not caught. R4 skips space-separated lists of references.
