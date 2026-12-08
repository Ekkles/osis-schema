## 20. Textual criticism: witnesses, gaps, reconstructions and readings

OSIS 2.1.2 adds a small set of optional elements for editions made from manuscripts and other damaged or disputed sources (A3). They take their names and meanings from the Text Encoding Initiative (TEI), so that anyone who knows TEI's critical-apparatus and transcription markup will recognize them, and so that texts can pass between the two with little loss.

The elements answer two older requests: ketiv and qere readings (#43) and texts with more than two variants (#44). They also give SWORD something it cannot get from USX: USX (and USFM) have no markup for a lacuna, a reconstruction, an uncertain letter, or a set of readings attributed to named witnesses, so an edition of the Dead Sea Scrolls, for example, loses that information on a USX to OSIS route.

One principle governs all of them: **text that the editor has reconstructed or supplied is always marked, and must always be shown to the reader as such.** It is never merged silently into the text that survives. Section 20.5 says how software should show it.

### 20.1. Declaring witnesses: witness

A witness is a manuscript, an edition or another source that a reading or a reconstruction comes from. Each witness the document cites is declared once, in the `work` element of the header, with a `witness` element. Its required `ID` attribute is the name used to refer to it, and its content is the siglum as it is printed, which may use `hi` for raised or lowered characters:

<!-- check: document -->
```xml
<?xml version="1.0" encoding="UTF-8"?>
<osis xmlns="http://www.bibletechnologies.net/2003/OSIS/namespace">
  <osisText osisIDWork="IsaScrolls" xml:lang="hbo">
    <header>
      <work osisWork="IsaScrolls">
        <title>Isaiah from the Judean Desert scrolls</title>
        <witness ID="MT">MT</witness>
        <witness ID="Q1QIsaa">1QIsa<hi type="super">a</hi></witness>
        <witness ID="Q4QIsab" osisRef="Q4QIsab:Isa">4QIsa<hi type="super">b</hi></witness>
      </work>
      <work osisWork="Q4QIsab"/>
    </header>
    <div type="book" osisID="Isa">
      <chapter osisID="Isa.40">
        <verse osisID="Isa.40.1">Comfort, comfort my people, says your God.</verse>
      </chapter>
    </div>
  </osisText>
</osis>
```

An `ID` must be an XML name, so it cannot begin with a digit: write `Q1QIsaa`, not `1QIsaa`, and keep the printed form in the content. The optional `osisRef` points at the witness's own encoding, if there is one. The older `witness` attribute of `rdg` takes a reference rather than a name, so a siglum such as 4QIsa<sup>b</sup> cannot be written in it; it is kept for existing documents but is deprecated in favour of `wit`.

The rule file (R11) checks that every `wit` and `source` value names a declared witness. The schema cannot check this itself, because libxml2, which SWORD's tools use, does not check references between IDs.

### 20.2. What is missing or uncertain: gap, supplied, unclear, damage

| Element | Marks | Attributes |
|---|---|---|
| `gap` (always empty) | Text that is lost, illegible or left out, where the editor supplies nothing. | `reason`: `lost`, `illegible`, `damage`, `omitted`, or an `x-` value. `extent` and `unit` (`characters`, `words`, `lines`, `columns`, `verses`, or `x-`): how much is missing. `cert`. |
| `supplied` | Text the editor has reconstructed or restored. | `reason` (as for `gap`), `source` (the witnesses the reconstruction comes from), `cert`. `supplied` is milestoneable. |
| `unclear` | Text that can be read but not with certainty. | `reason`, `cert`. |
| `damage` | Surviving text on a damaged part of the source. | `agent`: `fading`, `fire`, `hole`, `rubbing`, `tear`, `water`, or `x-`. `degree`, `extent`, `unit`. |

`cert` (certainty) takes `high`, `medium`, `low` or `unknown`.

All four may appear in `verse`, `p`, `l`, `q`, `note`, `seg`, `inscription` and `rdg`, and inside `w` for part of a word:

<!-- check: fragment -->
```xml
<verse osisID="Isa.40.3">A voice cries: prepare
  <supplied reason="lost" source="MT" cert="medium">the way of the LORD</supplied>
  <gap reason="lost" extent="3" unit="words"/>
  make <unclear reason="damage">s</unclear>traight
  <damage agent="hole">in the desert</damage>.</verse>
```

A reconstruction that crosses a verse boundary uses the milestone form of `supplied`, like any other milestoneable element (chapter 10). Letters supplied inside a word go inside the `w`:

<!-- check: fragment -->
```xml
<verse osisID="Isa.40.4"><supplied sID="s1" reason="lost" source="MT"/>Every valley</verse>
<verse osisID="Isa.40.5">shall be <w lemma="strong:H5375">ex<supplied reason="lost">alted</supplied></w><supplied eID="s1"/>.</verse>
```

Use `supplied` for text that is missing from the source and restored by the editor. Words a translator adds for sense, which no source ever had, remain `transChange type="added"` (section 13.15).

### 20.3. Readings: app, lem and rdg

A variation unit, `app`, holds the competing readings of one place in the text. It may appear wherever text may, inside a verse, a line or a note. It contains an optional `lem`, the reading the edition prints, followed by one or more readings, `rdg` (or groups of them, `rdgGrp`). Each reading names its witnesses with `wit`, and may give its certainty with `cert`:

<!-- check: fragment -->
```xml
<verse osisID="Isa.40.6">A voice says: <app>
    <lem wit="MT">and he said</lem>
    <rdg wit="Q1QIsaa">and I said</rdg>
  </app>, What shall I cry?</verse>
```

Ketiv and qere (#43) are two readings of one variation unit, typed `ketiv` and `qere`:

<!-- check: fragment -->
```xml
<verse osisID="Isa.40.7"><app>
    <rdg type="ketiv" wit="MT">wʾmr</rdg>
    <rdg type="qere" wit="MT">wʾmrh</rdg>
  </app> what shall I cry</verse>
```

There may be any number of readings in one `app` (#44), so software that offers one variant at a time, such as SWORD's variants option, can number them.

Existing documents that put `rdg` or `rdgGrp` inside a `note` (section 13.11) remain valid. For new work, `app` is recommended, because it keeps the printed reading and its alternatives together in the text.

### 20.4. Where the elements may appear

`gap`, `supplied`, `unclear`, `damage` and `app` may appear in `verse`, `p`, `l`, `q`, `note`, `seg`, `inscription` and `rdg`. All but `app` may also appear in `w`. `witness` appears only in `work`. `supplied` is also a valid value of `milestoneStart@type`.

### 20.5. Displaying the new elements

Software that does not know these elements will often show their content as plain text. For `supplied` text that is exactly what must not happen: the reader would see a reconstruction as if it were the surviving text. Software that displays OSIS should therefore show the elements as follows. "Must" marks what the principle at the head of this chapter requires; "should" marks the recommended display.

| Element | Display |
|---|---|
| `supplied` | **Must** be shown in square brackets: `[the way of the LORD]`. For the milestone form, the opening bracket goes at the `sID` and the closing one at the `eID`. Software may add a style (such as a lighter colour) and may show `reason`, `source` and `cert` on request. |
| `gap` | **Should** be shown as an ellipsis, `…`. Where the edition's own text also uses ellipses, software may write it in brackets, `[…]`, to keep the two apart. Software may add the extent: `[… 3 words]`. |
| `unclear` | **Should** be shown with a mark of uncertainty that does not hide the text, such as a dotted underline or a dot below each letter. |
| `damage` | **Should** be shown as ordinary text; a mark is optional. |
| `app` | **Must** show one reading in the text and the others apart from it, in a note or an apparatus, each with its witnesses. The reading in the text is the `lem`, or the first `rdg` when there is no `lem`. Readings must never be run together in the text. |
| `cert="low"` | **Should** be shown with a question mark after the element's text, or another sign of doubt. |
| `witness` | Where a reading or reconstruction is shown with its witnesses, **should** show the content of the `witness` element (the printed siglum), not its `ID`. |

So the verse in the first example of section 20.2 would be shown as:

> A voice cries: prepare [the way of the LORD]? … make ṣtraight in the desert.

These conventions are a simplified form of the Leiden conventions used in editions of ancient texts, where square brackets also mark restored text.

**SWORD 1.9.0.** `osis2mod` stores these elements in a module unchanged, but SWORD's display filters do not know them: they drop the tags and keep the words. Supplied text is then shown as if it survived, a gap disappears, and the readings of an `app` are run together in the text. SWORD's "Textual Variants" option acts only on its own markup, `seg type="x-variant"` with `subType="x-1"` or `"x-2"`, not on `app`. Do not build a SWORD module from a document that uses these elements until SWORD's filters follow this section. In the meantime, build it from a copy prepared by `tools/osis-sword-prep.py`, which writes the elements as text and markup SWORD already shows:

| Element | In the prepared copy |
|---|---|
| `supplied` | its text in square brackets |
| `gap` | `[…]` (or another text, set with `--gap`) |
| `unclear` | each letter with a dot below |
| `damage` | plain text |
| `app` | the printed reading in the text, and every reading with its witnesses in a footnote (`note type="variant"`). With `--app variants`, a unit of exactly two readings becomes SWORD's own `x-variant` pair instead, without its witnesses. |

```
tools/osis-sword-prep.py MyEdition.osis.xml -o MyEdition.sword.osis.xml
osis2mod modules/texts/ztext/myedition MyEdition.sword.osis.xml -z -v KJV
```

The prepared copy is for building only: keep the original as the source. The test is `tools/sword/tc-display.sh`, its results are in `reports/sword-tc-display-2026-12-07.md`, and `tools/sword/check-sword-prep.sh` checks the prepared copy in SWORD on every change to the repository.
