<#
Works Lexocad's windows from outside, so it also works while the MCP connector is off.

  status    Lexocad and its build, the connector, and every open window with its text and buttons
  connect   opens Lexocad if it is closed, presses the Ai icon and Start, and checks the port
  update    presses Help > Update cadwork... and shows what opens
  press     presses a button by its name:  press -Window "Update not possible" -Button Yes
  wait      returns at once when a window asks something. Otherwise it returns when a window or its
            buttons change, a permission prompt comes or goes, the build changes or Lexocad ends,
            and after -Seconds at the latest
  restart   asks Lexocad to close, opens it again and connects

Lexocad closes without a question even when it holds unsaved work that Claude made in it. So
update and restart stop when the open document holds elements. -Saved says that they are saved,
or that the user drops them.

Every action ends with the status. Exit code: 0 done, 1 failed, 2 stopped, because a window
or unsaved work waits for an answer.
Windows PowerShell 5.1 or later, with Lexocad's menus in English.
#>
param(
  [Parameter(Position = 0)][ValidateSet('status', 'connect', 'update', 'press', 'wait', 'restart')][string]$Do = 'status',
  [string]$Window,
  [string]$Button,
  [int]$Seconds = 50,
  [switch]$Saved,
  [int]$Port = 8765,
  [string]$Exe,
  [string]$Pictures = (Join-Path $env:TEMP 'lexocad-windows')
)
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes, System.Drawing
Add-Type @'
using System; using System.Text; using System.Collections.Generic; using System.Runtime.InteropServices;
public static class Win {
  public struct Rect { public int L, T, R, B; }
  public struct Pt { public int X, Y; }
  delegate bool Each(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumWindows(Each e, IntPtr l);
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint p);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out Rect r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
  [DllImport("user32.dll")] static extern bool ScreenToClient(IntPtr h, ref Pt p);
  [DllImport("user32.dll")] static extern IntPtr ChildWindowFromPointEx(IntPtr h, Pt p, uint f);
  [DllImport("user32.dll")] static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [DllImport("user32.dll")] static extern IntPtr SendMessageTimeout(IntPtr h, uint m, IntPtr w, IntPtr l, uint f, uint ms, out IntPtr r);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  public static List<IntPtr> Of(int pid) {
    var found = new List<IntPtr>();
    EnumWindows((h, l) => { uint p; GetWindowThreadProcessId(h, out p); if (p == pid && IsWindowVisible(h)) found.Add(h); return true; }, IntPtr.Zero);
    return found;
  }
  public static string Title(IntPtr h) { var s = new StringBuilder(400); GetWindowText(h, s, 400); return s.ToString(); }
  public static bool Answers(IntPtr h) { IntPtr r; return SendMessageTimeout(h, 0, IntPtr.Zero, IntPtr.Zero, 2, 500, out r) != IntPtr.Zero; }
  public static void Close(IntPtr h) { PostMessage(h, 0x10, IntPtr.Zero, IntPtr.Zero); }
  // A posted click returns at once. UI Automation's Invoke does not return while the window it opened stays open.
  public static void Click(IntPtr h, int x, int y) {
    while (true) {
      var p = new Pt { X = x, Y = y }; ScreenToClient(h, ref p);
      var child = ChildWindowFromPointEx(h, p, 1 | 4);
      if (child != IntPtr.Zero && child != h) { h = child; continue; }
      var at = (IntPtr)((p.Y << 16) | (p.X & 0xFFFF));
      PostMessage(h, 0x200, IntPtr.Zero, at); PostMessage(h, 0x201, (IntPtr)1, at); PostMessage(h, 0x202, IntPtr.Zero, at);
      return;
    }
  }
}
'@
[void][Win]::SetProcessDPIAware()
$UIA = [Windows.Automation.AutomationElement]
$Below = [Windows.Automation.TreeScope]::Descendants
$ConnectorTitle = 'Lexocad Python MCP Connector'

