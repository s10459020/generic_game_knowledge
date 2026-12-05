# R02 supplement-R1 Rerun

Use PowerShell 7 with parameterized roots; do not commit local paths:

pwsh -File r02_readonly_probe.ps1 -SteamRoot "<STEAM_ROOT>" -GameRoot "<GAME_ROOT>" > OBSERVATION.json

The probe parses the manifest and packs/valid_package_list.txt, enumerates the fixed 13 entries, reads structural fields, counts research references, compares duplicate key-field signatures, and emits safe metadata only. It records read/parse failures and never launches the game or writes the installation.
