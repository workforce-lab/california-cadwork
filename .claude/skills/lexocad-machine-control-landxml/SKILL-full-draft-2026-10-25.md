---
name: lexocad-machine-control-landxml
description: Writes the four machine-control LandXML 1.2 files for a road modeled in Lexocad (centerline with profile and superelevation, top of finished grade, finished subgrade, existing ground) and checks them against the LandXML 1.2 schema, the load rules a grading machine applies, and a simulated machine. Use when asked for machine-control, grade-control or AMG files, or for LandXML that a dozer, grader or paver can load, from a Lexocad road or corridor model.
---

# Machine-control LandXML 1.2 from a Lexocad road

This is an untested draft. Its scripts mc_01 to mc_11 and mc_common.py are not in this repository, so it cannot be run as it stands. The issue numbers refer to an internal Lexocad pilot report that is not public.

Lexocad has no LandXML exporter, so this skill writes the files itself. Its Python scripts sample the road from Lexocad, fit the centerline with arcs, write the four LandXML 1.2 files, and check them. Every number the checks report can be re-run from the files in the work folder.

## Inputs

1. **The Lexocad model** (`.lxz`). It must hold the road's alignment as one curve element. For the comparison checks it must also hold the road bodies (pavement, shoulders, fill and cut slopes) and the existing-ground TIN.
2. **The road design** (`design.json`). Lexocad holds no profile or superelevation that a script can read (issue 5), so the design comes from this file. It contains:
   - the profile: start elevation, PVI stations and elevations, and vertical curve lengths;
   - the superelevation: the rate rule or a station table, the runoff lengths and the pivot;
   - the section template: lane and shoulder widths and slopes, and the slab thickness;
   - the side slope ratio;
   - the existing ground, as points or as a TIN;
   - the section spacing (default 5 m);
   - the check stations, with their expected elevations.
3. **`surfaces.json`**: the names of the model's elements, for example `{"alignment": "...", "pavement": "...", "left_shoulder": "...", "right_shoulder": "...", "fill_slope": "...", "cut_slope": "...", "ground": "..."}`.
4. **`LandXML-1.2.xsd`**, downloaded once from landxml.org into a local folder. Validation never fetches it from the network.
5. Optional: a vendor LandXML sample, for the comparison step.

## Where each script runs

