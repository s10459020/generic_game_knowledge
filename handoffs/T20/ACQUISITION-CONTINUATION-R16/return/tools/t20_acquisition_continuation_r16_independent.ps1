param([Parameter(Mandatory=$true)][string]$GameRoot)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
$root = $GameRoot
$ret = Join-Path (Split-Path -Parent $PSScriptRoot) 't20_r16_return'
$result = Get-Content -Raw (Join-Path $ret 'RESULT.json') | ConvertFrom-Json
$checks = @()
function Check($name,$ok,$detail) { $script:checks += [pscustomobject]@{name=$name;pass=[bool]$ok;detail=$detail} }
foreach($resource in @('ferdonite','hazenite','rhodonite','tanzanite')) {
  $archive = Join-Path $root 'packs\00_win_data.zip'
  $zip = [IO.Compression.ZipFile]::OpenRead($archive)
  try {
    $entry = $zip.GetEntry("entities/items/loot/resources/shard_$resource.ent")
    $text = (New-Object IO.StreamReader($entry.Open())).ReadToEnd()
    Check "$resource shard declaration" ($text.Contains("resource_name/$resource") -and $text.Contains('lua/items/misc/resource_giver.lua')) '00 shard member read directly'
  } finally { $zip.Dispose() }
}
foreach($archiveName in @('00_win_data.zip','02_win_data.zip','03_win_data.zip')) {
  $zip = [IO.Compression.ZipFile]::OpenRead((Join-Path $root "packs\$archiveName"))
  try {
    $entry = $zip.GetEntry('scripts/blueprint_tables/crafting_table.dat')
    $text = (New-Object IO.StreamReader($entry.Open())).ReadToEnd()
    foreach($resource in @('ferdonite','hazenite','rhodonite','tanzanite')) {
      $pattern = 'resource\s+"' + $resource + '"'
      $n = ([regex]::Matches($text, $pattern)).Count
      $row = $result.row_counts.$resource."packs/$archiveName"
      Check "$archiveName $resource crafting rows" ($n -eq [int]$row.raw_resource_occurrences -and $n -gt 0) "direct token count=$n"
    }
  } finally { $zip.Dispose() }
}
$zip = [IO.Compression.ZipFile]::OpenRead((Join-Path $root 'packs\03_win_data.zip'))
try {
  $entry = $zip.GetEntry('scripts/blueprint_tables/loot_table.dat')
  $text = (New-Object IO.StreamReader($entry.Open())).ReadToEnd()
  foreach($resource in @('ferdonite','hazenite','rhodonite','tanzanite')) {
    Check "03 loot token $resource" ($text.Contains("shard_${resource}_item")) 'direct loot-table token'
  }
} finally { $zip.Dispose() }
Check 'qualified no-runtime answer' ($result.downstream_consumption.not_claimed -contains 'resource availability' -and $result.downstream_consumption.not_claimed -contains 'effective collection') 'engine boundary retained'
Check 'new downstream use' ($result.downstream_consumption.new_use -like '*four resource-specific*') 'distinct from prior single biomass guide'
$out = [pscustomobject]@{schema='ggk.t20.acquisition_continuation_r16.independent';method='PowerShell direct ZIP reads plus result cross-check';checks=$checks;pass_count=(@($checks|Where-Object pass).Count);total=$checks.Count;result=if(@($checks|Where-Object { -not $_.pass }).Count -eq 0){'PASS'}else{'FAIL'}}
$json=$out|ConvertTo-Json -Depth 8
[IO.File]::WriteAllText((Join-Path $ret 'INDEPENDENT_CHECK.json'),$json+[Environment]::NewLine,(New-Object Text.UTF8Encoding($false)))
$json
if($out.result -ne 'PASS'){exit 1}
