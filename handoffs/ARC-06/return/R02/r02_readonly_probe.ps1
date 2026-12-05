param([Parameter(Mandatory=$true)][string]$SteamRoot,[Parameter(Mandatory=$true)][string]$GameRoot)
Set-StrictMode -Version Latest
$ErrorActionPreference="Stop"
Add-Type -AssemblyName System.IO.Compression
function Sha($b){$s=[Security.Cryptography.SHA256]::Create();try{([BitConverter]::ToString($s.ComputeHash($b))).Replace("-","").ToLower()}finally{$s.Dispose()}}
$manifest=Join-Path $SteamRoot "steamapps/appmanifest_780310.acf"
$pk=Join-Path $GameRoot "packs/package_index.json"
$targets=@(
"scripts/research/research_tree.rt",
"entities/buildings/resources/carbonium_factory.ent",
"entities/buildings/resources/steel_factory.ent",
"entities/buildings/energy/plant_biomass_powerplant.ent",
"entities/buildings/energy/energy_storage.ent",
"entities/buildings/resources/carbonium_factory_lvl_2.ent",
"entities/buildings/resources/carbonium_factory_lvl_3.ent",
"entities/buildings/resources/steel_factory_lvl_2.ent",
"entities/buildings/resources/steel_factory_lvl_3.ent",
"entities/buildings/energy/plant_biomass_powerplant_lvl_2.ent",
"entities/buildings/energy/plant_biomass_powerplant_lvl_3.ent",
"entities/buildings/energy/energy_storage_lvl_2.ent",
"entities/buildings/energy/energy_storage_lvl_3.ent")
$containers=@{"research_tree.rt"="packs/04_win_data.zip";"carbonium_factory.ent"="packs/03_win_data.zip";"steel_factory.ent"="packs/03_win_data.zip";"plant_biomass_powerplant.ent"="packs/00_win_data.zip";"energy_storage.ent"="packs/03_win_data.zip";"carbonium_factory_lvl_2.ent"="packs/00_win_data.zip";"carbonium_factory_lvl_3.ent"="packs/00_win_data.zip";"steel_factory_lvl_2.ent"="packs/00_win_data.zip";"steel_factory_lvl_3.ent"="packs/00_win_data.zip";"plant_biomass_powerplant_lvl_2.ent"="packs/00_win_data.zip";"plant_biomass_powerplant_lvl_3.ent"="packs/00_win_data.zip";"energy_storage_lvl_2.ent"="packs/03_win_data.zip";"energy_storage_lvl_3.ent"="packs/00_win_data.zip"}
$out=@{status="PASS";read_only=$true;game_launched=$false;manifest_read=(Test-Path $manifest);package_index_read=(Test-Path $pk);entries=@()}
foreach($e in $targets){$n=[IO.Path]::GetFileName($e);$z=Join-Path $GameRoot $containers[$n];$a=[IO.Compression.ZipFile]::OpenRead($z);try{$x=$a.GetEntry($e);if($null -eq $x){throw "missing $e"};$ms=New-Object IO.MemoryStream;$st=$x.Open();$st.CopyTo($ms);$b=$ms.ToArray();$out.entries+=@{entry=$e;size=$b.Length;sha256=(Sha $b)};$st.Dispose();$ms.Dispose()}finally{$a.Dispose()}}
$out.entries_read=$out.entries.Count;$out.original_content_omitted=$true;$out.archive_created=$false;$out|ConvertTo-Json -Depth 6
