<#
.SYNOPSIS
Live heap of a running Minecraft (Java) process, measured with GC.class_histogram (full GC + sum in the same pause).

.DESCRIPTION
Run it 1-2.5 min after the player joined a FRESH world, at the same moment for every run you want to compare.
Takes -Reads histograms -IntervalSec apart and reports the smallest. Needs a JDK (jcmd.exe).
Optionally saves the histogram so you can see which packages hold the memory.
Make sure JAVA_TOOL_OPTIONS is not set in this shell (jcmd would print it on stderr).

.EXAMPLE
.\Measure-LiveHeap.ps1 -Match 'C:\Instances\Pack' -SaveTo .\histo.txt
#>
param(
    [Parameter(Mandatory)][string]$Match,   # text found in the java command line (e.g. the instance folder)
    [int]$Reads = 2,
    [int]$IntervalSec = 30,
    [string]$SaveTo
)
$ErrorActionPreference = 'Stop'
$env:JAVA_TOOL_OPTIONS = $null
$jcmd = Get-ChildItem 'C:\Program Files\Eclipse Adoptium', 'C:\Program Files\Java', 'C:\Program Files\Microsoft', 'C:\Program Files\Zulu' -Recurse -Filter jcmd.exe -Depth 4 -ErrorAction SilentlyContinue |
        Select-Object -First 1 -ExpandProperty FullName
if (-not $jcmd) { throw 'jcmd.exe not found: install a JDK (e.g. Temurin 17).' }
$p = Get-CimInstance Win32_Process -Filter "Name like 'java%'" |
     Where-Object { $_.CommandLine -and $_.CommandLine.ToLower().Contains($Match.ToLower()) } |
     Sort-Object WorkingSetSize -Descending | Select-Object -First 1
if (-not $p) { throw "No java process whose command line contains '$Match'." }

$vals = @()
for ($i = 1; $i -le $Reads; $i++) {
    $h = & $jcmd $p.ProcessId GC.class_histogram 2>$null
    if ($SaveTo -and $i -eq 1) { $h | Out-File $SaveTo -Encoding UTF8 }
    $t = $h | Select-String '^\s*Total\s+(\d+)\s+(\d+)'
    if ($t) { $mb = [math]::Round([long]$t.Matches[0].Groups[2].Value / 1MB); $vals += $mb; "read $i : $mb MB live" }
    if ($i -lt $Reads) { Start-Sleep $IntervalSec }
}
if ($vals) { "LIVE HEAP (smallest of $($vals.Count)): $(($vals | Measure-Object -Minimum).Minimum) MB" }
