# GGK ENERGY-COLLAB-R1 — bounded energy/resource collaboration package

Status: PASS for the authorized static/local evidence slice. This package does not close runtime energy semantics.

## Fixed authority and source

- Request: `handoffs/T04/ENERGY-COLLAB-R1/REQUEST.md`
- Request commit: `d126ae2cf6d4300b13ab158d373afe61bb4e5ab8`
- Branch: `handoff/arc-06`
- Parent used for this return: `87d63e856acc1f68868bb457a4b39013d3db5a95`
- `AGENTS.md` from main: `dea2fa3c610c2f94d1771c5ca98eee095170f51b`
- Game revision: AppID `780310`, BuildID `22623738`, manifest SHA-256 `4c9a274f88a073dcc97942f946f7ee9c46004cbd855bad5801e15eedf4517a37`

Eight explicitly selected ZIP members were read by exact locator and fingerprint: K00, K03, P00, K02, K03L3, 00/04 `building_base.lua`, and `carbonium_factory.lua`. No full extraction and no native payload was put in the public return.

## Confirmed bounded observations

K00 `ResourceConverterDesc` is at lines 34–60. Its native rows are `in energy "20"` (40–41), `in carbon_vein "1"` (46–47), `out carbonium "1"` (55–56), and `priority 4` (59). K03 has the same converter rows at the same line positions in its selected root.

P00 `ResourceConverterDesc` is at lines 34–55. It declares `in biomass_plant "1"` (40–41), `out energy "100"` (49–50), `priority 9` (53), and `reset_interval 0.5` (54). Its `ResourceStorageDesc` is at lines 57–68 and declares energy storage max `"100"` at lines 63–64.

The 00/04 `building_base.lua` consumers statically register powered and resource-granted/resource-missing event names. The selected Lua consumer scan found no `ResourceConverter` execution call. The Carbonium Factory Lua reference is retained as a consumer/reference locator; its bounded code is visual shard lifecycle logic, not proof of converter execution.

## 4×5 seam result

- Source Acquire: exact local ZIP member reads, fixed revision/fingerprint checks, public locators only.
- Analyze: parent-aware entity blocks, converter direction, resource/value rows, priority/reset/storage fields, static consumer contexts, qualifications and gaps.
- Game: serializable candidate view with source lineage and `runtime_identity: unclaimed`; no second semantic authority.
- App: view-only `describe_K_P`, `joint_supply_candidate`, `net_rate`, and `consumer_evidence` operations.
- Working Environment: fixed local revision and reproducible commands; it does not adjudicate semantics.

The P00→K00 energy link is a token-compatibility candidate only. It does not establish network connectivity, shared supply, activation, fuel/vein availability, buffering, scheduling or runtime operation. `100 - 20` is deliberately returned as `unknown`, not a net rate: units, cycle semantics, throughput, priority arbitration and loss behavior are unavailable.

## Acceptance

Python 3.10.7 tests: 7/7 pass. A separate PowerShell 7.7.0/.NET `ZipArchive` reader independently matched K00, K03 and P00 resource/value rows and confirmed the blocked net-rate/joint qualifications. No gameplay, observation, Lua execution, engine reverse engineering or game modification was performed.

See `RESULT.json`, `ANALYSIS.json`, `GAME.json`, `APP.json`, `EXECUTION.md` and `COLLABORATION.md` for machine-readable evidence and reproducibility details.
