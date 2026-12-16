---
name: goodson-tfes
description: Rebuild the Primavera P6 report "SR-08 Goodson Schedule Report - Sort by TF, ES" from a P6 XML export. The report lists every activity sorted by Total Float, then Early Start, with Original Duration and early/late dates, and comes out as a printable HTML/PDF plus a CSV. Use this whenever the user has a P6 .xml export and asks for the Goodson report, a "TF ES" / "TFES" report, a schedule sorted by total float, total float for each activity, the critical or near-critical activity list, or wants to check P6 float numbers outside P6. That includes casual requests like "run Goodson on this XML" or "what's critical in this P6 XML".
---

# Goodson TF-ES report from a P6 XML

v0.3, 16 December 2026

**The report is an output, not an input.** It lists the float that P6 worked out from P6's own durations and logic. A plan that gets its durations from production has to run its own CPM and report its own float. Never copy this report's float into a plan, an IFC file or a 4D model. Note added 8 December 2026: the RW3 plan of 3 December 2026 copied it.

This skill rebuilds P6 report **SR-08 Goodson Schedule Report - Sort by TF, ES** without opening P6:

- **Content:** every activity in the project. No WBS grouping and no filter.
- **Sort:** Total Float ascending, then Early Start ascending. Activities with blank float (completed ones) go last.
- **Columns:** Activity ID, Activity Name, Original Duration, Early Start, Early Finish, Late Start, Late Finish, Total Float.
- **Layout:** landscape letter, Arial 8 bold. Page header has the project name and report date on the left, "Primavera Project Planner" in the middle, and Project Start / Project Finish / Data Date on the right. The title is centered above the table.

A P6 XML export has **no Total Float field**, and it only carries the *remaining* early/late dates. So the script recalculates float the way P6 does:
1. Use the project's "Compute Total Float as" setting. The default is Finish Float = Late Finish − Early Finish.
2. Count the gap in work hours on each activity's own calendar, including its work week and holidays/exceptions (plus holidays inherited from a base calendar).
3. Divide by hours per day.

The full spec decoded from the original .erp, and the P6 behaviour rules, are in `references/sr08-report-spec.md`. Read it if you need to change the output or rebuild the logic in another language.

**How this relates to cpm-float-blocks:** this skill reproduces P6's SR-08 printout from the dates P6 already calculated. The cpm-float-blocks skill runs its own CPM and reads the schedule by float blocks and fragments. Use this one when the user wants the Goodson / TF-ES report itself, and cpm-float-blocks when they want to analyze the float.

## Running it

The script is Windows PowerShell 5.1 compatible (it also runs in `pwsh` 7). It needs no Python and no P6.

Run it from the root of the repository. `FILE.xml` stands for the P6 XML found as step 1 of the workflow below says.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .claude/skills/goodson-tfes/scripts/goodson-tfes.ps1 -XmlPath FILE.xml -Pdf
```

Outputs go next to the XML unless you pass `-OutDir`:

| File | What it is |
|---|---|
| `<ProjectId> - SR-08 Goodson TF-ES.html` | The printable report. Open it and print, or use `-Pdf`. |
| `<ProjectId> - SR-08 Goodson TF-ES.pdf` | Only with `-Pdf`. Rendered by Microsoft Edge in headless mode. |
| `<ProjectId> - SR-08 Goodson TF-ES.csv` | Same column order as P6's own "Delimited Text File" output of SR-08, so the two can be compared directly. |

Options:
- `-ProjectId <id>`: pick one project when the XML holds several. The default is all of them, one report each.
- `-FloatDecimals n` / `-DurationDecimals n`: P6's default preference shows whole days (0).
- `-HoursPerDay n`: override the hours/day used to turn hours into days. By default each activity calendar's Hours/Day is used, which matches P6 when the admin preference uses calendar hours.
- `-NoBaseCalendarHolidays`: stop inheriting holidays from a base calendar.
- `-NoHtml` / `-NoCsv`: skip that output.

## Workflow

1. **Find the XML.** Take the P6 XML from the repository. Where the user saved one on their computer, find it there. It must be a P6 XML export (root element `APIBusinessObjects`, made with File → Export → Primavera P6 (XML)). Ask the user for one only when neither place has one. If the user only has an .xer, ask them to export XML from P6. This script doesn't read XER.
2. **Run the script** with `-Pdf` unless the user wants something else. It finishes in a few seconds.
3. **Report back in plain terms:**
   - where the files are, and how many activities are listed
   - how many have zero or negative float (`ZeroOrNegativeFloat`), plus the first several critical activities with their dates
   - whether any float is negative, which means the schedule misses a constraint or the must-finish-by date
   - how many completed activities have blank float
4. **If `ScheduleWarnings` > 0,** tell the user P6's stored dates don't fit some activities' durations and calendars. The project was edited after the last schedule run, so they should press F9 in P6 and export the XML again. Floats from a stale schedule won't match what P6 shows.

## Checking against P6

To prove the output matches P6 for a project:
1. In P6, open the project and go to Tools → Reports → Reports.
2. Right-click SR-08, then choose Run → Report… → **Delimited Text File**, with delimiter `,` and text qualifier `"`.
3. Then run:

From the root of the repository, with `REPORT.csv` the CSV this skill wrote and `P6.csv` the one P6 wrote:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .claude/skills/goodson-tfes/scripts/compare-to-p6.ps1 -SkillCsv REPORT.csv -P6Csv P6.csv
```

It lists every cell and row-order difference and exits 0 when they're identical.

**Why a float can differ from P6:** P6 doesn't recalculate float until the schedule is run again. If an activity's calendar, duration or logic changed after the last F9, P6 still prints the old float. This skill prints the float for the current data, which is what P6 will show after the next F9. For example, an activity moved to a calendar with more work days after the last F9 keeps its old, smaller float in P6, while this skill gives the float on its current calendar. Check whether P6's number equals the activity's float on its old calendar or with its old duration. If one or two activities differ and the rest match, a stale schedule is the likely cause.

## Rules the script follows (verified against P6 25.12)

- **Float and dates:** float uses the remaining early/late dates. Completed activities show blank float, Early Start = Early Finish = data date, and Late Start = Late Finish = the project's late finish (must-finish-by date, else the latest late finish).
- **Milestones:** Start milestones leave Early/Late Finish blank. Finish milestones leave Early/Late Start blank. Sorting still uses the underlying date.
- **Ties:** equal float and Early Start are ordered by P6's internal activity ObjectId, which is creation order, not Activity ID.
- **Durations:** Original Duration = planned duration hours ÷ hours/day.
- **Calendar times:** a P6 work-time "Finish" like `11:59` means the shift runs to 12:00.

Not yet confirmed against P6, because the test project had none of these:
- in-progress activities (Early Start uses the remaining early start)
- the "Start Float" and "Smallest of" float settings
- holidays inherited from a base calendar
- admin hours-per-day settings that differ from calendar Hours/Day

If one of these shows up and the numbers look off, run the P6 comparison above.

## Test data

`assets/SR-08 Goodson Schedule Report - Sort by TF, ES.erp` is the original P6 report definition. Import it into another P6 database with Tools → Reports → Reports → right-click → Import.

## Optional dependency

- The scheduling skills in the public repository csfarrell3/claude-skills (https://github.com/csfarrell3/claude-skills, MIT license) cover CPM scheduling and project controls. They are optional: load scheduling/xer-data-analyzer only when reading a P6 XER export, and scheduling/critical-path-analyst only when analyzing the critical path.
