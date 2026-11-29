<#
.SYNOPSIS
  Compares the skill's CSV with a CSV of the same report run inside P6
  (Reports > SR-08 > Run > Report... > Delimited Text File, delimiter "," and qualifier ").
  Reports every row-order or cell difference. Exit code 0 = identical.
#>
param(
  [Parameter(Mandatory = $true)][string]$SkillCsv,
  [Parameter(Mandatory = $true)][string]$P6Csv
)
$ErrorActionPreference = 'Stop'
function Read-ReportCsv([string]$path) {
  # line 1 is the report title; line 2 is the header
  $lines = Get-Content -LiteralPath $path -Encoding UTF8 | Select-Object -Skip 1
  $rows = $lines | ConvertFrom-Csv
  foreach ($r in $rows) { foreach ($p in $r.PSObject.Properties) { if ($p.Value -is [string]) { $p.Value = $p.Value.Trim() } } }
  return , @($rows)
}
$skill = Read-ReportCsv $SkillCsv
$p6 = Read-ReportCsv $P6Csv
$cols = 'Activity ID', 'Activity Name', 'Original Duration', 'Total Float', 'Early Start', 'Early Finish', 'Late Start', 'Late Finish'

$diffs = New-Object System.Collections.Generic.List[string]
if ($skill.Count -ne $p6.Count) { $diffs.Add("Row count: skill=$($skill.Count) P6=$($p6.Count)") }

# cell values, matched by Activity ID
$p6ById = @{}; foreach ($r in $p6) { $p6ById[$r.'Activity ID'] = $r }
$cellDiffs = 0
foreach ($r in $skill) {
  $id = $r.'Activity ID'
  if (-not $p6ById.ContainsKey($id)) { $diffs.Add("$id only in skill output"); continue }
  $o = $p6ById[$id]
  foreach ($c in $cols) {
    if ("$($r.$c)" -ne "$($o.$c)") { $diffs.Add(("{0,-12} {1,-17} skill='{2}'  P6='{3}'" -f $id, $c, $r.$c, $o.$c)); $cellDiffs++ }
  }
}
$skillIds = @{}; foreach ($r in $skill) { $skillIds[$r.'Activity ID'] = 1 }
foreach ($r in $p6) { if (-not $skillIds.ContainsKey($r.'Activity ID')) { $diffs.Add("$($r.'Activity ID') only in P6 output") } }

# row order
$orderDiffs = 0
$n = [Math]::Min($skill.Count, $p6.Count)
for ($i = 0; $i -lt $n; $i++) {
  if ($skill[$i].'Activity ID' -ne $p6[$i].'Activity ID') {
    $diffs.Add(("Row {0,3}: skill={1,-12} P6={2}" -f ($i + 1), $skill[$i].'Activity ID', $p6[$i].'Activity ID')); $orderDiffs++
  }
}

"Rows: skill=$($skill.Count)  P6=$($p6.Count)   cell differences: $cellDiffs   row-order differences: $orderDiffs"
if ($diffs.Count -eq 0) { 'MATCH: the skill output is identical to P6''s SR-08 output.'; exit 0 }
$diffs | Select-Object -First 200
exit 1
