# RW3 scripts

These are the scripts that wrote Retaining Wall 3's schedule, cost and wall forms into the IFC model, and that made the RW3 4D page. An AI agent (Claude Opus 5.5) wrote them on 3 December 2026. They were copied here from that session's temporary folder on 8 December 2026.

**Unchecked. Not for bidding or construction.** No scheduler, estimator or engineer has checked these scripts or what they write.

## The plan's durations and float are wrong

The RW3 plan in `merced_sr99_rw3_v4_forms_4d.ifc`, in the Drive sandbox, took two things from P6 that it should not have:

- **Durations:** it took P6's durations. The three wall placements got P6's 27 work days, instead of 29 at the planning rule of one placement a work day.
- **Float:** `ifc_4d5d.py` reads the TF-ES report (`goodson_tfes.csv`) as an input and writes its 108 and 122 work days into the tasks and the property sets. The TF-ES report is an output: it is P6's float, from P6's own durations.

P6 should give the plan only its network logic. The durations have to come from production, and the float from a CPM run on those durations. Until the plan is rebuilt that way, its dates and float in the IFC file and on the 4D page are wrong. Note added 8 December 2026.

## Changes from the scripts that ran

The scripts that ran on 3 December said "pour". These copies say "placement" (in their text, task names, property names and variable names), and `ifc_pours.py` is now `ifc_placements.py`. They have not been run since that change. These parts were not renamed:

- `ifc_4d5d.py` quotes HeavyBid's own activity name "83500 Form/Pour".
- `forms/patch_page.py` searches the 3 December 4D page for its text, which says "pour", and for the page's JavaScript variable `pour`.

The model and the 4D page in the sandbox were made by the scripts before the change, so their task names and texts still say "pour". If you rerun the scripts, the names they write will say "placement". The storeys will also get new GlobalIds.

## The scripts

| Script | What it does |
|---|---|
| `align.py` | Reads the IFC as text and gives the world position of every IfcReferent, grouped by alignment |
| `p6_rw3.py` | Lists the RW3 activities of the P6 export with P6's float from the TF-ES report (an output of P6, see above) |
| `hb_rw3.py` | Lists the HeavyBid lines that match a pattern (needs `xlrd`) |
| `rw3_cost.py` | Splits HeavyBid's costs over RW3's activities by model volume, and the backfill by HeavyBid's RW3 lines (needs `xlrd`) |
| `ifc_4d5d.py` | Adds the RW3 work schedule, tasks, task times, cost schedule, cost items and AROW property sets to the model |
| `ifc_access.py` | Adds the access-road task (HeavyBid 51106) and assigns the haul-road elements to it |
| `pieces.py` | Cuts the footing, stem, rail and haul road into one piece per work day and writes the 4D page data |
| `page_data.py` | Writes the page data from the model's geometry |
| `ifc_placements.py` | Orders the three wall placements south to north and nests the 29 placement units in them |
| `forms/build_forms.py` | Adds the 58 form panels, their storeys, their set and strip tasks and their property sets |
| `forms/patch_page.py` | Adds the wall forms to the 4D page |
| `forms/meta_check.py`, `ifc_review.py`, `ifc_rw3.py`, `ifc_dup.py` | Checks: the page's data, and the model's spatial tree, elements and property sets |

The inputs are the model `merced_sr99_rw3_v4.ifc`, the P6 export `R99N-2.xml` (of which only the network logic should have been used), the HeavyBid exports `MER99_HCSS_excel.xls` and `MER99_HCSS_SureTrak.CSV`, and the geometry files that the agent made from the model. Those geometry files (`rw3_geom.json`, `haul_geom.json` and the page data) are not in the repository. Each script's first lines give its arguments. `forms/build_forms.py` and `forms/patch_page.py` use paths relative to that session's temporary folder.
