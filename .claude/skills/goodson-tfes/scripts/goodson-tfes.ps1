<#
.SYNOPSIS
  Rebuilds the Primavera P6 report "SR-08 Goodson Schedule Report - Sort by TF, ES"
  from a P6 XML export (File > Export > Primavera P6 (XML)).

.DESCRIPTION
  The report is a flat list of every activity in the project (no WBS grouping,
  no filter), sorted by Total Float ascending, then Early Start ascending.
  Columns: Activity ID, Activity Name, Original Duration, Early Start,
  Early Finish, Late Start, Late Finish, Total Float.

  A P6 XML export does not contain Total Float, so it is recomputed here the way
  P6 does it: the project's "Compute Total Float as" setting (Finish Float =
  LF - EF by default), measured in work hours on the activity's own calendar
  (work week + holidays/exceptions, including those inherited from a base
  calendar), then divided by hours per day.

  Outputs (written next to the XML unless -OutDir is given):
    <ProjectId> - SR-08 Goodson TF-ES.html   printable report (landscape letter)
    <ProjectId> - SR-08 Goodson TF-ES.csv    same columns/order as P6's
                                             "Delimited Text File" report output
    <ProjectId> - SR-08 Goodson TF-ES.pdf    only with -Pdf (uses Microsoft Edge)

.EXAMPLE
  From the root of the repository, with FILE.xml the P6 XML export, taken from the
  repository or found where the user saved it:
  powershell -NoProfile -ExecutionPolicy Bypass -File .claude/skills/goodson-tfes/scripts/goodson-tfes.ps1 -XmlPath FILE.xml -Pdf
#>
[CmdletBinding()]
param(
  [Parameter(Mandatory = $true)][string]$XmlPath,
  [string]$OutDir,
  [string]$ProjectId,                 # only needed when the XML holds several projects
  [switch]$Pdf,
  [int]$FloatDecimals = 0,            # P6 default user preference shows whole days
  [int]$DurationDecimals = 0,
  [double]$HoursPerDay = 0,           # 0 = use each activity calendar's Hours/Day
  [switch]$NoBaseCalendarHolidays,    # don't inherit holidays from a base calendar
  [switch]$NoHtml,
  [switch]$NoCsv
)

$ErrorActionPreference = 'Stop'
$inv = [Globalization.CultureInfo]::InvariantCulture
$ReportTitle = 'SR-08 Goodson Schedule Report - Sort by TF, ES'

# ---------------------------------------------------------------- helpers
function Get-Text($node, [string]$name) {
  # Child element text by local name (namespace/version independent); '' and xsi:nil -> $null
  $n = $node.SelectSingleNode("*[local-name()='$name']")
  if ($null -eq $n) { return $null }
  $v = $n.InnerText
  if ([string]::IsNullOrWhiteSpace($v)) { return $null }
  return $v.Trim()
}
function ConvertTo-P6Date([string]$s) {
  if ([string]::IsNullOrWhiteSpace($s)) { return $null }
  return [datetime]::ParseExact($s.Substring(0, 19), 'yyyy-MM-ddTHH:mm:ss', $inv)
}
function Format-P6Date($d) {
  if ($null -eq $d) { return '' }
  return $d.ToString('dd-MMM-yy', $inv)
}
function Format-Num($v, [int]$dec) {
  if ($null -eq $v) { return '' }
  $r = [Math]::Round([double]$v, $dec, [MidpointRounding]::AwayFromZero)
  if ($r -eq 0) { $r = 0 }   # no "-0"
  return $r.ToString("F$dec", $inv)
}
function ConvertTo-Minutes([string]$hms) {
  $p = $hms.Split(':'); return [int]$p[0] * 60 + [int]$p[1]
}
function Read-WorkTimes($parent) {
  # -> array of @(startMinute, endMinute). P6 writes a 08:00-12:00 shift as 08:00:00 / 11:59:00.
  $list = New-Object System.Collections.ArrayList
  foreach ($wt in $parent.SelectNodes("*[local-name()='WorkTime']")) {
    $s = Get-Text $wt 'Start'; $f = Get-Text $wt 'Finish'
    if ($null -eq $s -or $null -eq $f) { continue }
    $a = ConvertTo-Minutes $s; $b = (ConvertTo-Minutes $f) + 1
    if ($b -le $a) { $b = 1440 }
    [void]$list.Add(@($a, $b))
  }
  return , $list.ToArray()
}

