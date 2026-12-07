### Appendix A.1 Elements added in OSIS 2.1.2

All of these are optional and are described in chapter 20. Each also takes the global attributes of Appendix B.1.

- `app`: A variation unit: the competing readings of one place in the text. Contains an optional `lem` followed by one or more `rdg` or `rdgGrp` elements, and no text of its own. May appear in `verse`, `p`, `l`, `q`, `note`, `seg`, `inscription` and `rdg`.
- `damage`: Surviving text on a damaged part of the source. Attributes: `agent`, `degree`, `extent`, `unit`.
- `gap`: An empty element marking text that is lost, illegible or left out, where nothing is supplied. Attributes: `reason`, `extent`, `unit`, `cert`.
- `lem`: The reading an edition prints, as the first child of `app`. Attributes: `wit`, `cert`, `type`.
- `supplied`: Text the editor has reconstructed or restored. Milestoneable. Attributes: `reason`, `source`, `cert`. Must be shown to the reader as supplied (section 20.5).
- `unclear`: Text that can be read but not with certainty. Attributes: `reason`, `cert`.
- `witness`: Declares a manuscript, edition or other source, in `work`. Its content is the siglum as printed. Attributes: `ID` (required), `osisRef`.

`gap`, `supplied`, `unclear` and `damage` may appear wherever `app` may, and also inside `w`.

Attributes added to existing elements in 2.1.2: `cell@rows`, `cell@cols` (#41), `rdg@wit` and `rdg@cert` (A3), `transChange@osisRef` (#40), `w@phonetic` (#42). `rdg@witness` is deprecated in favour of `rdg@wit`.
