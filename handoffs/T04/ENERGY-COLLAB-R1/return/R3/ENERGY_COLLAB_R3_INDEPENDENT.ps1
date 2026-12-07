param(
    [Parameter(Mandatory=$true)][string]$GameRoot,
    [Parameter(Mandatory=$true)][string]$Output
)

$ErrorActionPreference = 'Stop'
$revision = [ordered]@{ appid='780310'; buildid='22623738'; manifest_sha256='4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37' }
$specs = [ordered]@{
    K00 = @('00_win_data.zip','entities/buildings/resources/carbonium_factory.ent',63524,9056,'d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b')
    K03 = @('03_win_data.zip','entities/buildings/resources/carbonium_factory.ent',1079,9102,'2004f9528ad4107821abd6a06cb06e0a6902b01ee69db2dfdf4b8874a05b6347')
    P00 = @('00_win_data.zip','entities/buildings/energy/plant_biomass_powerplant.ent',58520,8169,'a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7')
    K02 = @('00_win_data.zip','entities/buildings/resources/carbonium_factory_lvl_2.ent',947,4523,'c492480d74e769482b5480da64b1287ba9ba0269f63630e7052ead7b2e338518')
    K03L3 = @('00_win_data.zip','entities/buildings/resources/carbonium_factory_lvl_3.ent',7928,4627,'75b3b3faf93cccd6bebe674f6199b5e84980c04eb4dd0a3c5073144053c4a289')
    P02 = @('00_win_data.zip','entities/buildings/energy/plant_biomass_powerplant_lvl_2.ent',55143,3687,'00d63e206dda412bfbe0e3dd68ca3dd15604710f75f8d001c2799f8c24bfce48')
    P03 = @('00_win_data.zip','entities/buildings/energy/plant_biomass_powerplant_lvl_3.ent',921,3692,'36bf4999c156da61318a03625f895b5eade3e49f400d2ebbdc2793bbd657ff1d')
}

function Read-Entry([string]$archive, [string]$member) {
    $path = Join-Path (Join-Path $GameRoot 'packs') $archive
    $fs = [IO.File]::OpenRead($path)
    try {
        $zip = [IO.Compression.ZipArchive]::new($fs, [IO.Compression.ZipArchiveMode]::Read, $false)
        try {
            $entries = @($zip.Entries | Where-Object { $_.FullName -eq $member })
            if ($entries.Count -ne 1) { throw "member_count:${archive}:${member}:$($entries.Count)" }
            $entry = $entries[0]
            $ms = [IO.MemoryStream]::new()
            try { $entry.Open().CopyTo($ms); $bytes = $ms.ToArray() } finally { $ms.Dispose() }
            $sha = [Security.Cryptography.SHA256]::Create().ComputeHash($bytes)
            $hex = -join ($sha | ForEach-Object { $_.ToString('x2') })
            [pscustomobject]@{ Bytes=$bytes; Sha256=$hex; Length=$bytes.Length }
        } finally { $zip.Dispose() }
    } finally { $fs.Dispose() }
}

function Parse-Blocks([string[]]$lines) {
    $stack = [Collections.Generic.List[object]]::new()
    $all = [Collections.Generic.List[object]]::new()
    $pending = $null
    for ($i=0; $i -lt $lines.Count; $i++) {
        $n = $i + 1
        $structural = [regex]::Replace($lines[$i], '"(?:\\.|[^"\\])*"', '""')
        $structural = ($structural -split '//',2)[0].Trim()
        if ([string]::IsNullOrWhiteSpace($structural)) { continue }
        if ($structural -eq '}') {
            if ($stack.Count -eq 0) { throw "unmatched_close:$n" }
            $stack[$stack.Count-1].End = $n
            $stack.RemoveAt($stack.Count-1)
            $pending = $null
        } elseif ($structural.EndsWith('{')) {
            $name = $structural.Substring(0,$structural.Length-1).Trim()
            if ([string]::IsNullOrWhiteSpace($name)) { $name = $pending ?? '<anonymous>' }
            $parent = if ($stack.Count -gt 0) { $stack[$stack.Count-1] } else { $null }
            $b = [pscustomobject]@{ Name=$name; Start=$n; End=0; Parent=$parent }
            $all.Add($b); $stack.Add($b); $pending = $null
        } elseif ($structural.Contains('{') -or $structural.Contains('}')) { throw "inline_brace:$n" }
        else { $pending = $structural }
    }
    if ($stack.Count -ne 0) { throw 'unclosed_block' }
    return $all
}

