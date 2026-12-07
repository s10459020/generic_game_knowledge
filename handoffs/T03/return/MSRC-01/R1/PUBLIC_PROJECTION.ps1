param(
    [string]$Capture = "MSRC_CAPTURE.json",
    [string]$Output = "MSRC_CAPTURE_PUBLIC.json"
)
$ErrorActionPreference="Stop"
$x=Get-Content -Raw $Capture | ConvertFrom-Json
function CaseProjection($c) {
    [ordered]@{
        status=$c.status;archive=$c.archive;member=$c.member;occurrence=$c.occurrence
        central_index_0=$c.central_index_0;bytes=$c.bytes;sha256=$c.sha256
        identity=$c.identity
        configuration=$c.configuration
        qualifications=$c.qualifications
        references=$c.references
        resistance_lines=$c.resistance_lines
        text_line_count=$c.text_line_count
    }
}
$searchSummary=@($x.search | ForEach-Object {
    [ordered]@{
        archive=$_.archive
        selected_entry_count=$_.selected_entry_count
        read_entry_count=$_.read_entry_count
        name_hit_count=@($_.name_hits).Count
        content_hit_count=@($_.content_hits).Count
    }
})
$public=[ordered]@{
    status=$x.status
    method=$x.method
    source_revision=$x.source_revision
    scope=$x.scope
    cases=[ordered]@{K00=CaseProjection $x.cases.K00;K03=CaseProjection $x.cases.K03;P00=CaseProjection $x.cases.P00}
    raw_line_diff=[ordered]@{changed_line_count=$x.diff.changed_line_count;note="PowerShell line-index diff is retained as count only; the independent Python sequence diff supplies the minimal inserted block."}
    references=[ordered]@{
        script_references=$x.references.script_references
        exact_script_hits=$x.references.exact_script_hits
        unresolved=$x.references.unresolved
    }
    search_summary=$searchSummary
    public_limit="Full native text and full broad search hit list remain local; this is the legal public projection."
}
$json=$public|ConvertTo-Json -Depth 20
[IO.File]::WriteAllText($Output,$json,(New-Object Text.UTF8Encoding($false)))
Write-Output $json

