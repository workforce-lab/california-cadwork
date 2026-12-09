---
name: ifc-4d-cost
description: "Put a construction schedule and its costs into an IFC model (4D and 5D), cut long elements such as footings, walls, barriers or pavement into the pieces built each work day, and build a web page that plays the model day by day on early or late dates beside the early and late cost S-curves. It reads the activities, links, calendars and dates of a Primavera P6 XML export, writes IfcWorkSchedule, IfcTask, IfcTaskTime, IfcRelSequence, IfcCostSchedule and IfcCostItem as new lines of the IFC file's text, and sizes work units from the production of the limiting crew or resource. Use this skill whenever the user asks for a 4D model, 4D simulation, 5D or cost-loaded model, construction sequence or build-sequence animation, schedule or cost in an IFC file, P6 activities linked to model elements, IfcTask or IfcCostItem, placements, lifts, segments or work units cut by station along an alignment, or a page that shows the model building with its spending, even if they say only 'link the schedule to the model' or 'show it being built'. For cash flow, retention and overdraft use teicholz-cpm; for P6's float report use goodson-tfes."
---

# IFC 4D and cost

v0.2, 8 December 2026

**Correction, 8 December 2026: the TF-ES report is an output, not an input.** Total float comes out of a schedule's durations and logic, and the TF-ES report (skill `goodson-tfes`) only sorts P6's float. Take only the network logic from P6: the activities and their links. Get each duration from production, from the limiting crew or resource (for a wall, for example, one placement a work day). Then run the CPM on those durations, and report the float that comes out. Never copy float or durations from P6, or from a TF-ES report, into the plan. The scripts of v0.1 don't do this yet: `p6_tasks.py` reads P6's dates and float, and the steps below keep P6's durations. Until the scripts are changed, label their dates and float as P6's, not the plan's. The RW3 plan of 3 December 2026 made both mistakes, so its float is wrong (see `records/merced_sr99_rw3/scripts/README.md`).

A schedule says when work happens, a model says what gets built, and an estimate says what it costs. Kept apart, nobody can see whether the sequence makes sense on the ground or where the money goes in time. This skill joins them: each activity's elements and cost go into the IFC file as IFC4 process and cost entities, long elements are cut into the pieces built on each work day, and a page plays the build beside the early and late cost curves.

The skill holds the method and the scripts. The specifics of one project stay with its outputs: its plan file (`plan.json`), the meshes, the pieces and the page. Keep them in the project's own folder, not in this skill, so that the scripts serve any project.

## What it makes

| Output | Made by | What it holds |
|---|---|---|
| `plan.json` | `p6_tasks.py`, then edited by hand | the activities with P6's dates, links and calendars; the elements, cost lines, cut rules and line that you add |
| `meshes.json` | `lexocad_meshes.py` | each element's triangles in model coordinates |
| `pieces.json` | `cut_pieces.py` | each element cut into pieces, each piece with its task and work day; the work units of each task |
| `out.ifc` | `write_schedule.py` | the model with the work schedule, tasks, links, work units, cost schedule and property sets added |
| `index.html` (+ `elements.json`) | `build_page.py` | the 4D page |

The elements in the IFC file stay whole. The cut pieces exist only in `pieces.json` and the page. In the IFC file a work unit is an IfcTask nested under its activity, with its stations, volume and work day in its description.

## Python

The scripts use only Python's standard library, version 3.9 or later. Run them with `-I`, which keeps the current folder off the module path. Where no Python is on PATH, use the one that ships with an application, such as Lexocad's `lexocad.x64/Python/python.exe` in the cadwork install folder. Run `tests/run_tests.py` after changing a script: it builds a small made-up model and schedule in a temporary folder and checks every script on them.

## Workflow

### 1. Pick the activities

