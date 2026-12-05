# Rerun

Requires PowerShell 7 and read-only access to the installed game. From this directory:

pwsh -File r02_readonly_probe.ps1 -SteamRoot "D:\Gamer_Platform\Steam" -GameRoot "D:\Gamer_Platform\Steam\steamapps\common\Riftbreaker" > OBSERVATION.json

The probe reads the manifest, package index, selected ZIP entries, hashes them, parses only structural fields, reports research references, and performs no game launch or file write. It does not emit original content.
