param(
    [Parameter(Mandatory=$true)][string]$GameRoot,
    [string]$Output = "MSRC_CAPTURE.json"
)
$ErrorActionPreference = "Stop"

function Sha256Bytes([byte[]]$Bytes) {
    return ([BitConverter]::ToString([Security.Cryptography.SHA256]::HashData($Bytes))).Replace("-", "").ToLowerInvariant()
}
function ReadEntryBytes($Entry) {
    $stream=$Entry.Open(); $memory=[IO.MemoryStream]::new()
    try { $stream.CopyTo($memory); return $memory.ToArray() }
    finally { $stream.Dispose(); $memory.Dispose() }
}
function GetLineNumber([string]$Text,[int]$Index) {
    if($Index -lt 0){ return $null }
    return (($Text.Substring(0,$Index) -split '\n').Count)
}
function GetBlockRange([string[]]$Lines,[string]$Header,[int]$AfterLine=0) {
    for($i=$AfterLine; $i -lt $Lines.Count-1; $i++){
        if($Lines[$i].Trim() -ne $Header){ continue }
        $j=$i+1; while($j -lt $Lines.Count -and $Lines[$j].Trim() -eq ""){$j++}
        if($j -ge $Lines.Count -or $Lines[$j].Trim() -ne "{"){continue}
        $depth=0
        for($k=$j;$k -lt $Lines.Count;$k++){
            $struct=[regex]::Replace($Lines[$k],'"(?:\\.|[^"\\])*"','""')
            $struct=($struct -split "//",2)[0]
            $depth+=([regex]::Matches($struct,"\{")).Count
            $depth-=([regex]::Matches($struct,"\}")).Count
            if($depth -eq 0){return [pscustomobject]@{line_start=$j+1;line_end=$k+1;header_line=$i+1}}
        }
    }
    return $null
}
function Field([string[]]$Lines,[string]$Key,[int]$Start,[int]$End) {
    $pattern="^\s*"+[regex]::Escape($Key)+"\s+(.+?)\s*$"; $out=@()
    for($i=$Start-1;$i -lt $End -and $i -lt $Lines.Count;$i++){
        $m=[regex]::Match($Lines[$i],$pattern)
        if($m.Success){$out += [pscustomobject]@{line=$i+1;native_key=$Key;native_token=$m.Groups[1].Value}}
    }
    return $out
}
function GetResourceFields([string[]]$Lines,$Block) {
    $out=@(); if($null -eq $Block){return $out}
    foreach($i in $Block.line_start..$Block.line_end){
        foreach($key in @("carbonium","steel","building_time")){
            $m=[regex]::Match($Lines[$i-1],"^\s*"+$key+"\s+(.+?)\s*$")
            if($m.Success){$out += [pscustomobject]@{line=$i;native_key=$key;native_token=$m.Groups[1].Value}}
        }
    }
    return $out
}
function GetCase($Zip,[string]$Archive,[string]$Member) {
    $matches=@()
    for($i=0;$i -lt $Zip.Entries.Count;$i++){if($Zip.Entries[$i].FullName -eq $Member){$matches += [pscustomobject]@{index=$i;entry=$Zip.Entries[$i]}}}
    if($matches.Count -ne 1){return [ordered]@{status="rejected";diagnostic="expected one exact member";archive=$Archive;member=$Member;match_count=$matches.Count}}
    $selected=$matches[0]; $bytes=ReadEntryBytes $selected.entry
    $text=[Text.Encoding]::UTF8.GetString($bytes); $lines=$text -split '\r?\n'
    $bd=GetBlockRange $lines "BuildingDesc"; $costs=GetBlockRange $lines "costs" $bd.header_line
    $entry=GetBlockRange $lines "BuildingCostInfo" $costs.header_line; $bc=GetBlockRange $lines "building_cost" $entry.header_line
    $outer=[regex]::Match($text,'(?m)^\s*name\s+("[^"]+")'); $allNames=[regex]::Matches($text,'(?m)^\s*name\s+("[^"]+")')
    $short=$null; foreach($n in $allNames){if($n.Index -gt $outer.Index){$short=$n.Groups[1].Value;break}}
    $bp=[regex]::Match($text,'(?m)^\s*bp\s+("[^"]+")'); $category=[regex]::Match($text,'(?m)^\s*category\s+("[^"]+")')
    $require=[regex]::Matches($text,'(?m)^\s*require\s+("[^"]+")'); $scripts=[regex]::Matches($text,'(?m)^\s*script\s+("[^"]+")')
    $time=$null; if($entry){$tm=[regex]::Match(($lines[($entry.line_start-1)..($entry.line_end-1)] -join ([Environment]::NewLine)),'(?m)^\s*building_time\s+(.+?)\s*$');if($tm.Success){$time=[pscustomobject]@{line=(GetLineNumber $text ($text.IndexOf($tm.Value)));native_key="building_time";native_token=$tm.Groups[1].Value}}}
    $roots=@(); $rootMatches=[regex]::Matches($text,'(?m)^\s*EntityBlueprint\s*$')
    foreach($rm in $rootMatches){$root=GetBlockRange $lines "EntityBlueprint" ((GetLineNumber $text $rm.Index)-1);$rn=[regex]::Match($text.Substring($rm.Index,[Math]::Min($text.Length-$rm.Index,2000)),'(?m)^\s*name\s+("[^"]+")');$roots += [pscustomobject]@{line_start=$root.line_start;line_end=$root.line_end;name=if($rn.Success){$rn.Groups[1].Value}else{$null}}}
    $res=GetResourceFields $lines $bc; $resistance=@()
    for($i=0;$i -lt $lines.Count;$i++){if($lines[$i] -match '(?i)resistance'){$resistance += [pscustomobject]@{line=$i+1;text=$lines[$i].Trim()}}}
    return [ordered]@{
        status="ok";archive=$Archive;member=$Member;occurrence=1;central_index_0=$selected.index;bytes=$bytes.Length;sha256=Sha256Bytes $bytes
        identity=[ordered]@{outer_path_native=if($outer.Success){$outer.Groups[1].Value}else{$null};object_name_native=$short;blueprint_native=if($bp.Success){$bp.Groups[1].Value}else{$null};category_native=if($category.Success){$category.Groups[1].Value}else{$null};block=$bd;roots=$roots}
        configuration=[ordered]@{costs=$costs;entry=$entry;building_cost=$bc;building_time=$time;resources=$res}
        qualifications=@($require | ForEach-Object {[pscustomobject]@{line=GetLineNumber $text $_.Index;native_key="require";native_token=$_.Groups[1].Value}})
        references=@($scripts | ForEach-Object {[pscustomobject]@{line=GetLineNumber $text $_.Index;native_key="script";native_token=$_.Groups[1].Value}})
        resistance_lines=$resistance;text_line_count=$lines.Count;text=$lines
    }
}
function DiffCases($A,$B) {
    $la=$A.text;$lb=$B.text;$n=[Math]::Max($la.Count,$lb.Count);$diff=@()
    for($i=0;$i -lt $n;$i++){ $av=if($i -lt $la.Count){$la[$i]}else{$null};$bv=if($i -lt $lb.Count){$lb[$i]}else{$null};if($av -ne $bv){$diff += [pscustomobject]@{line_00=$i+1;line_03=$i+1;text_00=$av;text_03=$bv}}}
    return $diff
}
function SearchPack($PackPath,[string]$Archive) {
    $needles=@("carbonium_factory","plant_biomass_powerplant","carbonium_factory.lua","build_carbonium_factory.logic","BuildingDesc","building_cost","building_time","require","inherit","override","merge","replace","parent","resistance")
    $selected=0;$read=0;$hits=@();$nameHits=@();$z=[IO.Compression.ZipFile]::OpenRead($PackPath)
    try{
        for($i=0;$i -lt $z.Entries.Count;$i++){
            $e=$z.Entries[$i];$nameMatch=$e.FullName -match '(?i)(carbonium_factory|plant_biomass_powerplant|research_tree|build_carbonium_factory)'
            $textCandidate=($e.FullName -match '(?i)\.(ent|lua|logic|rt|cfg|json|txt)$') -and ($e.FullName -match '(?i)(building|resource|research|carbonium|biomass|config)')
            if(-not ($nameMatch -or $textCandidate)){continue};$selected++
            if($nameMatch){$nameHits += [pscustomobject]@{archive=$Archive;member=$e.FullName;central_index_0=$i;bytes=$e.Length}}
            try{$bytes=ReadEntryBytes $e;$read++;$sha=Sha256Bytes $bytes;$txt=[Text.Encoding]::UTF8.GetString($bytes)}catch{continue}
            $lines=$txt -split '\r?\n'
            foreach($needle in $needles){for($ln=0;$ln -lt $lines.Count;$ln++){if($lines[$ln].IndexOf($needle,[StringComparison]::OrdinalIgnoreCase) -ge 0){$hits += [pscustomobject]@{archive=$Archive;member=$e.FullName;central_index_0=$i;bytes=$e.Length;sha256=$sha;needle=$needle;line=$ln+1;context=$lines[$ln].Trim()}}}}
        }
    }finally{$z.Dispose()}
    return [pscustomobject]@{archive=$Archive;selected_entry_count=$selected;read_entry_count=$read;name_hits=$nameHits;content_hits=$hits}
}

