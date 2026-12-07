# K-DIAG minimal repair

The fixed R2 parser rejected K because it required exactly one top-level `EntityBlueprint`. The fixed read-only diagnostic found two roots:

- lines 2–414: outer path `"buildings/resources/carbonium_factory"`, directly owns the sole `BuildingDesc` at lines 6–32;
- lines 417–425: `"buildings/resources/carbonium_factory_shard"`, owns no `BuildingDesc`.

The repair changes only root selection in `STATIC_WIKI.py`:

1. retain all top-level `EntityBlueprint` roots;
2. require exactly one `BuildingDesc`;
3. select the unique root that directly owns that `BuildingDesc`;
4. return `error` when none owns it and `ambiguous` when more than one owns it.

This does not choose the first root, discard the shard root, weaken duplicate/invalid-structure rejection, or change effective-game semantics. The complete patched candidate is `STATIC_WIKI.py` in this return.

