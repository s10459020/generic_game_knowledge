# MSRC-02 R2 native acceptance run

Status: PASS. This is the fixed native-only acceptance; the R2 engine and verification scripts were read from fixed commit `2881ed7d645382f8bbe7bcee43b5f92c8a10d65e` and were not modified.

## Fixed authority

- Branch: `handoff/arc-06`
- Fixed request: `handoffs/T08/return/MSRC-02/R2/native/REQUEST.md`
- Fixed input commit: `803d8cdcb77ce4af3ef8d1ba40044fad8a9a9f10`
- Engine blob: `897c4a432e2205a8922dc8d56295f3ebd55f7834`
- `verify_compat.py` blob: `842c3554f22173e3382e25a19398075175f4fe73`
- `verify_native.py` blob: `634e6b0632116a1d092016b674185ee1aee4d812`
- Revision: AppID `780310`, BuildID `22623738`, manifest SHA-256 `4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37`

## Actual execution

The local game directory was supplied through the runtime argument; it is not recorded in the public output.

```text
python -m py_compile ENGINE.py verify_compat.py verify_native.py
python verify_native.py --game-root <legitimately available local game directory> --output native-result.json
python verify_compat.py native-view.json compat-result.json
```

Observed results:

- Python: 3.10.7
- compile exit: 0
- `verify_native.py`: printed `103 103`, exit 0
- historical compatibility: 94/94, exit 0
- native-specific: 9/9, all true
- failed assertions: none
- human intervention during acquisition or assertion evaluation: none; no manual result editing or source selection was performed

The nine native-specific checks were: five definitions, three candidate groups, two-source K agreement, K03 quicksand token, K00 quicksand unknown, shard unknown, effective payment unknown, wrong BuildID rejection, and nonexistent-member rejection. The fixed run acquired three real source occurrences and retained five definition occurrences.

## Public boundary and remaining uncertainty

`native-result.json` is a checked public projection. It contains source fingerprints/locators, native tokens, definitions, claims, adjudications, traces, checks, and public view data; it does not contain native byte payloads, credentials, or the local game path. The intentionally nonexistent member was rejected as absent by the actual source call.

No game modification, Lua execution, gameplay, runtime observation, or full extraction was performed. Effective configuration/payment, loader precedence, inheritance/merge semantics, units, and runtime identity remain unknown. CK010/CK027 are not declared complete by this handoff.
