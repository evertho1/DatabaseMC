<#
.SYNOPSIS
Counts content inside every mod jar of a folder (read-only) and writes a CSV ranked by weight_score.

.DESCRIPTION
weight_score = blockstates + item_models. It is a quick proxy for how much a mod adds to the model bake and
item registries. It under-rates item-heavy mods and mods whose weight is code (see METHOD.md).
Works on Forge/NeoForge (mods.toml / neoforge.mods.toml) and Fabric/Quilt (fabric.mod.json) jars.

.EXAMPLE
.\Count-JarContent.ps1 -ModsDir 'C:\Instances\Pack\mods' -Csv .\pack-counts.csv
#>
param(
    [Parameter(Mandatory)][string]$ModsDir,
    [Parameter(Mandatory)][string]$Csv
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem

function Read-Entry($zip, $name) {
    $e = $zip.GetEntry($name); if (-not $e) { return $null }
    $r = New-Object IO.StreamReader($e.Open()); try { $r.ReadToEnd() } finally { $r.Dispose() }
}

# Fast path: mcscan (Rust, minecraft-modpack skill; same counting rules, cached by sha1).
$mcscan = Join-Path $env:USERPROFILE '.claude\skills\minecraft-modpack\scripts\bin\mcscan.exe'
if (Test-Path -LiteralPath $mcscan) {
    $tmp = [IO.Path]::GetTempFileName()
    & $mcscan mods $ModsDir --out $tmp | Out-Null
    $rows = (Get-Content -LiteralPath $tmp -Raw -Encoding UTF8 | ConvertFrom-Json).jars | ForEach-Object {
        [pscustomobject]@{
            mod_id = "$(@($_.ids)[0])"; version = $_.version; file = $_.file
            blockstates = $_.blockstates; item_models = $_.item_models; textures = $_.textures; jar_in_jar = $_.jar_in_jar
            jar_kb = [math]::Round($_.size / 1KB); weight_score = $_.weight_score
        }
    }
    Remove-Item -LiteralPath $tmp
} else {
$rows = foreach ($jar in Get-ChildItem $ModsDir -File -Filter *.jar) {
    $z = [IO.Compression.ZipFile]::OpenRead($jar.FullName)
    try {
        $names = $z.Entries | ForEach-Object FullName
        $bs  = @($names -match '^assets/[^/]+/blockstates/[^/]+\.json$').Count
        $im  = @($names -match '^assets/[^/]+/models/item/.+\.json$').Count
        $tx  = @($names -match '^assets/[^/]+/textures/.+\.png$').Count
        $jij = @($names -match '^META-INF/jarjar/.+\.jar$').Count
        $id = ''; $ver = ''
        $toml = Read-Entry $z 'META-INF/mods.toml'; if (-not $toml) { $toml = Read-Entry $z 'META-INF/neoforge.mods.toml' }
        if ($toml) {
            $m = [regex]::Match($toml, 'modId\s*=\s*"([^"]+)"'); if ($m.Success) { $id = $m.Groups[1].Value }
            $m = [regex]::Match($toml, '(?m)^\s*version\s*=\s*"([^"]+)"'); if ($m.Success) { $ver = $m.Groups[1].Value }
            if ($ver -eq '${file.jarVersion}') {
                $mf = Read-Entry $z 'META-INF/MANIFEST.MF'
                $m = [regex]::Match("$mf", 'Implementation-Version:\s*(\S+)'); $ver = if ($m.Success) { $m.Groups[1].Value } else { '' }
            }
        } else {
            $fj = Read-Entry $z 'fabric.mod.json'
            if ($fj) { try { $o = $fj | ConvertFrom-Json; $id = $o.id; $ver = $o.version } catch {} }
        }
        [pscustomobject]@{
            mod_id = $id; version = $ver; file = $jar.Name
            blockstates = $bs; item_models = $im; textures = $tx; jar_in_jar = $jij
            jar_kb = [math]::Round($jar.Length / 1KB); weight_score = $bs + $im
        }
    } finally { $z.Dispose() }
}
}
$rows | Sort-Object weight_score -Descending | Export-Csv $Csv -NoTypeInformation -Encoding UTF8
"{0} jars, {1} blockstates, {2} item models -> {3}" -f @($rows).Count, ($rows | Measure-Object blockstates -Sum).Sum, ($rows | Measure-Object item_models -Sum).Sum, $Csv
