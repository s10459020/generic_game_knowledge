param(
    [Parameter(Mandatory = $true)][string]$GameRoot,
    [Parameter(Mandatory = $true)][string]$ReturnRoot
)

Add-Type -AssemblyName System.IO.Compression.FileSystem
$ErrorActionPreference = 'Stop'
$checks = New-Object System.Collections.Generic.List[object]
$failures = New-Object System.Collections.Generic.List[string]
$result = Get-Content -Raw (Join-Path $ReturnRoot 'RESULT.json') | ConvertFrom-Json

function Add-Check([string]$Id, [bool]$Pass, [string]$Detail) {
    $script:checks.Add([ordered]@{ id = $Id; pass = $Pass; detail = $Detail })
    if (-not $Pass) { $script:failures.Add($Id) }
}

function Read-ZipMember([string]$Archive, [string]$Member) {
    $zip = [System.IO.Compression.ZipFile]::OpenRead((Join-Path $GameRoot $Archive))
    try {
        $entry = $zip.GetEntry($Member)
        if ($null -eq $entry) { throw "missing member: $Archive::$Member" }
        $reader = New-Object System.IO.StreamReader($entry.Open())
        try { return $reader.ReadToEnd() } finally { $reader.Dispose() }
    } finally { $zip.Dispose() }
}

foreach ($archive in @('packs/00_win_data.zip', 'packs/02_win_data.zip', 'packs/03_win_data.zip')) {
    foreach ($resource in @('ferdonite', 'hazenite', 'rhodonite', 'tanzanite')) {
        if ($archive -eq 'packs/00_win_data.zip') {
            $shard = Read-ZipMember $archive "entities/items/loot/resources/shard_$resource.ent"
            Add-Check ("shard:{0}:{1}:resource-name" -f $archive,$resource) ($shard -match ("resource_name/{0}" -f $resource)) 'native ResourceComponent resource name present'
            Add-Check ("shard:{0}:{1}:item-bp" -f $archive,$resource) ($shard -match ('item_bp\s+"items/loot/resources/shard_' + $resource + '"')) 'native item blueprint reference present'
            Add-Check ("shard:{0}:{1}:producer-fields" -f $archive,$resource) (($shard -match 'type_produced') -and ($shard -match 'initial_amount')) 'native producer fields present in shard entry'
            Add-Check ("shard:{0}:{1}:giver" -f $archive,$resource) ($shard -match 'lua/items/misc/resource_giver.lua') 'native resource giver reference present'
        }
        $craft = Read-ZipMember $archive 'scripts/blueprint_tables/crafting_table.dat'
        $actual = ([regex]::Matches($craft, ('resource\s+"' + $resource + '"'))).Count
        $expected = [int]$result.raw_occurrence_summary.$resource.$archive
        Add-Check ("craft:{0}:{1}:raw-count" -f $archive,$resource) ($actual -eq $expected) ("actual={0} expected={1}" -f $actual,$expected)
    }
}

$craft00 = Read-ZipMember 'packs/00_win_data.zip' 'scripts/blueprint_tables/crafting_table.dat'
$targetPattern = '(?s)items/skills/damage_trail_cryo_extreme_item.*?ResearchCost.*?count\s+"2000\.000".*?resource\s+"ferdonite"'
Add-Check 'target:ferdonite-research-cost' ($craft00 -match $targetPattern) 'target item and fer donite ResearchCost block are present'

$loot = Read-ZipMember 'packs/00_win_data.zip' 'scripts/blueprint_tables/loot_table.dat'
Add-Check 'loot:parent' ($loot -match '(?s)LootItems\s+"props/cactus/anemone_big_01_skin2".*?shard_ferdonite_item') 'named loot parent contains shard item'
Add-Check 'loot:condition' (($loot -match 'condition\s+"has_research"') -and ($loot -match 'resource_handling_ferdonite')) 'source-visible research condition present'

$treasure = Read-ZipMember 'packs/00_win_data.zip' 'entities/items/loot/treasures/treasure_ferdonite.ent'
Add-Check 'treasure:records' (($treasure -match 'treasure_ferdonite_medium_lvl1') -and ($treasure -match 'treasure_ferdonite_small_lvl1') -and ($treasure -match 'shard_ferdonite_item')) 'named treasure records and blueprint present'
Add-Check 'treasure:amounts' (($treasure -match 'min\s+int:"500"') -and ($treasure -match 'max\s+int:"600"') -and ($treasure -match 'min\s+int:"20"') -and ($treasure -match 'max\s+int:"50"')) 'native treasure amount declarations present'

$research = Read-ZipMember 'packs/00_win_data.zip' 'scripts/research/research_tree.rt'
Add-Check 'research:name' ($research -match 'research_name\s+"gui/menu/research/name/resource_handling_ferdonite"') 'research name present'
Add-Check 'research:award' (($research -match 'ResearchAward') -and ($research -match 'items/loot/resources/shard_ferdonite_item')) 'research award blueprint present'

$guide = Get-Content -Raw (Join-Path $ReturnRoot 'GUIDE_RESULT.json')
Add-Check 'guide:conditional' ($guide -match 'conditional_source_result_not_effective_game_truth') 'Guide result is conditional'
Add-Check 'guide:no-runtime-claim' (($guide -match 'must not claim') -and ($guide -match 'payment') -and ($guide -match 'collection')) 'Guide result preserves limits'

$pass = $failures.Count -eq 0
$output = [ordered]@{ schema = 'ggk.t20.acquisition_context_r17.independent_check'; status = if ($pass) { 'PASS' } else { 'FAIL' }; check_count = $checks.Count; passed = ($checks | Where-Object pass).Count; failed = $failures.Count; checks = $checks; failures = $failures; method = 'independent PowerShell direct .NET ZipFile reads; no Python core outputs used for source reads' }
$json = $output | ConvertTo-Json -Depth 8
[System.IO.File]::WriteAllText((Join-Path $ReturnRoot 'INDEPENDENT_CHECK.json'), $json, (New-Object System.Text.UTF8Encoding($false)))
$json
if (-not $pass) { exit 1 }

