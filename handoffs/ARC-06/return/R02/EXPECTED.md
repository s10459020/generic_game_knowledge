# R02 supplement-R1 Expected / Actual

Expectations were fixed from direct scoped entry fields before arithmetic. The probe only reads and reports.

| Case | Expected | Actual |
|---|---|---|
| Plant then carbonium factory | initial C150/Steel20; after plant C50/Steel0; after factory C0/Steel0 | PASS |
| Plant | biomass_plant 1 -> energy field 100 | PASS |
| Carbonium | energy 20 + carbon_vein 1 -> carbonium 1 | PASS |
| Steel/storage | C50; HQ; required vein or cap10000 | PASS |
| Missing prerequisite/resource | static FAIL | PASS classification |
| Runtime placement/cadence/UI/precedence | UNKNOWN | UNKNOWN |

Independent arithmetic: 10 assertions PASS. No runtime claim.
