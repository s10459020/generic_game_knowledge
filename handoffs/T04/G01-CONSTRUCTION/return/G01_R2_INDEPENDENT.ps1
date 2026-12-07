param(
  [Parameter(Mandatory=$true)][string]$GameRoot,
  [string]$Output = "G01_R2_POWERSHELL.json"
)
$ErrorActionPreference = "Stop"
function Sha([byte[]]$b){([BitConverter]::ToString([Security.Cryptography.SHA256]::HashData($b))).Replace('-','').ToLowerInvariant()}
$manifest=Join-Path ([IO.DirectoryInfo]$GameRoot).Parent.Parent.FullName 'appmanifest_780310.acf';$mb=[IO.File]::ReadAllBytes($manifest);$mt=[Text.Encoding]::UTF8.GetString($mb);$rev=[ordered]@{appid=([regex]::Match($mt,'"appid"\s+"([0-9]+)"')).Groups[1].Value;buildid=([regex]::Match($mt,'"buildid"\s+"([0-9]+)"')).Groups[1].Value;manifest_sha256=Sha $mb}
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
$spec=[ordered]@{
 K00=@('00_win_data.zip','entities/buildings/resources/carbonium_factory.ent'); K03=@('03_win_data.zip','entities/buildings/resources/carbonium_factory.ent'); P00=@('00_win_data.zip','entities/buildings/energy/plant_biomass_powerplant.ent'); K02=@('00_win_data.zip','entities/buildings/resources/carbonium_factory_lvl_2.ent'); K03L3=@('00_win_data.zip','entities/buildings/resources/carbonium_factory_lvl_3.ent');
 '00_creator'=@('00_win_data.zip','lua/buildings/building_creator.lua'); '04_creator'=@('04_win_data.zip','lua/buildings/building_creator.lua'); '00_base'=@('00_win_data.zip','lua/buildings/building_base.lua'); '04_base'=@('04_win_data.zip','lua/buildings/building_base.lua'); ghost=@('00_win_data.zip','lua/misc/ghost.lua'); construct_objective=@('00_win_data.zip','lua/objectives/construct_building.lua'); building_exists=@('00_win_data.zip','lua/research/requirements/building_exists.lua'); carbonium_script=@('00_win_data.zip','lua/buildings/resources/carbonium_factory.lua'); building_script=@('00_win_data.zip','lua/buildings/building.lua'); research_00=@('00_win_data.zip','scripts/research/research_tree.rt'); research_03=@('03_win_data.zip','scripts/research/research_tree.rt'); research_04=@('04_win_data.zip','scripts/research/research_tree.rt')
}
$targets=[ordered]@{}
foreach($k in $spec.Keys){$targets[$k]=ReadEntry $spec[$k][0] $spec[$k][1]}
$ranges=[ordered]@{
 '00_creator'=@(@(15,26),@(37,105),@(219,285),@(330,365)); '04_creator'=@(@(15,26),@(37,105),@(219,285),@(330,365)); '00_base'=@(@(14,56),@(240,345),@(900,935),@(1040,1070)); '04_base'=@(@(14,56),@(240,345),@(900,935),@(1040,1070)); ghost=@(@(77,158),@(77,158)); construct_objective=@(@(7,40),@(49,98)); building_exists=@(@(7,18),@(7,18)); carbonium_script=@(@(1,30),@(1,30)); building_script=@(@(1,15),@(1,15))
}
$needles=[ordered]@{
 '00_creator'=@('CalculateBuildTime','building_time','BuildingStartEvent','BuildingBuildEvent','build_started','check_collison','IsFloor','wait_for_space','progress','RecreateComponentFromBlueprintRequest'); '04_creator'=@('CalculateBuildTime','building_time','BuildingStartEvent','BuildingBuildEvent','build_started','check_collison','IsFloor','wait_for_space','progress','RecreateComponentFromBlueprintRequest'); '00_base'=@('StartBuildingEvent','BuildingBuildEvent','BuildingBuildEndEvent','CalculateBuildTime','IsBuildingSpaceOccupied','EnablePhysics','PauseGuiTimer','ResumeGuiTimer','IsBuildingFinished','RecreateComponentFromBlueprintRequest','BuildingOverrideEvent'); '04_base'=@('StartBuildingEvent','BuildingBuildEvent','BuildingBuildEndEvent','CalculateBuildTime','IsBuildingSpaceOccupied','EnablePhysics','PauseGuiTimer','ResumeGuiTimer','IsBuildingFinished','RecreateComponentFromBlueprintRequest','BuildingOverrideEvent'); ghost=@('BuildBuildingRequest','CheckGhostBuildingStatus','CheckGhostFloorStatus','CBF_','missing_resources','BlinkBuildingSelector'); construct_objective=@('blueprint','GetFinishedBuildingByBp','GetFinishedBuildingByName','FinishObjectiveByObjectiveId','progress_current'); building_exists=@('building_blueprint','HasBuildingWithBp'); carbonium_script=@('require','class','OnAnimationMarker','SpawnAndAttachEntity'); building_script=@('require','building_base')
}
$contexts=[ordered]@{}
foreach($k in $ranges.Keys){$contexts[$k]=[ordered]@{locator=$targets[$k].locator;selected=(SelectLines $targets[$k].text $ranges[$k] $needles[$k])}}
$research=[ordered]@{}
foreach($k in @('research_00','research_03','research_04')){$lines=$targets[$k].text -split "`r?`n";$sel=@();for($n=1;$n -le $lines.Count;$n++){if($lines[$n-1] -match 'research_name ".*(basic_structures|basic_energy_production|buildings_handling)"|blueprint "buildings/resources/carbonium_factory"|blueprint "buildings/energy/plant_biomass_powerplant"'){$sel += [ordered]@{line=$n;context=$lines[$n-1].Trim()}}};$research[$k]=[ordered]@{locator=$targets[$k].locator;selected=$sel}}
$fixed=@{
 K00=@{central_index_0=63524;bytes=9056;sha256='d2125ea01892db962a52b8e4d6e50fa43fd189625bb32f5fd037e2c578328d0b'}; K03=@{central_index_0=1079;bytes=9102;sha256='2004f9528ad4107821abd6a06cb06e0a6902b01ee69db2dfdf4b8874a05b6347'}; P00=@{central_index_0=58520;bytes=8169;sha256='a4e008e7a4e09c5e7586ce63d55a14738b51a0b594dfa78cc9aef887a6dd55f7'}; K02=@{central_index_0=947;bytes=4523;sha256='c492480d74e769482b5480da64b1287ba9ba0269f63630e7052ead7b2e338518'}; K03L3=@{central_index_0=7928;bytes=4627;sha256='75b3b3faf93cccd6bebe674f6199b5e84980c04eb4dd0a3c5073144053c4a289'}; '00_creator'=@{central_index_0=49722;bytes=29629;sha256='8ce1135cbb68970d4c48b8bd73b60284f3126bb9becf3701633b1ac6521346c2'}; '04_creator'=@{central_index_0=25;bytes=29646;sha256='0c5666c178fcde803eacdd0db8960329b977713416c01d76c9b7d12fba660512'}; '00_base'=@{central_index_0=59127;bytes=41819;sha256='5ed93fe4b1c037967211f0d3e031cb3b0326ced9cb07eff360380bba8a69783e'}; '04_base'=@{central_index_0=21;bytes=41765;sha256='041adb6f18ef43fc1b08c4385dde88258b086a16b9f80fbec666d533a222585b'}; ghost=@{central_index_0=17661;bytes=7456;sha256='1ebdbb35a33b280951f0ade3dc541870df8d5c8795f7db3a14ce3663e88b137e'}; construct_objective=@{central_index_0=12175;bytes=4336;sha256='4b4a0a19c175aab44ae3fad6781bc93cced2e69d2c88ed860cb3e9345fc441b1'}; building_exists=@{central_index_0=18494;bytes=558;sha256='7377e74c2bb5bbd48a78a9c5b0a77e805ee335acdfbcae9f9a26b9b2dd05f4df'}; carbonium_script=@{central_index_0=14584;bytes=1662;sha256='194c7d3150661c22064e56e4fe0891731f656a68e0635638472e6f8612376787'}; building_script=@{central_index_0=30884;bytes=744;sha256='149bd19155f3e99ffdb87df413f17c2f21aab9a552ca92c79fc4def71133e041'}; research_00=@{central_index_0=30290;bytes=611079;sha256='dda72723eb3ba8e3625bbca3d36db7b33ae811f072531c9d89549d473af11fe1'}; research_03=@{central_index_0=1346;bytes=621674;sha256='9126d94b854e227b66ceacfd9bf324d830bf8eaace807da0d14ec91b7fe15d3b'}; research_04=@{central_index_0=15;bytes=621785;sha256='d108145f57cefe9aa7791d5fa9a35d39a23b47abbccc151ca1c160a3a0ab09f4'}
}
$fingerprints=$true; foreach($k in $fixed.Keys){$l=$targets[$k].locator;if($l.central_index_0 -ne $fixed[$k].central_index_0 -or $l.bytes -ne $fixed[$k].bytes -or $l.sha256 -ne $fixed[$k].sha256){$fingerprints=$false}}
$checks=[ordered]@{revision=($rev.appid -eq '780310');fixed_fingerprints=$fingerprints;dual_consumers=(($contexts['00_creator'].selected.Count -gt 0) -and ($contexts['04_creator'].selected.Count -gt 0) -and ($contexts['00_base'].selected.Count -gt 0) -and ($contexts['04_base'].selected.Count -gt 0));command_and_placement=(($contexts.ghost.selected.Count -gt 0) -and ($contexts['00_base'].selected.Count -gt 0));research_targets=(($research.research_00.selected.Count -gt 0) -and ($research.research_03.selected.Count -gt 0) -and ($research.research_04.selected.Count -gt 0))}
$out=[ordered]@{status=if(($checks.Values|Where-Object {$_ -eq $false}).Count -eq 0){'pass'}else{'fail'};method='independent PowerShell 7.7 .NET ZipArchive static read';revision=$rev;targets=($targets.GetEnumerator()|ForEach-Object{[ordered]@{id=$_.Key;locator=$_.Value.locator}});consumers=$contexts;research=$research;checks=$checks;scope='bounded exact members and key contexts; no full extraction; no Lua execution'}
$out|ConvertTo-Json -Depth 20|Set-Content -Encoding utf8 $Output; Write-Output (@{status=$out.status;checks=$checks}|ConvertTo-Json -Compress); if($out.status -ne 'pass'){exit 1}

