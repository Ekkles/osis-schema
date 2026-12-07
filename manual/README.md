# OSIS User's Manual

| File | Holds |
| --- | --- |
| `OSIS-2.1.2-User-Manual.md` | The manual for OSIS 2.1.2 (draft): the 2006 text with its errata corrected, chapters 19–22 on what 2.1.2 adds, Appendix A.1 (new elements) and Appendix P (every correction). **Read this one.** |
| `OSIS-2.1.1-User-Manual.md` | The OSIS 2.1.1 User's Manual of 6 March 2006, converted from its PDF to Markdown and not otherwise changed. Kept so every correction can be checked with a diff. |
| `images/` | The 19 pictures of rendered Bible pages from the 2006 manual, used by both files. |
| `additions/` | The new chapters and appendices, as separate files. |

## How the manual is made
The 2.1.2 manual is generated; do not edit it by hand.

1. `tools/manual/pdf2md.py` converted the 2006 PDF (`OSIS_2.1.1-User_Manual_06March2006.pdf`) to `OSIS-2.1.1-User-Manual.md`. It reads the PDF's fonts: Courier for examples, bold for markup names and headings, and the PDF's outline for the section numbers. It needs PyMuPDF and pypdf, and was run once.
2. `tools/manual/build-manual.py` applies every correction, each listed in the script with the item it answers, and inserts the files in `additions/`. Each correction must match exactly once, so none can silently stop applying. It writes `OSIS-2.1.2-User-Manual.md` and generates Appendix P from its list.
3. `tools/manual/check-examples.py` validates the examples in the new chapters against the 2.1.2 schema and rule file.

`tools/validate.sh` runs steps 2 (as a check that the committed file is up to date) and 3. The manual errata about markup are also tested as schema tests: `tests/pass/manual-*` and `tests/fail/manual-*` each pair a corrected example with the 2006 one it replaces.

To change the manual, edit `build-manual.py` or a file in `additions/`, then run `tools/manual/build-manual.py`.

## Copyright
The 2006 manual is © American Bible Society, 2006, and was written by Patrick Durusau on its behalf. Unlike the schema, whose header states that it is "freely available for all purposes", the manual carries no licence statement. It has been distributed publicly with OSIS since 2006, and CrossWire publishes it at https://crosswire.org/osis/. Before 2.1.2 is released, CrossWire should confirm the terms on which the manual, and this corrected edition of it, may be published.
