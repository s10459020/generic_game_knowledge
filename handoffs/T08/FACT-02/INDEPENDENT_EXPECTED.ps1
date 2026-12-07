param(
    [Parameter(Mandatory = $true)][string]$GameRoot,
    [string]$Archive = "00_win_data.zip"
)

# Independent R1 evidence reader. It does not import or call STATIC_WIKI.py.
$archivePath = Join-Path $GameRoot (Join-Path "packs" $Archive)
$targets = @(
    @{ object_name = "plant_biomass_powerplant"; member = "entities/buildings/energy/plant_biomass_powerplant.ent" },
    @{ object_name = "carbonium_factory"; member = "entities/buildings/resources/carbonium_factory.ent" }
)

function Get-LineNumber([string]$Text, [int]$Index) {
    return (($Text.Substring(0, $Index) -split "`n").Count)
}

function Get-BlockRange([string[]]$Lines, [string]$Header, [int]$AfterLine = 0) {
    for ($i = $AfterLine; $i -lt $Lines.Count - 1; $i++) {
        if ($Lines[$i].Trim() -ne $Header) { continue }
        $j = $i + 1
        while ($j -lt $Lines.Count -and $Lines[$j].Trim() -eq "") { $j++ }
        if ($j -ge $Lines.Count -or $Lines[$j].Trim() -ne "{") { continue }
        $depth = 0
        for ($k = $j; $k -lt $Lines.Count; $k++) {
            $depth += ([regex]::Matches($Lines[$k], "\{")).Count
            $depth -= ([regex]::Matches($Lines[$k], "\}")).Count
            if ($depth -eq 0) {
                return [pscustomobject]@{ line_start = $j + 1; line_end = $k + 1; header_line = $i + 1 }
            }
        }
    }
    return $null
}

$manifestPath = Join-Path ([IO.DirectoryInfo]$GameRoot).Parent.Parent.FullName "appmanifest_780310.acf"
$manifestBytes = [IO.File]::ReadAllBytes($manifestPath)
$manifestText = [Text.Encoding]::UTF8.GetString($manifestBytes)
$manifestSha = ([BitConverter]::ToString([Security.Cryptography.SHA256]::HashData($manifestBytes))).Replace("-", "").ToLowerInvariant()
$appid = ([regex]::Match($manifestText, '"appid"\s+"([0-9]+)"')).Groups[1].Value
$buildid = ([regex]::Match($manifestText, '"buildid"\s+"([0-9]+)"')).Groups[1].Value

$zip = [IO.Compression.ZipFile]::OpenRead($archivePath)
$cases = [ordered]@{}
try {
    $entries = @($zip.Entries)
    foreach ($target in $targets) {
        $matches = @()
        for ($i = 0; $i -lt $entries.Count; $i++) {
            if ($entries[$i].FullName -eq $target.member) {
                $matches += [pscustomobject]@{ index = $i; entry = $entries[$i] }
            }
        }
        if ($matches.Count -ne 1) { throw "expected one exact member: $($target.member)" }
        $selected = $matches[0]
        $stream = $selected.entry.Open()
        $memory = [IO.MemoryStream]::new()
        try { $stream.CopyTo($memory) } finally { $stream.Dispose() }
        $bytes = $memory.ToArray()
        $memory.Dispose()
        $text = [Text.Encoding]::UTF8.GetString($bytes)
        $lines = $text -split "`r?`n"
        $outer = [regex]::Match($text, '(?m)^\s*name\s+("[^"]+")')
        $allNames = [regex]::Matches($text, '(?m)^\s*name\s+("[^"]+")')
        $buildingDesc = Get-BlockRange $lines "BuildingDesc"
        $objectName = $allNames | Where-Object { $_.Index -gt $outer.Index } | Select-Object -First 1
        $bp = [regex]::Match($text, '(?m)^\s*bp\s+("[^"]+")')
        $category = [regex]::Match($text, '(?m)^\s*category\s+("[^"]+")')
        $require = [regex]::Match($text, '(?m)^\s*require\s+("[^"]+")')
        $time = [regex]::Match($text, '(?m)^\s*building_time\s+(.+?)\s*$')
        $costs = Get-BlockRange $lines "costs" $buildingDesc.header_line
        $entry = Get-BlockRange $lines "BuildingCostInfo" $costs.header_line
        $buildingCost = Get-BlockRange $lines "building_cost" $entry.header_line
        $resources = @()
        foreach ($match in [regex]::Matches($text, '(?m)^\s*(carbonium|steel)\s+("[^"]*"|\S+)\s*$')) {
            $line = Get-LineNumber $text $match.Index
            if ($line -ge $buildingCost.line_start -and $line -le $buildingCost.line_end) {
                $resources += [pscustomobject]@{ line = $line; native_key = $match.Groups[1].Value; native_token = $match.Groups[2].Value }
            }
        }
        $script = [regex]::Match($text, '(?m)^\s*script\s+("[^"]+")')
        $sha = ([BitConverter]::ToString([Security.Cryptography.SHA256]::HashData($bytes))).Replace("-", "").ToLowerInvariant()
        $cases[$target.object_name] = [pscustomobject]@{
            object_name = $target.object_name
            member = $target.member
            occurrence = 1
            central_index_0 = $selected.index
            bytes = $bytes.Length
            sha256 = $sha
            outer_path_native = $outer.Groups[1].Value
            object_name_native = $objectName.Groups[1].Value
            blueprint_native = $bp.Groups[1].Value
            category_native = $category.Groups[1].Value
            require_native = $require.Groups[1].Value
            building_time = $time.Groups[1].Value
            native_context = [pscustomobject]@{
                building_desc_lines = @($buildingDesc.line_start, $buildingDesc.line_end)
                costs_lines = @($costs.line_start, $costs.line_end)
                entry_lines = @($entry.line_start, $entry.line_end)
                building_cost_lines = @($buildingCost.line_start, $buildingCost.line_end)
                require_line = Get-LineNumber $text $require.Index
                script_line = Get-LineNumber $text $script.Index
            }
            script_native = $script.Groups[1].Value
            resources = $resources
        }
    }
} finally {
    $zip.Dispose()
}

[pscustomobject]@{
    method = "PowerShell $($PSVersionTable.PSVersion) / .NET $([Environment]::Version) direct ZipArchive"
    source_revision = [pscustomobject]@{ appid = $appid; buildid = $buildid; manifest_sha256 = $manifestSha }
    cases = $cases
} | ConvertTo-Json -Depth 10

