# T21 MECHANISM-ITERATION-R2 execution

- Native reads used the authorized local Steam snapshot only.
- The extractor read selected ZIP members directly and wrote member SHA-256 locators plus small contexts; it did not publish complete native members.
- The persisted projection was consumed by the query process.
- The independent verifier reopened the local ZIPs with a separate line-oriented method and checked negative identity/context cases.
- No game executable, Lua runtime, gameplay or restricted original was used.

See `EXECUTION.json` and the three `*.stdout.json` files for the recorded command results.

