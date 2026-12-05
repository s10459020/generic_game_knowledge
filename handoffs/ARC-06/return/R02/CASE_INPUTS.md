# R02 Case Inputs

Guide-start state is deliberately explicit: Headquarters=true; research_basic_structures=true; research_basic_energy_production=true; Carbonium=150; Steel=20; biomass_plant=1; one reachable carbon vein; no prebuilt target buildings.

Positive case: build one plant biomass powerplant, then one carbonium factory. Expected static build spend is Carbonium 150 and Steel 20. The plant requires one biomass_plant input and has energy field 100; the carbonium factory requires carbon_vein and has energy input 20 with carbonium output 1.

Additional static cases cover steel factory and energy storage, then L2/L3 upgrade links. Negative cases: missing research, missing Headquarters, missing carbon vein, insufficient Carbonium/Steel, and missing biomass_plant. Unknowns: runtime placement validity, actual converter period, UI unlock timing, and terminal behavior after L3.
