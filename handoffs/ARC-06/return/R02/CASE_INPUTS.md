# R02 supplement-R1 Case Inputs

All roots are parameters; no private path is evidence.

Initial state: Headquarters=true; basic_structures=true; basic_energy_production=true; Carbonium=150; Steel=20; biomass_plant=1; reachable carbon vein=1; no target buildings.

1. Plant biomass powerplant: before C=150, Steel=20, biomass_plant=1; prerequisites HQ/research; static spend C=100, Steel=20; after C=50, Steel=0; source endpoint has biomass_plant input 1 and energy field 100.
2. Carbonium factory: before C=50, Steel=0; prerequisites HQ/research/carbon_vein=1; static spend C=50; after C=0, Steel=0; endpoint has energy input 20, carbon_vein input 1 and carbonium output 1.

Additional static cases: steel factory (C=50, HQ/research/iron_vein=1), energy storage (C=50, HQ/research, cap=10000), and L2/L3 upgrades. Missing research/HQ/vein/biomass/material is static FAIL, never zero. Placement, cadence, UI timing, source precedence and L3 successor are UNKNOWN.
