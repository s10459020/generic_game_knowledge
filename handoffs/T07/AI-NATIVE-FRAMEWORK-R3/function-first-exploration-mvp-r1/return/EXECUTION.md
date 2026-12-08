# Execution record

Delivery: `GGK-R3-FUNCTION-FIRST-EXPLORATION-MVP-R1`  
Branch: `handoff/arc-06`  
Base: `c7afb88bc17d9fd51e2e2030af5424b3dab4da71`

## Commands actually run

```text
python -m unittest -v mvp.test_function_first_mvp
python -m mvp.function_first_mvp init <isolated-run>/workspace --scope riftbreaker --request "Can one Biomass Powerplant support one Carbonium Factory?"
python -m mvp.function_first_mvp query <isolated-run>/workspace "Can one biomass powerplant supply one Carbonium Factory?"
python -m mvp.function_first_mvp enumerate mvp/fixture --prefix .
python -m mvp.function_first_mvp read-block mvp/fixture objects/sample.ent --start 0 --length 32
```

## Result

- `4` tests passed; raw output is in `mvp/run_r1_20261208/TEST_OUTPUT.txt`.
- Init persisted an isolated workspace with one accepted historical literal projection, one candidate unresolved gap and one historical question.
- The changed question reused the stored question/projection join and returned `conditional`, `answer: null`, evidence references and a semantic-answer demand.
- Fixture enumeration found `2` files; the bounded read returned `32` bytes with SHA-256 `28e6df73a2bd5a45b90995144685d701c549d8b3e088a67b8e56cb707418df5`.
- Traversal, over-limit and symlink checks are exercised by the unit tests.

## Failure and repair

The first test invocation failed because the test imported a module as if `mvp` were the current directory. The package marker and absolute package import were added, then the complete suite was rerun and passed. This initial failure is not represented as a pass.

## Re-run

From the repository root, run the commands above. The source fixture is deliberately non-game and only proves adapter behavior. A real source may be supplied later through an explicit lawful root; no fixed Riftbreaker path is assumed.