function Get-App { Get-Process Lexocad -ErrorAction SilentlyContinue | Select-Object -Last 1 }
function Find-Exe {
  if ($Exe) { return $Exe }
  Get-Item "$env:ProgramFiles\cadwork.dir\EXE_*\lexocad.x64\Lexocad.exe" -ErrorAction SilentlyContinue |
    Sort-Object { [int]($_.FullName -replace '.*\\EXE_(\d+)\\.*', '$1') } | Select-Object -Last 1 -ExpandProperty FullName
}
function Get-Build {
  $path = (Get-App).Path; if (-not $path) { $path = Find-Exe }
  if ($path) { (Get-Item $path -ErrorAction SilentlyContinue).VersionInfo.ProductVersion }
}
function Get-PromptCount { @(Get-Process consent -ErrorAction SilentlyContinue).Count }
function Test-Connector {
  $app = Get-App
  $app -and [bool](Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue | Where-Object OwningProcess -eq $app.Id)
}
# The windows of Lexocad and of cadwork's two update programs.
function Get-Windows {
  $apps = Get-Process Lexocad, ci_start, Updater -ErrorAction SilentlyContinue | Where-Object { -not $_.Path -or $_.Path -like '*cadwork*' }
  foreach ($app in $apps) {
    foreach ($h in [Win]::Of($app.Id)) {
      $r = New-Object Win+Rect; [void][Win]::GetWindowRect($h, [ref]$r)
      if ($r.R -le $r.L -or $r.B -le $r.T) { continue }
      $title = [Win]::Title($h)
      [pscustomobject]@{
        Handle = $h; App = $app.ProcessName; Title = $title; Width = $r.R - $r.L; Height = $r.B - $r.T
        Main = $app.ProcessName -eq 'Lexocad' -and $title -like '* - Lexocad'; Answers = [Win]::Answers($h)
      }
    }
  }
}
function Get-Main { Get-Windows | Where-Object Main }
# Standard Windows controls, as in an updater, can come back as plain panes, so their class counts too.
function Get-Parts($w, $type) {
  if (-not $w.Answers) { return }
  $class = @{ Button = 'button'; Text = 'static' }[$type]
  try {
    $UIA::FromHandle($w.Handle).FindAll($Below, [Windows.Automation.Condition]::TrueCondition) | ForEach-Object { $_.Current } |
      Where-Object { $_.Name -and ($_.ControlType.ProgrammaticName -eq "ControlType.$type" -or $_.ClassName -match $class) } | ForEach-Object Name
  } catch { }
}
function Get-Question { Get-Windows | Where-Object { -not $_.Main -and $_.Title -ne $ConnectorTitle -and (Get-Parts $_ 'Button') } }
function Find-Part($name, $title) {
  $byName = New-Object Windows.Automation.PropertyCondition($UIA::NameProperty, $name)
  foreach ($w in Get-Windows | Where-Object { $_.Answers -and (-not $title -or $_.Title -eq $title) }) {
    try { $e = $UIA::FromHandle($w.Handle).FindFirst($Below, $byName) } catch { $e = $null }
    if ($e -and $e.Current.BoundingRectangle.Width -gt 0) { return [pscustomobject]@{ Handle = $w.Handle; At = $e.Current.BoundingRectangle } }
  }
}
function Wait-For([int]$s, [scriptblock]$test) {
  $end = (Get-Date).AddSeconds($s)
  do { $r = & $test; if ($r) { return $r }; Start-Sleep -Milliseconds 400 } while ((Get-Date) -lt $end)
}
function Press($name, $title, [int]$s = 10) {
  $part = Wait-For $s { Find-Part $name $title }
  if (-not $part) { return $false }
  [Win]::Click($part.Handle, [int]($part.At.X + $part.At.Width / 2), [int]($part.At.Y + $part.At.Height / 2))
  $true
}
function Show-Status {
  $app = Get-App
  if ($app) { "Lexocad: running, process $($app.Id), build $(Get-Build)" } else { "Lexocad: not running, build on disk $(Get-Build)" }
  "Connector: $(if (Test-Connector) { "on, port $Port" } else { 'off' })"
  $prompts = Get-PromptCount
  "Windows permission prompts: $(if ($prompts) { "$prompts WAITING. Only the user can answer, at the computer" } else { 'none' })"
  [void](New-Item -ItemType Directory -Force $Pictures); $i = 0
  foreach ($w in Get-Windows) {
    $line = "Window: `"$($w.Title)`"$(if ($w.Main) { ', the main window' } elseif ($w.App -ne 'Lexocad') { " of $($w.App)" })"
    if (-not $w.Answers) { "$line, busy and not answering yet"; continue }
    $i++; $file = Join-Path $Pictures "window-$i.png"
    $bmp = New-Object Drawing.Bitmap $w.Width, $w.Height; $g = [Drawing.Graphics]::FromImage($bmp); $dc = $g.GetHdc()
    [void][Win]::PrintWindow($w.Handle, $dc, 2); $g.ReleaseHdc($dc); $bmp.Save($file); $g.Dispose(); $bmp.Dispose()
    "$line, picture $file"
    if (-not $w.Main) {
      $text = @(Get-Parts $w 'Text' | Select-Object -Unique) -join ' / '; if ($text) { "  says: $text" }
      $buttons = @(Get-Parts $w 'Button') -join ', '; if ($buttons) { "  buttons: $buttons" }
    }
  }
}
function Stop-With($message, $code) { $message; Show-Status; exit $code }
function Stop-IfUnsaved {
  if ($Saved -or -not (Get-App)) { return }
  if (-not (Test-Connector)) { Stop-With 'The connector is off, so the open document cannot be checked for unsaved work. Run connect first.' 1 }
  $code = 'import OpenLxApp as lx\nprint(\"elements:\", len(list(lx.Application.getInstance().getActiveDocument().getElements())))'
  $answer = @(
    '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"lexocad.ps1","version":"1"}}}'
    '{"jsonrpc":"2.0","method":"notifications/initialized"}'
    '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"run_cad_script","arguments":{"script":"' + $code + '"}}}'
  ) | & (Join-Path (Split-Path (Get-App).Path) 'lexocad-python-mcp.exe') --port $Port
  if ("$answer" -notmatch 'elements: (\d+)') { Stop-With 'Lexocad did not say what the open document holds. Nothing was closed.' 1 }
  if ([int]$Matches[1] -gt 0) { Stop-With "The open document is not empty (elements: $($Matches[1])), and closing Lexocad would lose what is not saved. Nothing was closed. Ask the user. Once it is saved, or the user drops it, run this again with -Saved." 2 }
}
function Connect {
  if (-not (Get-App)) {
    $path = Find-Exe; if (-not $path) { Stop-With 'Found no Lexocad.exe. Give its path with -Exe.' 1 }
    # Explorer opens it, as a double-click does, so that Lexocad stays open when the agent's own program ends.
    Start-Process explorer.exe "`"$path`""
  }
  # A window with buttons that comes before the main window is a question, such as "Update successful".
  [void](Wait-For 60 { (Get-Main) -or (Get-Question) })
  if (-not (Get-Main)) {
    if (Get-Question) { Stop-With 'Lexocad waits for an answer before it opens. Press it, then run connect again.' 2 }
    Stop-With 'Lexocad did not finish opening. Run connect again.' 1
  }
  if (Test-Connector) { Stop-With 'The connector is on.' 0 }
  if (-not (Get-Windows | Where-Object Title -eq $ConnectorTitle)) {
    if (-not (Press 'MCP Connector' '' 15)) { Stop-With 'Found no Ai icon (MCP Connector) on the toolbar.' 1 }
  }
  if (-not (Press 'Start' $ConnectorTitle 10)) {
    if (Get-Question) { Stop-With 'The connector window did not open. Another window waits for an answer first.' 2 }
    Stop-With 'The connector window did not open, or has no Start button.' 1
  }
  if (Wait-For 10 { Test-Connector }) { Stop-With 'The connector is on.' 0 }
  Stop-With 'Pressed Start, but the connector is not on.' 1
}