```
python -I scripts/p6_tasks.py schedule.xml --list
python -I scripts/p6_tasks.py schedule.xml --ids ID1,ID2,ID3 --out plan.json
python -I scripts/p6_tasks.py schedule.xml --match "REGEX" --out plan.json
```

`--list` prints every activity with its original duration, dates, total float and calendar. Take the activities that build the part of the model asked about. The plan holds P6's own dates: the remaining early and late dates, or the actual dates of work that has started. P6 has already run the calendar-correct CPM, so the scripts never run it again. Total float is counted in work days of the activity's calendar from early finish to late finish. The script prints the links among the chosen activities and the links to activities outside them (`outside_links`); say which outside activities drive the chosen ones.

### 2. Fill in the plan

Edit `plan.json` by hand. Add to each task:

- `elements`: the GlobalIds (22 characters, or the 36-character UUID form) or entity numbers (`"#123"`) of the IFC elements the activity builds. Find them in the model; a GlobalId used by two entities is refused, so name that one by its entity number.
- `cost_lines`: one line per estimate item, `{"code", "description", "cost", "basis", "category", "kind", "note"}`; only `cost` is required. Take the costs from the user's estimate and say in `basis` where each came from. Do not invent costs: a made-up cost gives a curve that looks exact and means nothing. If the estimate has no cost for an activity, leave its lines empty and say so.

Add at the top: `guid_seed` (any text unique to this plan; it fixes the GlobalIds), `currency`, `schedule` (`name`, `description`, `identification`, `creation_date`, and an optional `summary` `{id, name}` for a summary task over the chosen activities), `cost_schedule` (`name`, `description`, `identification`, `status`), `unscheduled_costs` for estimate lines with no activity, `psets` for property sets to attach to elements, and `page` (`title`, `subtitle`, `z_scale`, `start`). The full list of keys is in "Plan file" below.

### 3. Export the meshes

Run `scripts/lexocad_meshes.py` with the Lexocad connector: with `run_cad_script` on the open model and `IFC_PATH` left empty, or with `run_cad_script_headless` and `IFC_PATH` set to an IFC file in a folder Lexocad may read, such as the temp folder. Set `SELECT_GUIDS` or `SELECT_PREFIXES` to the elements wanted, or leave both empty for every element with a shape. It writes `meshes.json` to the temp folder. The points Lexocad gives are already in model coordinates; do not apply the element's placement to them. Any other tool that writes `{"elements": [{"g", "name", "cls", "storey", "vol", "v": [[x, y, z]], "f": [[i, j, k]]}]}` in model coordinates works too.

### 4. Set the line and the cut rules

Give the plan an `alignment`: `{"points": [[x, y, station], ...]}`, a polyline in plan through the work with the station at each point, in model units. Two points make a straight line. Take the stations from the drawings or the model's alignment, so that the page's stations match the plans.

Then read each element's station range before writing a rule:

```
python -I scripts/cut_pieces.py meshes.json plan.json --extents
```

A cut rule, in `cuts`, cuts the elements it names at stations along the line, by vertical planes square to the line:

| Key | Meaning |
|---|---|
| `task` | the task the pieces belong to |
| `elements` or `name_prefix` | the elements to cut: GlobalIds, or names that start with this text |
| `from`, `to` | the stations the task works from and to; cover the element's whole range from `--extents` |
| `pieces` | the number of equal pieces; default is the task's number of work days |
| `unit_length` | instead of `pieces`: the length of one work unit; the number of units is the length over `unit_length`, rounded up unless it would be at most 5 % over |
| `direction` | `up` (default) builds from `from` towards `to`; `down` builds from `to` back |
| `remove` | true for demolition or removal: the piece is shown until its day, then goes |
| `clamp` | true gives a part of the element outside `from` and `to` to the nearest piece, instead of a warning |
| `cap` | false for open surfaces; default true closes each piece at its cuts so the volumes add up |
| `units` | true writes the pieces as work units even when `pieces` is used |

