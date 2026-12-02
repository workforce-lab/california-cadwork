---
name: k-rail-ends
description: "How to design and model the ends of a run of K-rail, Temporary Railing (Type K) or another temporary barrier: the approach end, which faces oncoming traffic, by a taper to 15 ft from the lane or by a crash cushion, and the departure end by a 60 ft departure zone, with the Caltrans source and page for each rule, the MASH status of Type K and of crash cushions, and how to build the ends in Lexocad. Use this skill whenever the user says K-rail end, barrier end, end treatment, approach end, departure end or trailing end, taper, flare, kicked K-rail, kicked krail, crash cushion, crash cussion, attenuator, sand barrels, TS14, ABSORB-M or SLED; whenever a run of temporary barrier is laid, cut short or moved; and whenever an agent checks a temporary barrier in a model for safety. Use it even when the user names only one end, or says only that the model should be safe."
---

# K-rail ends

v0.1, 1 December 2026

A run of K-rail protects the work only between its ends. Its approach end, the end that faces oncoming traffic, is a blunt concrete end that a car can hit head on, so Caltrans requires the approach end to be tapered away from traffic or shielded by a crash cushion. A model that stops a run of K-rail with a bare end hands students an unsafe design. This skill gives the rules for both ends, each with its source and page, and the way they were built in the MER99 corridor model. For K-rail itself, its dimensions and how it is modelled, see skill k-rail. For the lane width beside it, see skill k-rail-lane-width.

Every result that uses this skill carries the status of skill caltrans-wall-spec: "This is a preliminary design for teaching. No registered engineer has checked or sealed it, and it is not for construction."

## Terms

- The author's "kicked krail" is, in Caltrans terms, a **taper**: the Standard Specifications say "taper" and "tapered offset" (source 3, section 12-3.20C(1)); the Traffic Safety Systems Manual says "flare/taper/skew" and "flare rate" (source 4, B.6(3)); the 2014 California MUTCD says "flaring" (source 6, section 6F.85).
- The **approach end** faces oncoming traffic; the **departure end**, or trailing end, faces departing traffic (source 4, B.2; Revised Standard Plan RSP T3G2, source 1).
- The **approach zone**, the **work area** and the **departure zone** make up the length of the run (source 3, 12-3.20C(1), p. 169).
- "Buried end" is a guardrail term (source 4, p. 30); it is not a K-rail end.

## The approach end

Source 3, section 12-3.20C(1), page 172, unless another source is named.

1. Offset the approach end at least 15 ft from the edge of the open lane, by a taper toward the lane at the rate for the posted speed through the work zone:

| Posted speed | Taper rate | Taper to 15 ft |
|---|---|---|
| 0 to 45 mph | 10:1 | 150 ft (45.7 m) |
| 46 to 60 mph | 15:1 | 225 ft (68.6 m) |
| 61 to 65 mph | 20:1 | 300 ft (91.4 m), 15 sections |

   Source 4, B.6(3), Table A, page 89, gives the same rates, with 20:1 over 60 mph. 20:1 serves any posted speed up to 65 mph; the author chose it for RW3: "we need a 20:1 taper probably of krail".
2. Where the 15 ft offset cannot be met, place the first section at the approach end parallel to the road and install an authorized temporary crash cushion at the approach end. The approach zone is then at least 60 ft (45 mph or less) or 100 ft (over 45 mph).
3. A taper that stops short of 15 ft, for want of room, still needs the crash cushion of step 2. Put at least 20 ft of barrier in a straight line with the crash cushion, parallel to the edge of the traveled way, staked with 4 stakes per K-rail section (source 4, B.6(4), page 90).
4. Keep the space behind the K-rail clear, because K-rail moves when hit (skill k-rail, source 3 there). Keep about 2 ft between the K-rail and a drop-off, such as a bridge deck edge; with less, attach the K-rail to the deck (skill k-rail).
5. Put the K-rail on a level, firm base. Where the ground beside the lane falls away, as it did by 0.2 to 0.35 m beside ramp 1, build a pad to the lane grade under the taper. No source read for this skill gives the cross slope K-rail may stand on; the pad is the agent's choice and is marked "not designed".
6. A sloping terminal panel is not an end treatment: "The sloping terminal panel is no longer an acceptable end-treatment" (source 2, Appendix A, page 9).

## The departure end