- **In the Lexocad, headless** (the MCP connector's `run_cad_script_headless`): `mc_01` and `mc_07`. Each opens the model in a new headless document. Never run them in the open Lexocad (issue 17).
- **In Python 3 with numpy and lxml:** every other script.

Every script takes `--work <folder>` for its intermediate files. The scripts that write or read the LandXML files also take `--out <folder>` and `--name <prefix>`. Nothing is hard-coded: `mc_common.py` builds the work paths, the four file names and the LandXML namespace from these arguments.

## Steps, in order

| # | Script and arguments | Runs in | Writes |
|---|---|---|---|
| 1 | `mc_01_sample_and_export.py --model <road.lxz> --surfaces <surfaces.json> --work <work> [--step 0.25]` | Lexocad, headless | `work/spline_025m.json` |
| 2 | `mc_02_fit_alignment.py --work <work> [--tol 0.005]` | Python | `work/alignment_fit.json` |
| 3 | `mc_03_write_landxml.py --work <work> --design <design.json> --out <out> --name <prefix> [--section-step 5]` | Python | the four LandXML files, `work/mc_sections.json`, `work/mc_file_stats.json` |
| 4 | `mc_11_profile_check.py --work <work> --design <design.json> --out <out> --name <prefix>` | Python | `work/check5_profile.json` |
| 5 | `mc_04_validate.py --xsd <LandXML-1.2.xsd> --work <work> --out <out> --name <prefix>` | Python | `work/check9_schema.json` |
| 6 | `mc_05_load_rules.py --work <work> --out <out> --name <prefix>` | Python | `work/check10_load_rules.json` |
| 7 | `mc_06_random_points.py --work <work> [--n 500] [--seed 20261024]` | Python | `work/random_points.json` |
| 8 | `mc_07_lexocad_reference.py --model <road.lxz> --surfaces <surfaces.json> --work <work>` | Lexocad, headless | `work/lexocad_reference.json`, `work/lexocad_ground.json` |
| 9 | `mc_08_guidance.py --work <work> --out <out> --name <prefix>` | Python | `work/check11_12.json`, `out/check11_machine_guidance_points.csv` |
| 10 | Optional: `mc_09_images.py --work <work> --out <out> --name <prefix>`, and `mc_10_compare.py --sample <vendor.xml> --work <work> --out <out> --name <prefix>` | Python | two images of the finished grade, and `work/check13_compare.json` |

What each step does:

1. **Sample the alignment** every 0.25 m: station, x, y, unit tangent, curvature and the curve's parameter. It also writes a table from the parameter to the station, because the curve's parameter is not its length (issue 12).
2. **Fit the centerline** with tangent-continuous circular arcs (biarcs), within the tolerance, and with a heading error under 1e-4 rad. A machine reads lines, arcs and spirals. LandXML has no Bezier or spline element that a machine loads, and IFC 4.3 has no such segment either.
3. **Write the files:**
   - `<prefix>_ALG.xml`: the fitted centerline, the profile (PVI and ParaCurve) and the superelevation;
   - `<prefix>_TFG.xml`: the top of finished grade, out to the catch lines;
   - `<prefix>_FSG.xml`: the finished subgrade;
   - `<prefix>_ETM.xml`: the existing ground.

   Each file carries `Units/Metric` with all its required attributes, and its points in N E Z order. Each surface is a full TIN with one boundary, and the crown, edges of pavement, shoulder edges and catch lines are triangle edges. The section spacing is the design's (5 m by default).
4. **Check the profile** as written in `_ALG` at the design's check stations.
5. **Validate** the four files against the LandXML 1.2 schema, with lxml, with network access and entity resolution turned off.
6. **Apply the load rules** a machine applies. Each file is under 50 MB. The alignment uses only Line, Curve and Spiral, and is continuous in position and direction. Each surface has its points in N E Z order, at least one triangle above the smallest-area limit, no vertical faces, no overlaps or gaps, and one boundary. Surface names are unique.
7. **Draw random positions**, uniform over the `_TFG` area, each sorted into pavement, shoulder or slope.
8. **Read the model's reference.** It reads the model's own triangulated bodies and its existing-ground TIN, and projects each random position onto the alignment (`Topo.EdgeTool.projectPointOnEdge`). It reads the ground TIN with `PolygonMesh.getMesh()` (issue 16).
9. **Simulate the machine.** At each random position it reads the design elevation, station and offset from the files, and compares them with the model. It also checks the tie-in of `_TFG` to `_ETM` along the catch lines, every 0.25 m.
10. **Optional:** two pictures of `_TFG` on a curve, and a comparison with a vendor file. The vendor file is read as data only.

## Outputs

- `out/<prefix>_ALG.xml`, `_TFG.xml`, `_FSG.xml` and `_ETM.xml`. The names follow the North Carolina DOT convention.
- `out/check11_machine_guidance_points.csv`: one row per random position.
- `work/check5_profile.json`, `check9_schema.json`, `check10_load_rules.json` and `check11_12.json` (and `check13_compare.json` if step 10 ran). Report each check against its target from these files.

## Checks and their targets

| Check | Target |
|---|---|
| Schema | 0 errors in all four files |
| Load rules | every rule in step 6 met |
| Alignment fit against the Lexocad curve | within 5 mm, heading error under 1e-4 rad |
| Profile at the check stations | to the millimetre (rounding only) |
| Design elevation at the random positions | 3 mm on the pavement and shoulders, 10 mm on the slopes |
| Station and offset | 5 mm |
| Tie-in of `_TFG` to `_ETM` along the catch lines | 10 mm |

## Lexocad issues met, and their workarounds

- **Issue 6.** The headless Lexocad cannot export IFC or import OBJ, and its OBJ export also fails. The skill needs no Lexocad export, because it writes the LandXML itself. Run any OBJ or IFC export in the open Lexocad.
- **Issue 15.** `OBJ_Exporter.setHeader` writes its text with no "#" and no line break, so the first line runs into "mtllib". If you export an OBJ, leave the header empty.
- **Issue 16.** `PolygonMesh.getPoints()` and `getPolygons()` return empty lists, and `Topo.ShapeTool.triangulationToMesh()` returns no points for the ground TIN. Read a TIN with `PolygonMesh.getMesh()`, then `getPoints(v)` and `getModel(v)`.
- **Issue 17.** In the open Lexocad, `Application.newDocument()` replaces the open model without asking, and after `closeDocument()` Lexocad can be left with no document. Open, create and close documents only in the headless Lexocad, as `mc_01` and `mc_07` do.
- **Slope sampling.** The files follow the design at the section spacing (5 m). If the model's slope bodies were built from coarser sections, the slope comparison misses its 10 mm target, because on a tight curve the model's straight chords sit off the design. On the test road, with 10 m sections, the miss was 25.2 mm, and within 1 m of the model's sections the two agreed to 4.9 mm. Compare against a model built at the same spacing, or rebuild the slope bodies every 5 m. A miss of that kind comes from the model, not from the files.

## Notes

- How many arcs the centerline needs depends on its shape. A Bezier spline needs many (192 on the test road). A road designed in a road design tool, such as cadwork 2dr, has a few lines, arcs and spirals.
- The coordinates are the model's local coordinates. No datum or site calibration is written; those are outside LandXML.
- Not checked: loading the files into machine-control office software or onto a machine.
