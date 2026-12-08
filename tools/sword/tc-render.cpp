// Render the TCTest module (tests/sword/tc-display.osis.xml) through SWORD's OSIS filters: raw, plain, XHTML,
// HTMLHREF and RTF, then Isa 40:6 and 40:8 under each "Textual Variants" option. Built and run by tools/sword/tc-display.sh.
#include <swmgr.h>
#include <swmodule.h>
#include <markupfiltmgr.h>
#include <versekey.h>
#include <iostream>
using namespace sword;
int main(int argc, char **argv) {
  if (argc < 2) { std::cerr << "usage: tc-render MODULE_DIR\n"; return 2; }
  const char *names[] = {"raw","plain","XHTML","HTMLHREF","RTF"};
  char fmts[] = {FMT_PLAIN, FMT_PLAIN, FMT_XHTML, FMT_HTMLHREF, FMT_RTF};
  for (int f = 0; f < 5; f++) {
    SWMgr mgr(argv[1], true, new MarkupFilterMgr(fmts[f]));
    SWModule *m = mgr.getModule("TCTest");
    if (!m) { std::cerr << "no module\n"; return 1; }
    std::cout << "===== " << names[f] << "\n";
    for (int v = 1; v <= 8; v++) {
      VerseKey k("Isa.40.1"); k.setVerse(v); m->setKey(k);
      if (f == 0) std::cout << v << ": " << m->getRawEntry() << "\n";
      else std::cout << v << ": " << m->renderText().c_str() << "\n";
    }
  }
  // variants option, on Isa 40:6 (an app, or after --prep --app variants an x-variant pair) and 40:8 (x-variant)
  for (const char *opt : {"Primary Reading","Secondary Reading","All Readings"}) {
    SWMgr mgr(argv[1], true, new MarkupFilterMgr(FMT_PLAIN));
    mgr.setGlobalOption("Textual Variants", opt);
    SWModule *m = mgr.getModule("TCTest");
    for (int v : {6, 8}) {
      VerseKey k("Isa.40.1"); k.setVerse(v); m->setKey(k);
      std::cout << "variants=" << opt << " " << v << ": " << m->renderText().c_str() << "\n";
    }
  }
}