function Child($all, $parent, [string]$name) { @($all | Where-Object { $_.Parent -eq $parent -and $_.Name -eq $name }) }
function Direct-Fields([string[]]$lines, $block, $all, [string]$key) {
    $direct = @($all | Where-Object { $_.Parent -eq $block })
    $out = @()
    for ($n=$block.Start+1; $n -lt $block.End; $n++) {
        if (@($direct | Where-Object { $_.Start -le $n -and $_.End -ge $n }).Count -gt 0) { continue }
        $m = [regex]::Match($lines[$n-1], '^\s*' + [regex]::Escape($key) + '\s+(.+?)\s*$')
        if ($m.Success) { $out += [pscustomobject]@{ line=$n; native_token=$m.Groups[1].Value.Trim() } }
    }
    return $out
}
function First-Field([string[]]$lines, $block, $all, [string]$key) { @(Direct-Fields $lines $block $all $key) | Select-Object -First 1 }
function Strip-Quote([string]$v) { if ($null -eq $v) { return $null }; return $v.Trim().Trim('"') }

$rows = [ordered]@{}
$checks = @()
foreach ($id in $specs.Keys) {
    $s = $specs[$id]; $r = Read-Entry $s[0] $s[1]
    if ($r.Length -ne $s[3] -or $r.Sha256 -ne $s[4]) { throw "fingerprint:$id" }
    $text = [Text.Encoding]::UTF8.GetString($r.Bytes); $lines = $text -split "\r?\n"; $all = Parse-Blocks $lines
    $rootBlock = @($all | Where-Object { $_.Name -eq 'EntityBlueprint' -and $null -eq $_.Parent }) | Select-Object -First 1
    if ($null -eq $rootBlock) { throw "root:$id" }
    $conv = @(Child $all $rootBlock 'ResourceConverterDesc') | Select-Object -First 1
    if ($null -eq $conv) { throw "converter:$id" }
    $outRows = @()
    foreach ($direction in @('in','out')) {
        $side = @(Child $all $conv $direction) | Select-Object -First 1
        if ($null -eq $side) { continue }
        foreach ($resource in @(Child $all $side 'GameplayResource')) {
            $rf = First-Field $lines $resource $all 'resource'; $vf = First-Field $lines $resource $all 'value'
            if ($null -ne $rf -and $null -ne $vf) {
                $outRows += [pscustomobject]@{ direction=$direction; resource=(Strip-Quote $rf.native_token); value_token=$vf.native_token; direction_block=@($side.Start,$side.End); resource_block=@($resource.Start,$resource.End); field_lines=[ordered]@{ resource=$rf.line; value=$vf.line } }
            }
        }
    }
    $direct = [ordered]@{}
    foreach ($key in @('priority','reset_interval')) { $direct[$key] = @(Direct-Fields $lines $conv $all $key | ForEach-Object { $_.native_token }) }
    $rows[$id] = [ordered]@{ source_id=$id; locator=[ordered]@{archive=$s[0];member=$s[1];occurrence=1;central_index_0=$s[2];bytes=$r.Length;sha256=$r.Sha256}; converter_block=@($conv.Start,$conv.End); direct_fields=$direct; rows=$outRows }
    $checks += [ordered]@{ id=$id; status='pass'; method='PowerShell/.NET brace-stack parser'; parent_positions=$outRows.Count }
}

$result = [ordered]@{
    status='pass'; method='PowerShell/.NET ZipArchive + independent brace-stack parser'; revision=$revision
    converter_projections=$rows; checks=$checks
    limitations=@('No native bytes emitted','No Lua/game execution','No unit or engine topology inference')
}
$json = $result | ConvertTo-Json -Depth 30
[IO.File]::WriteAllText($Output, $json, [Text.UTF8Encoding]::new($false))
Write-Output $json