switch ($Do) {
  'status' { Show-Status }
  'connect' { Connect }
  'update' {
    Stop-IfUnsaved
    if (-not (Press 'Help' '' 5)) { Stop-With 'Found no Help menu.' 1 }
    if (-not (Press 'Update cadwork...' '' 5)) { Stop-With 'Found no "Update cadwork..." in the Help menu.' 1 }
    # Lexocad gives the user 30 seconds for Windows' permission, and asks about its internal update after that.
    $asked = Wait-For 45 { Get-Question }
    Stop-With 'Pressed Help > Update cadwork...' $(if ($asked) { 2 } else { 0 })
  }
  'press' {
    if (-not $Button) { Stop-With 'Give the name of the button with -Button.' 1 }
    if (Press $Button $Window 5) { Start-Sleep -Seconds 1; Stop-With "Pressed `"$Button`"." 0 }
    $where = if ($Window) { " in the window `"$Window`"" }
    Stop-With "Found no `"$Button`"$where." 1
  }
  'wait' {
    # A question that came between two commands is there already. A download shows only Cancel, so it does not count.
    if (Get-Question | Where-Object { @(Get-Parts $_ 'Button') -notmatch '^&?Cancel$' }) { Stop-With 'A window waits for an answer.' 2 }
    $mark = { (@(Get-Windows | ForEach-Object { "$($_.Handle) $($_.Title) $(if (-not $_.Main) { @(Get-Parts $_ 'Button') -join ',' })" }) + "$(Get-PromptCount) $(Get-Build) $([bool](Get-App))") -join '|' }
    $first = & $mark
    # Look twice, because a window that is busy for a moment shows no buttons.
    $changed = Wait-For $Seconds { if ((& $mark) -ne $first) { Start-Sleep -Milliseconds 800; (& $mark) -ne $first } }
    if ($changed) { 'Something changed.' } else { "No change in $Seconds seconds." }
    Show-Status
  }
  'restart' {
    if (Get-Question) { Stop-With 'A window waits for an answer. Answer it before the restart.' 2 }
    Stop-IfUnsaved
    $app = Get-App; $main = Get-Main
    if ($main) { [Win]::Close($main.Handle); [void](Wait-For 30 { $app.HasExited -or (Get-Question) }) }
    if ($app -and -not $app.HasExited) {
      if (Get-Question) { Stop-With 'Lexocad asks something before it closes. Unsaved work is for the user to decide.' 2 }
      Stop-With 'Lexocad did not close.' 1
    }
    Connect
  }
}
