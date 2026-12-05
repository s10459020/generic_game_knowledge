param([Parameter(Mandatory=$true)][string]$SteamRoot,[Parameter(Mandatory=$true)][string]$GameRoot)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.IO.Compression
function Read-Entry([string]$zip,[string]$name){$a=[IO.Compression.ZipFile]::OpenRead($zip);try{$e=$a.GetEntry($name);if($null -eq $e){throw 'missing entry'};$sr=[IO.StreamReader]::new($e.Open());try{return $sr.ReadToEnd()}finally{$sr.Dispose()}}finally{$a.Dispose()}}
function Hash-Text([string]$s){$h=[Security.Cryptography.SHA256]::Create();try{return ([BitConverter]::ToString($h.ComputeHash([Text.Encoding]::UTF8.GetBytes($s)))).Replace('-','').ToLower()}finally{$h.Dispose()}}
function Key-Signature([string]$s){return (($s -split [Environment]::NewLine|?{$_ -match 'carbonium|steel|carbon_vein|iron_vein|biomass_plant|resource_requirement|converter|energy|storage|upgrade'}|%{$_ -replace 's',''}) -join '|')}
$manifest=Join-Path $SteamRoot 'steamapps/appmanifest_780310.acf';$packageList=Join-Path $GameRoot 'packs/valid_package_list.txt'
if(!(Test-Path $manifest)){throw 'manifest unavailable'};if(!(Test-Path $packageList)){throw 'package list unavailable'}
$m=Get-Content $manifest -Raw;$p=Get-Content $packageList -Raw;if($m -notmatch 'appid|buildid' -or $p.Length -eq 0){throw 'native metadata parse failed'}
$targets=@(
@('packs/04_win_data.zip','scripts/research/research_tree.rt','research'),
@('packs/03_win_data.zip','entities/buildings/resources/carbonium_factory.ent','entity'),
@('packs/03_win_data.zip','entities/buildings/resources/steel_factory.ent','entity'),
@('packs/00_win_data.zip','entities/buildings/energy/plant_biomass_powerplant.ent','entity'),
@('packs/03_win_data.zip','entities/buildings/energy/energy_storage.ent','entity'),
@('packs/00_win_data.zip','entities/buildings/resources/carbonium_factory_lvl_2.ent','entity'),
@('packs/00_win_data.zip','entities/buildings/resources/carbonium_factory_lvl_3.ent','entity'),
@('packs/00_win_data.zip','entities/buildings/resources/steel_factory_lvl_2.ent','entity'),
@('packs/00_win_data.zip','entities/buildings/resources/steel_factory_lvl_3.ent','entity'),
@('packs/00_win_data.zip','entities/buildings/energy/plant_biomass_powerplant_lvl_2.ent','entity'),
@('packs/00_win_data.zip','entities/buildings/energy/plant_biomass_powerplant_lvl_3.ent','entity'),
@('packs/03_win_data.zip','entities/buildings/energy/energy_storage_lvl_2.ent','entity'),
@('packs/00_win_data.zip','entities/buildings/energy/energy_storage_lvl_3.ent','entity'))
$rows=@();$fail=@{};foreach($t in $targets){try{$s=Read-Entry (Join-Path $GameRoot $t[0]) $t[1];$parsed=($t[2] -eq 'research' -or $s -match 'names*=|resource_requirement|converter|upgrade|storage');if(!$parsed){throw 'structural parse failed'};$rows+=@{entry=$t[1];kind=$t[2];bytes=[Text.Encoding]::UTF8.GetByteCount($s);sha256=(Hash-Text $s);parsed=$true}}catch{$fail[$t[1]]=$_.Exception.Message}}
$rtext=Read-Entry (Join-Path $GameRoot 'packs/04_win_data.zip') 'scripts/research/research_tree.rt';$refCounts=@{};foreach($k in 'basic_structures','basic_energy_production','carbonium_factory','steel_factory','plant_biomass_powerplant'){$refCounts[$k]=[regex]::Matches($rtext,$k).Count}
function Compare-Dup($a,$b){$x=Read-Entry (Join-Path $GameRoot $a[0]) $a[1];$y=Read-Entry (Join-Path $GameRoot $b[0]) $b[1];return ((Key-Signature $x) -eq (Key-Signature $y) -and (Hash-Text $x) -ne (Hash-Text $y))}
$matrix=@{carbonium_factory=(Compare-Dup @('packs/03_win_data.zip','entities/buildings/resources/carbonium_factory.ent') @('packs/00_win_data.zip','entities/buildings/resources/carbonium_factory.ent'));steel_factory=(Compare-Dup @('packs/03_win_data.zip','entities/buildings/resources/steel_factory.ent') @('packs/00_win_data.zip','entities/buildings/resources/steel_factory.ent'));energy_storage=(Compare-Dup @('packs/03_win_data.zip','entities/buildings/energy/energy_storage.ent') @('packs/00_win_data.zip','entities/buildings/energy/energy_storage.ent'))}
[pscustomobject]@{status=if($fail.Count -eq 0 -and $rows.Count -eq 13){'PASS'}else{'FAIL'};read_only=$true;manifest_parsed=$true;package_list_parsed=$true;entries=$rows;entries_read=$rows.Count;failures=$fail;research_reference_counts=$refCounts;resolution_matrix=$matrix;safe_observation=@{absolute_paths_emitted=$false;original_content_omitted=$true;archive_created=$false}}|ConvertTo-Json -Depth 8