Piece j of n of a task with D work days goes on work day ceil(j × D / n). So with as many pieces as work days, one piece goes on each day; with more pieces than days, several go on one day.

Two rules may cut the same element, for example the first and second half of a wall built by two activities. An element no rule names stays whole, with the task whose `elements` lists it, or with no task, which the page shows grey.

### 5. Size the work units from production

The size of a work unit comes from the resource that limits the work, not from the drawing. For a cast-in-place element it is usually the concrete placed in a shift, the forms on hand, or the crew; for precast or barrier it is the pieces set in a day; for paving it is the paver's or plant's output.

- unit length = daily production ÷ quantity per unit of length. For example, a crew that places q m³ a day on a wall of a m³ per metre of length places q / a metres a day.
- If forms are reused, the unit is the length of one set of forms, and the cycle (form, place, cure, strip) sets how many days each unit takes.
- Check the result against the activity's duration: n units over D work days. If n is far from D, either the production rate or the duration is off. Say which, and do not quietly change the P6 duration.

Say where each production rate comes from: the estimate, a crew sheet, a supplier, or a stated assumption. Write that in the task's `note` and in the cost line's `basis`.

### 6. Cut

```
python -I scripts/cut_pieces.py meshes.json plan.json pieces.json
```

Read what it prints: for each rule, the number of pieces or units, their length, the direction, the work days and the busiest day's volume. Fix every warning before going on:

- "outside every cut rule": part of an element lies beyond the rule's `from` or `to`, so it has no task. Widen the rule to the element's range from `--extents`, or set `clamp`.
- "pieces hold … but the element holds …": the mesh is not closed. Check the element, or set `cap` false for a surface.

### 7. Write the schedule into the IFC file

```
python -I scripts/write_schedule.py model.ifc plan.json out.ifc --units pieces.json
```

The script adds new lines before the last `ENDSEC;` of the DATA section. The only existing line it changes is the IfcUnitAssignment, to add the monetary unit when the plan holds a cost and the model has no monetary unit yet. It never opens the file through an IFC library, which would rewrite every line. It refuses:

- an IFC2X3 file (IfcTask and IfcWorkSchedule are IFC4 entities);
- a file with an entity written over more than one line;
- an element reference that does not resolve, or a GlobalId used twice;
- a currency that differs from the model's monetary unit;
- a file that already holds this plan's schedule. To revise it, edit those lines as text, or write again from the model without the schedule.

The same plan gives the same file every time, because each GlobalId comes from the `guid_seed` and the entity's role. So a diff of `out.ifc` always means a change in the plan.

Read what it prints: the lines added, the tasks, links, units and element assignments, and the total cost. Then check:

- `diff model.ifc out.ifc` shows one changed line at most, and the rest added.
- The total cost matches the estimate's total for these activities plus the unscheduled costs.
- The model opens in an IFC viewer that reads IFC4 schedules. Lexocad's IFC import does not read IfcTask; it does read property sets, so to see the schedule in Lexocad, add a pset with the task, dates and cost to the elements (`psets` in the plan).

`references/ifc-schedule-entities.md` gives each entity's attributes in order and how the entities link to one another.

### 8. Build the page

```
python -I scripts/build_page.py plan.json pieces.json page/
python -I scripts/build_page.py plan.json pieces.json page/ --inline
```

The page shows the model, a card for the selected piece, the cost chart with the early and late curves, a Gantt chart with each task's notes, and a table of activities with their cost lines. A slider and a play button step through the days; a toggle switches between early and late dates. Pieces wait as ghosts, the day's pieces are lit, built pieces are solid, removed pieces disappear.

Each task's cost is spread evenly over its work days, once on its early dates and once on its late dates, and the two running totals are the curves. The band between them is how far spending can move within the float. Unscheduled costs are listed beside the chart, outside the curves.

