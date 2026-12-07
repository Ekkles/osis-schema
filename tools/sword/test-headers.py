#!/usr/bin/env python3
"""Prove that generated SWORD headers work in SWORD.

  test-headers.py DIR

DIR holds registry entries (<name>.xml) and the headers v11n.py built from them (canon_user_*.h).
This compiles one program against libsword that includes every header, registers each system with
VersificationMgr::registerVersificationSystem, and asks SWORD to map every verse to KJVA. The
result is then checked against the registry entries with verify-registry.py.
Needs g++, pkg-config and libsword-dev.
"""
import os, re, subprocess, sys, tempfile
d = sys.argv[1]
here = os.path.dirname(os.path.abspath(__file__))
headers = sorted(f for f in os.listdir(d) if f.startswith("canon_user_") and f.endswith(".h"))
regs = []
for h in headers:
    text = open(os.path.join(d, h)).read()
    m = re.search(r'registerVersificationSystem\("([^"]+)",[\s*]*(\w+), (\w+), (\w+), (\w+)\);', text)
    regs.append((h,) + m.groups())
cpp = ['#include <defs.h>', '#include <versificationmgr.h>', '#include <cstdio>', 'using namespace sword;']
cpp += [f'#include "{os.path.abspath(os.path.join(d, h))}"' for h, *_ in regs]
cpp += ['int main() {', '  VersificationMgr *mgr = VersificationMgr::getSystemVersificationMgr();',
        '  const VersificationMgr::System *kjva = mgr->getVersificationSystem("KJVA");']
for h, name, ot, nt, vm, mp in regs:
    cpp.append(f'  mgr->registerVersificationSystem("{name}", {ot}, {nt}, {vm}, {mp});')
cpp.append('  const char *names[] = {' + ", ".join(f'"{r[1]}"' for r in regs) + '};')
cpp.append('''  for (unsigned n = 0; n < sizeof(names)/sizeof(*names); n++) {
    const VersificationMgr::System *s = mgr->getVersificationSystem(names[n]);
    printf("SYSTEM\\t%s\\n", names[n]);
    for (int b = 0; b < s->getBookCount(); b++) {
      const VersificationMgr::Book *bk = s->getBook(b);
      printf("BOOK\\t%s\\t%s\\t%s\\t", bk->getOSISName(), bk->getLongName(), bk->getPreferredAbbreviation());
      for (int c = 1; c <= bk->getChapterMax(); c++) printf("%s%d", c > 1 ? " " : "", bk->getVerseMax(c));
      printf("\\n");
    }
    for (int b = 0; b < s->getBookCount(); b++) {
      const VersificationMgr::Book *bk = s->getBook(b);
      for (int c = 1; c <= bk->getChapterMax(); c++) for (int v = 1; v <= bk->getVerseMax(c); v++) {
        const char *book = bk->getOSISName(); int ch = c, vs = v, ve = v;
        s->translateVerse(kjva, &book, &ch, &vs, &ve);
        printf("MAP\\t%s.%d.%d\\t%s.%d.%d\\t%d\\n", bk->getOSISName(), c, v, book, ch, vs, ve);
      }
    }
  }
}''')
t = tempfile.mkdtemp()
open(os.path.join(t, "t.cpp"), "w").write("\n".join(cpp) + "\n")
flags = subprocess.run(["pkg-config", "--cflags", "--libs", "sword"], capture_output=True, text=True, check=True).stdout.split()
subprocess.run(["g++", "-o", os.path.join(t, "t"), os.path.join(t, "t.cpp")] + flags, check=True)
with open(os.path.join(t, "dump.tsv"), "w") as f:
    subprocess.run([os.path.join(t, "t")], stdout=f, check=True)
sys.exit(subprocess.run([sys.executable, os.path.join(here, "verify-registry.py"), d, os.path.join(t, "dump.tsv")]).returncode)
