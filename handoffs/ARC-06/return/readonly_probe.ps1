param(
  [Parameter(Mandatory=$true)][string]$SteamRoot,
  [Parameter(Mandatory=$true)][string]$GameRoot
)
Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.IO.Compression.FileSystem

function Get-Sha256Bytes([byte[]]$Bytes) {
  $h = [Security.Cryptography.SHA256]::Create().ComputeHash($Bytes)
  return ([BitConverter]::ToString($h)).Replace("-", "").ToLowerInvariant()
}
function Read-ZipEntry([string]$RelativeZip, [string]$EntryName) {
  $zip = Join-Path $GameRoot ($RelativeZip -replace "/", "\")
  $archive = [IO.Compression.ZipFile]::OpenRead($zip)
  try {
    $entry = $archive.GetEntry($EntryName)
    if ($null -eq $entry) {
      return [ordered]@{ container=$RelativeZip; entry=$EntryName; found=$false }
    }
    $memory = [IO.MemoryStream]::new()
    try {
      $stream = $entry.Open()
      try { $stream.CopyTo($memory) } finally { $stream.Dispose() }
      return [ordered]@{
        container=$RelativeZip; entry=$EntryName; found=$true
        size=$entry.Length; sha256=(Get-Sha256Bytes $memory.ToArray()); read="success"
      }
    } finally { $memory.Dispose() }
  } finally { $archive.Dispose() }
}

$manifestPath = Join-Path $SteamRoot "steamapps\appmanifest_780310.acf"
$manifest = Get-Content -LiteralPath $manifestPath -Raw
$targets = @(
  @("packs/04_win_data.zip","scripts/research/research_tree.rt"),
  @("packs/03_win_data.zip","entities/buildings/resources/carbonium_factory.ent"),
  @("packs/03_win_data.zip","entities/buildings/resources/steel_factory.ent"),
  @("packs/03_win_data.zip","entities/buildings/energy/energy_storage.ent"),
  @("packs/00_win_data.zip","entities/buildings/energy/plant_biomass_powerplant.ent"),
  @("packs/00_win_data.zip","entities/buildings/resources/carbonium_factory_lvl_2.ent"),
  @("packs/00_win_data.zip","entities/buildings/resources/carbonium_factory_lvl_3.ent"),
  @("packs/00_win_data.zip","entities/buildings/resources/steel_factory_lvl_2.ent"),
  @("packs/00_win_data.zip","entities/buildings/resources/steel_factory_lvl_3.ent"),
  @("packs/03_win_data.zip","entities/buildings/energy/energy_storage_lvl_2.ent"),
  @("packs/00_win_data.zip","entities/buildings/resources/carbonium_factory.ent"),
  @("packs/00_win_data.zip","entities/buildings/resources/steel_factory.ent"),
  @("packs/00_win_data.zip","entities/buildings/energy/energy_storage.ent")
)
$indexPath = Join-Path $GameRoot "packs\valid_package_list.txt"
$indexHash = (Get-FileHash -LiteralPath $indexPath -Algorithm SHA256).Hash.ToLowerInvariant()
$out = [ordered]@{
  delivery_id="ARC-06-R01"; probe="arc06-readonly-probe-v2"; date=(Get-Date -Format "yyyy-MM-dd")
  aliases=@{steam_root="STEAM_ROOT";game_root="GAME_ROOT"}
  manifest=@{
    relative_path="STEAM_ROOT/steamapps/appmanifest_780310.acf"
    appid=([regex]::Match($manifest,'"appid"\s+"(\d+)"')).Groups[1].Value
    name=([regex]::Match($manifest,'"name"\s+"([^"]+)"')).Groups[1].Value
    installdir=([regex]::Match($manifest,'"installdir"\s+"([^"]+)"')).Groups[1].Value
    buildid=([regex]::Match($manifest,'"buildid"\s+"(\d+)"')).Groups[1].Value
    sizeondisk=([regex]::Match($manifest,'"SizeOnDisk"\s+"(\d+)"')).Groups[1].Value
  }
  package_index=@{relative_path="GAME_ROOT/packs/valid_package_list.txt";size=(Get-Item $indexPath).Length;sha256=$indexHash}
  entries=@($targets | ForEach-Object { Read-ZipEntry $_[0] $_[1] })
}
$out | ConvertTo-Json -Depth 8
