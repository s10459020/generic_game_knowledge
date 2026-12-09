param(
    [Parameter(Mandatory=$true)][string]$GameRoot,
    [Parameter(Mandatory=$true)][string]$Output
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem

function ReadZip([string]$Archive, [string]$Member) {
    $zip = [IO.Compression.ZipFile]::OpenRead((Join-Path $GameRoot $Archive))
    try {
        $entry = $zip.GetEntry($Member)
        if ($null -eq $entry) { throw "missing:$Archive::$Member" }
        $stream = $entry.Open(); $memory = New-Object IO.MemoryStream
        try { $stream.CopyTo($memory); return $memory.ToArray() }
        finally { $stream.Dispose(); $memory.Dispose() }
    } finally { $zip.Dispose() }
}
function HashBytes([byte[]]$Bytes) {
    $hash = [Security.Cryptography.SHA256]::Create()
    try { return ([BitConverter]::ToString($hash.ComputeHash($Bytes))).Replace('-', '').ToLowerInvariant() }
    finally { $hash.Dispose() }
}
function Text([byte[]]$Bytes) { return [Text.Encoding]::UTF8.GetString($Bytes) }
function Check([string]$Name, [bool]$Passed, [string]$Detail) {
    return [pscustomobject]@{ name=$Name; passed=$Passed; detail=$Detail }
}

$expected = [ordered]@{
  '00::entities/items/loot/resources/biomass_plant.ent'='26af47266a3c779fa5bc1194b253d12fcf6e6e97281841f9df1a53db2579f4fe'
  '00::entities/items/loot/resources/biomass_animal.ent'='f2b21e29695b0257e111aff56533fb446c060283190be9206bf1318484515325'
  '00::entities/items/loot/resources/sample_poo.ent'='91c48a2cb8ea7ac3247a7dbfa0537fb786be4145b166f29af1282f2ad478e232'
  '00::entities/props/special/interactive/poogret_poo.ent'='ef5aa3d1c77ff8e8c233095110ec408490d546fec2597ce0baca51e9e98881be'
  '00::entities/spawners/loot_spawner.ent'='d90edf7b492b15d6a245a1686b87de6fab75db73a3fdd833e83637e43d4ae491'
  '00::entities/spawners/loot_container_spawner.ent'='8cbbd1d71199ccf68268894be97630fee4846a1b9d86dafc0e618a6be7e7c1b1'
  '00::entities/spawners/resource_spawner.ent'='30ccec4d289614fb5d573879efb44c9a1ac88b70eb9a5168822971508354ec42'
  '00::entities/units/drones/drone_resource_collector.ent'='ef217c169b38e260c94dfa09856b7b498f289db233f6444f6ba449738ee1d547'
  '00::entities/units/drones/drone_flora_collector.ent'='1cb871f623b17feb58362e36f2bdb8c8fe372aac17374da8321b5338fad55022'
  '00::entities/units/drones/drone_loot_collector.ent'='c0c5ba5597dd43ce92d4ff78b35b4ca82d51f83dc0b9f5ad655628af42c53fab'
  '00::entities/units/drones/drone_player_loot_collector.ent'='9d72aa63b0ea2c37b7b0e4901848481da578bef47f4a058ec5d5a7d6fa9babd3'
  '00::entities/buildings/resources/loot_collector.ent'='e62415c84501aad7ca6e74d23a94f875f8e3364dc182722cce6a4dfab92d37ed'
  '00::entities/buildings/resources/flora_collector.ent'='5388a7b18e4f8b5b4b00294d50346b4583b6634c1420c48babffed0829530ec1'
  '00::entities/resources/resource_carbon.ent'='065d2ecc1e45beeff376efbff4330f53a00bcfa06e211f7709e26cf113c44936'
  '00::entities/resources/volume_resource_carbon.ent'='cf8799c88d35fa65d921a7e5c082ef91f3dbe5064faaba3141c27e2fe7a3c30a'
  '00::lua/items/misc/resource_giver.lua'='97907e507cb004104aa72260b0bc592901791780318c257b0954c221d8d45f8c'
  '00::lua/spawners/loot_spawner.lua'='c62d27bee7216d6811de9a61018548142311660811ea3f8800bb104e2de026a6'
  '00::lua/spawners/loot_container_spawner.lua'='361e99a0a17bec917c17626c11ee62cb281cb4d68cfc33e2d516fb90225a2a46'
  '00::lua/spawners/resource_spawner.lua'='baa7aa07f93ca7c9176f725886811056f83ad256364cde9a67d96ff4aa61b5e1'
  '00::lua/units/air/resource_harvester_drone.lua'='6ac25094670d9820f65cb44f8d5a9f4dec89d5820b626fffefffc245ff9b3f08'
  '00::lua/units/air/loot_collector_drone.lua'='2174e835343f7c1e7efe4bf524065bd990587bd5e63d180aef65fa37bd12221c'
  '00::scripts/blueprint_tables/loot_table.dat'='c0fe22096ee0ba2a4808a12f883e919ea44a028639cd6a6403a41d7694f15f4f'
  '03::entities/resources/resource_carbon.ent'='189cb7a4f14bdfa731198175161c37a29e82d945a4768733e92f4d8f5aadb99f'
  '03::entities/spawners/loot_container_spawner.ent'='19c10252c4d5ec8b13609350034aabc520dc77858da40daefcc50ce18c4422c5'
  '03::scripts/blueprint_tables/loot_table.dat'='081bc5f883858b40c486eb69c60709136f7a852719993ac280f0f479f958feb4'
}

$checks = New-Object Collections.Generic.List[object]
$texts = @{}
foreach ($key in $expected.Keys) {
    $sep = $key.IndexOf('::'); $archiveId = $key.Substring(0, $sep); $member = $key.Substring($sep + 2)
    $archive = "packs/$archiveId`_win_data.zip"
    $raw = ReadZip $archive $member
    $actual = HashBytes $raw
    $checks.Add((Check "hash:$key" ($actual -eq $expected[$key]) "actual=$actual"))
    $texts[$key] = Text $raw
}

$plant = $texts['00::entities/items/loot/resources/biomass_plant.ent']
$animal = $texts['00::entities/items/loot/resources/biomass_animal.ent']
$giver = $texts['00::lua/items/misc/resource_giver.lua']
$harvester = $texts['00::lua/units/air/resource_harvester_drone.lua']
$loot = $texts['00::lua/spawners/loot_spawner.lua']
$container = $texts['00::lua/spawners/loot_container_spawner.lua']
$spawner = $texts['00::lua/spawners/resource_spawner.lua']
$collector = $texts['00::lua/units/air/loot_collector_drone.lua']
$table00 = $texts['00::scripts/blueprint_tables/loot_table.dat']
$table03 = $texts['03::scripts/blueprint_tables/loot_table.dat']
$floraBp = $texts['00::entities/buildings/resources/flora_collector.ent']
$floraDrone = $texts['00::entities/units/drones/drone_flora_collector.ent']

$checks.Add((Check 'plant:resource-component' ($plant -match 'type_produced\s+biomass_plant' -and $plant -match 'initial_amount\s+1') 'literal item resource declaration'))
$checks.Add((Check 'plant:resource-giver-link' ($plant.Contains('lua/items/misc/resource_giver.lua')) 'literal Lua reference'))
$checks.Add((Check 'animal:resource-component' ($animal -match 'type_produced\s+biomass_animal' -and $animal -match 'initial_amount\s+1') 'literal item resource declaration'))
$checks.Add((Check 'giver:player-credit' ($giver.Contains('PlayerService:AddResourceAmount') -and $giver.Contains('EntityService:GetResourceAmount')) 'resource read then player credit call'))
$checks.Add((Check 'giver:pickup-handlers' ($giver.Contains('OnPickUp') -and $giver.Contains('OnPickedUpItemRequest') -and $giver.Contains('CanFitResourceGiver')) 'pickup and fit checks present'))
$checks.Add((Check 'harvester:vegetation-branch' ($harvester.Contains('GetGatherableResources') -and $harvester.Contains('GetGatherResourceAmount') -and $harvester.Contains('ChangeGatherResourceAmount')) 'vegetation engine calls present'))
$checks.Add((Check 'harvester:vein-branch' ($harvester.Contains('FindResourceVeinEntity') -and $harvester.Contains('GetResourceAmount') -and $harvester.Contains('ChangeResourceAmount')) 'resource entity calls present'))
$checks.Add((Check 'harvester:unload-credit' ($harvester.Contains('PlayerService:AddResourceAmount(player, resource, amount, true)')) 'unload credit call present'))
$checks.Add((Check 'flora:drone-wiring' ($floraBp.Contains('units/drones/drone_flora_collector') -and $floraDrone.Contains('lua/units/air/resource_harvester_drone.lua') -and $harvester.Contains('GetIntOrDefault("harvest_vegetation", 1 )')) 'building-to-drone-to-script path; script default vegetation=1'))
$checks.Add((Check 'loot:spawn-boundary' ($loot.Contains('ItemService:SpawnLoot') -and $loot.Contains('CreateItemInInventoryRequest')) 'two source-visible loot routes'))
$checks.Add((Check 'loot:award-boundary' ($loot.Contains('SpawnFromLootContainerRequest') -and $loot.Contains('loot_award')) 'loot award event route'))
$checks.Add((Check 'container:force-group' ($container.Contains('ForceLootContainerTypeRequest') -and $container.Contains('DestroyEntity')) 'interaction force-group and destroy calls'))
$checks.Add((Check 'resource-spawner:finite-infinite' ($spawner.Contains('ResourceService:SpawnResources(') -and $spawner.Contains('ResourceService:SpawnResourcesInfinite(')) 'finite and infinite branches'))
$checks.Add((Check 'collector:inventory-transfer' ($collector.Contains('ItemService:FlyItemToInventory') -and $collector.Contains('CanFitResourceGiver')) 'collector transfer and capacity calls'))
$checks.Add((Check 'loot-table:plant-00' ($table00 -match 'LootItems "props/bush/bush_furry_big_01"[\s\S]{0,300}LootItem "items/loot/resources/biomass_plant_item"[\s\S]{0,300}chance "0\.6600"') 'sample exact plant loot block'))
$checks.Add((Check 'loot-table:animal-00' ($table00 -match 'LootItems "props/special/great_tree/evil_root_bloob_01"[\s\S]{0,300}LootItem "items/loot/resources/biomass_animal_item"[\s\S]{0,300}chance "1\.0000"') 'sample exact animal loot block'))
$checks.Add((Check 'loot-table:plant-03' ($table03 -match 'LootItems "props/bush/bush_furry_big_01"[\s\S]{0,300}LootItem "items/loot/resources/biomass_plant_item"[\s\S]{0,300}chance "0\.6600"') 'variant sample exact plant loot block'))
$checks.Add((Check 'loot-table:animal-03' ($table03 -match 'LootItems "props/special/great_tree/evil_root_bloob_01"[\s\S]{0,300}LootItem "items/loot/resources/biomass_animal_item"[\s\S]{0,300}chance "1\.0000"') 'variant sample exact animal loot block'))

$passed = @($checks | Where-Object { $_.passed }).Count
$failed = @($checks | Where-Object { -not $_.passed }).Count
$result = [ordered]@{
    schema='ggk.t20_t21.resource_acquisition_r10.independent_verify'
    method='PowerShell System.IO.Compression.ZipFile + fixed SHA-256 + literal source markers'
    status=$(if ($failed -eq 0) { 'PASS' } else { 'FAIL' })
    checks=$checks; passed=$passed; failed=$failed
    runtime_execution=$false; manual_intervention=$false
}
$json = $result | ConvertTo-Json -Depth 10
[IO.File]::WriteAllText($Output, $json, (New-Object Text.UTF8Encoding($false)))
$json
if ($failed -ne 0) { exit 1 }
