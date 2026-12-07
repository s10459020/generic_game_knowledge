param(
  [Parameter(Mandatory=$true)][string]$GameRoot,
  [string]$Output = "G01_POWERSHELL.json"
)
$ErrorActionPreference = "Stop"
function Sha([byte[]]$b){([BitConverter]::ToString([Security.Cryptography.SHA256]::HashData($b))).Replace('-','').ToLowerInvariant()}
function ReadEntry([string]$archive,[string]$member){
  $path=Join-Path (Join-Path $GameRoot 'packs') $archive
  $z=[IO.Compression.ZipFile]::OpenRead($path)
  try{
    $found=@(); for($i=0;$i -lt $z.Entries.Count;$i++){if($z.Entries[$i].FullName -eq $member){$found += [pscustomobject]@{index=$i;entry=$z.Entries[$i]}}}
    if($found.Count -ne 1){throw "expected one member: $archive::$member ($($found.Count))"}
    $s=$found[0].entry.Open();$m=[IO.MemoryStream]::new();try{$s.CopyTo($m);$b=$m.ToArray()}finally{$s.Dispose();$m.Dispose()}
    return [pscustomobject]@{locator=[ordered]@{archive=$archive;member=$member;occurrence=1;central_index_0=$found[0].index;bytes=$b.Length;sha256=Sha $b};text=[Text.Encoding]::UTF8.GetString($b)}
  }finally{$z.Dispose()}
}
function SelectLines($text,[int[][]]$ranges,[string[]]$needles){
  $lines=$text -split "`r?`n";$out=@()
  foreach($range in $ranges){for($n=$range[0];$n -le $range[1] -and $n -le $lines.Count;$n++){if(($needles | Where-Object {$lines[$n-1].ToLower().Contains($_.ToLower())}).Count -gt 0){$out += [ordered]@{line=$n;context=$lines[$n-1].Trim()}}}}
  return $out
}
$manifest=Join-Path ([IO.DirectoryInfo]$GameRoot).Parent.Parent.FullName 'appmanifest_780310.acf';$mb=[IO.File]::ReadAllBytes($manifest);$mt=[Text.Encoding]::UTF8.GetString($mb)
$rev=[ordered]@{appid=([regex]::Match($mt,'"appid"\s+"([0-9]+)"')).Groups[1].Value;buildid=([regex]::Match($mt,'"buildid"\s+"([0-9]+)"')).Groups[1].Value;manifest_sha256=Sha $mb}
$targets=[ordered]@{}
foreach($pair in @(@('K00','00_win_data.zip','entities/buildings/resources/carbonium_factory.ent'),@('K03','03_win_data.zip','entities/buildings/resources/carbonium_factory.ent'),@('P00','00_win_data.zip','entities/buildings/energy/plant_biomass_powerplant.ent'),@('building_creator','04_win_data.zip','lua/buildings/building_creator.lua'),@('building_base','04_win_data.zip','lua/buildings/building_base.lua'),@('research_tree','04_win_data.zip','scripts/research/research_tree.rt'))){$x=ReadEntry $pair[1] $pair[2];$targets[$pair[0]]=$x}
$creator=SelectLines $targets.building_creator.text @(@(15,26),@(37,61),@(245,285),@(330,365)) @('CalculateBuildTime','building_time','BuildingStartEvent','BuildingBuildEvent','BuildingModifiedEvent','check_collison','build_started','IsFloor','progress','PauseGuiTimer','ResumeGuiTimer')
$base=SelectLines $targets.building_base.text @(@(14,56),@(147,168),@(1039,1069)) @('StartBuildingEvent','BuildingBuildEvent','BuildingBuildEndEvent','CalculateBuildTime','BuildingDesc','IsBuildingFinished','mode')
$researchLines=$targets.research_tree.text -split "`r?`n";$research=@();for($n=1;$n -le $researchLines.Count;$n++){if($researchLines[$n-1] -match 'research_name ".*(basic_structures|basic_energy_production|buildings_handling)"|blueprint "buildings/(resources/carbonium_factory|energy/plant_biomass_powerplant)"'){$research += [ordered]@{line=$n;context=$researchLines[$n-1].Trim()}}}
$fixed=@{
'K00'=@{central_index_0=63524;bytes=9056;sha256='d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b'};
'K03'=@{central_index_0=1079;bytes=9102;sha256='2004f9528ad4107821abd6a06cb06e0a6902b01ee69db2dfdf4b8874a05b6347'};
'P00'=@{central_index_0=58520;bytes=8169;sha256='a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7'};
'building_creator'=@{central_index_0=25;bytes=29646;sha256='0c5666c178fcde803eacdd0db8960329b977713416c01d76c9b7d12fba660512'};
'building_base'=@{central_index_0=21;bytes=41765;sha256='041adb6f18ef43fc1b08c4385dde88258b086a16b9f80fbec666d533a222585b'};
'research_tree'=@{central_index_0=15;bytes=621785;sha256='d108145f57cefe9aa7791d5fa9a35d39a23b47abbccc151ca1c160a3a0ab09f4'}
}
$checks=[ordered]@{revision=($rev.appid -eq '780310' -and $rev.buildid -eq '22623738' -and $rev.manifest_sha256 -eq '4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37');fixed_fingerprints=$true;creator_context=($creator.Count -gt 0);base_context=($base.Count -gt 0);research_targets=($research.Count -ge 3)}
foreach($k in $fixed.Keys){$l=$targets[$k].locator;if($l.central_index_0 -ne $fixed[$k].central_index_0 -or $l.bytes -ne $fixed[$k].bytes -or $l.sha256 -ne $fixed[$k].sha256){$checks.fixed_fingerprints=$false}}
$out=[ordered]@{status=if(($checks.Values | Where-Object {$_ -eq $false}).Count -eq 0){'pass'}else{'fail'};method='independent PowerShell 7 ZipArchive static read';revision=$rev;targets=($targets.GetEnumerator() | ForEach-Object {[ordered]@{id=$_.Key;locator=$_.Value.locator}});consumers=[ordered]@{building_creator=$creator;building_base=$base};research=[ordered]@{locator=$targets.research_tree.locator;selected=$research};checks=$checks;scope='bounded native entries, direct consumer candidates and relevant research nodes only; no full extraction'}
$out | ConvertTo-Json -Depth 20 | Set-Content -Encoding utf8 $Output
Write-Output (@{status=$out.status;checks=$checks}|ConvertTo-Json -Compress)
if($out.status -ne 'pass'){exit 1}

