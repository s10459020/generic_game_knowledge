param(
  [Parameter(Mandatory=$true)][string]$GameRoot,
  [Parameter(Mandatory=$true)][string]$Output
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem

function Read-Entry([string]$archive, [string]$member) {
  $path = Join-Path $GameRoot $archive
  $zip = [System.IO.Compression.ZipFile]::OpenRead($path)
  try {
    $entry = $zip.GetEntry($member)
    if ($null -eq $entry) { throw "missing:$archive::$member" }
    $stream = $entry.Open(); $ms = New-Object System.IO.MemoryStream
    try { $stream.CopyTo($ms); return $ms.ToArray() } finally { $stream.Dispose(); $ms.Dispose() }
  } finally { $zip.Dispose() }
}
function Sha([byte[]]$bytes) { $h=[System.Security.Cryptography.SHA256]::Create(); try { return ([BitConverter]::ToString($h.ComputeHash($bytes))).Replace('-','').ToLowerInvariant() } finally { $h.Dispose() } }
function Text([byte[]]$bytes) { return [System.Text.Encoding]::UTF8.GetString($bytes) }
function Check([string]$name, [bool]$ok, [string]$detail) { return [pscustomobject]@{name=$name; passed=$ok; detail=$detail} }

$expected = @{
  'packs/00_win_data.zip::scripts/blueprint_tables/vegetation_lifecycle.dat'='fa98bd4144d6b04e49f44f6a814e0f3c0909158815e476b445a5706fb0b55d2c'
  'packs/03_win_data.zip::scripts/blueprint_tables/vegetation_lifecycle.dat'='18e796eb754c27243d229f2135611d7a447751f16d1775193d4ad298312b53da'
  'packs/00_win_data.zip::entities/items/saplings/biomass_sapling.ent'='39c68c5a386200cacd44455944fdb37a1b53d2356afd4b7e06c724b44b3492f2'
  'packs/00_win_data.zip::entities/props/special/interactive/poogret_plant.ent'='9742087442e72bab09fbdde8eb66243100268f14ad70a0fa2ec8911e3aae2f17'
  'packs/00_win_data.zip::lua/items/interactive/lift_interactive.lua'='79083ddb460c0fffc6b6127e93f0a157e7119acf4581af1e84870328c98bf304'
  'packs/00_win_data.zip::lua/items/consumables/poogret_food.lua'='df4a3eb972e9d74945e7e7abc84e5d4b9e0833cc09fff977ff493978f04a1684'
  'packs/00_win_data.zip::entities/buildings/energy/plant_biomass_powerplant.ent'='a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7'
}
$checks = New-Object System.Collections.Generic.List[object]
$texts = @{}
foreach ($key in $expected.Keys) {
  $sep = $key.IndexOf('::'); $archive = $key.Substring(0,$sep); $member = $key.Substring($sep+2)
  $raw=Read-Entry $archive $member; $actual=Sha $raw
  $checks.Add((Check "hash:$key" ($actual -eq $expected[$key]) "actual=$actual"))
  $texts[$key]=Text $raw
}
$v00 = Text (Read-Entry 'packs/00_win_data.zip' 'scripts/blueprint_tables/vegetation_lifecycle.dat')
$v03 = Text (Read-Entry 'packs/03_win_data.zip' 'scripts/blueprint_tables/vegetation_lifecycle.dat')
$sap = $texts['packs/00_win_data.zip::entities/items/saplings/biomass_sapling.ent']
$plant = $texts['packs/00_win_data.zip::entities/props/special/interactive/poogret_plant.ent']
$lift = $texts['packs/00_win_data.zip::lua/items/interactive/lift_interactive.lua']
$food = $texts['packs/00_win_data.zip::lua/items/consumables/poogret_food.lua']
$power = $texts['packs/00_win_data.zip::entities/buildings/energy/plant_biomass_powerplant.ent']
$checks.Add((Check 'vegetation:poogret-chain-both-archives' (($v00.Contains('VegetationChain "props/special/interactive/poogret_plant_01"')) -and ($v03.Contains('VegetationChain "props/special/interactive/poogret_plant_01"'))) 'both selected bodies contain the explicit chain'))
$checks.Add((Check 'vegetation:no-biomass-token' (($v00.ToLowerInvariant().IndexOf('biomass') -lt 0) -and ($v03.ToLowerInvariant().IndexOf('biomass') -lt 0)) 'zero biomass tokens in both selected lifecycle bodies'))
$checks.Add((Check 'vegetation:no-sapling-token' (($v00.ToLowerInvariant().IndexOf('sapling') -lt 0) -and ($v03.ToLowerInvariant().IndexOf('sapling') -lt 0)) 'zero sapling tokens in both selected lifecycle bodies'))
$checks.Add((Check 'sapling:prefab-count' (([regex]::Matches($sap,'plant_prefab')).Count -eq 6) 'six plant_prefab declarations'))
$checks.Add((Check 'interactive:plant-to-food' ([regex]::IsMatch($plant,'item\s+"props/special/interactive/poogret_food_item"')) 'explicit InteractiveComponent item'))
$checks.Add((Check 'interactive:lift-event' ($lift.Contains('emitEventName') -and $lift.Contains('QueueEvent')) 'lift script forwards configured event'))
$checks.Add((Check 'interactive:fruit-event' ($food.Contains('FruitHarvestedEvent')) 'food script queues FruitHarvestedEvent'))
$checks.Add((Check 'biomass:resource-input' ($power.Contains('resource             "biomass_plant"') -or $power.Contains('resource 			"biomass_plant"')) 'powerplant declares biomass_plant input'))
$checks.Add((Check 'biomass:energy-output' ($power.Contains('resource             "energy"') -or $power.Contains('resource 			"energy"')) 'powerplant declares energy output'))
$zipPath=Join-Path $GameRoot 'packs/00_win_data.zip'; $zip=[System.IO.Compression.ZipFile]::OpenRead($zipPath); try { $missing=$zip.GetEntry('scripts/blueprint_tables/__ggk_missing__.dat'); $checks.Add((Check 'query:wrong-member-rejected' ($null -eq $missing) 'missing member returns null')); } finally { $zip.Dispose() }
$zipPath=Join-Path $GameRoot 'packs/00_win_data.zip'; $zip=[System.IO.Compression.ZipFile]::OpenRead($zipPath); try { $amb=$zip.GetEntry('scripts/blueprint_tables/vegetation_lifecycle.dat'); $checks.Add((Check 'query:archive-qualified-lookup' ($null -ne $amb) 'archive-qualified lookup resolves')); } finally { $zip.Dispose() }
$passed=@($checks | Where-Object passed).Count; $failed=@($checks | Where-Object { -not $_.passed }).Count
$result=[ordered]@{schema='ggk.t20_t21.source_structure_r7.independent_verify'; method='PowerShell System.IO.Compression.ZipFile + SHA-256 + direct token checks'; status=($(if($failed -eq 0){'PASS'}else{'FAIL'})); checks=$checks; passed=$passed; failed=$failed; manual_intervention=$false; runtime_execution=$false}
$result | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $Output -Encoding utf8
$result | ConvertTo-Json -Depth 8
if ($failed -ne 0) { exit 1 }