# ---------------------------------------------------------------- load XML
$XmlPath = (Resolve-Path -LiteralPath $XmlPath).Path
if (-not $OutDir) { $OutDir = Split-Path -Parent $XmlPath }
if (-not (Test-Path -LiteralPath $OutDir)) { New-Item -ItemType Directory -Path $OutDir | Out-Null }

$doc = New-Object System.Xml.XmlDocument
$doc.Load($XmlPath)
$root = $doc.DocumentElement
if ($root.LocalName -ne 'APIBusinessObjects') { throw "Not a P6 XML export (root element is <$($root.LocalName)>)." }

$projects = @($root.SelectNodes("*[local-name()='Project']"))
if ($projects.Count -eq 0) { throw 'No <Project> found in the XML.' }
if ($ProjectId) {
  $projects = @($projects | Where-Object { (Get-Text $_ 'Id') -eq $ProjectId })
  if ($projects.Count -eq 0) { throw "Project '$ProjectId' not found in the XML." }
}

# ---------------------------------------------------------------- calendars
$Cals = @{}
foreach ($c in $root.SelectNodes("//*[local-name()='Calendar']")) {
  $id = Get-Text $c 'ObjectId'
  if ($null -eq $id -or $Cals.ContainsKey($id)) { continue }
  $week = New-Object 'object[]' 7
  for ($i = 0; $i -lt 7; $i++) { $week[$i] = @() }
  foreach ($sw in $c.SelectNodes("*[local-name()='StandardWorkWeek']/*[local-name()='StandardWorkHours']")) {
    $dow = [int][DayOfWeek](Get-Text $sw 'DayOfWeek')
    $week[$dow] = Read-WorkTimes $sw
  }
  $exc = @{}
  foreach ($h in $c.SelectNodes("*[local-name()='HolidayOrExceptions']/*[local-name()='HolidayOrException']")) {
    $d = ConvertTo-P6Date (Get-Text $h 'Date')
    if ($null -ne $d) { $exc[$d.ToString('yyyy-MM-dd')] = Read-WorkTimes $h }
  }
  $hpd = Get-Text $c 'HoursPerDay'
  $Cals[$id] = [pscustomobject]@{
    Id = $id; Name = (Get-Text $c 'Name'); Base = (Get-Text $c 'BaseCalendarObjectId')
    HoursPerDay = $(if ($hpd) { [double]::Parse($hpd, $inv) } else { 8.0 })
    Week = $week; Exc = $exc; Cum = $null; D0 = $null
  }
}

