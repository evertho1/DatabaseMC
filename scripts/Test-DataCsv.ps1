<#
.SYNOPSIS
  Validates every CSV in a folder: same column count on every row (real CSV parser, quoted fields allowed),
  BOM and CRLF flags, and the distinct values of each low-cardinality column (to spot enum typos).
.EXAMPLE
  .\scripts\Test-DataCsv.ps1 -Dir data
  Exits 1 when any file has a bad row, a BOM or CRLF line endings.
#>
param([string]$Dir)
Add-Type -AssemblyName Microsoft.VisualBasic
$failed = @()
# Allowed values per file and column (';' lists are split). A value outside the list is reported as bad.
$enums = @{
    'conflicts.csv' = @{ type = 'crash|incompatible|duplicate|redundant|performance|dependency'; confidence = 'tested|verified-in-source|reported|documented|inferred|unverified' }
    'mods.csv'      = @{ side = 'both|client|server|review'; side_source = 'modrinth|jar-content|jar-hint|jar-deps|none' }
    'cases.csv'     = @{ side = 'client|server'; result = 'fixed|partial|failed|unknown'; verification = 'tested|tested-diagnosis|reported' }
    'sources.csv'   = @{ status = 'mined|tool|hint|idea|on-demand|later|dropped' }
    'error-signatures.csv' = @{ confidence = 'verified-in-source|documented|tested'; severity = 'fatal|error|warning|hint|info' }
    'flags.csv'     = @{ flag = 'fake|ai-generated|redundant|harmful|stale|ineffective'; loaders = 'forge|neoforge|fabric|quilt|any' }
    'baselines.csv' = @{ loader = 'forge|neoforge|fabric|quilt'; side = 'client|server|both'; tier = 'core|optional|user|situational|tool' }
    'mod-cost.csv'  = @{ loader = 'forge|neoforge|fabric|quilt'; side_measured = 'client|server' }
    'neruina-reports.csv' = @{ cause_type = 'entity|block_entity|block_state|item_stack|unknown'; loaders = 'forge|neoforge|fabric|quilt' }
    'neruina-reports-skipped.csv' = @{ reason = 'no_report|no_stack_trace|gist_failed' }
}
foreach ($f in Get-ChildItem -LiteralPath $Dir -Filter *.csv) {
    $p = New-Object Microsoft.VisualBasic.FileIO.TextFieldParser($f.FullName, [Text.Encoding]::UTF8)
    $p.SetDelimiters(','); $p.HasFieldsEnclosedInQuotes = $true
    $hdr = $p.ReadFields(); $n = $hdr.Count; $rows = 0; $bad = @()
    $vals = @{}; foreach ($h in $hdr) { $vals[$h] = @{} }
    while (-not $p.EndOfData) {
        $line = $p.LineNumber
        try { $r = $p.ReadFields() } catch { $bad += "parse@$line"; continue }
        $rows++
        if ($r.Count -ne $n) { $bad += "L$line=$($r.Count)" }
        for ($i = 0; $i -lt [Math]::Min($n, $r.Count); $i++) {
            $vals[$hdr[$i]][$r[$i]] = 1 + [int]$vals[$hdr[$i]][$r[$i]]
            $en = $enums[$f.Name]
            if ($en -and $en.ContainsKey($hdr[$i]) -and $r[$i] -ne '') {
                foreach ($v in ($r[$i] -split ';')) { if ($v -notmatch "^($($en[$hdr[$i]]))$") { $bad += "L$line.$($hdr[$i])=$v" } }
            }
        }
    }
    $p.Close()
    $bytes = [IO.File]::ReadAllBytes($f.FullName)
    $bom = ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF)
    $crlf = ([Text.Encoding]::UTF8.GetString($bytes) -match "`r`n")
    if ($bad -or $bom -or $crlf) { $failed += $f.Name }
    "== $($f.Name): cols=$n rows=$rows bom=$bom crlf=$crlf bad=$($bad -join ' ')"
    foreach ($h in $hdr) {
        $d = $vals[$h]
        if ($d.Count -le 12) { "   $h : " + (($d.GetEnumerator() | Sort-Object Name | ForEach-Object { "$($_.Name)($($_.Value))" }) -join ', ') }
        else { "   $h : $($d.Count) distinct" }
    }
}
if ($failed) { "FAILED: $($failed -join ', ')"; exit 1 }
"All CSVs ok"