The two-file page needs a web server, because a browser will not let a page opened from disk read `elements.json`. `--inline` writes one file with the data inside, which can be opened from disk or published as an artifact. Open the page and look at it: the first day, the busiest day and the last day, on early and on late dates.

## Changing the order P6 gives

Sometimes the plan builds in an order P6 does not hold: a different direction along the line, a unit split P6 does not show, or a date moved to meet a constraint. The IFC file and the page then differ from the P6 file, and whoever reads them must be able to see that.

- Change the dates in the plan's task, and keep P6's dates in `original`: `{"es", "ef", "ls", "lf"}`. The page shows them as "was".
- Write in the task's `note` what changed and why, in a sentence the reader of the page can follow.
- Tell the user that the P6 file needs the same change, and that the float in the plan is no longer P6's until P6 is run again.

Do not change a P6 duration or link to make the pieces fit. If the pieces do not fit the duration, say so (step 5).

## Plan file

| Key | Read by | Meaning |
|---|---|---|
| `source`, `project`, `data_date` | all | written by `p6_tasks.py` |
| `calendars` | all | `{name: {hours_per_day, work_week (0 = Monday), nonwork [dates], work [dates]}}` |
| `tasks[]` | all | `id`, `name`, `od` (days), `es`, `ef`, `ls`, `lf`, `tf`, `status`, `type`, `calendar`; added by hand: `elements`, `cost_lines`, `note`, `description`, `original`, `units`, `unit_order` |
| `links[]` | write | `{pred, succ, type FS/SS/FF/SF, lag (days)}` |
| `outside_links[]` | — | links to activities not in the plan, for the record |
| `guid_seed` | write | text that fixes the GlobalIds; default the schedule's identification |
| `currency` | write, page | ISO 4217 code; default USD |
| `station_format` | cut, write, page | `plus` (12+34.56) or `plain` |
| `schedule` | write | `name`, `description`, `identification`, `creation_date`, `summary {id, name}` |
| `cost_schedule` | write | `name`, `description`, `identification`, `status` |
| `unscheduled_costs[]` | write, page | cost lines with no activity |
| `psets[]` | write | `{name, description, elements, properties {name: value or {value, type}}}`; a string is IfcText, an integer IfcInteger, a decimal IfcReal |
| `alignment` | cut | `{points: [[x, y, station], ...]}` |
| `cuts[]` | cut | the cut rules (step 4) |
| `page` | page | `title`, `subtitle`, `z_scale` (vertical exaggeration), `start` (the day the page opens on) |

A task's `units` may be written by hand instead of coming from `--units`: `[{id, name, description, from, to, m3, day, elements}]`, where `day` is the work day of the task and `elements` may name IFC elements that the unit builds.

## Before handing it over

- Every cut-rule warning is fixed or explained.
- The pieces' volumes add up to the elements' (the script warns if not).
- `out.ifc` differs from the model by added lines and at most the unit assignment.
- The total cost matches the estimate, and each cost line says where it came from.
- The page opens, plays from the first day to the last, and both curves end at the same total.
- Any change from P6's order is in the task's `note` and `original`, and the user knows the P6 file needs it too.

## Files

- `scripts/p6_tasks.py`: P6 XML to plan: activities, links, calendars, dates, float.
- `scripts/lexocad_meshes.py`: run with the Lexocad connector; element meshes to `meshes.json`.
- `scripts/cut_pieces.py`: cut elements by station into pieces and work units, each with its task and work day.
- `scripts/write_schedule.py`: write the schedule, units, costs and property sets into the IFC file as text.
- `scripts/build_page.py`: fill `assets/page.html` with the plan and pieces.
- `assets/page.html`: the page template (three.js r128 from cdnjs, OrbitControls from jsdelivr).
- `references/ifc-schedule-entities.md`: the IFC4 entities the skill writes, their attributes in order, and how they link.
- `tests/run_tests.py`: the tests, on a made-up model; `--fixture DIR` writes only the made-up model, schedule and meshes.