- Place a departure zone at least 60 ft long beyond the end of the work area (source 3, 12-3.20C(1), page 172). For K-rail that is 3 sections; laid to whole sections from the last section's end, it is often 4.
- On a two-way road the trailing end also faces traffic and is treated as an approach end: a taper with a crash cushion (source 2, Appendix A, page 10; source 3, 12-4.03C, page 204, for falsework openings, crash cushions at the departing end when less than 6 ft from a lane).
- No source read for this skill gives a rule for the departure end on a one-way road beyond the 60 ft departure zone.

## Type K, MASH and crash cushions

- "Do not install Type K temporary railings on projects advertised after December 31, 2026" (source 3, 12-3.20C(2)(c)(iii), page 174). Bridge Design Memo 13.1 lets projects advertised before January 1, 2027 keep Type K (source 2, page 3). Type K is the only system exempted from MASH TL-3 (source 3, 12-3.20A(4)(a), page 166). So state the advertise date the model assumes; after December 31, 2026 the run needs a MASH temporary barrier.
- Crash cushions, temporary barriers and end treatments on projects advertised on or after January 1, 2027 must be MASH 2016 (Caltrans memo of May 7, 2026, source 5).
- Standard Plan T2, "Temporary Crash Cushion, Sand Filled (Shoulder Installations)", defines array TS14: 14 sand modules, 13,200 lb in all, for 45 mph or more, on shoulders 8 to 15 ft wide, with traffic on one side only; it is tested under NCHRP 350, not MASH (source 1). On a shoulder narrower than 8 ft, T2 Note 6 calls for another approved cushion. The 2009 MER99 contract plans, `Contract_Plans_Merced_Rte_99.pdf` in this repository, use ARRAY "TS14" at the begin of Temporary Railing (Type K), with "TAPER 6:1" (sheet 108, TH-12) and "TAPER 10:1" (sheet 98, TH-2).
- The Caltrans list "Caltrans Approved MASH Temporary Crash Cushions" (XLSX dated 20261009, source 5) holds ABSORB-M, ABSORB-RZ, ArmorBuffa, Big Sandy, Energite III Modified sand barrels, QUASH, REACT M, SLED, SmartPod and Tau-XR. TAU-II, QuadGuard, Smart Cushion and ABSORB 350 are not on it.
- ABSORB-M, TL-3: Caltrans approval letter of 7 December 2023, for temporary installations (source 7). Vendor sheets give about 21 ft (6.40 m) effective length, 7.22 m from nose plate to transition strap, 24 in (0.61 m) wide and 42 in (1.07 m) high (source 8). Its width equals the K-rail base, so it sits in line with the run on a narrow shoulder. Check these numbers against the Lindsay installation manual before relying on them; it was not read for this skill.
- Lexocad 31's road library, `BuildingBlocks/12` in the Lexocad install folder, has no crash cushion (checked 1 December 2026). Model the cushion as its envelope.

## Steps

1. Find every run of temporary barrier and its two ends. For each end, say what it faces: approaching traffic, departing traffic, or construction traffic only, such as a haul road. The direction of travel comes from the plans; for example sheet 71 of the MER99 contract plans calls R1 the "NB ON-RAMP".
2. Measure, from the model, the end's offset from the lane edge and the room beyond it: the lane, the shoulder, a drop-off or deck edge, walls, forms, kickers and haul roads. Measure the ground across the taper, not only under the line, because a taper moves the K-rail off the lane's grade.
3. Take the posted speed and the advertise date from the record, or ask the author.
4. Approach end: taper to 15 ft at the rate for the speed. Where the room ends first, taper as far as the room allows, then run at least 20 ft straight and parallel, and put the crash cushion at the end. Departure end: 60 ft departure zone.
5. Build each end in one run in Lexocad, so that one undo takes it back (skill lexocad-mcp). Move existing sections with `setLocalPlacement` to keep their GlobalIds; add sections with `copy()` of a neighbouring section, so that they keep its stakes and property sets. A section's placement has its origin at the start of its base centre line, its z axis along the chord and its x axis across, horizontal.
6. Model the crash cushion as an `lx.ImpactProtectionDevice` with the predefined type CRASHCUSHION and a box `lx.FacetedBrep` of its envelope, named with the product, its MASH status and its envelope. Model a pad as an `lx.EarthworksFill` named "not designed".
7. Read back every changed section and check: the joints between sections (about 51 mm), the clearance from the base to the lane edge, to a drop-off or edge barrier (2 ft), to kicker feet and to the haul road, and any element whose top lies above the K-rail base.
8. Report what each end faces, the rule applied with its source and page, the transaction numbers, what was read back, and what is not designed. Do not save the model unless the author says so.

