# R02 supplement-R2 rerun

G1/G2 synthetic:
python probe_synthetic.py --root "<FIXTURE_ROOT>" --cases cases.json --format synthetic
python acceptance_gate.py expected.json generated.json claimed.json context.json

G3 real:
pwsh -File probe_real_readonly.ps1 -SteamRoot "<STEAM_ROOT>" -GameRoot "<GAME_ROOT>" > real/OBSERVATION.json

All paths are parameters/placeholders. The synthetic probe uses the fixed fixture only; the real probe reads the four scoped original entries and emits metadata/field locations/derived values without original content. G2 must pass before G3.
