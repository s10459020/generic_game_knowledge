param(
  [Parameter(Mandatory=$true)][string]$GameRoot,
  [Parameter(Mandatory=$true)][string]$OutFile
)
Add-Type -AssemblyName System.IO.Compression.FileSystem
$archive = Join-Path $GameRoot 'packs/00_win_data.zip'
$memberName = 'scripts/research/research_tree.rt'
$archiveHash = (Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant()
$zip = [System.IO.Compression.ZipFile]::OpenRead($archive)
try {
  $exact = @($zip.Entries | Where-Object { $_.FullName -ceq $memberName })
  $normalized = @($zip.Entries | Where-Object { $_.FullName.ToLowerInvariant() -eq $memberName.ToLowerInvariant() })
  $rows = @()
  foreach ($e in $exact) {
    $stream = $e.Open()
    try {
      $sha = [System.Security.Cryptography.SHA256]::Create()
      try { $digest = ([BitConverter]::ToString($sha.ComputeHash($stream))).Replace('-','').ToLowerInvariant() } finally { $sha.Dispose() }
    } finally { $stream.Dispose() }
    $rows += [ordered]@{ fullName=$e.FullName; length=$e.Length; compressedLength=$e.CompressedLength; sha256=$digest }
  }
  $out = [ordered]@{
    schema='ggk.t20.ktc_native_autonomy_r23.occurrence_check'
    archive='packs/00_win_data.zip'
    variant='packs/00_win_data.zip'
    archiveSha256=$archiveHash
    member=$memberName
    exactOccurrenceCount=$exact.Count
    caseInsensitiveOccurrenceCount=$normalized.Count
    exactOccurrences=$rows
    uniqueExactMember=($exact.Count -eq 1)
    noCaseVariantDuplicate=($normalized.Count -eq 1)
    method='independent PowerShell .NET System.IO.Compression.ZipFile enumeration and SHA-256 stream read'
    limits=@('This verifies archive/member identity and occurrence only; it does not establish effective runtime semantics.')
  }
  $out | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $OutFile -Encoding UTF8
  $out | ConvertTo-Json -Compress -Depth 8
} finally { $zip.Dispose() }
