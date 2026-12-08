# T20 WIKI-COHORT-R1 execution

## Fixed authority

- main HEAD: `af9ded713d18d6f6d56292c6fdbacf06d1227653`
- `AGENTS.md` blob: `ad7fb2a1dad6af1c4d1e90f4088d3e1fbdaff0a2`
- `ACTIVE.md` blob: `4da9cd28ad21fec77d776454256d9f7327d65f3d`
- fixed REQUEST: commit `55fa43c7a042a88685eebdb9b346f85593777196`, blob `9bcd88268f1dea31c18400d621d79798e294fdf1`
- fixed source index: commit `b9a1110395c2f3bc237c22a9e7060730de7cbde6`, blob `92b771662f2a9ded60607ac73ec76ab7c025425d`
- prior catalog basis: commit `94b7a1e23baf1fb25a9b8838d08840aa85765950`

## Environment and commands actually run

Runtime: Python 3.10.7; PowerShell 7.7.0. Existing authorized Steam binding was reused read-only; AppID `780310`, BuildID `22623738`.

```text
python t20_wiki_cohort.py <resolved-game-root> t20_wiki_return_r3
python t20_wiki_verify.py <resolved-game-root> t20_wiki_return_r3 --output t20_wiki_return_r3/VERIFY.stdout.json
python t20_wiki_query.py t20_wiki_return_r3 --needle sniper --field FIRE_RATE --output t20_wiki_return_r3/QUERY_SNIPER_FIRE_RATE.json
python t20_wiki_query.py t20_wiki_return_r3 --needle definitely_absent_identifier --field DOES_NOT_EXIST --output t20_wiki_return_r3/QUERY_MISSING.json
```

The parser read ZIP members directly, retained source line numbers and SHA-256 values, and emitted bounded projections. It did not launch or modify the game and did not export native member bodies.

## Actual run result

```json
{"charge_rows":30,"crafting_rows":147,"definition_blocks":523,"mod_rows":68,"native_variant_groups":4,"research_hits":385,"table_sources":9,"table_variant_rows":113,"weapon_occurrences":54,"weapon_path_identifiers":49,"weapon_stats_rows":147}
```

Independent verification returned `status=verified`; it re-read three native ZIP members through a separate direct path and checked exact markers, including a cross-package sniper declaration and the weapon-mod table. The query consumer returned bounded `sniper`/`FIRE_RATE` results and a missing-key query returned zero matches without fabricating a value.

