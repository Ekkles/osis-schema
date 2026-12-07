#!/usr/bin/env python3
"""Build the OSIS 2.1.2 manual from the converted 2006 manual.

    tools/manual/build-manual.py            # writes manual/OSIS-2.1.2-User-Manual.md
    tools/manual/build-manual.py --check    # fails if the committed file is out of date

Input:  manual/OSIS-2.1.1-User-Manual.md (the 2006 manual converted by pdf2md.py, not edited by hand)
        manual/additions/*.md            (new chapters and appendices)
Output: manual/OSIS-2.1.2-User-Manual.md

Every correction is listed in EDITS below, with the item it answers. Each must match exactly once in its section,
so a correction can never silently stop applying. Each leaves a marker comment (<!-- 2.1.2: ITEM -->) in the
output, and the list of corrections is generated into Appendix P.1.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAN = ROOT / "manual"
SRC = MAN / "OSIS-2.1.1-User-Manual.md"
OUT = MAN / "OSIS-2.1.2-User-Manual.md"
ADD = MAN / "additions"

SCHEMA = "https://crosswire.org/osis/osisCore.2.1.2.xsd"
LIST = "https://www.crosswire.org/mailman/listinfo/sword-devel"
ISO639 = "https://www.loc.gov/standards/iso639-2/"
IANA = "https://www.iana.org/assignments/language-subtag-registry/language-subtag-registry"
BCP47 = "https://www.rfc-editor.org/info/bcp47"


def m(item):
    return f"<!-- 2.1.2: {item} -->"


# (item, section heading it lies under, description for Appendix P, old text, new text)
# section None means the whole document. A marker is appended to `new` unless it already holds one, or the
# edit is inside a code block (then the marker goes before the block: see BLOCK_MARKS).
EDITS = [
    # ---- contact addresses and links
    ("Links", "## Foreword", "The OSIS Users' Group and bibletechnologies addresses no longer work; replaced by the sword-devel list and crosswire.org/osis.",
     "join the OSIS Users' Group. To do so, send mail to osis-user@whi.wts.edu, setting the Subject line to \"subscribe\". Online information about OSIS is also available at http://www.bibletechnologies.org and http://www.bibletechnologieswg.org.",
     f"join the sword-devel mailing list ({LIST}), where OSIS is now discussed. Online information about OSIS is available at https://crosswire.org/osis/."),
    ("Links", "## Foreword", "The osis-editors address no longer works; replaced by the sword-devel list.",
     "should be addressed to to osis-editors@bibletechnologieswg.org.",
     "should be sent to the sword-devel mailing list, sword-devel@crosswire.org."),
    ("Links", "## 2. Getting started", "The two web-based validators named in 2006 no longer exist; replaced by xmllint.",
     "you can still validate your OSIS document using a web based validator. These validators allow you to select a file on your local computer and its schema and the service will validate it for your. Two such services are: http://apps.gotdotnet.com/xmltools/xsdvalidator/, and http://tools.decisionsoft.com/schemaValidate.html.",
     "you can still validate your OSIS document with a command-line validator such as `xmllint`, which comes with the free libxml2 library: `xmllint --noout --schema osisCore.2.1.2.xsd MyBible.osis.xml`. (The two web-based validators this manual named in 2006 no longer exist.)"),
    ("Links", "## 3. Some authoring tools", "Apache FOP's address has moved.",
     "(http://xml.apache.org/fop/.",
     "(https://xmlgraphics.apache.org/fop/)."),
    ("Links", "## 5. XML and OSIS declarations", "Namespace examples: schemaLocation pointed at a misspelled, non-existent domain; now the 2.1.2 schema at crosswire.org. The namespace name is unchanged.",
     "http://www.bibltechnolgologies.net/OSIS/osisCore.2.1.1.xsd", SCHEMA, 2),
    ("Links", "## 4. Your First OSIS Document", "First example: schemaLocation pointed at a misspelled, non-existent domain; now the 2.1.2 schema at crosswire.org.",
     "http://www.bibltechnolgologies.net/OSIS/osisCore.2.1.xsd", SCHEMA),
    ("Links", "## 5. XML and OSIS declarations", "Local validation: corrected the misspelled schema address and mentioned the imported xml.xsd.",
     "Note that the URL to the location of the OSIS schema is given. This means that you must be connected to the WWW in order to validate a document. For local use, you must have a local copy of the schema in the same directory as your document. In that case, http://www.bibltechnolgologies.net/OSIS/osisCore.2.1.xsd\" becomes, osisCore.2.1.xsd\".",
     f"Note that the URL to the location of the OSIS schema is given. A validator may fetch the schema from that address, which needs a connection to the Internet. For local use, keep a copy of the schema, and of `xml.xsd`, which it imports, in the same directory as your document. In that case, `{SCHEMA}` becomes `osisCore.2.1.2.xsd`."),
    ("Version", "## 5. XML and OSIS declarations", "Version named in the namespace section.",
     "to start encoding texts using OSIS 2.1.1.", "to start encoding texts using OSIS 2.1.2."),
    ("Vulg", "## 5. XML and OSIS declarations", "Reserved name \"Vugl\" is a misspelling of Vulg, the name SWORD uses for the Vulgate's versification.",
     "- `Vugl` Vulgate", "- `Vulg` Vulgate"),
    ("A2", "## 5. XML and OSIS declarations", "The promised schema for versification systems is now the versification registry (chapter 21).",
     "OSIS is developing a schema for declaring versification systems formally, and for declaring some systems in terms of others. This will enable programs to map between systems. However, at this time we merely reserve the names above for some systems we know to be substantially different and important.",
     "The 2006 edition promised a schema for declaring versification systems formally, and for declaring some systems in terms of others, so that programs could map between systems. OSIS 2.1.2 provides it as a registry of versification systems, each mapped to KJVA, which includes most of the names above; see chapter 21."),
    ("Links", "## 5. XML and OSIS declarations", "ISO 639 and IANA language-code addresses updated.",
     "- ISO 639: http://lcweb.loc.gov/standards/iso639-2/langhome.html, or\n- IANA: ftp://ftp.isi.edu/in-notes/iana/assignments/languages/tags",
     f"- ISO 639: {ISO639}, or\n- IANA: {IANA}"),
    ("Links", "##### 7.2.14.1. subject classification systems", "The osis-editors address no longer works.",
     "notify the OSIS editors (osis-editors@bibletechnologieswg.org)", "notify the sword-devel mailing list (sword-devel@crosswire.org)"),
    ("Found in conversion", "## 7. work", "Misspelled end tag `</identifer>` in the work example (twice).",
     "</identifer>", "</identifier>", 2),
    ("Found in conversion", "#### 7.2.10. description", "Misspelled start tag `<decription>`.",
     "<decription>", "<description>"),
    # ---- #25 head in div
    ("#25", "### 7.5. The div Element", "`head` is not allowed directly in `div`; the examples now use `title`.",
     "The `head` element follows the `div` element and is used to provide the title for a book or chapter.",
     "The `title` element follows the start of the `div` element and is used to provide the title for a book or chapter. (Earlier editions showed a `head` element here, which the schema does not allow directly in a `div`.)"),
    ("#25", "### 7.5. The div Element", None,
     "<head>New Testament</head>\n<div type=\"book\">\n      <head>Matthew</head>\n           <chapter>\n                <head>Chapter 1</head>",
     "<title>New Testament</title>\n<div type=\"book\">\n      <title>Matthew</title>\n           <chapter>\n                <title>Chapter 1</title>"),
    ("#25", "### 7.5. The div Element", None,
     "      <head>Mark</head>\n           <chapter>\n                <head>Chapter 1</head>",
     "      <title>Mark</title>\n           <chapter>\n                <title>Chapter 1</title>"),
    ("#25", "### 7.5. The div Element", None,
     "It should be noted that `head` elements in the example", "It should be noted that `title` elements in the example"),
    ("#25", "### 7.5. The div Element", None,
     "<div type=\"section\"><head>Divorce</head>", "<div type=\"section\"><title>Divorce</title>"),
    # ---- #23 p milestoneable
    ("#23", "#### 8.1.1. Elements allowed in p elements", "`p` is milestoneable from 2.1.2.",
     "It is not a milestoneable element. It allows for mixed (text and element) content.",
     "In OSIS 2.1.1 it is not a milestoneable element; from OSIS 2.1.2 it is (section 19.3). It allows for mixed (text and element) content."),
    # ---- #24 milestoneable list
    ("#24", "## 10. Elements that cross other elements", "`div` added to the list of milestoneable elements (the schema always allowed it); `p` and `supplied` added for 2.1.2.",
     "- `closer`\n- `foreign`\n- `l`\n- `lg`\n- `q`\n- `salute`\n- `seg`\n- `signed`\n- `speech`\n- `verse`",
     "- `closer`\n- `div`\n- `foreign`\n- `l`\n- `lg`\n- `p` (from OSIS 2.1.2)\n- `q`\n- `salute`\n- `seg`\n- `signed`\n- `speech`\n- `supplied` (from OSIS 2.1.2)\n- `verse`"),
    # ---- #59
    ("#59", "#### 11.5.2. l", "Psalm 7 example: `divineName` needs no invented type (and `type='yhwh'` is invalid); the text is \"Lord\", which software sets in small capitals.",
     "<title>The <divineName type='x-yhwh'>LORD</divineName> Always Does", "<title>The <divineName>Lord</divineName> Always Does"),
    ("#59", "#### 11.5.2. l", None,
     "You, <divineName\n               type='yhwh'>LORD</divineName> God,", "You, <divineName>Lord</divineName> God,"),
    # ---- #57
    ("#57", "## 12. milestone", "Page break milestone type is `pb`, not `page`.",
     "`<milestone type=\"page\" n=\"3\"/>`", "`<milestone type=\"pb\" n=\"3\"/>`"),
    ("Links", "## 12. milestone", "The osis-editors address no longer works.",
     "please send a note to osis-editors@bibletechnologieswg.org.", "please send a note to the sword-devel mailing list, sword-devel@crosswire.org."),
    # ---- #64
    ("#64", "### 13.4. divineName", "`divineName` is not the same as USFM's `\\nd`.",
     "```xml\n<divineName>El Shaddai</divineName>\n```",
     "```xml\n<divineName>El Shaddai</divineName>\n```\n\n**Note:** `divineName` is not the same as USFM's `\\nd` marker, although Appendix F maps one to the other. `\\nd` is a character style, used mainly to set a name such as \"Lord\" in small capitals. `divineName` marks a name of the Deity whatever its typography; how it is displayed is left to the software. Text marked `\\nd` that is not a divine name should not become `divineName`."),
    # ---- #58
    ("#58", "### 13.14. seg", "`<word>` is not an OSIS element; the word element is `w`.",
     "<word><seg>W:</seg><seg>R74W.XA</seg></word>", "<w><seg>W:</seg><seg>R74W.XA</seg></w>"),
    ("#58", "### 13.17. w", "`<word>` is not an OSIS element; also a missing quotation mark.",
     "<word gloss=\"s:H325>Ahasuerus</word>", "<w gloss=\"s:H325\">Ahasuerus</w>"),
    # ---- section 16
    ("Found in conversion", None, "Chapter 16 was numbered as a section of chapter 15 in the 2006 document's outline.",
     "### 16. osisRefs", "## 16. osisRefs"),
    ("Found in conversion", "### 16.1. Fine Grained References", "Grain parameters are written in square brackets, as in Appendix K.4 and the schema; round brackets are invalid.",
     "    grainType(parameters)", "    grainType[parameters]"),
    ("Found in conversion", "### 16.1. Fine Grained References", None,
     "    Matt.1.1@cp(3)-Matt.1.1@cp(12)", "    Matt.1.1@cp[3]-Matt.1.1@cp[12]"),
    ("#53", "### 16.1. Fine Grained References", "Documented the occurrence number of a string grain, and the 2.1.2 grain changes (#51, #52).",
     "If the string is not found, the user agent must warn the user, and may offer to suggest a best guess (for example, by searching again while ignoring case, whitespace, punctuation, accents, spelling variation, etc).",
     "If the string is not found, the user agent must warn the user, and may offer to suggest a best guess (for example, by searching again while ignoring case, whitespace, punctuation, accents, spelling variation, etc).\n\nTo point at a later occurrence of the string, add its number in a second pair of square brackets: `Gen.1.1@s[the][2]` is the second \"the\" in the verse. From OSIS 2.1.2 the string may contain any characters except `]` and white space, and a span is written as a range, `@s[first]-[last]` (section 19.6)."),
    ("Links", "## 18. Conclusion", "The OSIS Users' Group and bibletechnologies addresses no longer work.",
     "Please join the OSIS Users' Group. To do so, send mail to osis-user@whi.wts.edu, setting the Subject line to \"subscribe\". Online information about OSIS is also available at http://www.bibletechnologies.org and http://www.bibletechnologieswg.org.",
     f"Please join the sword-devel mailing list ({LIST}), where OSIS is now discussed. Online information about OSIS is available at https://crosswire.org/osis/."),
    # ---- Appendix A
    ("Found in conversion", "- `a`:", "Attribute name `subtype` is `subType`.", "**subtype**", "`subType`"),
    # ---- Appendix B
    ("Links", "### Appendix B.1 Global attributes", "Language and country code addresses updated; RFC 1766 is now BCP 47.",
     "particularly IETF RFC 1766, **Tags for the Identification of Languages.**",
     f"particularly IETF RFC 1766, **Tags for the Identification of Languages** (now BCP 47, {BCP47})."),
    ("Links", "### Appendix B.1 Global attributes", None,
     "http://www.oasis-open.org/cover/iso639a.html", ISO639),
    ("Links", "### Appendix B.1 Global attributes", None,
     "http://www.oasis-open.org/cover/country3166.html", "https://www.iso.org/iso-3166-country-codes.html"),
    ("Links", "### Appendix B.1 Global attributes", None,
     "http://www.iana.org/assignments/language-tags.", IANA + "."),
    ("Links", "### Appendix B.1 Global attributes", None,
     "(see http://www.ethnologue.com/codes/).", "(see https://iso639-3.sil.org/, where SIL maintains them as ISO 639-3)."),
    ("Links", "#### Appendix B.2.2 date", "GeoCities closed in 2009; Gregorian and Julian links replaced.",
     "http://www.geocities.com/calendopaedia/gregory.htm", "https://www.webexhibits.org/calendars/calendar-christian.html"),
    ("Links", "#### Appendix B.2.2 date", None,
     "http://www.geocities.com/calendopaedia/julian.htm", "https://www.webexhibits.org/calendars/calendar-christian.html"),
    ("#33", "#### Appendix B.2.2 date", "Ethiopian calendar added in 2.1.2.",
     "- `Gregorian` Standard calendar", "- `Ethiopian` The calendar of the Ethiopian and Eritrean churches. (Added in OSIS 2.1.2.)\n- `Gregorian` Standard calendar"),
    ("Links", "#### Appendix B.2.5 language", "Language-code addresses updated.",
     "http://www.ietf.org/rfc/rfc1766.txt", BCP47 + " (BCP 47, which replaced RFC 1766)"),
    ("Links", "#### Appendix B.2.5 language", None,
     "http://www.oasis-open.org/cover/iso639.html", ISO639),
    ("Links", "#### Appendix B.2.5 language", None,
     "http://lcweb.loc.gov/standards/iso639-2/langhome.html", ISO639),
    ("Links", "#### Appendix B.2.5 language", None,
     "http://www.linguistlist.org/.", "https://linguistlist.org/."),
    ("Links", "#### Appendix B.2.5 language", None,
     "http://www.ethnologue.com/codes/ (the definitive site for language codes).",
     "https://iso639-3.sil.org/ (SIL's codes, now maintained as ISO 639-3)."),
    ("#37", "#### Appendix B.2.7 name", "Name types ethnic, book and calendric added in 2.1.2.",
     "- `geographic` Name of a place or location.",
     "- `book` Name of a book. (Added in OSIS 2.1.2.)\n- `calendric` Name of a month, day or other unit of a calendar. (Added in OSIS 2.1.2.)\n- `ethnic` Name of a people or ethnic group. (Added in OSIS 2.1.2.)\n- `geographic` Name of a place or location."),
    ("#39", "#### Appendix B.2.10 titles", "Recommended custom values for chapter labels and descriptions.",
     "- `sub` Use for subparts of a title.",
     "- `sub` Use for subparts of a title.\n\nTwo custom values are in common use and are recommended, so that software can expect one spelling: `x-chapterLabel`, for a chapter label such as \"Chapter 3\" (USFM `\\cl`), and `x-chapterDescription`, for a description of a chapter's contents (USFM `\\cd`)."),
    # ---- Appendix F
    ("#39", "## Appendix F USFM to OSIS Mapping", "`\\cl` maps to `title[@type=\"x-chapterLabel\"]` (was the misspelled and invalid `title type=\"chatperLabel\"`).",
     "| title type=\"chatperLabel\" |", "| `title[@type=\"x-chapterLabel\"]` |"),
    ("#64", "## Appendix F USFM to OSIS Mapping", "`\\nd` row points to the note in section 13.4.",
     "| `nd` | `divineName` | nd...nd\\* - Character - Name of Deity |",
     "| `nd` | `divineName` (see the note in section 13.4) | nd...nd\\* - Character - Name of Deity |"),
    ("#56", "#### Appendix D.1.1 English Editions (prefix \"en:\")", "Added English translations published after 2006.",
     "- `YLT` Young's Literal Translation of the Bible",
     "- `YLT` Young's Literal Translation of the Bible\n\nAdded in OSIS 2.1.2, for translations published after the 2006 list:\n\n- `BSB` Berean Standard Bible\n- `CEB` Common English Bible\n- `CSB` Christian Standard Bible\n- `EHV` Evangelical Heritage Version\n- `LEB` Lexham English Bible\n- `MEV` Modern English Version\n- `NABRE` New American Bible, Revised Edition\n- `NRSVue` New Revised Standard Version, Updated Edition\n- `TLV` Tree of Life Version"),
    ("Links", "## Appendix G USMARC Relator Codes", "Relator code list moved.",
     "http://lcweb.loc.gov/marc/relators/re0002r1.html.", "https://id.loc.gov/vocabulary/relators.html."),
    # ---- #54
    ("#54", "### Appendix J.3 Extension (optional)", "Replaced the \"other examples?\" placeholder; documented that an extension has only one `!`.",
     "- other examples?",
     "- Ps.4.1!title.note.a ID for note a on the title of Psalm 4.\n\nThe extension may have several parts separated by periods, but only one exclamation mark: `Ps.4.1!title!note.a` is not valid."),
    ("#54", "### Appendix K.3 Extension (optional)", None,
     "- other examples?",
     "- Ps.4.1!title.note.a osisRef for note a on the title of Psalm 4.\n\nThe extension may have several parts separated by periods, but only one exclamation mark: `Ps.4.1!title!note.a` is not valid."),
    ("#53", "### Appendix K.4 Grains (optional)", "Documented the occurrence number of a string grain, and the 2.1.2 grain changes (#51, #52).",
     "it was decided that word level matching would meet most users needs.",
     "it was decided that word level matching would meet most users needs.\n\nIf a string occurs more than once, a number in a second pair of square brackets selects the occurrence: `RSV:Gen.1.1@s[the][2]` points at the second \"the\". From OSIS 2.1.2 a string may hold any characters except `]` and white space, such as hyphens and other punctuation, and a span of words is written as a range of two strings: `@s[first]-[last]` (section 19.6)."),
]



def section_bounds(text, heading):
    if heading is None:
        return 0, len(text)
    i = text.find("\n" + heading)
    if i < 0:
        sys.exit(f"section not found: {heading}")
    i += 1
    lvl = len(heading) - len(heading.lstrip("#")) if heading.startswith("#") else 7
    if heading.startswith("#"):
        pat = re.compile(r"\n#{1,%d} " % lvl)
        mt = pat.search(text, i + len(heading))
        j = mt.start() if mt else len(text)
    else:  # a list item: up to the next item at the same level or a heading
        mt = re.compile(r"\n(- `|#)").search(text, i + len(heading))
        j = mt.start() if mt else len(text)
    return i, j


def in_code(text, pos):
    return text.count("```", 0, pos) % 2 == 1


def add_marker(text, pos, item):
    """Put the item's marker at the end of the paragraph, list or table that holds text position pos."""
    end = text.find("\n\n", pos)
    if end < 0:
        end = len(text.rstrip("\n"))
    start = text.rfind("\n\n", 0, pos) + 2
    block = text[start:end]
    mark = m(item)
    if block.rstrip().endswith(mark) or (mark + "\n") in text[end:end + len(mark) + 4]:
        return text
    first = block.lstrip()
    if re.match(r"(- |\||\d+\. |#|```)", first):
        return text[:end] + "\n\n" + mark + text[end:]
    return text[:end] + " " + mark + text[end:]


