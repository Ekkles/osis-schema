## 19. Changes in OSIS 2.1.2

OSIS 2.1.2 is a point release. It gathers the change requests CrossWire collected on its wiki from 2010 onward ([OSIS 211 CR](https://wiki.crosswire.org/OSIS_211_CR) and its talk page), fixes defects found by testing the schema, and adds three optional features: textual-criticism elements (chapter 20), a versification registry (chapter 21) and a rule file (chapter 22). Item numbers in this chapter (#1–#68 for wiki requests, E1–E10 for defects, A1–A3 for additions, R1–R12 for rules) are those of the 2.1.2 proposal, so each change can be traced to its request.

The starting point was not the 2006 schema but CrossWire's interim schema, `osisCore.2.1.1-cw-latest.xsd`, which SWORD modules have been built against for years. Changes already made there are part of 2.1.2 but are not repeated here.

### 19.1. Compatibility

Every document that is valid under `osisCore.2.1.1-cw-latest.xsd` stays valid under 2.1.2, with one kind of exception: a document that is valid only because of a bug in the schema. Those fixes are listed separately in section 19.8, with the modules they affect, and are not part of 2.1.2 until the sword-devel list agrees to them.

All new elements and attributes are optional. Changes to the content of existing elements that would make current documents invalid are left for a later OSIS 2.2.

### 19.2. Using the 2.1.2 schema

The namespace does not change. Only the schema's location does:

<!-- check: document -->
```xml
<?xml version="1.0" encoding="UTF-8"?>
<osis xmlns="http://www.bibletechnologies.net/2003/OSIS/namespace"
      xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
      xsi:schemaLocation="http://www.bibletechnologies.net/2003/OSIS/namespace
                          https://crosswire.org/osis/osisCore.2.1.2.xsd">
  <osisText osisIDWork="KJV" osisRefWork="Bible" xml:lang="en">
    <header>
      <work osisWork="KJV">
        <title>King James Version</title>
        <refSystem>Bible.KJV</refSystem>
      </work>
    </header>
    <div type="book" osisID="Gen">
      <chapter osisID="Gen.1">
        <verse osisID="Gen.1.1">In the beginning God created the heaven and the earth.</verse>
      </chapter>
    </div>
  </osisText>
</osis>
```

Each released file has a fixed address that includes its version, such as `https://crosswire.org/osis/osisCore.2.1.2.xsd`, and there is also an address for the latest release. A document should name the versioned file, so that it keeps validating against the schema it was written for.

The 2.1.2 schema imports W3C's `xml.xsd` (which defines `xml:lang` and `xml:space`) from a copy shipped beside it, instead of fetching it from w3.org each time (E7). Validation therefore works offline once the two files are local. With libxml2's `xmllint`:

```
xmllint --noout --schema osisCore.2.1.2.xsd MyBible.osis.xml
```

A document is conformant OSIS 2.1.2 when it is valid against the schema and the rule file reports no errors (chapter 22).

### 19.3. Where elements may appear

| Item | Change |
|---|---|
| #4 | `l` may appear directly in `div`, `chapter`, `p`, `q` and `speech`. This is where the lines of a milestoned `lg` end up when the line group crosses a paragraph or a verse. |
| #6 | The children of `work` may appear in any order. (This also settles #60: the 2006 work example lists `creator` before `contributor`, in a different order from its own list.) |
| #19 | `transChange` inside `inscription`. |
| #20, #21 | `divineName` and `name` inside `name`. |
| #22 | `speaker` directly inside `lg`. |
| #23 | `p` is milestoneable, so a document that keeps its verses as containers can still mark paragraphs that run over several verses: the `p sID` and `p eID` milestones stand between the verses. `p` is also a valid value of `milestoneStart@type`. |
| E8 | A nested `note` may appear anywhere in a note, not only before the note's other content. |
| E10 | The milestone form of `div` may appear inside `verse`, so that a section or paragraph division that falls inside a verse can be marked. The rule file (R12) checks that only the milestone form is used there. |

For example, a paragraph that runs over two verses kept as containers (#23), followed by a paragraph that begins inside a verse, marked with the milestone form of `div` (E10):

<!-- check: fragment -->
```xml
<p sID="p1"/>
<verse osisID="Isa.40.1">Comfort ye, comfort ye my people, saith your God.</verse>
<verse osisID="Isa.40.2">Speak ye comfortably to Jerusalem, and cry unto her.</verse>
<p eID="p1"/>
<verse osisID="Isa.40.3">The voice of him that crieth in the wilderness,
  <div type="paragraph" sID="d1"/>Prepare ye the way of the LORD.</verse>
<verse osisID="Isa.40.4">Every valley shall be exalted.<div type="paragraph" eID="d1"/></verse>
```

### 19.4. New attribute values

| Item | Attribute | New values |
|---|---|---|
| #30 | `hi@type` | `caps`, `dotted-underline`, `dashed-underline`, `drop-caps` |
| #32 | `hi@type` | several values at once, separated by spaces: `<hi type="bold italic">` |
| #33 | `date@type` (calendar) | `Ethiopian` |
| #34 | `q@type` | `initial`, `medial`, `final` (the manual already used these) |
| #35, #36 | `seg@type` | `benediction`, `refrain`, `selah` |
| #37 | `name@type` | `ethnic`, `book`, `calendric` |
| #38 | `divineName@type` | `normal`, `added`. Other values still need the `x-` prefix. |
| A3 | `rdg@type` | `ketiv`, `qere` (#43; see chapter 20) |

`chapterLabel` and `chapterDescription` (#39) are not added as title types. Write them as `x-chapterLabel` and `x-chapterDescription`, as Appendix B.2.10 now recommends, so that software can expect one spelling.

### 19.5. New attributes

| Item | Element | Attribute |
|---|---|---|
| #40 | `transChange` | `osisRef`: the passage the supplied words come from, as in 2 Sam 23:8 completed from 1 Chr 11:11. |
| #41 | `cell` | `rows` and `cols`: the number of rows and columns the cell spans (positive whole numbers). |
| #42 | `w` | `phonetic`: a phonetic form of the word. How a document declares which phonetic scheme it uses is still open. |
| A3 | `rdg` | `wit` and `cert` (chapter 20). |

<!-- check: fragment -->
```xml
<verse osisID="Isa.40.3"><hi type="bold italic">The voice</hi> of him that crieth
  <transChange type="added" osisRef="Matt.3.3">in the wilderness</transChange>
  <w lemma="strong:H4057" phonetic="midbar">wilderness</w></verse>
```

### 19.6. References

These changes affect `osisID` and `osisRef` values.

- **E2.** Every part of a reference must have at least one character. `Gen..1` and `Gen.1.` were accepted by the 2.1.1 schema and are now rejected, as `osisID` values already were.
- **#5.** A slash, `/`, may separate the parts of a reference instead of a period, for modules that are not keyed by verse, such as `Mod:Div1/Div2/Div3`.
- **#51, #52.** A string grain, `@s[...]`, may contain any characters except `]` and white space, so it can hold hyphens and other punctuation (`Gen.16.14@s[Beer–lahai–roi]`). Because `osisRef` holds a list of references separated by spaces, a grain still cannot hold a phrase; a span of words is written as a range of two grains, `@s[first]-[last]`.
- **#53.** A string grain may be followed by a second bracket holding a number, to point at that occurrence of the string rather than the first: `Gen.1.1@s[the][2]` is the second "the" in the verse. This was always allowed by the schema but never documented.
- **#54.** In an `osisID` the extension that follows `!` is a sequence of parts separated by periods; a second `!` is not allowed. `Ps.4.1!title!note.a` is therefore invalid, and should be written `Ps.4.1!title.note.a`.

<!-- check: fragment -->
```xml
<verse osisID="Isa.40.4">Every valley
  <note osisID="Isa.40.4!note.a">See <reference osisRef="Gen.1.1@s[the][2]">the second "the"</reference>
  and <reference osisRef="Luke.3.5@s[Every]-[low]">Luke 3:5</reference>.</note></verse>
```

### 19.7. Corrections

- **E5.** The fixed `TEIform` attribute, which names the matching TEI element, was wrong on two elements: it is now `lb` on `lb` (it said `milestone`) and `speaker` on `speaker` (it said `sp`, which is TEI's speech element). A document that wrote out these fixed attributes with the old values would no longer validate; documents normally leave them out.
- **E6.** `a@href` is a URI (`xs:anyURI`), not any string.
- **E7.** `xml.xsd` is imported from a local copy (section 19.2).
- The schema's documentation link points to https://crosswire.org/osis/.

### 19.8. Fixes that may break existing documents

These fix bugs that let invalid markup through. They are proposed for 2.1.2 but are held on a separate branch until the sword-devel list decides, because a few existing modules would need an edit. `tools/osis-fix.py --x-prefix` makes the edit for #7–#9 automatically.

| Item | Fix | Effect on existing modules |
|---|---|---|
| #7, #8, #9 | Custom `type` values on `rdg`, `l` and `lg` must begin with `x-`, as on every other element. `lg` regains its one listed value, `doxology`. | In a survey of 34 SWORD module files, one file uses `l type="acrostic"` (22 times), which would become `x-acrostic`. |
| E1 | An `osis` element must contain an `osisText` or an `osisCorpus`; an empty `<osis/>` is no longer valid. | No surveyed file is affected. |

### 19.9. Not yet decided

- **#31.** Hebrew small, large and suspended letters need agreed `hi` values. The proposal suggests `small-letter`, `large-letter` and `suspended-letter`.
- **#37.** A `sex` attribute on `name` needs a design.
- **#42.** How a document declares the phonetic scheme used by `w@phonetic` needs a design.
- **E9.** Some comments in the schema are out of step with its definitions (the comment listing subject systems omits `LCC`). The proposal is to generate the documentation from the schema; this is not yet done.
- **R2.** The rule that a milestone pair should not cross a boundary it does not need to cross (chapter 10's "for future reference" rule) needs a definition precise enough to check.
