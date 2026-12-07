# G01-CONSTRUCTION R2 execution

All operations were local, read-only ZIP member reads. `<GAME_ROOT>` is a documentation placeholder. No gameplay, Lua execution, modification, full extraction, or native payload publication was performed.

Tool versions:

- Python 3.10.7
- PowerShell 7.7.0
- Git 2.37.2.windows.2

Commands and actual results:

```text
python -m py_compile G01_R2_RESEARCH.py
python G01_R2_RESEARCH.py --game-root <GAME_ROOT> --output G01_R2_PYTHON.json
=> exit 0; status=pass; 17 targets; fixed revision/fingerprints, dual consumer versions, command/placement candidates, research nodes, and same-name diff passed

pwsh -NoProfile -File ./G01_R2_INDEPENDENT.ps1 -GameRoot <GAME_ROOT> -Output G01_R2_POWERSHELL.json
=> exit 0; status=pass; fixed fingerprints, dual consumers, command/placement candidates, and research targets passed

python G01_R2_COMPARE.py
=> exit 0; status=pass; 17 target locators, 9 consumer files, 3 research files, contexts and method distinction matched

python G01_R2_PACKAGE.py
=> exit 0; status=pass; O02–O06 and O08=partial with evidence; O07=unresolved with checked negative evidence
```

The Python method also performed the bounded keyword scan for construction/status/payment candidates and the structural K00/K03 comparison. The PowerShell method independently re-read exact entries and selected contexts. Raw local outputs remain local and are not part of the public return.