def apply(text):
    log = []
    for e in EDITS:
        item, sec, desc, old, new = e[:5]
        count = e[5] if len(e) > 5 else 1
        a, b = section_bounds(text, sec)
        part = text[a:b]
        n = part.count(old)
        if n != count:
            sys.exit(f"{item} in {sec!r}: expected {count} match(es), found {n}:\n{old[:120]}")
        pos = a + part.find(old)
        if in_code(text, pos):
            # mark the code block once
            fence = text.rfind("```xml", 0, pos)
            if fence < 0:
                fence = text.rfind("```", 0, pos)
            mark = m(item) + "\n"
            if not text[:fence].endswith(mark):
                text = text[:fence] + mark + text[fence:]
                a += len(mark)
                b += len(mark)
                part = text[a:b]
            part = part.replace(old, new)
        else:
            part = part.replace(old, new)
            text = text[:a] + part + text[b:]
            text = add_marker(text, pos + len(new), item)
            if desc:
                log.append((item, sec, desc))
            continue
        text = text[:a] + part + text[b:]
        if desc:
            log.append((item, sec, desc))
    return text, log


def curly_quotes(text):
    """#55: curly quotation marks used as attribute delimiters in examples become straight ones."""
    n = 0

    def fix(mt):
        nonlocal n
        n += 1
        return '="' + mt.group(1) + '"'

    text = re.sub(r"=[”“]([^”“\n]*)[”“]", fix, text)
    # two examples with broken syntax around a curly quotation mark
    for old, new in [
        ("<milestone type=\"cQuote\" marker='”'\">", "<milestone type=\"cQuote\" marker='”'>"),
        ("<q sID=\"q.Dan.83\"/ marker=\"'\">", "<q sID=\"q.Dan.83\" marker=\"'\"/>"),
    ]:
        if text.count(old) != 1:
            sys.exit(f"#55: expected one match for {old}")
        text = text.replace(old, new)
    # mark each code block that changed
    return text, n


