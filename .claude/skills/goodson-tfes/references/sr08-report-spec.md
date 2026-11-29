# SR-08 Goodson Schedule Report - Sort by TF, ES: specification

This file has two sources: the decoded P6 report definition (`assets/SR-08 … .erp`, a Delphi `TCVReport` stream), and P6 25.12's actual output for project R99N-2.

## Report definition (from the .erp)

| Item | Value |
|---|---|
| Title | `SR-08 Goodson Schedule Report - Sort by TF, ES` (centered, Arial bold, Heading 1) |
| Source table | `TASK` (activities). It was built from SR-01 "Classic Schedule Report - Sort by ES, TF". |
| Grouping | none (flat list, no WBS bands) |
| Filter | none (`#begin_and … #end` is empty), so all activities are included |
| Sort | `total_float_hr_cnt ASC`, then `early_start_date ASC` |
| Page | Letter, landscape (11 × 8.5 in). Report margins 0.5 in left/right, 1 in top, 0.75 in bottom. |
| Page header (first page) | Left: `[project_name]` / `Report Date [date] [time]`. Middle: `Primavera Project Planner`. Right: `Project Start [project_start_date]` / `Project Finish [project_end_date]` / `Data Date [data_date]`. Arial 8. |
| Report header | `[title]`, then `[notes]` (the run-time notes field, usually empty) |
| Footer | `Page [page_number] of [total_pages]` is defined, but the page footer is set to `no_pages` |
| Body font | Arial 8, bold (style `rfsBody3`) |

Columns in printed order:

| # | Header | P6 field | Align |
|---|---|---|---|
| 1 | Activity ID | `task_code` | left (indented) |
| 2 | Activity Name | `task_name` | left |
| 3 | Original Duration | `target_drtn_hr_cnt` (shown in days) | right |
| 4 | Early Start | `early_start_date` | left |
| 5 | Early Finish | `early_end_date` | left |
| 6 | Late Start | `late_start_date` | left |
| 7 | Late Finish | `late_end_date` | left |
| 8 | Total Float | `total_float_hr_cnt` (shown in days) | right |

P6's **Delimited Text File** output uses a different column order: `Activity ID, Activity Name, Original Duration, Total Float, Early Start, Early Finish, Late Start, Late Finish`. Line 1 is the title (P6 adds a stray "ES" prefix) and line 2 is the header. Activity IDs have a leading indent space. Dates are `dd-MMM-yy`.

## Mapping P6 XML fields to report fields

| Report field | XML source |
|---|---|
| Activity ID / Name | `Activity/Id`, `Activity/Name` |
| Original Duration | `PlannedDuration` (hours) ÷ hours/day |
| Early Start / Finish | `RemainingEarlyStartDate` / `RemainingEarlyFinishDate` |
| Late Start / Finish | `RemainingLateStartDate` / `RemainingLateFinishDate` |
| Total Float | not in the XML; calculated (see below) |
| Hours/day | `Calendar/HoursPerDay` of `Activity/CalendarObjectId` (falls back to the project default calendar, then 8) |
| Float type | `Project/ScheduleOptions/ComputeTotalFloatType` |
| Project Start / Finish / Data Date | `Project/PlannedStartDate`, `ScheduledFinishDate`, `DataDate` |

## Total Float calculation

```
FinishFloat = workHours(cal, EarlyFinish, LateFinish)
StartFloat  = workHours(cal, EarlyStart,  LateStart)
TF hours    = FinishFloat | StartFloat | min(both)   per ComputeTotalFloatType
TF days     = TF hours / hoursPerDay      (rounded for display, half away from zero)
```

`workHours(cal, a, b)` is the number of calendar work minutes in [a, b) ÷ 60, and it is negative when b < a. To find the work intervals for a given day:
1. Use the calendar's `HolidayOrException` for that date, if there is one. A nil WorkTime means no work.
2. Otherwise, use the base calendar's exception for that date (follow `BaseCalendarObjectId`).
3. Otherwise, use the `StandardWorkWeek` entry for that weekday.

`WorkTime` `Finish` values are the last working minute: `11:59` means work until 12:00.

Check: for every activity that isn't complete, P6's remaining early dates (and late dates) span exactly `RemainingDuration` work hours on the activity calendar. In R99N-2, 156 of 156 activities pass this check. When it fails, the project was edited after the last schedule run.

## Display rules observed in P6 output

- Completed activities have blank Total Float, ES = EF = data date, and LS = LF = project late finish (09-Apr-29 in R99N-2, which equals the must-finish-by date).
- Start Milestone: Early Finish and Late Finish are blank. Finish Milestone: Early Start and Late Start are blank.
- Activities with blank float sort after all others.
- Ties on (float, early start datetime) are ordered by activity `ObjectId` ascending. For example, S2P1R1012 comes before MS1040 even though "MS" < "S2".
