## 21. The versification registry

Chapter 17 explains why different versification systems exist, and section 5 reserved names for the major ones. The 2006 manual also promised "a schema for declaring versification systems formally, and for declaring some systems in terms of others". That schema never appeared, and in practice the versification systems built into SWORD became the ones OSIS documents use. OSIS 2.1.2 writes them down as data (A2), in the `versification/` folder published beside the schema.

### 21.1. Naming a document's versification

A document names its versification system in the `refSystem` element of its `work` declaration, as `Bible.` followed by the system's name:

<!-- check: document -->
```xml
<?xml version="1.0" encoding="UTF-8"?>
<osis xmlns="http://www.bibletechnologies.net/2003/OSIS/namespace">
  <osisText osisIDWork="RST" osisRefWork="Bible" xml:lang="ru">
    <header>
      <work osisWork="RST">
        <title>Russian Synodal Translation</title>
        <refSystem>Bible.Synodal</refSystem>
      </work>
    </header>
    <div type="book" osisID="Gen">
      <chapter osisID="Gen.1">
        <verse osisID="Gen.1.1">В начале сотворил Бог небо и землю.</verse>
      </chapter>
    </div>
  </osisText>
</osis>
```

The registered names are SWORD's 18 systems:

`Calvin`, `Catholic`, `Catholic2`, `DarbyFr`, `German`, `KJV`, `KJVA`, `Leningrad`, `Luther`, `LXX`, `MT`, `NRSV`, `NRSVA`, `Orthodox`, `Segond`, `Synodal`, `SynodalProt`, `Vulg`

and two of the names reserved in 2006 that SWORD lacks, `NA27` and `SamPent`. The rule file (R10) warns when `refSystem` names a system that is not registered.

The other names reserved in 2006 are settled as follows:

- **Vugl** was a misspelling. The Vulgate's system is `Vulg`.
- **Loeb** is not encoded. It names the citation schemes of classical literature, which are not arranged by book, chapter and verse.
- **NA27** follows the Nestle-Aland numbering as recorded in STEPBible's Translators Amalgamated Greek NT (TAGNT). It differs from KJVA in five places. One changes a verse count: Acts 19 has 40 verses, because the words English Bibles number 19:41 belong to 19:40 (the SBL Greek New Testament numbers them the same way). The others are whole-verse differences in 2 Corinthians 13, Philippians 1, 3 John and Revelation 12.

### 21.2. What a registry entry holds

Each system is one XML file. It lists the system's books in order, the number of verses in every chapter, and the rules that map its verses to KJVA, which serves as the common reference:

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

A mapping rule is an exception. A verse with no rule in its chapter has the same number in KJVA. A verse after a rule follows that rule, shifted by the same amount: after `Num.13.2` → `Num.13.1`, Num 13:3 is KJVA Num 13:2. Verse 0 is a psalm title. These are the rules SWORD itself applies, and the registry has been checked against the SWORD library verse by verse: for all 18 systems, the books, the verse counts and the KJVA mapping of every verse agree.

### 21.3. Defining a new system

A text whose versification is in no registered system does not need a change to SWORD. Its editor writes the system as a short text file, one line per book:

```
# name: x-DSS
# base: KJVA
[OT]
Gen: 31 25 24 26 32 22 24 22 29 32 32 20 18 24 21 16 27 33 38 18 34 24 20 67 34 35 46 22 35 43 55 32 20 31 29 43 36 30 23 23 57 38 34 34 28 34 31 22 33 26
Ps [Psalms]: 6 12 9
1QS [Community Rule]: 26 25 26
Ps.3.1 = Ps.3.0
Ps.3.2 = Ps.3.1
```

`tools/v11n.py` checks the file and builds both a registry entry and a SWORD header (`canon_*.h`) from it. A contributed system's name begins with `x-`, like any other custom OSIS value, so it cannot collide with a registered one, and a document names it as `<refSystem>Bible.x-DSS</refSystem>`. A book that no registered system has, such as the Community Rule above, needs its long name in square brackets.

Section 17's advice stands: a Bible that differs from a standard system only in small ways, such as verses split into parts "a" and "b", should keep the standard system and mark the differences with the existing reference syntax, not declare a new system.

### 21.4. Open questions

- SWORD's `MT` system has no mapping rules, so it treats MT numbering as KJV numbering where they differ (MT Gen 32:1 is KJV Gen 31:55). `SamPent`, which follows MT's numbering, inherits this. Adding MT-to-KJVA rules would correct both.
- NA27 was derived from TAGNT, not from a printed edition. A check of the whole system against a printed NA27 is still recommended.
- The registry's location and namespace (`https://crosswire.org/osis/versification`) are for CrossWire to confirm.
