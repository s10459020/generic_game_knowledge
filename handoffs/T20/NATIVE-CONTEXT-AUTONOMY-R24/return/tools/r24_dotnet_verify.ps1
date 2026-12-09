param(
  [Parameter(Mandatory=$true)][string]$GameRoot,
  [Parameter(Mandatory=$true)][string]$Out
)

Add-Type -AssemblyName System.IO.Compression.FileSystem

function Get-Sha256Bytes([byte[]]$Bytes) {
  $sha = [System.Security.Cryptography.SHA256]::Create()
  try { return ([BitConverter]::ToString($sha.ComputeHash($Bytes))).Replace('-', '').ToLowerInvariant() }
  finally { $sha.Dispose() }
}

function Get-ZipBytes($Entry) {
  $stream = $Entry.Open()
  try {
    $ms = New-Object System.IO.MemoryStream
    try { $stream.CopyTo($ms); return $ms.ToArray() }
    finally { $ms.Dispose() }
  }
  finally { $stream.Dispose() }
}

function Get-Sha256File([string]$Path) {
  $sha = [System.Security.Cryptography.SHA256]::Create()
  $stream = [IO.File]::OpenRead($Path)
  try { return ([BitConverter]::ToString($sha.ComputeHash($stream))).Replace('-', '').ToLowerInvariant() }
  finally { $stream.Dispose(); $sha.Dispose() }
}

$archive = Join-Path $GameRoot 'packs\00_win_data.zip'
$selected = @(
  'entities/buildings/resources/crystal_collector.ent',
  'entities/buildings/resources/crystal_collector_lvl_2.ent',
  'entities/buildings/resources/crystal_collector_lvl_3.ent',
  'entities/units/drones/drone_crystal_collector.ent',
  'entities/units/drones/drone_base.ent',
  'lua/buildings/drone_spawner_building.lua',
  'lua/units/air/resource_harvester_drone.lua',
  'entities/units/ground/stregaros_crystal.ent',
  'entities/units/ground/stregaros_alpha.ent',
  'entities/units/ground/stregaros.ent',
  'entities/items/loot/resources/sample_crystal.ent'
)
$expected = @{
  'entities/buildings/resources/crystal_collector.ent'='c19d417d8ba45da0ccc3f35dbe9345d3b58efaac989aef98d62e8acd5e7bc9a4'
  'entities/buildings/resources/crystal_collector_lvl_2.ent'='8c3f2be2dff2da914c27ce51fd284949878af1693de1cadcd13c9cc23fa2eed0'
  'entities/buildings/resources/crystal_collector_lvl_3.ent'='8447668ca9d763c44934e402dc79a272237d2efc5c35a46df83990a6a0cd73f2'
  'entities/units/drones/drone_crystal_collector.ent'='77bc2e133a82489db2bb2ba164d9a09e1e6a0e2bfa80efb0e7d1378e4ee74445'
  'entities/units/drones/drone_base.ent'=''
  'lua/buildings/drone_spawner_building.lua'='4e3d87d9ff02471b29a37603070cd19557af1898506f7a6697d63b04e7008fe2'
  'lua/units/air/resource_harvester_drone.lua'='6ac25094670d9820f65cb44f8d5a9f4dec89d5820b626fffefffc245ff9b3f08'
  'entities/units/ground/stregaros_crystal.ent'=''
  'entities/units/ground/stregaros_alpha.ent'='f018b451437c7952a3a3fdf921498070ae264cf9feaf9bd4d21ce59a70a828b0'
  'entities/units/ground/stregaros.ent'='82d4fc72a9fa2a60ff882e299d595b0809dab81972cad2aae01a4a3609def8ab'
  'entities/items/loot/resources/sample_crystal.ent'=''
}

