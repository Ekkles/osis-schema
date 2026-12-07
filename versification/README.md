# Versification registry (OSIS 2.1.2, addition A2)

The 2006 manual promised a schema for declaring versification systems; it never appeared. In practice SWORD's
versification systems became the standard. This registry writes them down as data, one file per system, so that a
document can name its system and software other than SWORD can map between systems.

| File | Holds |
| --- | --- |
| `index.xml` | the registered systems |
| `<Name>.xml` | one system: its books in order, the verses in each chapter, and its mapping to KJVA |
| `osisVersification.xsd` | the schema for these files |
| `osis/` | systems the 2006 manual reserved that SWORD lacks: NA27 and SamPent, each with its `.v11n` source, registry entry and SWORD header |
| `contrib/` | contributed systems, defined as flat `.v11n` files with `tools/v11n.py` (see `contrib/README.md`) |

The 18 systems are SWORD 1.9.0's: Calvin, Catholic, Catholic2, DarbyFr, German, KJV, KJVA, LXX, Leningrad, Luther, MT,
NRSV, NRSVA, Orthodox, Segond, Synodal, SynodalProt, Vulg. They are generated from SWORD's `include/canon*.h` by
`tools/sword-canon-to-registry.py`, and checked against the compiled SWORD library by `tools/sword/verify-registry.py`
(books, chapter and verse counts, and the KJVA mapping of every verse in every system: all match).

The Debian/Ubuntu `libsword-dev` package installs only 15 of SWORD 1.9.0's 19 `canon*.h` files; the library itself
contains all 18 systems. The registry is built from the full source.

## The names the 2006 manual reserved
| Name | In the registry |
| --- | --- |
| NRSVA, KJV, LXX, MT, Synodal | SWORD systems of the same name |
| Vugl (Vulgate) | SWORD's `Vulg`. The manual's "Vugl" is a misspelling; the name to use is `Vulg` |
| NA27 | `osis/NA27.xml`. Verse counts from STEPBible's TAGNT (CC BY 4.0), whose references follow NRSV numbering and mark where Nestle-Aland differs; the only difference that changes a count is Acts 19 (40 verses). Mapped to KJVA at whole verses: Acts 19:40, 2 Cor 13:12–13, Phil 1:16–17 (the two verses are numbered the other way round), 3 John 1:15, Rev 12:18. Part-verse boundary differences are not mapped. Acts 19's 40 verses agree with the SBL Greek New Testament, which also ends the chapter at 19:40. A check of the whole system against a printed NA27 is still recommended. |
| SamPent | `osis/SamPent.xml`. Verse counts from the DT-UCPH Samaritan Pentateuch (CC BY-NC 4.0), which numbers the text in the MT system: every chapter has MT's verse count. It assigns no verse numbers to Exod 30:1–10 (a passage Samaritan manuscripts place after Exod 26:35) or Deut 34:2–3. No mapping rules, like SWORD's MT. |
| Loeb | not encoded. The manual describes it as the system "used for most classical literature"; classical works are cited by section schemes of their own, not by book, chapter and verse. |

SWORD's MT system has no mapping rules, so SWORD treats MT numbering as KJV numbering where they differ (for example
MT Gen 32:1 is KJV Gen 31:55). SamPent inherits that. Adding MT-to-KJVA rules would fix both; that is a question for the list.

## A system file
```xml
<versification name="Synodal" base="KJVA" source="SWORD 1.9.0: include/canon_synodal.h">
  <book osisID="Gen" name="Genesis" abbrev="Gen" testament="OT" verses="31 25 24 ..."/>
  ...
  <mapping to="KJVA">
    <map from="Num.13.1" to="Num.12.16"/>
    <map from="Num.13.2" to="Num.13.1"/>
    ...
  </mapping>
</versification>
```
`verses` lists the verses in each chapter; its length is the number of chapters.

## How the mapping rules are read
This is how SWORD 1.9.0 reads them (`VersificationMgr::System::translateVerse`), and the verification checks it verse by verse.

1. A verse with no rule in its chapter keeps its number: chapter and verse are the same in KJVA.
2. A rule `<map from="B.c.v" to="B.c2.v2"/>` says that verse `v` of chapter `c` is verse `v2` of chapter `c2` in KJVA.
   A range on either side (`Lev.14.55` to `Lev.14.55-Lev.14.56`) means one verse here is several in KJVA, or the reverse.
3. Later verses in the same chapter follow the last rule before them, shifted by the same amount: after
   `<map from="Num.13.2" to="Num.13.1"/>`, Num 13:3 is KJVA Num 13:2.
4. A rule only applies within its own chapter.
5. The book can change: `<map from="Dan.3.24" to="PrAzar.1.1"/>` (Synodal keeps the Prayer of Azariah inside Daniel).
6. Verse 0 is a psalm title: `<map from="Ps.3.1" to="Ps.3.0"/>` says Synodal counts the title as verse 1.

KJV and KJVA map to each other without rules. To map between two other systems, go through KJVA.

## Open questions for the list
- The namespace, `https://crosswire.org/osis/versification`, is a proposal.
- SWORD's `canon*.h` files are distributed under the GNU GPL version 2. The registry holds the same facts (book order,
  verse counts, verse correspondences) in another form. CrossWire should confirm the registry can carry the OSIS terms.
- Converting the registry to and from Paratext's `.vrs` files is not done yet.
