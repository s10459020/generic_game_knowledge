# Execution record

All commands were run locally against the already-installed game data in read-only mode. `<GAME_ROOT>` is a documentation placeholder; no private local path is present in this return.

Tool versions:

- Python 3.10.7
- PowerShell 7.7.0
- Git 2.37.2.windows.2

Commands and observed results:

```text
python -m py_compile G01_RESEARCH.py
python G01_RESEARCH.py --game-root <GAME_ROOT> --output G01_PYTHON.json
=> status=pass; revision, consumer fingerprints, native fixed fingerprints, and research target checks passed; research_nodes=6

pwsh -NoProfile -File ./G01_INDEPENDENT.ps1 -GameRoot <GAME_ROOT> -Output G01_POWERSHELL.json
=> status=pass; revision, fixed fingerprints, creator context, base context, and research target checks passed

python G01_COMPARE.py
=> status=pass; Python and PowerShell locators, revision, contexts, research locator, and target presence matched; methods_distinct=true

python G01_DIFF.py --game-root <GAME_ROOT> --output G01_DIFF.json
=> status=pass; K00=425 lines, K03=428 lines, one non-equal opcode, one projected ResistanceComponent difference

python G01_PACKAGE.py
=> status=pass; native_cases=3; research_nodes=6; all independent checks passed
```

The Python method uses stdlib `zipfile` plus a bounded structural block parser. The independent PowerShell method uses .NET `ZipArchive` and separate line-context selection. The diff method uses Python stdlib `SequenceMatcher` on the two exact selected members. No full archive extraction was performed and no native bytes were written to the return package.

Failure/unfinished items: none for the bounded static scope. Runtime payment, placement, completion ordering, effective precedence, and concrete initial state remain unavailable under the fixed request and are recorded as limitations rather than guessed.

