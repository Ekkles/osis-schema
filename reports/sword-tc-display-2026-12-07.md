# How SWORD 1.9.0 handles the textual-criticism elements (A3), 7 December 2026

Run with `tools/sword/tc-display.sh`, which builds a module from `tests/sword/tc-display.osis.xml` (valid against
`osisCore.2.1.2.xsd`, no rule-file findings) with `osis2mod` and renders it through SWORD's own filters.

## Result
- **osis2mod keeps the elements.** Every `supplied`, `gap`, `unclear`, `damage`, `app`, `lem` and `rdg` is stored in the
  module unchanged, attributes included (the "raw" lines below).
- **SWORD's display filters drop them.** The plain, XHTML, HTMLHREF and RTF filters do not know these elements. They
  remove the tags and keep the words, so:
  - supplied text is shown as if it survived, with nothing to mark it (verses 1, 4–5);
  - a gap disappears, leaving a double space (verse 2);
  - unclear and damaged text look like ordinary text (verse 3);
  - every reading of an `app` is run together into the text: "and he saidand I said" (verse 6), and ketiv and qere
    become "wʾmrwʾmrh" (verse 7). XHTML, HTMLHREF and RTF set each `rdg` in italics, because they already italicize
    `rdg` wherever it appears.
- SWORD's "Textual Variants" option does not act on `app`. It works only on SWORD's own markup,
  `seg type="x-variant"` with `subType="x-1"` or `"x-2"` (verse 8), which shows the first reading by default and
  the second on request. That markup has two readings at most and no witnesses.

So, until SWORD's filters learn the new elements, a module that uses them would show reconstructed text as if it
survived and run competing readings into the text. That is the silent merging the proposal rules out.

## Interim conversion
`tools/osis-sword-prep.py` writes a copy that SWORD 1.9.0 displays correctly; `tools/sword/check-sword-prep.sh`
checks it in SWORD (run with `tools/sword/tc-display.sh --prep` to see the output).

## Output (the document as it is)
```
SWORD 1.9.0
===== raw
1: Comfort <supplied reason="lost" source="MT">ye, comfort ye</supplied> my people.
2: Speak <gap extent="3" reason="lost" unit="words"/> to Jerusalem.
3: make <unclear reason="damage">s</unclear>traight <damage agent="hole">in the desert</damage>.
4: <supplied reason="lost" sID="s1"/>Every valley
5: shall be exalted<supplied eID="s1"/>.
6: A voice says: <app><lem wit="MT">and he said</lem><rdg wit="Q1QIsaa">and I said</rdg></app>, What shall I cry?
7: <app><rdg type="ketiv" wit="MT">wʾmr</rdg><rdg type="qere" wit="MT">wʾmrh</rdg></app> what shall I cry <chapter eID="gen2" osisID="Isa.40"/><div eID="gen1" osisID="Isa" type="book"/>
8: A voice says: <seg subType="x-1" type="x-variant">and he said</seg><seg subType="x-2" type="x-variant">and I said</seg>.
===== plain
1: Comfort ye, comfort ye my people.
2: Speak  to Jerusalem.
3: make straight in the desert.
4: Every valley
5: shall be exalted.
6: A voice says: and he saidand I said, What shall I cry?
7: wʾmrwʾmrh what shall I cry 
8: A voice says: and he said.
===== XHTML
1: Comfort ye, comfort ye my people.
2: Speak  to Jerusalem.
3: make straight in the desert.
4: Every valley
5: shall be exalted.
6: A voice says: and he said<span class="rdg">and I said</span>, What shall I cry?
7: <span class="rdg">wʾmr</span><span class="rdg">wʾmrh</span> what shall I cry 
8: A voice says: <span class="x-variant">and he said</span>.
===== HTMLHREF
1: Comfort ye, comfort ye my people.
2: Speak  to Jerusalem.
3: make straight in the desert.
4: Every valley
5: shall be exalted.
6: A voice says: and he said<i>and I said</i>, What shall I cry?
7: <i>wʾmr</i><i>wʾmrh</i> what shall I cry 
8: A voice says: and he said.
===== RTF
1: Comfort ye, comfort ye my people.
2: Speak to Jerusalem.
3: make straight in the desert.
4: Every valley
5: shall be exalted.
6: A voice says: and he said{\i1 and I said}, What shall I cry?
7: {\i1 wʾmr}{\i1 wʾmrh} what shall I cry 
8: A voice says: and he said.
variants=Primary Reading 8: A voice says: and he said.
variants=Secondary Reading 8: A voice says: and I said.
variants=All Readings 8: A voice says: and he saidand I said.
```

## Where the behaviour comes from
`src/modules/filters/swbasicfilter.cpp` (SWORD 1.9.0): a token that a filter's `handleToken` does not handle is
dropped unless the filter sets `passThruUnknownToken`, which the display filters do not; the text between the
tags is kept. `osisxhtml.cpp` and `osishtmlhref.cpp` italicize `rdg`; `osisvariants.cpp` acts only on
`seg type="x-variant"`.
