# Rerun notes

The fixed ZIP is referenced by commit/blob/hash in RESULT and G1_SIDECAR; it is not copied into this public return. Use the fixed material checkout as FIXTURE_ROOT.

Run G1/G2 with probe_synthetic.py and the supplied acceptance_gate.py from the fixed material. Capture stdout directly to synthetic/GENERATED.json and retain exit/stderr sidecar. Compare the generated document with expected.json before G3.

Run G3 with probe_real_readonly.ps1 against the authorized local installation. Its output intentionally omits local roots and original text. The real probe does not launch the game or write files.