def mark_curly(orig, text):
    """Put a #55 marker before each code block, and after each paragraph, whose content changed."""
    ob = re.split(r"(```xml\n.*?```|\n\n)", orig, flags=re.S)
    nb = re.split(r"(```xml\n.*?```|\n\n)", text, flags=re.S)
    assert len(ob) == len(nb)
    out = []
    for o, nw in zip(ob, nb):
        if o == nw:
            out.append(nw)
        elif nw.startswith("```xml"):
            out.append(m("#55") + "\n" + nw)
        elif re.match(r"(- |\||\d+\. )", nw.lstrip()):
            out.append(nw + "\n\n" + m("#55"))
        else:
            out.append(nw + " " + m("#55"))
    return "".join(out)


def build():
    src = SRC.read_text()
    # title and "about this edition" replace the 2006 title lines
    head_end = src.index("\n## Foreword")
    text = (ADD / "00-title.md").read_text().rstrip() + "\n" + src[head_end:]

    before = text
    text, nq = curly_quotes(text)
    text = mark_curly(before, text)
    # inline code and table cells that changed get a marker at the end of their paragraph
    text, log = apply(text)
    log.insert(0, ("#55", None, f"Curly quotation marks used as attribute delimiters in examples replaced by straight ones ({nq} places); two examples with a misplaced `/` or a stray quotation mark corrected."))

    # new chapters before Appendix A, Appendix A.1 before Appendix B, Appendix P at the end
    chapters = "".join((ADD / f).read_text().rstrip() + "\n\n" for f in
                       ["19-changes.md", "20-textual-criticism.md", "21-versification.md", "22-rules.md"])
    k = text.index("\n## Appendix A OSIS Elements")
    text = text[:k] + "\n" + chapters.rstrip() + "\n" + text[k:]
    k = text.index("\n## Appendix B Alphabetical list")
    text = text[:k] + "\n" + (ADD / "A1-new-elements.md").read_text().rstrip() + "\n" + text[k:]

    p = ["## Appendix P Corrections in this edition", "",
         "This appendix answers #61, which asked for a list of corrections. Each correction is marked in the Markdown "
         "source with a comment naming its item, such as `<!-- 2.1.2: #57 -->`. Item numbers are those of the OSIS 2.1.2 "
         "proposal. \"Links\" are addresses that no longer work, replaced by their current equivalents. \"Found in "
         "conversion\" are errors found while converting the manual, not filed as requests.", "",
         "### Appendix P.1 Corrections made", "",
         "| Item | Where | Correction |", "|---|---|---|"]
    for item, sec, desc in log:
        where = (sec or "whole manual").replace("`", "")
        where = "Appendix A, " + where[2:].rstrip(":") if where.startswith("- ") else where.lstrip("# ")
        p.append(f"| {item} | {where} | {desc.replace('|', chr(92) + '|')} |")
    p.append("")
    p.append("Request #60 (the order of `creator` and `contributor` in the work example) needs no correction: from OSIS 2.1.2 the children of `work` may appear in any order (#6).")
    p.append("")
    p.append((ADD / "P-noticed.md").read_text().rstrip())
    text = text.rstrip() + "\n\n" + "\n".join(p) + "\n"
    text = table_of_contents(text)
    return text


def table_of_contents(text):
    toc = ["## Contents", ""]
    for mt in re.finditer(r"^(#{2,3}) (.+)$", text, re.M):
        lvl, title = len(mt.group(1)), mt.group(2)
        if title in ("Contents", "About this edition"):
            continue
        if title.startswith("Appendix") and lvl == 3:
            continue
        anchor = re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")
        toc.append(("" if lvl == 2 else "   ") + f"- [{title}](#{anchor})")
    k = text.index("\n## Foreword")
    return text[:k] + "\n" + "\n".join(toc) + "\n" + text[k:]


if __name__ == "__main__":
    out = build()
    if "--check" in sys.argv:
        if OUT.read_text() != out:
            sys.exit("manual/OSIS-2.1.2-User-Manual.md is out of date: run tools/manual/build-manual.py")
        print("manual up to date")
    else:
        OUT.write_text(out)
        print(f"wrote {OUT.relative_to(ROOT)}")
