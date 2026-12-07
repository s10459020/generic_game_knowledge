# T11 K-DIAG result

Task: T11 K-DIAG — diagnose, minimally repair and verify the real K case
Status: completed local repair and verification
Main authority: 644942b99568974bd01ecd8ba50ce073c1c2577d
AGENTS blob: 357a0ad25bac859422a06ffaea662ca22367a4f2
ACTIVE blob: c2ad14839167b77a9a7a4416123ab515707e9434
REQUEST blob: 7463ce94f6012586c08802775bb728981a01bd4d
Fixed R2 candidate blob: 93b0840affe45092f7973bc1e4d390ec0d04d0e3
Fixed R2 verifier blob: a939e5b4c4dd1f2e4af43faa047d056897c2132e
Independent reader blob: cae76432fd3bff8ec5e9f9733c2e24ec9461999e
Work branch: handoff/arc-06
Work start: dd55a1cf80f6df5cfd2c0784eb34de33fddaef3d
Allowed return path: handoffs/T11/return/K-DIAG/

## Diagnosis

The read-only fixed diagnostic ran against the actual authorized source and returned `status=diagnosed`, exit 0. K is not structurally unclosed and has one `BuildingDesc`; it has two top-level `EntityBlueprint` roots:

- lines 2–414, outer path `"buildings/resources/carbonium_factory"`, directly owns `BuildingDesc` lines 6–32;
- lines 417–425, outer path `"buildings/resources/carbonium_factory_shard"`, directly owns only `MeshDesc`.

The prior fixed parser rejected K because it required one root globally. The diagnostic is preserved as `K_DIAGNOSTIC.json` without complete source text.

## Minimal repair

The patched candidate selects the unique top-level root that directly owns the sole `BuildingDesc`. It keeps all roots in the structural scan and rejects zero or multiple owning roots. No first-root fallback, ambiguity suppression, source rewrite or semantic interpretation was introduced. The exact change is documented in `K_DIAG_PATCH.md`; the patched candidate is `STATIC_WIKI.py`.

## Independent order and actual verification

After fixing the candidate, the independent PowerShell/.NET reader was run first:

    pwsh -NoProfile -File ./INDEPENDENT_EXPECTED.ps1 -GameRoot GAME_ROOT | Set-Content -Encoding utf8 INDEPENDENT_KFIX_RAW.json

It exited 0 and produced the same source revision and member digests. The fixed verifier was then run:

    python ./VERIFY_STATIC01.py --game-root GAME_ROOT --expected ./INDEPENDENT_KFIX_RAW.json

It exited 0 with `status=pass`. The complete output is `VERIFIED_KFIX.json`.

Real results: P passed 31/31 checks; K passed 31/31 checks. Both matched independent member, occurrence, central index, bytes, SHA-256, identity tokens, four parent ranges, default time, qualification, script reference, ordered direct resources, effective unknown, wrong revision rejection and invalid occurrence rejection.

Additional fixed verifier synthetic controls were run after the real verification: exit 0, `status=pass`, 27/27 checks. They are controls only and are saved as `SYNTHETIC_KFIX.json`, not game evidence.

Environment: Python 3.10.7, PowerShell 7.7.0, .NET 11.0.0. Source revision: AppID 780310, BuildID 22623738, manifest SHA-256 `4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37`; K member SHA-256 `d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b`.

## Boundary

The original R2 failure and main fixed files remain unchanged. This return contains only the minimal repair and evidence under the K-DIAG path. No gameplay, behavior observation, game modification, full parser, effective payment/construction inference, T04 work or formal broader Target/Task acceptance was performed.

