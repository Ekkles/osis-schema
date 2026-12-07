# Versification registry (OSIS 2.1.2, addition A2)

The 2006 manual promised a schema for declaring versification systems; it never appeared. In practice SWORD's
versification systems became the standard. This registry writes them down as data, one file per system, so that a
document can name its system and software other than SWORD can map between systems.

| File | Holds |
| --- | --- |
| `index.xml` | the registered systems |
| `<Name>.xml` | one system: its books in order, the verses in each chapter, and its mapping to KJVA |
| `osisVersification.xsd` | the schema for these files |
| `contrib/` | contributed systems, defined as flat `.v11n` files with `tools/v11n.py` (see `contrib/README.md`) |

The 18 systems are SWORD 1.9.0's: Calvin, Catholic, Catholic2, DarbyFr, German, KJV, KJVA, LXX, Leningrad, Luther, MT,
NRSV, NRSVA, Orthodox, Segond, Synodal, SynodalProt, Vulg. They are generated from SWORD's `include/canon*.h` by
`tools/sword-canon-to-registry.py`, and checked against the compiled SWORD library by `tools/sword/verify-registry.py`
(books, chapter and verse counts, and the KJVA mapping of every verse in every system: all match).

The Debian/Ubuntu `libsword-dev` package installs only 15 of SWORD 1.9.0's 19 `canon*.h` files; the library itself
contains all 18 systems. The registry is built from the full source.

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
- The 2006 manual also reserved NA27, SamPent, Vulgate and Loeb. SWORD has no NA27, SamPent or Loeb system; its Vulg
  is presumably the manual's Vulgate.
- Converting the registry to and from Paratext's `.vrs` files is not done yet.