$manifest=Join-Path ([IO.DirectoryInfo]$GameRoot).Parent.Parent.FullName "appmanifest_780310.acf"
$manifestBytes=[IO.File]::ReadAllBytes($manifest);$manifestText=[Text.Encoding]::UTF8.GetString($manifestBytes)
$revision=[ordered]@{appid=([regex]::Match($manifestText,'"appid"\s+"([0-9]+)"')).Groups[1].Value;buildid=([regex]::Match($manifestText,'"buildid"\s+"([0-9]+)"')).Groups[1].Value;manifest_sha256=Sha256Bytes $manifestBytes}
$packRoot=Join-Path $GameRoot "packs";$cases=@{}
$z00=[IO.Compression.ZipFile]::OpenRead((Join-Path $packRoot "00_win_data.zip"));try{$cases.K00=GetCase $z00 "00_win_data.zip" "entities/buildings/resources/carbonium_factory.ent";$cases.P00=GetCase $z00 "00_win_data.zip" "entities/buildings/energy/plant_biomass_powerplant.ent"}finally{$z00.Dispose()}
$z03=[IO.Compression.ZipFile]::OpenRead((Join-Path $packRoot "03_win_data.zip"));try{$cases.K03=GetCase $z03 "03_win_data.zip" "entities/buildings/resources/carbonium_factory.ent"}finally{$z03.Dispose()}
$d=DiffCases $cases.K00 $cases.K03
$search=@();foreach($pack in @("00_win_data.zip","03_win_data.zip","04_win_data.zip")){$search += SearchPack (Join-Path $packRoot $pack) $pack}
$result=[ordered]@{status="ok";method="PowerShell $($PSVersionTable.PSVersion) / .NET $([Environment]::Version) direct ZipArchive";source_revision=$revision;scope=[ordered]@{packs=@("00_win_data.zip","03_win_data.zip","04_win_data.zip");target_members=@("entities/buildings/resources/carbonium_factory.ent","entities/buildings/energy/plant_biomass_powerplant.ent");selection="target names, target paths, research_tree, and relevant text candidates";unread="All other members and unselected entries were not read; no full extraction."};cases=$cases;diff=[ordered]@{line_differences=$d;changed_line_count=$d.Count};search=$search;references=[ordered]@{script_references=@($cases.K00.references+$cases.K03.references);exact_script_hits=@($search.content_hits|Where-Object{$_.needle -in @("carbonium_factory.lua","build_carbonium_factory.logic")});unresolved=@("No direct proof of loader selection, merge/override precedence, or runtime consumer was established by this bounded static search; absent candidates remain unknown.")}}
$json=$result|ConvertTo-Json -Depth 30
[IO.File]::WriteAllText((Join-Path (Get-Location) $Output),$json,(New-Object Text.UTF8Encoding($false)))
Write-Output $json