## Example: RW3, northbound SR 99 at ramp 1, 1 December 2026

Station s runs along the RW3 face from its south-east end; northbound traffic travels toward higher s. The open document was `merced_sr99_rw3_design6.lxz`; nothing was saved.

| End | Faces | Design built | Lexocad |
|---|---|---|---|
| Ramp 1 gore run, s -250 | approaching ramp 1 traffic | sections 001-015 moved onto a 20:1 taper, 0 to 15 ft (4.57 m) away from lane G38-01 over 91.4 m; fill pad to the lane grade under it, 92 m³, not designed | transaction 95 |
| NB shoulder run, s 415 | departing NB traffic | sections 68-71 straight on, about 22 m past the wall end | transaction 97 |
| NB shoulder run, s 2.5 | approaching NB traffic | 20:1 taper onto the 1950 NB bridge shoulder to 3.35 m over 67 m (T01-T11), two parallel sections (P01, P02), ABSORB-M TL-3 envelope 7.22 x 0.61 x 1.07 m | transactions 104 and 112 |
| 1950 NB bridge deck edge | (edge of the taper's room) | simplified edge barrier, IfcRailing, 0.30 x 0.80 m, one solid of 140 points: "you can also just use a simplified barrier for edge of roadway bridge ... in the lowest weight MB possible" | transaction 110 |
| Ramp 1 gore run, s 323 | departing ramp traffic and the haul road entrance | not designed | none |

- On the NB approach the bridge deck edge left room for 3.35 m, not 15 ft, so the crash cushion stayed (step 4). An agent first took the bridge shoulder, "road bank left", for a raised strip; it is level with the lanes, and the author asked: "shouldnt the krail taper over to the bridge shoulder?"
- Not designed: the pad, the stakes or deck anchors on the bridge, the real 1950 bridge rail, the clear width to the lanes on the bridge, the gore departure end, and the front kickers within 12 ft of lane G38-01 from s 373 to 417, which the gore run does not reach.

## Check before answering

Before reporting an end, check that each end names what it faces, that each rule names its source and page, that an approach end short of 15 ft has a crash cushion, that the departure zone is at least 60 ft, that the MASH status and the advertise date are stated, and that every new or moved section was read back from the model.

## Sources

1. Caltrans. Standard Plans, 2024 edition, sheets T1A, T1A1, T1B, T2, T3A, T3B, T5 and Revised Standard Plan RSP T3G2. Read on 1 December 2026. https://dot.ca.gov/-/media/dot-media/programs/design/documents/2024-standard-plans-locked-a11y.pdf
2. Caltrans. Bridge Design Memo 13.1, Temporary Barrier Systems, December 2025, with Appendix A, Memo to Designers 14-19, April 1990. Read on 1 December 2026. https://dot.ca.gov/-/media/dot-media/programs/engineering/documents/bridgedesignmemos/13/202512bdm1301-a11y.pdf
3. Caltrans. Standard Specifications, 2025 edition, sections 12-3.20 and 12-4.03C. Read on 1 December 2026. https://dot.ca.gov/-/media/dot-media/programs/design/documents/2025_stdspecs.pdf
4. Caltrans. Traffic Safety Systems Manual, April 2025, Appendix B. Read on 1 December 2026. https://dot.ca.gov/-/media/dot-media/programs/safety-programs/documents/safety-devices/20250404-tssm-a11y.pdf
5. Caltrans. MASH implementation memos of 23 December 2016 and 7 May 2026, and the list "Caltrans Approved MASH Temporary Crash Cushions" (XLSX, 20261009), on the Caltrans MASH page. Read on 1 December 2026.
6. Caltrans. California Manual on Uniform Traffic Control Devices, 2014 edition, Revision 8, sections 6F.85 and 6F.86; 2026 edition, sections 6M.02 and 6M.05. Read on 1 December 2026.
7. Caltrans. ABSORB-M approval letter, 7 December 2023. https://dot.ca.gov/-/media/dot-media/programs/safety-programs/documents/mash/ABSORB-M-Approval-Letter-12-07-2023-a11y.pdf
8. Lindsay, ABSORB-M product information sheet (https://getbarricades.com/wp-content/uploads/2018/07/absorb-m-product-information-august-2019.pdf), and CSP Pacific, ABSORB-M crash cushion (https://www.csp.co.nz/products/absorbm-crash-cushion), vendor pages, read through a web search on 1 December 2026, not in full.

The facts of sources 1 to 6 were read by a search agent on 1 December 2026; the page numbers are its reading. Re-read a page before relying on it in a deliverable.
