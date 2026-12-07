# MSRC-01 R1 collaboration and execution record

## Roles

- User/Chat research side: supplied the fixed delivery, authorized scope, and required evidence categories; retains semantic interpretation and CK completion decisions.
- Codex: read main authority files, reused the existing authorized local game source, ran the two static acquisition/verification methods, produced the public projection, and prepared the branch return.
- GitHub connector: created blobs/tree/commit and moved `handoff/arc-06` with an expected-head lease; no public source files outside the authorized return path were changed.

## Actual commands

```powershell
pwsh -NoProfile -File .\MSRC_CAPTURE.ps1 -GameRoot D:\Gamer_Platform\Steam\steamapps\common\Riftbreaker -Output MSRC_CAPTURE.json 2>&1 | Tee-Object -FilePath MSRC_CAPTURE.raw.txt
python -m py_compile MSRC_VERIFY.py
python MSRC_VERIFY.py --game-root D:\Gamer_Platform\Steam\steamapps\common\Riftbreaker --capture MSRC_CAPTURE.json --output MSRC_VERIFY.json 2>&1 | Tee-Object -FilePath MSRC_VERIFY.raw.txt
pwsh -NoProfile -File .\MSRC_PUBLIC.ps1 -Capture MSRC_CAPTURE.json -Output MSRC_CAPTURE_PUBLIC.json 2>&1 | Tee-Object -FilePath MSRC_CAPTURE_PUBLIC.raw.json
```

PowerShell capture exited 0. Independent Python verification exited 0 with 36/36 checks passing. Public projection exited 0. The first capture contains full native text and remains local; only the sanitized projection and its raw output are returned.

## Submission and readback

Before write, main `AGENTS.md` and `handoffs/ACTIVE.md` were fetched again and the branch head was checked at `72b907774579d270f67d7c247101381516ead8a8`. The return commit was based on that head, used a non-force expected-head update, and was restricted to `handoffs/T03/return/MSRC-01/R1/`. After the ref update, the commit and each returned artifact were fetched back and checked for `RESULT.status=pass`, 36 checks, the fixed native hashes, and the sanitized-output hashes.

## Decisions and limits

The public repository is treated as public. Complete native entries, full capture JSON, and full raw capture output were not uploaded. No summary was used as a substitute for a permitted complete source block: the public return explicitly records the exclusion and preserves structural positions, hashes, references, bounded search results, and reproducibility tooling. No semantic inference or follow-on task was started.
