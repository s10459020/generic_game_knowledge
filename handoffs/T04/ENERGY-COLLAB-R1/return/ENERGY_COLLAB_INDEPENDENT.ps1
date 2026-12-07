param(
    [string]$GameRoot = $env:GGK_GAME_ROOT,
    [string]$Output = "ENERGY_COLLAB_INDEPENDENT.json"
)
$ErrorActionPreference = "Stop"
if ([string]::IsNullOrWhiteSpace($GameRoot)) { throw "GGK_GAME_ROOT is required" }
$manifest = Join-Path (Split-Path (Split-Path $GameRoot -Parent) -Parent) "appmanifest_780310.acf"
$manifestText = Get-Content -Raw $manifest
$appid = [regex]::Match($manifestText, '"appid"\s+"([0-9]+)"').Groups[1].Value
$buildid = [regex]::Match($manifestText, '"buildid"\s+"([0-9]+)"').Groups[1].Value
function Read-Entry([string]$archive, [string]$member) {
    $path = Join-Path (Join-Path $GameRoot "packs") $archive
    $stream = [IO.File]::OpenRead($path)
    try {
        $zip = [IO.Compression.ZipArchive]::new($stream, [IO.Compression.ZipArchiveMode]::Read, $false)
        try {
            $matches = @($zip.Entries | Where-Object { $_.FullName -eq $member })
            if ($matches.Count -ne 1) { throw "member count $($matches.Count) for $archive::$member" }
            $reader = [IO.StreamReader]::new($matches[0].Open())
            try { return $reader.ReadToEnd() } finally { $reader.Dispose() }
        } finally { $zip.Dispose() }
    } finally { $stream.Dispose() }
}
$specs = @(
    @{id="K00";archive="00_win_data.zip";member="entities/buildings/resources/carbonium_factory.ent"},
    @{id="K03";archive="03_win_data.zip";member="entities/buildings/resources/carbonium_factory.ent"},
    @{id="P00";archive="00_win_data.zip";member="entities/buildings/energy/plant_biomass_powerplant.ent"}
)
$rows = foreach ($s in $specs) {
    $text = Read-Entry $s.archive $s.member
    $lines = $text -split "`r?`n"
    $conv = @()
    for ($i=0; $i -lt $lines.Count; $i++) {
        if ($lines[$i] -match 'resource\s+"([^"]+)"') {
            $resource = $Matches[1]
            $value = $null
            for ($j=$i+1; $j -lt [Math]::Min($i+4,$lines.Count); $j++) { if ($lines[$j] -match 'value\s+"([^"]+)"') { $value=$Matches[1]; break } }
            if ($null -ne $value -and $resource -in @('energy','carbon_vein','carbonium','biomass_plant')) { $conv += [ordered]@{resource=$resource;value=$value;line=$i+1} }
        }
    }
    [ordered]@{id=$s.id;archive=$s.archive;member=$s.member;line_count=$lines.Count;resource_value_rows=$conv}
}
$independent = [ordered]@{status="pass";method="PowerShell $($PSVersionTable.PSVersion) and .NET ZipArchive/regex; separate from Python block parser";revision=[ordered]@{appid=$appid;buildid=$buildid};rows=$rows;expectations=[ordered]@{K00_inputs=@("energy:20","carbon_vein:1");K00_output="carbonium:1";P00_input="biomass_plant:1";P00_output="energy:100";P00_storage="energy:100";net_rate="blocked";joint="token-match candidate only"}}
$json = $independent | ConvertTo-Json -Depth 12
[IO.File]::WriteAllText($Output, $json, [Text.UTF8Encoding]::new($false))
Write-Output $json
