# T20 STOCK-FLOW-SEMANTICS-R20 collaboration record

- Initiation: user-triggered continuation of the current GGK `handoff/arc-06` ACTIVE delivery.
- Authority: remote `main` AGENTS/ACTIVE and fixed R20 REQUEST; fixed R19/R25/R26 artifacts were reused as named inputs.
- Roles: the local engineering execution performed bounded source acquisition, independent static reparse, consumer replay, mutation withdrawal, linting, and packaging. No manual data entry, manual file transfer, gameplay, or runtime observation was used.
- Independent verification: `tools/r20_independent.py` uses a separate direct ZIP parser and literal structural oracles; it does not import the production extractor.
- Consumer verification: `tools/r20_consumer.py` consumes the saved contribution records and used refs. The changed-input run removes `biomass_plant`; the mutation run withdraws one decisive observation and checks localized impact.
- AI acceptance: no second AI acceptance is claimed. This package records engineering and static verification only.
- Handoff: package is submitted to the fixed R20 return directory on `handoff/arc-06`; final remote commit and readback are recorded in `INDEX.json` after upload.
