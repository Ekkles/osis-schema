<?xml version="1.0" encoding="UTF-8"?>
<!--
  OSIS 2.1.2 rule file (ISO Schematron, XSLT 1.0 query binding).

  Checks the rules that XSD 1.0 cannot express. Run it after XSD validation:
  a document is conformant OSIS 2.1.2 when it is valid against osisCore.2.1.2.xsd
  and this file reports no errors. Warnings flag likely mistakes.

  Each assertion carries the rule number used in the 2.1.2 proposal (R1, R3, ...)
  as the start of its id (R1-1, R1-2, ...), and role="error" or role="warning".

  Not yet implemented:
    R2  milestone pairs crossing containers needlessly (needs a precise definition)

  Licence: the same terms as OSIS 2.1.1.
-->
<sch:schema xmlns:sch="http://purl.oclc.org/dsdl/schematron"
            xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
            queryBinding="xslt" xml:lang="en">
  <sch:title>OSIS 2.1.2 rules</sch:title>
  <sch:ns prefix="o" uri="http://www.bibletechnologies.net/2003/OSIS/namespace"/>
  <sch:ns prefix="str" uri="http://exslt.org/strings"/>

  <!-- Milestones by element name and id. -->
  <xsl:key name="sid" match="*[@sID]" use="concat(local-name(), '|', @sID)"/>
  <xsl:key name="eid" match="*[@eID]" use="concat(local-name(), '|', @eID)"/>
  <!-- osisID values on container and start elements (an end milestone repeats its start's osisID). -->
  <!-- Books present in the document (R4 only checks references into books the document holds). -->
  <xsl:key name="book" match="*[local-name() = 'div'][@type = 'book'][@osisID]" use="normalize-space(@osisID)"/>
  <!-- Milestoned chapters by osisID. -->
  <xsl:key name="chapterStart" match="*[local-name() = 'chapter'][@sID]" use="normalize-space(@osisID)"/>
  <xsl:key name="osisid" match="*[@osisID][not(@eID)]" use="normalize-space(@osisID)"/>

  <!-- The OSIS 2.1.1 manual, Appendix C: normative book abbreviations, plus the further books in the
       versification registry (versification/*.xml): PssSol 1En Odes EsthGr AddPs EpLao. -->
  <sch:let name="books" value="' PssSol 1En Odes EsthGr AddPs EpLao Gen Exod Lev Num Deut Josh Judg Ruth 1Sam 2Sam 1Kgs 2Kgs 1Chr 2Chr Ezra Neh Esth Job Ps Prov Eccl Song Isa Jer Lam Ezek Dan Hos Joel Amos Obad Jonah Mic Nah Hab Zeph Hag Zech Mal Matt Mark Luke John Acts Rom 1Cor 2Cor Gal Eph Phil Col 1Thess 2Thess 1Tim 2Tim Titus Phlm Heb Jas 1Pet 2Pet 1John 2John 3John Jude Rev Bar AddDan PrAzar Bel SgThree Sus 1Esd 2Esd AddEsth EpJer Jdt 1Macc 2Macc 3Macc 4Macc PrMan Sir Tob Wis '"/>
  <!-- Versification names: the systems in versification/index.xml, then Loeb, which the 2006 manual reserved but the registry does not encode. -->
  <sch:let name="v11n" value="' KJV Leningrad MT KJVA NRSV NRSVA Synodal SynodalProt Vulg German Luther Catholic Catholic2 LXX Orthodox Calvin DarbyFr Segond NA27 SamPent Loeb '"/>
  <!-- Declared witnesses (A3). -->
  <sch:let name="witIDs" value="//o:work/o:witness/@ID"/>
  <!-- Does the document contain verses? R4 only applies to Bibles. -->
  <sch:let name="isBible" value="boolean(//o:verse)"/>

  <sch:pattern id="milestones">
    <!-- R1: every start milestone has exactly one matching end milestone of the same element, later in the document. -->
    <sch:rule context="o:*[@sID]">
      <sch:let name="k" value="concat(local-name(), '|', @sID)"/>
      <sch:assert id="R1-1" role="error" test="count(key('eid', $k)) &gt; 0">
        R1: start milestone &lt;<sch:value-of select="local-name()"/> sID="<sch:value-of select="@sID"/>"/&gt; has no matching eID.
      </sch:assert>
      <sch:assert id="R1-2" role="error" test="count(key('eid', $k)) &lt; 2">
        R1: start milestone &lt;<sch:value-of select="local-name()"/> sID="<sch:value-of select="@sID"/>"/&gt; has more than one matching eID.
      </sch:assert>
      <sch:assert id="R1-3" role="error" test="count(key('sid', $k)) = 1">
        R1: sID "<sch:value-of select="@sID"/>" is used by more than one &lt;<sch:value-of select="local-name()"/>&gt;.
      </sch:assert>
      <sch:assert id="R1-4" role="error" test="not(key('eid', $k)) or generate-id((. | key('eid', $k))[1]) = generate-id(.)">
        R1: the end milestone for &lt;<sch:value-of select="local-name()"/> sID="<sch:value-of select="@sID"/>"/&gt; comes before it.
      </sch:assert>
    </sch:rule>
    <sch:rule context="o:*[@eID]">
      <sch:assert id="R1-5" role="error" test="key('sid', concat(local-name(), '|', @eID))">
        R1: end milestone &lt;<sch:value-of select="local-name()"/> eID="<sch:value-of select="@eID"/>"/&gt; has no matching sID.
      </sch:assert>
    </sch:rule>
  </sch:pattern>

  <sch:pattern id="identifiers">
    <!-- R3: osisID values are unique within the document. -->
    <sch:rule context="o:*[@osisID][not(@eID)]">
      <sch:assert id="R3-1" role="error" test="count(key('osisid', normalize-space(@osisID))) = 1">
        R3: osisID "<sch:value-of select="@osisID"/>" is used more than once.
      </sch:assert>
    </sch:rule>
  </sch:pattern>

  <sch:pattern id="references">
    <!-- R4: a reference with no work prefix, into a book this document holds, points at an osisID that exists (both ends of a range). -->
    <sch:rule context="o:reference[@osisRef][not(contains(@osisRef, ':'))][not(contains(normalize-space(@osisRef), ' '))]">
      <sch:let name="r" value="normalize-space(@osisRef)"/>
      <sch:let name="a0" value="substring-before(concat($r, '-'), '-')"/>
      <sch:let name="b0" value="substring-after($r, '-')"/>
      <sch:let name="a" value="substring-before(concat($a0, '@'), '@')"/>
      <sch:let name="b1" value="substring-before(concat($b0, '@'), '@')"/>
      <!-- "@s[first]-[last]" is a span within one verse, not a range of verses. -->
      <sch:let name="b" value="substring($b1, 1, number(not(starts-with($b0, '['))) * string-length($b1))"/>
      <sch:assert id="R4-1" role="warning" test="not($isBible) or not(key('book', substring-before(concat($a, '.'), '.'))) or key('osisid', $a)">
        R4: osisRef "<sch:value-of select="@osisRef"/>" points at "<sch:value-of select="$a"/>", which is not an osisID in this document.
      </sch:assert>
      <sch:assert id="R4-2" role="warning" test="not($isBible) or $b = '' or not(key('book', substring-before(concat($b, '.'), '.'))) or key('osisid', $b)">
        R4: osisRef "<sch:value-of select="@osisRef"/>" ends at "<sch:value-of select="$b"/>", which is not an osisID in this document.
      </sch:assert>
    </sch:rule>
  </sch:pattern>

  <sch:pattern id="books">
    <!-- R5: book names come from the normative list or the versification registry. A warning: a document may use a book no registered system has. -->
    <sch:rule context="o:div[@type='book'][@osisID] | o:chapter[@osisID][not(@eID)] | o:verse[@osisID][not(@eID)]">
      <sch:let name="t" value="substring-before(concat(normalize-space(@osisID), ' '), ' ')"/>
      <sch:let name="id" value="concat(substring-after($t, ':'), substring($t, 1, number(not(contains($t, ':'))) * string-length($t)))"/>
      <sch:let name="book" value="substring-before(concat($id, '.'), '.')"/>
      <sch:assert id="R5-1" role="warning" test="contains($books, concat(' ', $book, ' '))">
        R5: "<sch:value-of select="$book"/>" is not an OSIS book name in the manual or the versification registry.
      </sch:assert>
    </sch:rule>
  </sch:pattern>

  <sch:pattern id="versification">
    <!-- R10: a refSystem of the form Bible.NAME names a registered versification system, a name the 2006 manual reserved,
         or a contributed system (Bible.x-NAME, defined by a .v11n file published with the text).
         A warning: 2.1.1 allowed any value, and SWORD takes the versification from the module's .conf file. -->
    <sch:rule context="o:refSystem[starts-with(normalize-space(.), 'Bible.')]">
      <sch:let name="n" value="substring-after(normalize-space(.), 'Bible.')"/>
      <sch:assert id="R10-1" role="warning" test="contains($v11n, concat(' ', $n, ' ')) or starts-with($n, 'x-')">
        R10: refSystem "<sch:value-of select="normalize-space(.)"/>" does not name a registered versification system.
      </sch:assert>
    </sch:rule>
  </sch:pattern>

  <sch:pattern id="witnesses">
    <!-- R11 (A3): wit and source name declared witnesses; readings in a variation unit say whose they are. -->
    <sch:rule context="o:rdg[@wit] | o:lem[@wit]">
      <sch:assert id="R11-1" role="error" test="not(str:tokenize(normalize-space(@wit), ' ')[not(. = $witIDs)])">
        R11: wit="<sch:value-of select="@wit"/>" names a witness that is not declared in the header.
      </sch:assert>
    </sch:rule>
    <sch:rule context="o:supplied[@source]">
      <sch:assert id="R11-2" role="error" test="not(str:tokenize(normalize-space(@source), ' ')[not(. = $witIDs)])">
        R11: source="<sch:value-of select="@source"/>" names a witness that is not declared in the header.
      </sch:assert>
    </sch:rule>
    <sch:rule context="o:app/o:rdg | o:app/o:rdgGrp/o:rdg">
      <sch:assert id="R11-3" role="warning" test="@wit or @witness">
        R11: a reading in a variation unit does not say which witness has it (wit).
      </sch:assert>
    </sch:rule>
  </sch:pattern>

  <sch:pattern id="verses">
    <!-- R6: a verse's osisID agrees with its enclosing chapter (container or milestoned). -->
    <sch:rule context="o:verse[@osisID][not(@eID)][ancestor::o:chapter[@osisID][not(@sID)][not(@eID)]]">
      <sch:let name="t" value="substring-before(concat(normalize-space(@osisID), ' '), ' ')"/>
      <sch:let name="id" value="concat(substring-after($t, ':'), substring($t, 1, number(not(contains($t, ':'))) * string-length($t)))"/>
      <sch:let name="c" value="normalize-space(ancestor::o:chapter[@osisID][not(@sID)][not(@eID)][1]/@osisID)"/>
      <sch:assert id="R6-1" role="error" test="starts-with($id, concat($c, '.'))">
        R6: verse "<sch:value-of select="$id"/>" is not in its chapter "<sch:value-of select="$c"/>".
      </sch:assert>
    </sch:rule>
    <sch:rule context="o:verse[@osisID][not(@eID)]">
      <!-- Milestoned chapters: the verse lies between the start and end of the chapter its osisID names. -->
      <sch:let name="t" value="substring-before(concat(normalize-space(@osisID), ' '), ' ')"/>
      <sch:let name="id" value="concat(substring-after($t, ':'), substring($t, 1, number(not(contains($t, ':'))) * string-length($t)))"/>
      <sch:let name="c" value="concat(substring-before($id, '.'), '.', substring-before(substring-after($id, '.'), '.'))"/>
      <sch:let name="cs" value="key('chapterStart', $c)"/>
      <sch:let name="ce" value="key('eid', concat('chapter|', $cs/@sID))"/>
      <sch:assert id="R6-2" role="error"
                  test="not($cs) or (generate-id(($cs | .)[1]) = generate-id($cs) and (not($ce) or generate-id((. | $ce)[last()]) = generate-id($ce)))">
        R6: verse "<sch:value-of select="$id"/>" lies outside chapter "<sch:value-of select="$c"/>".
      </sch:assert>
    </sch:rule>
  </sch:pattern>

  <sch:pattern id="content">
    <!-- R7 (#10, #11; A3): these elements must not be empty unless milestoned. A w carrying lemma or morph may be empty (the KJV marks untranslated words this way). -->
    <sch:rule context="o:note | o:abbr | o:q | o:seg | o:title | o:w | o:hi | o:name | o:divineName | o:foreign | o:transChange | o:catchWord | o:rdg | o:reference | o:l | o:p | o:item | o:speaker | o:inscription | o:mentioned | o:supplied | o:unclear | o:damage | o:lem">
      <sch:assert id="R7-1" role="error"
                  test="* or normalize-space() or @sID or @eID or (self::o:w and (@lemma or @morph))">
        R7: &lt;<sch:value-of select="local-name()"/>&gt; is empty.
      </sch:assert>
    </sch:rule>
  </sch:pattern>

  <sch:pattern id="words">
    <!-- R8 (#12): at most one divineName in a w. -->
    <sch:rule context="o:w">
      <sch:assert id="R8-1" role="error" test="count(.//o:divineName) &lt;= 1">
        R8: a &lt;w&gt; holds more than one &lt;divineName&gt;.
      </sch:assert>
    </sch:rule>
  </sch:pattern>

  <sch:pattern id="milestone-only">
    <!-- R9 (E4): chapter inside l, lg or list only in milestone form. -->
    <sch:rule context="o:chapter[parent::o:l or parent::o:lg or parent::o:list]">
      <sch:assert id="R9-1" role="error" test="(@sID or @eID) and not(node())">
        R9: &lt;chapter&gt; inside &lt;<sch:value-of select="local-name(..)"/>&gt; must be a milestone (sID or eID, no content).
      </sch:assert>
    </sch:rule>
    <!-- R12 (E10): div inside verse only in milestone form. -->
    <sch:rule context="o:div[parent::o:verse]">
      <sch:assert id="R12-1" role="error" test="(@sID or @eID) and not(node())">
        R12: &lt;div&gt; inside &lt;verse&gt; must be a milestone (sID or eID, no content).
      </sch:assert>
    </sch:rule>
  </sch:pattern>
</sch:schema>
