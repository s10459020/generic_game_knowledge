param(
  [Parameter(Mandatory=$true)][string]$GameRoot,
  [Parameter(Mandatory=$true)][string]$OutFile
)
Add-Type -AssemblyName System.IO.Compression.FileSystem
$archive = Join-Path $GameRoot 'packs/00_win_data.zip'
$members = @(
  'entities/buildings/resources/crystal_collector.ent',
  'entities/buildings/resources/crystal_collector_lvl_2.ent',
  'entities/buildings/resources/crystal_collector_lvl_3.ent',
  'entities/units/drones/drone_crystal_collector.ent',
  'entities/units/drones/drone_resource_collector.ent',
  'lua/buildings/drone_spawner_building.lua',
  'lua/units/air/resource_harvester_drone.lua',
  'scripts/research/research_tree.rt'
)
$archiveHash = (Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant()
$zip = [System.IO.Compression.ZipFile]::OpenRead($archive)
try {
  $rows = @()
  foreach ($memberName in $members) {
    $exact = @($zip.Entries | Where-Object { $_.FullName -ceq $memberName })
    $occ = @()
    foreach ($e in $exact) {
      $stream = $e.Open()
      try {
        $sha = [System.Security.Cryptography.SHA256]::Create()
        try { $digest = ([BitConverter]::ToString($sha.ComputeHash($stream))).Replace('-','').ToLowerInvariant() } finally { $sha.Dispose() }
      } finally { $stream.Dispose() }
      $occ += [ordered]@{ fullName=$e.FullName; length=$e.Length; compressedLength=$e.CompressedLength; sha256=$digest }
    }
    $rows += [ordered]@{ member=$memberName; occurrenceCount=$exact.Count; occurrences=$occ }
  }
  $out = [ordered]@{ schema='ggk.t20.ktc_native_autonomy_r23.dotnet_source_check'; archive='packs/00_win_data.zip'; variant='packs/00_win_data.zip'; archiveSha256=$archiveHash; members=$rows; method='independent PowerShell .NET ZipArchive enumeration and stream hashing'; allUnique=($rows | Where-Object { $_.occurrenceCount -ne 1 }).Count -eq 0 }
  $out | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $OutFile -Encoding UTF8
  $out | ConvertTo-Json -Compress -Depth 10
} finally { $zip.Dispose() }
