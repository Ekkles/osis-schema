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

### Corrections
- E5: `TEIform` on `lb` is now `lb` (was `milestone`), on `speaker` is now `speaker` (was `sp`, TEI's speech element). **Breaking** only for a document that sets these fixed attributes to the old values.
- E6: `a@href` typed as `xs:anyURI` (was `xs:string`).

### Pending for the rule file
- E10: a `div` inside `verse` must be in milestone form.