function Get-DayIntervals($cal, [datetime]$day) {
  $key = $day.ToString('yyyy-MM-dd')
  if ($cal.Exc.ContainsKey($key)) { return , $cal.Exc[$key] }
  if (-not $NoBaseCalendarHolidays) {
    $b = $cal.Base; $guard = 0
    while ($b -and $Cals.ContainsKey($b) -and $guard -lt 10) {
      $bc = $Cals[$b]
      if ($bc.Exc.ContainsKey($key)) { return , $bc.Exc[$key] }
      $b = $bc.Base; $guard++
    }
  }
  return , $cal.Week[[int]$day.DayOfWeek]
}
function Get-MinutesInDay($cal, [datetime]$day, [int]$from, [int]$to) {
  $m = 0
  foreach ($iv in (Get-DayIntervals $cal $day)) {
    $s = [Math]::Max($iv[0], $from); $e = [Math]::Min($iv[1], $to)
    if ($e -gt $s) { $m += $e - $s }
  }
  return $m
}
$script:RangeStart = $null; $script:RangeEnd = $null
function Initialize-CalendarIndex($cal) {
  # cumulative work minutes per day over the project's date range, for O(1) interior sums
  $n = [int]($script:RangeEnd - $script:RangeStart).TotalDays + 1
  $cum = New-Object 'long[]' $n
  $run = 0L
  for ($i = 0; $i -lt $n; $i++) {
    $run += Get-MinutesInDay $cal $script:RangeStart.AddDays($i) 0 1440
    $cum[$i] = $run
  }
  $cal.Cum = $cum; $cal.D0 = $script:RangeStart
}
function Get-WorkMinutes($cal, [datetime]$a, [datetime]$b) {
  if ($b -lt $a) { return -(Get-WorkMinutes $cal $b $a) }
  $da = $a.Date; $db = $b.Date
  $ma = [int]($a - $da).TotalMinutes; $mb = [int]($b - $db).TotalMinutes
  if ($da -eq $db) { return Get-MinutesInDay $cal $da $ma $mb }
  if ($null -eq $cal.Cum) { Initialize-CalendarIndex $cal }
  $ia = [int]($da - $cal.D0).TotalDays; $ib = [int]($db - $cal.D0).TotalDays
  $mid = 0L
  if ($ia -ge 0 -and $ib -le $cal.Cum.Length) {
    $mid = $cal.Cum[$ib - 1] - $cal.Cum[$ia]
  } else {
    for ($d = $da.AddDays(1); $d -lt $db; $d = $d.AddDays(1)) { $mid += Get-MinutesInDay $cal $d 0 1440 }
  }
  return (Get-MinutesInDay $cal $da $ma 1440) + $mid + (Get-MinutesInDay $cal $db 0 $mb)
}

# ---------------------------------------------------------------- HTML/CSV writers
function ConvertTo-HtmlText([string]$s) { return [System.Net.WebUtility]::HtmlEncode($s) }
function ConvertTo-CsvField([string]$s) {
  if ($s -match '[",\r\n]') { return '"' + $s.Replace('"', '""') + '"' }
  return $s
}

