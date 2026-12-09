param(
  [Parameter(Mandatory=$true)][string]$GameRoot,
  [Parameter(Mandatory=$true)][string]$ReturnDir
)
$ErrorActionPreference = 'Stop'
$checks = @()
function Add-Check([string]$Name, [bool]$Passed, [string]$Detail) {
  $script:checks += [pscustomobject]@{ name=$Name; passed=$Passed; detail=$Detail }
}
function Read-ZipEntry([string]$ZipPath, [string]$Member) {
  Add-Type -AssemblyName System.IO.Compression.FileSystem
  $zip = [IO.Compression.ZipFile]::OpenRead($ZipPath)
  try {
    $entry = $zip.GetEntry($Member)
    if ($null -eq $entry) { throw "missing zip member $Member" }
    $reader = New-Object IO.StreamReader($entry.Open())
    try { return $reader.ReadToEnd() } finally { $reader.Dispose() }
  } finally { $zip.Dispose() }
}
function Get-Bytes([string]$ZipPath, [string]$Member) {
  Add-Type -AssemblyName System.IO.Compression.FileSystem
  $zip = [IO.Compression.ZipFile]::OpenRead($ZipPath)
  try {
    $entry = $zip.GetEntry($Member)
    if ($null -eq $entry) { throw "missing zip member $Member" }
    $stream = $entry.Open(); $memory = New-Object IO.MemoryStream
    try { $stream.CopyTo($memory); return $memory.ToArray() } finally { $stream.Dispose(); $memory.Dispose() }
  } finally { $zip.Dispose() }
}
function Sha([byte[]]$Bytes) { return ([Security.Cryptography.SHA256]::Create().ComputeHash($Bytes) | ForEach-Object ToString x2) -join '' }
function Has([string]$Text, [string]$Needle) { return $Text.Contains($Needle) }
function JsonWrite([string]$Path, $Value) {
  $json = $Value | ConvertTo-Json -Depth 12
  [IO.File]::WriteAllText($Path, $json, (New-Object Text.UTF8Encoding($false)))
}
$pack00 = Join-Path $GameRoot 'packs\00_win_data.zip'
$pack03 = Join-Path $GameRoot 'packs\03_win_data.zip'
$plantMember = 'entities/items/loot/resources/biomass_plant.ent'
$lootMember = 'scripts/blueprint_tables/loot_table.dat'
$plant = Read-ZipEntry $pack00 $plantMember
$loot00 = Read-ZipEntry $pack00 $lootMember
$loot03 = Read-ZipEntry $pack03 $lootMember
Add-Check 'native:plant-hash' ((Sha (Get-Bytes $pack00 $plantMember)) -eq '26af47266a3c779fa5bc1194b253d12fcf6e6e97281841f9df1a53db2579f4fe') 'exact biomass_plant member hash'
Add-Check 'native:loot00-hash' ((Sha (Get-Bytes $pack00 $lootMember)) -eq 'c0fe22096ee0ba2a4808a12f883e919ea44a028639cd6a6403a41d7694f15f4f') 'exact 00 loot table hash'
Add-Check 'native:loot03-hash' ((Sha (Get-Bytes $pack03 $lootMember)) -eq '081bc5f883858b40c486eb69c60709136f7a852719993ac280f0f479f958feb4') 'exact 03 loot table hash'
Add-Check 'native:plant-structure' ((Has $plant "type_produced `tbiomass_plant") -and (Has $plant "item_bp`t`t`t`"items/loot/resources/biomass_plant`"") -and (Has $plant 'script "lua/items/misc/resource_giver.lua"')) 'bounded plant declarations present'
Add-Check 'native:loot00-parent' ((Has $loot00 'LootItems "props/bush/bush_furry_big_01"') -and (Has $loot00 'LootItem "items/loot/resources/biomass_plant_item"') -and (Has $loot00 'gather_amount "6"')) '00 bounded parent block present'
Add-Check 'native:loot03-parent' ((Has $loot03 'LootItems "props/bush/bush_furry_big_01"') -and (Has $loot03 'LootItem "items/loot/resources/biomass_plant_item"') -and (Has $loot03 'gather_amount "6"')) '03 bounded parent block present'
$versionInput = Get-Content (Join-Path $PSScriptRoot 'VERSION_INPUT.json') -Raw | ConvertFrom-Json
$same = ($versionInput.scope -eq 'riftbreaker') -and ($versionInput.snapshot -eq 'steam:780310:22623738')
$old = @($versionInput.records | Where-Object { $_.id -eq 'harvest-interpretation' -and $_.revision -eq 'r1' })[0]
$new = @($versionInput.records | Where-Object { $_.id -eq 'harvest-interpretation' -and $_.revision -eq 'r2' })[0]
$before = @($versionInput.activeBefore | Where-Object { $_[0] -in @('harvest-interpretation','harvest-view') })
$after = @($versionInput.activeAfter | Where-Object { $_[0] -in @('harvest-interpretation','harvest-view') })
Add-Check 'version:scope-snapshot' $same 'fixed scope and snapshot'
Add-Check 'version:old-retained' ($null -ne $old -and $old.qualification -eq 'candidate') 'r1 retained as historical candidate'
Add-Check 'version:new-qualified' ($null -ne $new -and $new.qualification -eq 'supported' -and $new.value.effective -eq 'unknown') 'r2 qualified without gameplay effect claim'
Add-Check 'version:dependency-swap' (@($after | Where-Object { $_[1] -eq 'r2' }).Count -eq 2 -and @($before | Where-Object { $_[1] -eq 'r1' }).Count -eq 2) 'two dependent selections swap r1 to r2'
Add-Check 'version:unrelated-preserved' ((($versionInput.activeBefore | Where-Object { $_[0] -eq 'credit-call' })[0][1] -eq ($versionInput.activeAfter | Where-Object { $_[0] -eq 'credit-call' })[0][1]) -and (($versionInput.activeBefore | Where-Object { $_[0] -eq 'loot-declaration-1' })[0][1] -eq ($versionInput.activeAfter | Where-Object { $_[0] -eq 'loot-declaration-1' })[0][1])) 'unrelated and 03 selections unchanged'
Add-Check 'version:variant-separated' (@($versionInput.records | Where-Object { $_.id -eq 'carbon-base-declaration' }).Count -eq 2 -and @($versionInput.records | Where-Object { $_.id -eq 'loot-declaration-1' }).Count -eq 1) 'archive variants remain separate'
function ContextStatus($ident, $rev, $archive, $scope, $snapshot) {
  if ($scope -ne $versionInput.scope -or $snapshot -ne $versionInput.snapshot) { return 'reject_scope' }
  $target = @($versionInput.activeAfter | Where-Object { $_[0] -eq $ident -and $_[1] -eq $rev -and $_[2] -eq $archive })
  if ($target.Count -eq 0) {
    if (@($versionInput.activeAfter | Where-Object { $_[0] -eq $ident }).Count -eq 0) { return 'unknown_not_absent' }
    return 'historical_or_withdrawn'
  }
  $row = @($versionInput.records | Where-Object { $_.id -eq $ident -and $_.revision -eq $rev -and $_.archive -eq $archive })
  if ($row.Count -gt 0 -and $row[0].qualification -eq 'supported') { return 'supported' }
  return 'candidate_only'
}
Add-Check 'query:unknown-not-absent' ((ContextStatus 'res:biomass_plant' 'r1' '00' $versionInput.scope $versionInput.snapshot) -eq 'unknown_not_absent') 'unindexed selector does not become absence'
Add-Check 'query:wrong-scope' ((ContextStatus 'harvest-view' 'r2' '00' 'other-game' $versionInput.snapshot) -eq 'reject_scope') 'wrong scope rejected'
Add-Check 'query:wrong-snapshot' ((ContextStatus 'harvest-view' 'r2' '00' $versionInput.scope 'steam:780310:other') -eq 'reject_scope') 'wrong snapshot rejected'
Add-Check 'query:withdrawn' ((ContextStatus 'harvest-view' 'r1' '00' $versionInput.scope $versionInput.snapshot) -eq 'historical_or_withdrawn') 'withdrawn selection is not active'
$loot0 = @($versionInput.records | Where-Object { $_.id -eq 'loot-declaration-0' })[0]
Add-Check 'query:missing-evidence' ($loot0.source.returnedLines -eq 0 -and $loot0.qualification -eq 'candidate') 'missing returned lines cannot support claim'
$passed = @($checks | Where-Object passed).Count
$failed = @($checks | Where-Object { -not $_.passed }).Count
$result = [pscustomobject]@{
  schema='ggk.t09.independent_resume_r11.check'; status=$(if ($failed -eq 0) {'PASS'} else {'FAIL'}); passed=$passed; failed=$failed
  checks=$checks; source_members=3; generated_utc=[DateTime]::UtcNow.ToString('o'); note='Independent PowerShell check against native ZIP bytes and compact controlled input; not a prior verification replay.'
}
JsonWrite (Join-Path $ReturnDir 'INDEPENDENT_CHECK.json') $result
$result | ConvertTo-Json -Depth 12
if ($failed -ne 0) { exit 1 }
