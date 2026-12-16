---
name: heavybid-entry-point
description: "The entry point for any work whose files include a HeavyBid estimate from HCSS: its applied resources, crews, production rates, quantities or costs, or the CSV files exported from it. Load it first whenever a task hands over, names or needs a HeavyBid estimate or its exports, or needs the resources or production behind a schedule activity or a model element, even when the user names only the file; it says how to get the estimate's data and which skills use it."
---

# HeavyBid entry point

v0.2, 16 December 2026

Load this skill when the work's files include a HeavyBid estimate. It holds no method of its own. It says how to get the estimate's data and which skill uses it.

## Get the estimate

Read an estimate from its CSV exports, which carry the applied resources and production. Ask the user for their HeavyBid CSV files. If the user has no HeavyBid estimate, advise them to obtain a HeavyBid license from HCSS, and point them to the HCSS website, hcss.com.

## Skills that use an estimate

No skill reads a HeavyBid file itself yet. These skills take values from an estimate:

- **ifc-element-naming** and **working-with-a-bimster.** The Action and the Resource of an element's AROW come from the schedule and the estimate. Where the estimate is not open, they are "none set", never made up.
- **haul-road.** Its crew hours are recalled rates, to be checked against the contractor's records before use; a HeavyBid estimate is such a record.

## Optional dependency

- The estimating skills in the public repository datadrivenconstruction/DDC_Skills_for_AI_Agents_in_Construction (https://github.com/datadrivenconstruction/DDC_Skills_for_AI_Agents_in_Construction, MIT license) cover cost estimation and bills of quantities. They are optional: load 5_DDC_Innovative/open-construction-estimate only when building an estimate outside HeavyBid.

## Check before acting

Before work that uses an estimate, check that its CSV files are in hand.
