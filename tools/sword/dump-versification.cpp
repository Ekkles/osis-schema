// Dump every SWORD versification system and its mapping of every verse to KJVA, as SWORD computes it.
#include <versificationmgr.h>
#include <swbuf.h>
#include <cstdio>
using namespace sword;
int main() {
    VersificationMgr *mgr = VersificationMgr::getSystemVersificationMgr();
    const VersificationMgr::System *kjva = mgr->getVersificationSystem("KJVA");
    StringList names = mgr->getVersificationSystems();
    for (StringList::iterator it = names.begin(); it != names.end(); ++it) {
        const VersificationMgr::System *s = mgr->getVersificationSystem(it->c_str());
        printf("SYSTEM\t%s\t%d\t%d\n", it->c_str(), s->getBMAX()[0], s->getBMAX()[1]);
        for (int b = 0; b < s->getBookCount(); b++) {
            const VersificationMgr::Book *bk = s->getBook(b);
            printf("BOOK\t%s\t%s\t%s\t", bk->getOSISName(), bk->getLongName(), bk->getPreferredAbbreviation());
            for (int c = 1; c <= bk->getChapterMax(); c++) printf("%s%d", c > 1 ? " " : "", bk->getVerseMax(c));
            printf("\n");
        }
        for (int b = 0; b < s->getBookCount(); b++) {
            const VersificationMgr::Book *bk = s->getBook(b);
            for (int c = 1; c <= bk->getChapterMax(); c++) for (int v = 1; v <= bk->getVerseMax(c); v++) {
                const char *book = bk->getOSISName(); int ch = c, vs = v, ve = v;
                s->translateVerse(kjva, &book, &ch, &vs, &ve);
                printf("MAP\t%s.%d.%d\t%s.%d.%d\t%d\n", bk->getOSISName(), c, v, book, ch, vs, ve);
            }
        }
    }
}
