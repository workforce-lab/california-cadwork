# RW3 K-rail

The record of the K-rail at Retaining Wall 3 (RW3) of the MER99 corridor model, northbound SR 99 at ramp 1. The method is in the skill `k-rail`, which holds the former skills `k-rail-ends` and `k-rail-lane-width`.

Status: a preliminary design for teaching. No registered engineer has checked or sealed it, and it is not for construction.

## The ends, 1 December 2026

The ends were built with the skill `k-rail-ends`, now part of `k-rail`, in design 6, open in Lexocad. They were saved later: the main model holds the two tapers, the parallel sections, the four departure sections, the crash cushion, the edge barrier and the pad. Station s runs along the RW3 face from its south-east end; northbound traffic travels toward higher s.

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
- On the NB approach the bridge deck edge left room for 3.35 m, not 15 ft, so the crash cushion stayed (skill `k-rail`, "The approach end", step 3). The distance that this leaves to the deck edge is in the last section. An agent first took the bridge shoulder, "road bank left", for a raised strip; it is level with the lanes, and the author asked: "shouldnt the krail taper over to the bridge shoulder?"
- Not designed: the pad, the clear area behind the K-rail (last section), the stakes or deck anchors on the bridge, the real 1950 bridge rail, the clear width to the lanes on the bridge, the gore departure end, and the front kickers within 12 ft of lane G38-01 from s 373 to 417, which the gore run does not reach.

## The contract plans

The 2009 MER99 contract plans, `Contract_Plans_Merced_Rte_99.pdf` at the root of this repository, use ARRAY "TS14" at the begin of Temporary Railing (Type K), with "TAPER 6:1" (sheet 108, TH-12) and "TAPER 10:1" (sheet 98, TH-2). Sheet 71 calls R1 the "NB ON-RAMP".

## Lane width, 1 December 2026

The lane width of northbound SR 99 was checked with the skill `k-rail-lane-width`, now part of `k-rail`, for two lanes between the 67 sections "K-rail NB shoulder RW3, Temporary Railing (Type K)" and the RW6/7 K-rail "barrier type K" #300068. In the preliminary model r2, "barrier type K" is one element with many mapped sections, so it was the other side, not a line coloured by section. Station s runs along the RW3 face from its south-east end.

| Sections | s (m) | Clear width | Lane width | Tier |
|---|---|---|---|---|
| 1 to 41 | 5 to 253 | 24.6 ft or more | 12.3 ft or more | 1, green |
| 42 to 58 | 259 to 357 | 22.0 to 23.6 ft | 11.0 to 11.8 ft | 2, orange |
| 59 to 67 | 363 to 412 | 21.0 to 21.7 ft | 10.5 to 10.85 ft | 3, yellow |

No section is in tier 4, red. The author's conclusion: "i see we never are in the red: then we are fine". Sections 59 to 67 still need the committee concurrence of tier 3. Lexocad transactions 77 to 80 coloured them; the model was not saved.

## The clear area behind the K-rail, 31 December 2026

The clear area width is the least distance from the back toe of the K-rail to a drop-off, the top of a slope steeper than 4:1, a deck edge or an object (skill `k-rail`, "Check these two things first"). It was measured in the main model with `clear_area.py` of that skill, without a change to the model.

| Sections | What is behind them | Distance from the back toe | The table asks for |
|---|---|---|---|
| NB shoulder run, 01 to 26 | the RW3 cut, about 8 to 15.6 ft deep, held by shoring that is not designed | 0.7 to 1.7 ft | 3 ft, held in any way |
| NB shoulder run, 30 to 40 and 42 to 50 | a slope of about 1:1 that is 3 to 8 ft deep | 0.3 to 0.7 ft to the top of the slope, 3.4 ft at section 30 | no width for four stakes; 1 ft with two stakes on the traffic side |
| NB shoulder run, 41 and 51 to 66 | a drop of 3 ft or less | 0.3 to 0.6 ft | the same |
| NB bridge, P01, P02 and T05 to T11 | the edge of the bridge deck | 3.1 to 7.6 ft | 3 ft with anchor bolts, 8 ft free-standing |
| NB bridge, T01 to T04 | the edge of the bridge deck | more than 8 ft | the same |

At sections 27, 28, 29 and 67 of the shoulder run, the script found no drop nearer than the table allows. Their base stands 1.1 to 1.8 ft above the ground that was measured, so the edge of a pavement under them is still to be measured.

Clear area not met, not designed:

- Sections 01 to 26 are nearer to the cut than the table allows for K-rail held in any way. Their names say "4 capped stakes". Stakes do not change that: in a Caltrans crash test beside an excavation about 2 ft deep, K-rail with four capped stakes in every other section moved 26 in, and a stake near the edge broke out of the pavement (skill `k-rail`, source 1, pages 37 and 66).
- Sections 30 to 66 are named with four stakes, for which the table gives no width beside a height difference of 8 ft or less. With two stakes on the traffic side, section 30 would meet the table, and sections 31 to 66 would still stand nearer than the 1 ft that it asks for.
- The names of the sections on the bridge also say "4 capped stakes". On a deck, K-rail is held by anchor bolts and not by stakes. P01, P02 and T05 to T11 meet the table only with anchor bolts, and no anchor is designed.
- An edge barrier stands on that deck edge in the model. Its near side is about 1 ft nearer: 2.0 to 2.8 ft from the back toe at P01, P02, T10 and T11. If it counts as a fixed object, these four do not meet the 3 ft of the table with bolts either.
- Not measured: 95 of the 99 sections of the ramp 1 gore run and three of the four departure sections, because the ground of the model does not reach under them.
- The base of the shoulder run stands 0.2 to 2.1 ft above the ground that was measured, so a pavement between them was not measured.
- This record does not state the date on which the project is advertised. K-rail may not be installed on a project advertised after 31 December 2026.

The contract plans are of 2009, so this section compares the model with the table of today and not with the contract. What could meet the table: a line nearer to the lanes, another way of holding it, another barrier, or a smaller drop behind the rail. The engineer of record chooses.