$zip = [System.IO.Compression.ZipFile]::OpenRead($archive)
try {
  $rows = @()
  foreach ($member in $selected) {
    $entries = @($zip.Entries | Where-Object { $_.FullName -eq $member })
    $occ = @()
    foreach ($entry in $entries) {
      $bytes = Get-ZipBytes $entry
      $occ += [ordered]@{ index=($occ.Count + 1); bytes=$bytes.Length; sha256=(Get-Sha256Bytes $bytes) }
    }
    $rows += [ordered]@{ member=$member; occurrenceCount=$occ.Count; occurrences=$occ; expectedSha256=$expected[$member] }
  }
  $stCrystal = [Text.Encoding]::UTF8.GetString((Get-ZipBytes ($zip.Entries | Where-Object {$_.FullName -eq 'entities/units/ground/stregaros_crystal.ent'})))
  $stAlpha = [Text.Encoding]::UTF8.GetString((Get-ZipBytes ($zip.Entries | Where-Object {$_.FullName -eq 'entities/units/ground/stregaros_alpha.ent'})))
  $stAll = [Text.Encoding]::UTF8.GetString((Get-ZipBytes ($zip.Entries | Where-Object {$_.FullName -eq 'entities/units/ground/stregaros.ent'})))
  $spawner = [Text.Encoding]::UTF8.GetString((Get-ZipBytes ($zip.Entries | Where-Object {$_.FullName -eq 'lua/buildings/drone_spawner_building.lua'})))
  $harvester = [Text.Encoding]::UTF8.GetString((Get-ZipBytes ($zip.Entries | Where-Object {$_.FullName -eq 'lua/units/air/resource_harvester_drone.lua'})))
  $drone = [Text.Encoding]::UTF8.GetString((Get-ZipBytes ($zip.Entries | Where-Object {$_.FullName -eq 'entities/units/drones/drone_crystal_collector.ent'})))
  $sourceChecks = [ordered]@{
    crystalBaseToken = [bool]($stCrystal -match 'base_blueprint\s+"units/ground/stregaros_alpha"')
    alphaHeader = [bool]($stAlpha -match 'name\s+"units/ground/stregaros_alpha"')
    alphaHealthMax = [bool]($stAlpha -match 'max_health\s+"800"')
    alphaHealth = [bool]($stAlpha -match '(?m)^\s*health\s+"800"')
    nextBaseToken = [bool]($stAlpha -match 'base_blueprint\s+"units/ground/stregaros_base"')
    nextBaseHeader = [bool]($stAll -match 'name\s+"units/ground/stregaros_base"')
    landingSplit = [bool]($spawner -match 'Split\( self\.drone_attachments, "," \)')
    attachSpawn = [bool]($spawner -match 'SpawnAndAttachEntity\(self\.entity, spot')
    radiusTransferRead = [bool]($spawner -match 'GetFloatOrDefault\("drone_search_radius"') -and [bool]($harvester -match 'HasFloat\("drone_search_radius"')
    ownerTarget = [bool]($spawner -match 'SetCurrentTarget\( drone, "owner", attachment \)')
    crystalSearchType = [bool]($drone -match 'search_type\s+string:"crystal"')
    resourceSignature = [bool]($harvester -match 'signature="ResourceComponent,GridMarkerComponent"')
    unlockFilter = [bool]($harvester -match 'PlayerService:IsResourceUnlocked\(self\.player, result\.first\)')
    resourceAmountRead = [bool]($harvester -match 'EntityService:GetResourceAmount\(entity\)')
    branchGuard = [bool]($harvester -match 'if self\.harvest_vegetation then')
  }
  $wrongVariant = $false
  $wrongPresent = $false
  $wrongPath = Join-Path $GameRoot 'packs\03_win_data.zip'
  $wrongSha = $null
  if (Test-Path $wrongPath) {
    $wrong = [System.IO.Compression.ZipFile]::OpenRead($wrongPath)
    try {
      $e = $wrong.Entries | Where-Object {$_.FullName -eq 'entities/buildings/resources/crystal_collector.ent'} | Select-Object -First 1
      if ($null -ne $e) { $wrongPresent = $true; $wrongSha = Get-Sha256Bytes (Get-ZipBytes $e); $wrongVariant = $wrongSha -ne $expected['entities/buildings/resources/crystal_collector.ent'] }
      else { $wrongVariant = $true }
    } finally { $wrong.Dispose() }
  }
  $result = [ordered]@{
    schema='ggk.t20.native_context_autonomy_r24.dotnet_source_check'
    archive='packs/00_win_data.zip'
    archiveSha256=(Get-Sha256File $archive)
    members=$rows
    allUnique=($rows | Where-Object {$_.occurrenceCount -ne 1}).Count -eq 0
    memberHashExpected=($rows | Where-Object {$_.expectedSha256 -and $_.occurrences[0].sha256 -ne $_.expectedSha256}).Count -eq 0
    sourceChecks=$sourceChecks
    wrongVariant=[ordered]@{archive='packs/03_win_data.zip'; memberPresent=$wrongPresent; memberSha256=$wrongSha; differsFrom00=$wrongVariant}
    limits=@('Independent .NET ZIP enumeration and direct literal checks; no runtime or gameplay semantics.')
  }
  $json = $result | ConvertTo-Json -Depth 12
  Set-Content -LiteralPath $Out -Value $json -Encoding UTF8
  [Console]::WriteLine(([pscustomobject]$result | Select-Object archiveSha256,allUnique,memberHashExpected,sourceChecks,wrongVariant | ConvertTo-Json -Compress -Depth 8))
} finally { $zip.Dispose() }
