$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$ret = Join-Path $root 't20_r15_return'
$x = Get-Content -Raw (Join-Path $ret 'COMPARISON_RESULT.json') | ConvertFrom-Json
$checks = @()
function Check($name, $ok, $detail) { $script:checks += [pscustomobject]@{name=$name; pass=[bool]$ok; detail=$detail} }
Check 'exact-case authority' ($x.authority_used.manifest.blob -eq 'd66a4ffc64d52ffb2c74879f64042dec8cdea530' -and $x.authority_used.manifest.activeCanonicalR3Content) ''
Check 'audit counts' ($x.authority_used.audit.assets -eq '15/15' -and $x.authority_used.audit.declared_counts -eq '71/71' -and $x.authority_used.audit.definitions -eq '8/8') ''
Check 'five admitted definitions used' ($x.admitted_refs.Count -eq 5) ''
Check 'four production rows' ($x.rows.Count -eq 4) ''
Check 'biomass branch literal' (($x.rows | Where-Object family -eq 'plant_biomass_powerplant').declared_input[0].resource -eq 'biomass_plant' -and ($x.rows | Where-Object family -eq 'plant_biomass_powerplant').build_literal.steel -eq '20') ''
Check 'carbonium branch literal' (($x.rows | Where-Object family -eq 'carbonium_powerplant').declared_input[0].resource -eq 'carbon_vein') ''
Check 'empty input not promoted' ($x.literal_conclusions -contains 'Carbonium and biomass rows carry explicit declared input tokens, while wind and solar have empty selected input arrays; the latter remains an unresolved operational condition, not free production.') ''
Check 'non-ranking limit' ($x.literal_conclusions -contains 'The candidate values expose a declaration comparison, not a ranking: no rate, uptime, network, availability or efficiency claim is derived.') ''
Check 'prior consumption' ($x.guide_outcome.relation_to_prior -like 'extends the R12/R13*') ''
Check 'canonical unchanged' ($x.status -eq 'candidate_maintenance_not_canonical' -and $x.authority_used.manifest.activeCanonicalR3Content) ''
$out = [pscustomobject]@{schema='ggk.t20.authority_resume_r15.independent'; method='PowerShell assertions over substantive comparison'; checks=$checks; pass_count=(@($checks | Where-Object pass).Count); total=$checks.Count; result=if(@($checks | Where-Object { -not $_.pass }).Count -eq 0){'PASS'}else{'FAIL'}}
$json = $out | ConvertTo-Json -Depth 8
[IO.File]::WriteAllText((Join-Path $ret 'INDEPENDENT_CHECK.json'), $json + [Environment]::NewLine, (New-Object Text.UTF8Encoding($false)))
$json
if($out.result -ne 'PASS'){ exit 1 }
