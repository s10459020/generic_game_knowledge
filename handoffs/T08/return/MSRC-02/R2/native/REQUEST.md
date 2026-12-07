# MSRC-02 R2 | Native acceptance handoff

Scope: execute the prepared verification using legitimately available local game files, not further design or code changes.

Fixed input commit: 803d8cdcb77ce4af3ef8d1ba40044fad8a9a9f10
Branch: handoff/arc-06
Directory: handoffs/T08/return/MSRC-02/R2
ENGINE.py blob: 897c4a432e2205a8922dc8d56295f3ebd55f7834
verify_compat.py blob: 842c3554f22173e3382e25a19398075175f4fe73
verify_native.py blob: 634e6b0632116a1d092016b674185ee1aee4d812

Use the fixed AppID 780310 BuildID 22623738 and manifest SHA-256 4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37. Source.acquire checks the fixed K00/K03/P00 locator fingerprints. If the exact revision is unavailable, report blocked rather than substituting files. No game modification or Lua execution.

From the directory above, run:
    python verify_native.py --game-root "<legitimately available local game directory>" --output native-result.json

Record exit status, Python version, actual assertion counts (94 historical assertions plus 9 native-specific assertions), failed assertions, and any human intervention or absence thereof. Confirm the intentionally nonexistent member is absent. If a check fails or raises an exception, preserve a sanitized failure report; do not manufacture passing results or repair the engine as part of this handoff. Check any proposed output for native bytes, private local paths, credentials or unrelated data before publishing. Return only permitted public evidence to handoff/arc-06 under handoffs/T08/return/MSRC-02/R2/native/ (native-result.json and RUN.md; if blocked, RUN.md with actual reason). Keep historical returns unchanged. Do not merge or release. Report remaining uncertainty about effective configuration/payment; CK010/027 are not automatically complete.

Existing local evidence: 19/19 synthetic, 10/10 public projection replay, 94/94 historical compatibility. These are not fresh native acquisition results. Full evidence bundle is retained in GGK Library, not required for this native-only execution. Human intervention record must reflect actual interaction, not a fabricated transcript.
