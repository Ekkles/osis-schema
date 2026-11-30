# Tests
- `pass/` — documents that must validate against `schema/osisCore.2.1.2.xsd`.
- `fail/` — documents that must not.
Each fix adds at least one file to each, named after its item (e.g. `pass/n19-transChange-in-inscription.xml`, `fail/e2-empty-ref-segment.xml`), with a comment giving the item number.
Run `tools/validate.sh`. GitHub Actions runs it on every push.
