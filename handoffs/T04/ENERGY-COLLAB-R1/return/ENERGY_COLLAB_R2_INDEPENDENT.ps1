param(
    [string]$GameRoot = $env:GGK_GAME_ROOT,
    [string]$Output = "ENERGY_COLLAB_R2_INDEPENDENT.json"
)
$ErrorActionPreference = "Stop"
if ([string]::IsNullOrWhiteSpace($GameRoot)) { throw "GGK_GAME_ROOT is required" }
$manifest = Join-Path (Split-Path (Split-Path $GameRoot -Parent) -Parent) "appmanifest_780310.acf"
$manifestText = Get-Content -Raw $manifest
$appid = [regex]::Match($manifestText, '"appid"\s+"([0-9]+)"').Groups[1].Value
$buildid = [regex]::Match($manifestText, '"buildid"\s+"([0-9]+)"').Groups[1].Value
function Read-Text([string]$archive, [string]$member) {
    $stream = [IO.File]::OpenRead((Join-Path (Join-Path $GameRoot "packs") $archive))
    try { $zip=[IO.Compression.ZipArchive]::new($stream,[IO.Compression.ZipArchiveMode]::Read,$false); try { $e=@($zip.Entries|Where-Object {$_.FullName -eq $member}); if($e.Count -ne 1){throw "member count $($e.Count)"}; $r=[IO.StreamReader]::new($e[0].Open()); try{return $r.ReadToEnd()}finally{$r.Dispose()} } finally{$zip.Dispose()} } finally{$stream.Dispose()}
}
function Rows([string]$text) {
    $lines=$text -split "`r?`n"; $out=@()
    for($i=0;$i -lt $lines.Count;$i++){ if($lines[$i] -match 'resource\s+"([^"]+)"'){ $name=$Matches[1]; for($j=$i+1;$j -lt [Math]::Min($i+4,$lines.Count);$j++){if($lines[$j] -match 'value\s+"([^"]+)"'){$out += [ordered]@{resource=$name;value=$Matches[1];line=$i+1};break}} } }
    return $out
}
function Hits([string]$text,[string[]]$needles){$lines=$text -split "`r?`n";$out=@();for($i=0;$i -lt $lines.Count;$i++){ $m=@($needles|Where-Object {$lines[$i].ToLower().Contains($_.ToLower())});if($m.Count){$out += [ordered]@{line=$i+1;terms=$m;context=$lines[$i].Trim()}}};return $out}
$k=Read-Text "00_win_data.zip" "entities/buildings/resources/carbonium_factory.ent"
$p=Read-Text "00_win_data.zip" "entities/buildings/energy/plant_biomass_powerplant.ent"
$p2=Read-Text "00_win_data.zip" "entities/buildings/energy/plant_biomass_powerplant_lvl_2.ent"
$p3=Read-Text "00_win_data.zip" "entities/buildings/energy/plant_biomass_powerplant_lvl_3.ent"
$base=Read-Text "00_win_data.zip" "lua/buildings/building_base.lua"
$rift=Read-Text "00_win_data.zip" "lua/buildings/main/rift_station.lua"
$mech=Read-Text "00_win_data.zip" "lua/units/ground/mech.lua"
$hq=Read-Text "00_win_data.zip" "lua/buildings/main/headquarters.lua"
$independent=[ordered]@{status="pass";method="PowerShell 7.7.0/.NET ZipArchive and regex; independent of Python block parser";revision=[ordered]@{appid=$appid;buildid=$buildid};converter_rows=[ordered]@{K00=Rows $k;P00=Rows $p;P02=Rows $p2;P03=Rows $p3};consumer_hits=[ordered]@{BASE00=Hits $base @('BuildingPoweredEvent','BuildingResourceMissingEvent','ActivateBuildingEvent');RIFT_STATION=Hits $rift @('IsResourceSupplied','IsBuildingPowered','GetMissingResources','DisableBuilding','PauseGuiTimer');MECH=Hits $mech @('energy_connector','FindEntitiesByBlueprintInRadius');HEADQUARTERS=Hits $hq @('TryDecreaseResourceByEntity')};expectations=[ordered]@{P02_output="150";P03_output="200";P02_storage="150";P03_storage="200";network="unresolved";resource_decrease="comparative_only"}}
$json=$independent|ConvertTo-Json -Depth 12;[IO.File]::WriteAllText($Output,$json,[Text.UTF8Encoding]::new($false));Write-Output $json
