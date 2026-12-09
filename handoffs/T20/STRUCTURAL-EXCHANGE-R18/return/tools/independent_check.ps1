param(
    [Parameter(Mandatory = $true)][string]$GameRoot,
    [Parameter(Mandatory = $true)][string]$ReturnRoot
)

Add-Type -AssemblyName System.IO.Compression.FileSystem
$ErrorActionPreference = 'Stop'
$checks = New-Object System.Collections.Generic.List[object]
$failures = New-Object System.Collections.Generic.List[string]
$evidence = Get-Content -Raw (Join-Path $ReturnRoot 'STRUCTURAL_EVIDENCE.json') | ConvertFrom-Json
$guide = Get-Content -Raw (Join-Path $ReturnRoot 'GUIDE_RESULT.json')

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

function Get-Block([object[]]$Lines, [int]$Start) {
    $open = $Start
    while ($open -lt $Lines.Count -and -not ($Lines[$open] -like '*{*')) { $open++ }
    $depth = 0
    for ($i = $open; $i -lt $Lines.Count; $i++) {
        $left = (($Lines[$i] -split '\{').Count - 1)
        $right = (($Lines[$i] -split '\}').Count - 1)
        $depth += $left - $right
        if ($depth -eq 0) { return [ordered]@{ start = $Start + 1; end = $i + 1; lines = @($Lines[$Start..$i]) } }
    }
    throw "unbalanced block at $($Start + 1)"
}

function Get-Sha([string]$Text) {
    $bytes = [System.Text.Encoding]::UTF8.GetBytes($Text)
    $hash = [System.Security.Cryptography.SHA256]::Create()
    try { return ([BitConverter]::ToString($hash.ComputeHash($bytes))).Replace('-', '').ToLowerInvariant() } finally { $hash.Dispose() }
}

$archives = @('packs/00_win_data.zip', 'packs/02_win_data.zip', 'packs/03_win_data.zip')
$target = 'items/skills/damage_trail_cryo_extreme_item'
$parent = 'props/cactus/anemone_big_01_skin2'
$item = 'items/loot/resources/shard_ferdonite_item'
$expected = @{'packs/00_win_data.zip' = '2000.000'; 'packs/02_win_data.zip' = '2000'; 'packs/03_win_data.zip' = '2000'}

foreach ($archive in $archives) {
    $craftLines = @((Read-ZipMember $archive 'scripts/blueprint_tables/crafting_table.dat') -split "`r?`n")
    $targetIndex = -1
    for ($i = 0; $i -lt $craftLines.Count; $i++) { if ($craftLines[$i].Trim() -eq $target) { $targetIndex = $i; break } }
    $targetBlock = Get-Block $craftLines $targetIndex
    $targetText = $targetBlock.lines -join "`n"
    $row = [regex]::Match($targetText, '(?s)ResearchCost\s*\{\s*count\s+"([^"]+)"\s*resource\s+"ferdonite"')
    $key = $evidence.crafting.PSObject.Properties[$archive].Value
    Add-Check ("craft:{0}:target-block" -f $archive) (($targetIndex -ge 0) -and ($targetBlock.start -eq $key.target_block.line_start) -and ($targetBlock.end -eq $key.target_block.line_end) -and ((Get-Sha $targetText) -eq $key.target_block.sha256)) 'target block range and SHA match independent balanced parse'
    Add-Check ("craft:{0}:cost-row" -f $archive) ($row.Success -and ($row.Groups[1].Value -eq $expected[$archive]) -and (([regex]::Matches($targetText, '\bResearchCost\b')).Count -eq 4)) 'four nested ResearchCost blocks and exact fer donite count'

    $lootLines = @((Read-ZipMember $archive 'scripts/blueprint_tables/loot_table.dat') -split "`r?`n")
    $parentIndex = -1
    for ($i = 0; $i -lt $lootLines.Count; $i++) { if ($lootLines[$i].Trim() -eq ('LootItems "' + $parent + '"')) { $parentIndex = $i; break } }
    $parentBlock = Get-Block $lootLines $parentIndex
    $parentText = $parentBlock.lines -join "`n"
    $itemIndex = -1
    for ($i = $parentIndex; $i -le ($parentBlock.end - 1); $i++) { if ($lootLines[$i].Trim() -eq ('LootItem "' + $item + '"')) { $itemIndex = $i; break } }
    $itemBlock = Get-Block $lootLines $itemIndex
    $itemText = $itemBlock.lines -join "`n"
    $lootKey = $evidence.loot.PSObject.Properties[$archive].Value
    Add-Check "loot:$archive:parent-block" (($parentBlock.start -eq $lootKey.parent_block.line_start) -and ($parentBlock.end -eq $lootKey.parent_block.line_end) -and ((Get-Sha $parentText) -eq $lootKey.parent_block.sha256)) 'named LootItems block range and SHA match'
    Add-Check "loot:$archive:nested-item" (($itemBlock.start -eq $lootKey.item_block.line_start) -and ($itemBlock.end -eq $lootKey.item_block.line_end) -and ((Get-Sha $itemText) -eq $lootKey.item_block.sha256) -and ($itemText -match 'condition_value\s+"gui/menu/research/name/resource_handling_ferdonite"')) 'nested LootItem block and condition are structurally in parent'
}

$shard = Read-ZipMember 'packs/00_win_data.zip' 'entities/items/loot/resources/shard_ferdonite.ent'
Add-Check 'shard:component' (($shard -match '(?s)ResourceComponent\s*\{.*?type_produced\s+ferdonite.*?initial_amount\s+1') -and ($shard -match 'name\s+"resource_name/ferdonite"') -and ($shard -match 'item_bp\s+"items/loot/resources/shard_ferdonite"')) 'ResourceComponent and InventoryItemDesc declarations present'
Add-Check 'guide:conditional' (($guide -match 'conditional_source_result_not_effective_game_truth') -and ($guide -match 'must not state')) 'consumed Guide result remains conditional'
Add-Check 'guide:no-effective-claim' (($guide -match 'unlock') -and ($guide -match 'payment/collection') -and ($guide -match 'no runtime/effective semantics')) 'Guide preserves effective-semantics boundary'

$pass = $failures.Count -eq 0
$output = [ordered]@{ schema = 'ggk.t20.structural_exchange_r18.independent_check'; status = if ($pass) { 'PASS' } else { 'FAIL' }; check_count = $checks.Count; passed = ($checks | Where-Object pass).Count; failed = $failures.Count; checks = $checks; failures = $failures; method = 'independent PowerShell direct .NET ZipFile reads plus balanced brace parsing; source blocks re-derived without Python output' }
$json = $output | ConvertTo-Json -Depth 10
[System.IO.File]::WriteAllText((Join-Path $ReturnRoot 'INDEPENDENT_CHECK.json'), $json, (New-Object System.Text.UTF8Encoding($false)))
$json
if (-not $pass) { exit 1 }

