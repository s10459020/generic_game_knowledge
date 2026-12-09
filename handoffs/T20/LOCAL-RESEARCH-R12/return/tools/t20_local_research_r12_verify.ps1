param(
  [Parameter(Mandatory=$true)][string]$GameRoot,
  [Parameter(Mandatory=$true)][string]$ReturnDir
)
$ErrorActionPreference='Stop'
$checks=@()
function Add-Check([string]$Name,[bool]$Passed,[string]$Detail){$script:checks += [pscustomobject]@{name=$Name;passed=$Passed;detail=$Detail}}
function Read-Entry([string]$Zip,[string]$Member){Add-Type -AssemblyName System.IO.Compression.FileSystem;$z=[IO.Compression.ZipFile]::OpenRead($Zip);try{$e=$z.GetEntry($Member);if($null -eq $e){throw "missing $Member"};$r=New-Object IO.StreamReader($e.Open());try{return $r.ReadToEnd()}finally{$r.Dispose()}}finally{$z.Dispose()}}
function Bytes([string]$Zip,[string]$Member){Add-Type -AssemblyName System.IO.Compression.FileSystem;$z=[IO.Compression.ZipFile]::OpenRead($Zip);try{$e=$z.GetEntry($Member);if($null -eq $e){throw "missing $Member"};$s=$e.Open();$m=New-Object IO.MemoryStream;try{$s.CopyTo($m);return $m.ToArray()}finally{$s.Dispose();$m.Dispose()}}finally{$z.Dispose()}}
function Sha([byte[]]$B){return ([Security.Cryptography.SHA256]::Create().ComputeHash($B)|ForEach-Object ToString x2)-join ''}
function JsonWrite([string]$Path,$Value){[IO.File]::WriteAllText($Path,($Value|ConvertTo-Json -Depth 12),(New-Object Text.UTF8Encoding($false)))}
$p00=Join-Path $GameRoot 'packs\00_win_data.zip';$p03=Join-Path $GameRoot 'packs\03_win_data.zip';$p04=Join-Path $GameRoot 'packs\04_win_data.zip'
$plantM='entities/buildings/energy/plant_biomass_powerplant.ent';$plant2M='entities/buildings/energy/plant_biomass_powerplant_lvl_2.ent';$storeM='entities/buildings/energy/energy_storage.ent';$store2M='entities/buildings/energy/energy_storage_lvl_2.ent';$store3M='entities/buildings/energy/energy_storage_lvl_3.ent';$treeM='scripts/research/research_tree.rt'
$plant=Read-Entry $p00 $plantM;$plant2=Read-Entry $p00 $plant2M;$store=Read-Entry $p03 $storeM;$store2=Read-Entry $p03 $store2M;$store3=Read-Entry $p03 $store3M;$tree=Read-Entry $p04 $treeM
Add-Check 'native:plant-hash' ((Sha(Bytes $p00 $plantM)) -eq 'a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7') 'base plant exact member hash'
Add-Check 'native:plant2-hash' ((Sha(Bytes $p00 $plant2M)) -eq '00d63e206dda412bfbe0e3dd68ca3dd15604710f75f8d001c2799f8c24bfce48') 'level 2 plant exact member hash'
Add-Check 'native:storage-hashes' ((Sha(Bytes $p03 $storeM)) -eq '357ae59e9b4cff33e1d098c87f21cd3763458f0532fcf44bc2e8d054ed62df8e' -and (Sha(Bytes $p03 $store2M)) -eq 'dc99511f284e2bb4ad0a56c73aedaea020b61cd6780b21a3d6a88e8661c728cf' -and (Sha(Bytes $p03 $store3M)) -eq '66966ad6076eaf93585a7bff4b6a9cd0ebd51383e2d2f3fc103586e820f57d97') 'storage base/2/3 exact member hashes'
Add-Check 'native:research-hash' ((Sha(Bytes $p04 $treeM)) -eq 'd108145f57cefe9aa7791d5fa9a35d39a23b47abbccc151ca1c160a3a0ab09f4') 'research tree exact member hash'
Add-Check 'native:converter' (($plant.Contains('resource 			"biomass_plant"') -and $plant.Contains('resource 			"energy"') -and $plant.Contains('value			 	"1"') -and $plant.Contains('value			 	"100"') -and $plant.Contains('reset_interval 0.5')) -or ($plant.Contains('biomass_plant') -and $plant.Contains('energy') -and $plant.Contains('reset_interval 0.5')) ) 'base converter input/output/reset markers'
Add-Check 'native:building-cost' ($plant.Contains('require 			"headquarters"') -and $plant.Contains('building_time 10') -and $plant.Contains('carbonium 	"100"') -and $plant.Contains('steel 		"20"')) 'base building prerequisite/cost/time markers'
Add-Check 'native:storage' ($plant.Contains('ResourceStorageDesc') -and $plant.Contains('resource "energy"') -and $plant.Contains('max 	 "100"')) 'base plant energy storage marker'
Add-Check 'native:storage-base' ($store.Contains('require 			"headquarters"') -and $store.Contains('building_time 30') -and $store.Contains('carbonium 	"50"') -and $store.Contains('max 	 "10000"')) 'base energy storage prerequisite/cost/cap markers'
Add-Check 'native:upgrade' ($plant2.Contains('base_blueprint buildings/energy/plant_biomass_powerplant') -and $plant2.Contains('resource 			"biomass_plant"') -and $plant2.Contains('value			 	"150"') -and $plant2.Contains('max 	 "150"')) 'level 2 upgrade markers'
Add-Check 'native:basic-energy-node' ($tree.Contains('research_name "gui/menu/research/name/basic_energy_production"') -and $tree.Contains('blueprint "buildings/energy/plant_biomass_powerplant"') -and $tree.Contains('blueprint "buildings/energy/energy_storage"')) 'basic energy node and awards'
Add-Check 'native:basic-energy-require' ($tree.Contains('research_name "gui/menu/research/name/buildings_handling"')) 'basic energy prerequisite marker'
Add-Check 'native:upgrade-node' ($tree.Contains('research_name "gui/menu/research/name/biomass_energy_lvl2"') -and $tree.Contains('research_name "gui/menu/research/name/energy_storage_lvl2"') -and $tree.Contains('blueprint "buildings/energy/plant_biomass_powerplant_lvl_2"')) 'level 2 research prerequisites/award'
Add-Check 'native:upgrade3-node' ($tree.Contains('research_name "gui/menu/research/name/biomass_energy_lvl3"') -and $tree.Contains('research_name "gui/menu/research/name/energy_storage_lvl3"') -and $tree.Contains('blueprint "buildings/energy/plant_biomass_powerplant_lvl_3"')) 'level 3 research prerequisites/award'
$knowledge=Get-Content (Join-Path $ReturnDir 'KNOWLEDGE_RESULT.json') -Raw|ConvertFrom-Json
Add-Check 'answer:conditional' ($knowledge.answer.guide_result -like '*conditional*' -and $knowledge.not_claimed -contains 'runtime/gameplay') 'Guide result preserves conditional boundary'
Add-Check 'answer:unknowns' (@($knowledge.unknowns).Count -ge 5 -and $knowledge.not_claimed -contains 'complete Guide') 'unknowns and non-claims preserved'
Add-Check 'answer:prior-reuse' ($knowledge.initial_conditions[0] -like '*R10*' -and $knowledge.wiki_result.important_boundary -like '*runtime*') 'prior evidence reuse and boundary stated'
$passed=@($checks|Where-Object passed).Count;$failed=@($checks|Where-Object {-not $_.passed}).Count
$result=[pscustomobject]@{schema='ggk.t20.local_research_r12.independent_check';status=$(if($failed -eq 0){'PASS'}else{'FAIL'});passed=$passed;failed=$failed;checks=$checks;note='Independent PowerShell reread of native ZIP bytes and persisted answer boundaries; not a replay of core output.';generated_utc=[DateTime]::UtcNow.ToString('o')}
JsonWrite (Join-Path $ReturnDir 'INDEPENDENT_CHECK.json') $result
$result|ConvertTo-Json -Depth 12
if($failed -ne 0){exit 1}
