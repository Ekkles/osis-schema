# Contributed versification systems

Anyone can define a versification system as a short text file, check it, and publish it with their text. Nobody has
to compile it into SWORD first. Contributed systems live here, one folder per contributor (`contrib/<namespace>/`),
apart from the registered SWORD systems one level up.

## 1. Write the flat file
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
- `# name:` is required. A contributed system's name starts with `x-`, like other OSIS custom values, so it cannot
  collide with a registered one. A document names it as `<refSystem>Bible.x-DSS</refSystem>`.
- One line per book, in order: the OSIS book name, an optional long name in square brackets (required for a book no
  registered system has), then the number of verses in each chapter.
- `[OT]` and `[NT]` lines mark the sections; without them, New Testament books are recognised by name.
- Mapping lines say where this system's verses are in KJVA, as exceptions: `Num.13.1 = Num.12.16`. A verse with no
  rule in its chapter keeps its number; later verses follow the last rule before them, shifted by the same amount.
  Ranges are written `Lev.14.55 = Lev.14.55-56`. Verse 0 is a psalm title. See `../README.md`.

Starting from Paratext? `tools/v11n.py from-vrs MyBible.vrs --name x-MyBible` converts the books and verse counts.
A `.vrs` file's mapping lines map to Paratext's "Original" versification, not KJVA, so they are kept as comments for
you to rewrite. Starting from a registered system? `tools/v11n.py export versification/KJV.xml -o x-Mine.v11n`
gives you a file to edit.

## 2. Check it
    tools/v11n.py check x-DSS.v11n

Errors (nothing is written until they are fixed): a missing name, a chapter with no verses, a book listed twice, a new
book without a long name, a mapping from a chapter the system does not have, a range that runs backwards, a mapping
into another book this system also has. Warnings: a book name the manual and registry do not know, a mapping past the
last verse of a chapter, mapping lines out of order, two rules starting at the same verse.

## 3. Build it
    tools/v11n.py build x-DSS.v11n --namespace your-name

This writes `versification/contrib/your-name/x-DSS.xml` (the registry entry) and
`versification/contrib/your-name/canon_user_your_name_x_DSS.h` (the same system as a SWORD header).

## 4. Prove the SWORD header works
    tools/sword/test-headers.py versification/contrib/your-name

With `libsword-dev` installed, this compiles a program against SWORD that registers the system at run time
(`VersificationMgr::registerVersificationSystem`) and checks that SWORD maps every verse to KJVA exactly as the
registry entry says. A header that passes can be offered to CrossWire already tested.
