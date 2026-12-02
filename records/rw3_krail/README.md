# RW3 K-rail

The record of the K-rail at Retaining Wall 3 (RW3) of the MER99 corridor model, northbound SR 99 at ramp 1. The method is in the skill `k-rail`, which holds the former skills `k-rail-ends` and `k-rail-lane-width`.

Status: a preliminary design for teaching. No registered engineer has checked or sealed it, and it is not for construction.

## The ends, 1 December 2026

The ends were built with the skill `k-rail-ends`, now part of `k-rail`, in the open Lexocad document `merced_sr99_rw3_design6.lxz`. Nothing was saved, so no file of this repository holds them. Station s runs along the RW3 face from its south-east end; northbound traffic travels toward higher s.

| End | Faces | Design built | Lexocad |
|---|---|---|---|
| Ramp 1 gore run, s -250 | approaching ramp 1 traffic | sections 001-015 moved onto a 20:1 taper, 0 to 15 ft (4.57 m) away from lane G38-01 over 91.4 m; fill pad to the lane grade under it, 92 m³, not designed | transaction 95 |
| NB shoulder run, s 415 | departing NB traffic | sections 68-71 straight on, about 22 m past the wall end | transaction 97 |
| NB shoulder run, s 2.5 | approaching NB traffic | 20:1 taper onto the 1950 NB bridge shoulder to 3.35 m over 67 m (T01-T11), two parallel sections (P01, P02), ABSORB-M TL-3 envelope 7.22 x 0.61 x 1.07 m | transactions 104 and 112 |
| 1950 NB bridge deck edge | (edge of the taper's room) | simplified edge barrier, IfcRailing, 0.30 x 0.80 m, one solid of 140 points | transaction 110 |
| Ramp 1 gore run, s 323 | departing ramp traffic and the haul road entrance | not designed | none |

- The author chose the 20:1 taper for RW3: "we need a 20:1 taper probably of krail".
- On the edge barrier of the bridge, the author said: "you can also just use a simplified barrier for edge of roadway bridge ... in the lowest weight MB possible".
- The ground beside ramp 1 falls away by 0.2 to 0.35 m, so the gore taper stands on a pad to the lane grade.
- On the NB approach the bridge deck edge left room for 3.35 m, not 15 ft, so the crash cushion stayed (step 4 of the skill). An agent first took the bridge shoulder, "road bank left", for a raised strip; it is level with the lanes, and the author asked: "shouldnt the krail taper over to the bridge shoulder?"
- Not designed: the pad, the stakes or deck anchors on the bridge, the real 1950 bridge rail, the clear width to the lanes on the bridge, the gore departure end, and the front kickers within 12 ft of lane G38-01 from s 373 to 417, which the gore run does not reach.

## The contract plans

The 2009 MER99 contract plans, `Contract_Plans_Merced_Rte_99.pdf` at the root of this repository, use ARRAY "TS14" at the begin of Temporary Railing (Type K), with "TAPER 6:1" (sheet 108, TH-12) and "TAPER 10:1" (sheet 98, TH-2). Sheet 71 calls R1 the "NB ON-RAMP".

## Lane width, 1 December 2026

The lane width of northbound SR 99 was checked with the skill `k-rail-lane-width`, now part of `k-rail`, for two lanes between the 67 sections "K-rail NB shoulder RW3, Temporary Railing (Type K)" and the RW6/7 K-rail "barrier type K" #300068. In `merced_sr99_lexo_ifc43_preliminary_r2.ifc`, "barrier type K" is one element with many mapped sections, so it was the other side, not a line coloured by section. Station s runs along the RW3 face from its south-east end.

| Sections | s (m) | Clear width | Lane width | Tier |
|---|---|---|---|---|
| 1 to 41 | 5 to 253 | 24.6 ft or more | 12.3 ft or more | 1, green |
| 42 to 58 | 259 to 357 | 22.0 to 23.6 ft | 11.0 to 11.8 ft | 2, orange |
| 59 to 67 | 363 to 412 | 21.0 to 21.7 ft | 10.5 to 10.85 ft | 3, yellow |

No section is in tier 4, red. The author's conclusion: "i see we never are in the red: then we are fine". Sections 59 to 67 still need the committee concurrence of tier 3. Lexocad transactions 77 to 80 coloured them; the model was not saved.
