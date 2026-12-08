# T20 execution record

## Authority and binding

Read `main/AGENTS.md` and `main/handoffs/ACTIVE.md` at the authority values recorded in `INDEX.json`, then read fixed REQUEST `f89885bfbcf7237ef00919cc778b24fc13d73f33`. The newly clarified recovery step was followed using ordinary read-only registry/library configuration access.

The existing Steam registry resolved the previously authorized installation. The manifest and package anchor were read directly:

```text
appid=780310
buildid=22623738
package_list_sha256=c4f1680f4fbcab360db2b65ad1c10bd386e9aeb02478c42a0bf2f8936219014d
one_game_root_metadata_read=changed_content_full_05.txt, 477 bytes
```

No broad disk search, game launch, modification or entitlement operation was used.

## Commands actually run

```text
python t20_object_catalog.py <resolved-game-root> t20_catalog.json
python t20_verify_catalog.py <resolved-game-root> t20_catalog.json
python t20_catalog_query.py <public-return-directory> --family entities/items --needle biomass
```

The first catalog build exposed and repaired one implementation path error: the Steam manifest lookup climbed one directory too few from `GAME_ROOT`. The code was corrected to resolve `SteamRoot/steamapps/appmanifest_780310.acf`, then the catalog was rebuilt successfully. The original failure is retained in the collaboration/execution record, not counted as success.

## Actual result

- Five `*_win_data.zip` archives were enumerated through ZIP central directories.
- 70,948 central members and 4,603 breadth-first candidates were cataloged.
- 4,575 candidates are `.ent` members; the remainder are research/blueprint text candidates.
- 15 entity families and scripts were represented; no prescribed family was asserted to exist without a native row.
- 218 same-name variant groups retain archive and occurrence metadata.
- Ten representative native members were read under the 2 MiB cap and reduced to SHA-256, line count and bounded marker-line observations.
- A separate verification process re-counted all five archives and validated identity anchors, candidate counts, representative coverage and path safety: `status=verified`.
- The first single-blob public upload was detected on readback as truncated by the connector's approximately 1 MiB transfer ceiling. It was discarded as a valid return and replaced with a metadata index plus 16 candidate chunks, a variants file and a representatives file. The query command consumes the chunked projection and returned 3 biomass item matches.

The chunked catalog is a metadata/projection artifact. Native member contents remain local and are not included.

