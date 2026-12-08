# T21 ITERATION-DEPTH-R1 execution

## Authority and source

- Fixed REQUEST: `8696fb09c2f53bd0f508c5a3cbf646f8251707b3`, `handoffs/T21/ITERATION-DEPTH-R1/REQUEST.md`.
- Source: AppID `780310`, BuildID `22623738`, manifest SHA-256 `4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37`.
- Existing T20 return was reused. No whole-catalog rescan or new authorization gate was performed.

## Commands and raw results

1. `python t21_iteration_depth.py`

   ```json
   {"status": "pass", "output": "E:\\Desktop\\riftbreaker-codex\\t21_return_r1", "research_rows": 45, "before_after_scopes": 9, "source_building_rows": 6, "guide_options": 4}
   ```

2. `python t21_iteration_verify.py`

   Raw result is preserved in `VERIFY.stdout.json`. It reports `status: verified`, 45 corrected research rows, 330 research relationships, 6 source-building rows, 4 Guide alternatives, 0 corrected self-prerequisites, and direct native checks for the energy family, Carbonium Factory, representative weapon stats, crafting data and the research node.

3. `python t21_iteration_query.py`

   Query output is reproducible from the returned projections; it is not an additional source scan.

## Test notes

The first verifier run stopped at a harness regex assertion while locating the target ResearchNode. The verifier was corrected to locate the native node by its exact source line and rerun successfully. No source-data failure occurred. The verifier uses direct native ZIP reads and does not compare the result to the projection itself.

## Not executed

- No game launch, gameplay, runtime observation, Lua execution, save-state manipulation or modding.
- No public upload of full native members or restricted originals.
- No full-game semantic interpretation, CK077/CK078 closure or final Guide claim.