# ---------------------------------------------------------------- per project
$results = @()
foreach ($proj in $projects) {
  $pid_ = Get-Text $proj 'Id'
  $pname = Get-Text $proj 'Name'
  $dataDate = ConvertTo-P6Date (Get-Text $proj 'DataDate')
  $pStart = ConvertTo-P6Date (Get-Text $proj 'PlannedStartDate')
  $pFinish = ConvertTo-P6Date (Get-Text $proj 'ScheduledFinishDate')
  $mustFinish = ConvertTo-P6Date (Get-Text $proj 'MustFinishByDate')
  $defaultCal = Get-Text $proj 'ActivityDefaultCalendarObjectId'

  $floatType = 'Finish'
  $opt = $proj.SelectSingleNode("*[local-name()='ScheduleOptions']")
  if ($opt) {
    $t = Get-Text $opt 'ComputeTotalFloatType'
    if ($t -match '^Start') { $floatType = 'Start' } elseif ($t -match '^Smallest') { $floatType = 'Smallest' }
  }

  $acts = @($proj.SelectNodes("*[local-name()='Activity']"))
  if ($acts.Count -eq 0) { Write-Warning "Project $pid_ has no activities; skipped."; continue }

  # raw activity data
  $raw = foreach ($a in $acts) {
    [pscustomobject]@{
      ObjectId = [long](Get-Text $a 'ObjectId')
      Id       = Get-Text $a 'Id'
      Name     = Get-Text $a 'Name'
      Type     = Get-Text $a 'Type'
      Status   = Get-Text $a 'Status'
      Cal      = $(if (Get-Text $a 'CalendarObjectId') { Get-Text $a 'CalendarObjectId' } else { $defaultCal })
      PlanHrs  = [double]::Parse($(if (Get-Text $a 'PlannedDuration') { Get-Text $a 'PlannedDuration' } else { '0' }), $inv)
      RemHrs   = $(if (Get-Text $a 'RemainingDuration') { [double]::Parse((Get-Text $a 'RemainingDuration'), $inv) } else { $null })
      RES      = ConvertTo-P6Date (Get-Text $a 'RemainingEarlyStartDate')
      REF      = ConvertTo-P6Date (Get-Text $a 'RemainingEarlyFinishDate')
      RLS      = ConvertTo-P6Date (Get-Text $a 'RemainingLateStartDate')
      RLF      = ConvertTo-P6Date (Get-Text $a 'RemainingLateFinishDate')
      Start    = ConvertTo-P6Date (Get-Text $a 'StartDate')
      Finish   = ConvertTo-P6Date (Get-Text $a 'FinishDate')
    }
  }

  # late finish used for completed activities (P6 parks their late dates at the project's late finish)
  $lateFinish = $mustFinish
  if ($null -eq $lateFinish) {
    $lateFinish = ($raw | Where-Object { $_.RLF } | Measure-Object -Property RLF -Maximum).Maximum
    if ($null -eq $lateFinish) { $lateFinish = $pFinish }
  }

  # date range for the calendar index
  $allDates = @($raw | ForEach-Object { $_.RES; $_.REF; $_.RLS; $_.RLF } | Where-Object { $_ })
  $allDates += @($dataDate, $lateFinish) | Where-Object { $_ }
  $script:RangeStart = (($allDates | Measure-Object -Minimum).Minimum).Date.AddDays(-2)
  $script:RangeEnd = (($allDates | Measure-Object -Maximum).Maximum).Date.AddDays(2)
  foreach ($k in @($Cals.Keys)) { $Cals[$k].Cum = $null }

  $staleWarnings = New-Object System.Collections.Generic.List[string]
  $rows = foreach ($r in $raw) {
    $cal = $null
    if ($r.Cal -and $Cals.ContainsKey($r.Cal)) { $cal = $Cals[$r.Cal] }
    $hpd = 8.0
    if ($HoursPerDay -gt 0) { $hpd = $HoursPerDay } elseif ($cal) { $hpd = $cal.HoursPerDay }

    $completed = ($r.Status -eq 'Completed')
    if ($completed) {
      $es = $dataDate; $ef = $dataDate; $ls = $lateFinish; $lf = $lateFinish
    } else {
      $es = $r.RES; $ef = $r.REF; $ls = $r.RLS; $lf = $r.RLF
      if ($null -eq $es) { $es = $r.Start }
      if ($null -eq $ef) { $ef = $r.Finish }
    }

    $tfHrs = $null
    if (-not $completed -and $cal) {
      $ff = $null; $sf = $null
      if ($ef -and $lf) { $ff = (Get-WorkMinutes $cal $ef $lf) / 60.0 }
      if ($es -and $ls) { $sf = (Get-WorkMinutes $cal $es $ls) / 60.0 }
      switch ($floatType) {
        'Finish'   { $tfHrs = $ff }
        'Start'    { $tfHrs = $sf }
        'Smallest' { if ($null -eq $ff) { $tfHrs = $sf } elseif ($null -eq $sf) { $tfHrs = $ff } else { $tfHrs = [Math]::Min($ff, $sf) } }
      }
    }
    $tfDays = $null
    if ($null -ne $tfHrs) { $tfDays = $tfHrs / $hpd }

    # consistency check: P6's own early/late dates should span exactly the remaining duration on this calendar.
    # If not, the project was edited after the last F9 and P6's stored dates/float may be stale.
    if (-not $completed -and $cal -and $null -ne $r.RemHrs -and $r.RES -and $r.REF -and $r.RLS -and $r.RLF) {
      $eSpan = (Get-WorkMinutes $cal $r.RES $r.REF) / 60.0; $lSpan = (Get-WorkMinutes $cal $r.RLS $r.RLF) / 60.0
      if ([Math]::Abs($eSpan - $r.RemHrs) -gt 0.01 -or [Math]::Abs($lSpan - $r.RemHrs) -gt 0.01) {
        $staleWarnings.Add(("{0}: remaining duration {1}h but early dates span {2}h / late dates span {3}h on '{4}'" -f $r.Id, $r.RemHrs, $eSpan, $lSpan, $cal.Name))
      }
    }

    # milestones show only the date that applies to them
    $showEs = $es; $showEf = $ef; $showLs = $ls; $showLf = $lf
    if ($r.Type -eq 'Start Milestone') { $showEf = $null; $showLf = $null }
    if ($r.Type -eq 'Finish Milestone') { $showEs = $null; $showLs = $null }

    [pscustomobject]@{
      ObjectId = $r.ObjectId; Id = $r.Id; Name = $r.Name; Type = $r.Type; Status = $r.Status
      CalendarName = $(if ($cal) { $cal.Name } else { '' })
      OrigDur = $r.PlanHrs / $hpd
      TF = $tfDays; TFHours = $tfHrs
      ES = $showEs; EF = $showEf; LS = $showLs; LF = $showLf
      SortES = $es
    }
  }

  # Sort: Total Float ASC (blank float last), then Early Start ASC, then P6 internal order (ObjectId)
  $sorted = $rows | Sort-Object `
    @{ Expression = { if ($null -eq $_.TF) { 1 } else { 0 } } }, `
    @{ Expression = { if ($null -eq $_.TF) { 0 } else { [Math]::Round($_.TFHours, 4) } } }, `
    @{ Expression = { if ($null -eq $_.SortES) { [datetime]::MaxValue } else { $_.SortES } } }, `
    @{ Expression = { $_.ObjectId } }

  $base = Join-Path $OutDir ("{0} - SR-08 Goodson TF-ES" -f ($pid_ -replace '[\\/:*?"<>|]', '_'))
  $out = [ordered]@{ Project = $pid_; Activities = @($sorted).Count }

  # ---- CSV (same column order as P6's delimited text output of SR-08)
  if (-not $NoCsv) {
    $csv = New-Object System.Collections.Generic.List[string]
    $csv.Add((ConvertTo-CsvField $ReportTitle))
    $csv.Add('Activity ID,Activity Name,Original Duration,Total Float,Early Start,Early Finish,Late Start,Late Finish')
    foreach ($r in $sorted) {
      $csv.Add((@(
        (ConvertTo-CsvField $r.Id), (ConvertTo-CsvField $r.Name),
        (Format-Num $r.OrigDur $DurationDecimals), (Format-Num $r.TF $FloatDecimals),
        (Format-P6Date $r.ES), (Format-P6Date $r.EF), (Format-P6Date $r.LS), (Format-P6Date $r.LF)
      ) -join ','))
    }
    [IO.File]::WriteAllLines("$base.csv", $csv, (New-Object System.Text.UTF8Encoding($true)))
    $out.Csv = "$base.csv"
  }

  # ---- HTML (printed layout of SR-08: landscape letter, Arial 8 bold)
  if (-not $NoHtml -or $Pdf) {
    $now = Get-Date
    $sb = New-Object System.Text.StringBuilder
    [void]$sb.Append(@"
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>$(ConvertTo-HtmlText "$pid_ - $ReportTitle")</title>
<style>
  @page { size: letter landscape; margin: 0.5in 0.5in 0.6in 0.5in; }
  :root { color-scheme: light; }
  html, body { background: #fff; color: #000; }
  body { font-family: Arial, Helvetica, sans-serif; font-size: 8pt; margin: 0; padding: 16px; }
  @media print { body { padding: 0; } }
  .page-head { display: grid; grid-template-columns: 1fr 1fr 1fr; align-items: start; margin-bottom: 10px; }
  .page-head .l { text-align: left; } .page-head .m { text-align: center; } .page-head .r { text-align: right; }
  h1 { font-size: 12pt; font-weight: bold; text-align: center; margin: 6px 0 12px; }
  table { width: 100%; border-collapse: collapse; table-layout: fixed; }
  thead { display: table-header-group; }
  th, td { font-weight: bold; padding: 1px 5px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; vertical-align: top; }
  th { text-align: left; border-bottom: 1px solid #000; padding-bottom: 3px; white-space: normal; vertical-align: bottom; }
  tbody tr:first-child td { padding-top: 4px; }
  .num { text-align: right; }
  col.id { width: 10%; } col.nm { width: 36%; } col.od { width: 8%; } col.dt { width: 9.5%; } col.tf { width: 8%; }
  tr { break-inside: avoid; }
</style></head><body>
<div class="page-head">
  <div class="l">$(ConvertTo-HtmlText $pname)<br>Report Date $($now.ToString('dd-MMM-yy', $inv)) $($now.ToString('HH:mm', $inv))</div>
  <div class="m">Primavera Project Planner</div>
  <div class="r">Project Start $(Format-P6Date $pStart)<br>Project Finish $(Format-P6Date $pFinish)<br>Data Date $(Format-P6Date $dataDate)</div>
</div>
<h1>$(ConvertTo-HtmlText $ReportTitle)</h1>
<table>
<colgroup><col class="id"><col class="nm"><col class="od"><col class="dt"><col class="dt"><col class="dt"><col class="dt"><col class="tf"></colgroup>
<thead><tr><th>Activity ID</th><th>Activity Name</th><th class="num">Original Duration</th><th>Early Start</th><th>Early Finish</th><th>Late Start</th><th>Late Finish</th><th class="num">Total Float</th></tr></thead>
<tbody>
"@)
    foreach ($r in $sorted) {
      [void]$sb.AppendFormat('<tr><td>{0}</td><td>{1}</td><td class="num">{2}</td><td>{3}</td><td>{4}</td><td>{5}</td><td>{6}</td><td class="num">{7}</td></tr>',
        (ConvertTo-HtmlText $r.Id), (ConvertTo-HtmlText $r.Name), (Format-Num $r.OrigDur $DurationDecimals),
        (Format-P6Date $r.ES), (Format-P6Date $r.EF), (Format-P6Date $r.LS), (Format-P6Date $r.LF), (Format-Num $r.TF $FloatDecimals))
      [void]$sb.Append("`n")
    }
    [void]$sb.Append("</tbody></table>`n</body></html>`n")
    [IO.File]::WriteAllText("$base.html", $sb.ToString(), (New-Object System.Text.UTF8Encoding($false)))
    $out.Html = "$base.html"

    if ($Pdf) {
      $edge = @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe", "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe") |
        Where-Object { $_ -and (Test-Path -LiteralPath $_) } | Select-Object -First 1
      if (-not $edge) {
        Write-Warning 'Microsoft Edge not found; PDF skipped. Open the HTML and print to PDF instead.'
      } else {
        $profileDir = Join-Path ([IO.Path]::GetTempPath()) ("goodson-tfes-edge-" + [guid]::NewGuid().ToString('N'))
        $uri = ([Uri]"$base.html").AbsoluteUri
        $edgeArgs = @('--headless', '--disable-gpu', '--no-first-run', "--user-data-dir=`"$profileDir`"",
                      '--no-pdf-header-footer', "--print-to-pdf=`"$base.pdf`"", "`"$uri`"")
        Start-Process -FilePath $edge -ArgumentList $edgeArgs -Wait -WindowStyle Hidden
        Remove-Item -LiteralPath $profileDir -Recurse -Force -ErrorAction SilentlyContinue
        if (Test-Path -LiteralPath "$base.pdf") { $out.Pdf = "$base.pdf" } else { Write-Warning 'Edge did not produce a PDF.' }
      }
      if ($NoHtml) { Remove-Item -LiteralPath "$base.html" -ErrorAction SilentlyContinue; $out.Remove('Html') }
    }
  }

  # ---- console summary
  $crit = @($sorted | Where-Object { $null -ne $_.TF -and [Math]::Round($_.TF, $FloatDecimals) -le 0 }).Count
  $neg = @($sorted | Where-Object { $null -ne $_.TF -and [Math]::Round($_.TF, $FloatDecimals) -lt 0 }).Count
  $out.FloatType = $floatType
  $out.ZeroOrNegativeFloat = $crit
  $out.NegativeFloat = $neg
  $out.CompletedNoFloat = @($sorted | Where-Object { $null -eq $_.TF }).Count
  $out.ScheduleWarnings = $staleWarnings.Count
  $results += [pscustomobject]$out
  if ($staleWarnings.Count -gt 0) {
    Write-Warning ("{0}: {1} activities have dates that don't fit their duration/calendar - the project may need to be rescheduled (F9) in P6 before exporting:" -f $pid_, $staleWarnings.Count)
    $staleWarnings | Select-Object -First 20 | ForEach-Object { Write-Warning "  $_" }
  }
}

$results | Format-List
