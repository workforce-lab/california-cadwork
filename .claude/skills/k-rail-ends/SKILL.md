---
name: k-rail-ends
description: "How to design and model the ends of a run of K-rail, Temporary Railing (Type K) or another temporary barrier: the approach end, which faces oncoming traffic, by a taper to 15 ft from the lane or by a crash cushion, and the departure end by a 60 ft departure zone, with the Caltrans source and page for each rule, the MASH status of Type K and of crash cushions, and how to build the ends in an IFC model. It also says what a bridge barrier is, which deck edges take one, why a run of temporary barrier can stand on a bridge deck, and where the rule for a bridge barrier's ends is to be read. Use this skill whenever the user says K-rail end, barrier end, end treatment, approach end, departure end or trailing end, taper, flare, kicked K-rail, kicked krail, crash cushion, crash cussion, attenuator, sand barrels, TS14, ABSORB-M or SLED, or bridge barrier, bridge rail or bridge railing; whenever a run of temporary barrier is laid, cut short or moved, or a barrier is put on a bridge; and whenever an agent checks a barrier in a model for safety. Use it even when the user names only one end, or says only that the model should be safe."
---

# K-rail ends

v0.3, 2 December 2026

A run of K-rail protects the work only between its ends. Its approach end, the end that faces oncoming traffic, is a blunt concrete end that a car can hit head on, so Caltrans requires the approach end to be tapered away from traffic or shielded by a crash cushion. A model that stops a run of K-rail with a bare end hands students an unsafe design. This skill gives the rules for both ends, each with its source and page, and how to build them in a model. It also says what a bridge barrier is and which deck edges take one, because K-rail on a bridge and the bridge's own barrier are different things, and an agent that mixed them up put the wrong barrier on a bridge. For K-rail itself, its dimensions and how it is modelled, see skill k-rail. For the lane width beside it, see skill k-rail-lane-width.

The skill holds the method. The record of the ends built in a project stays at the root of the repository, in the project's folder.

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

   Source 4, B.6(3), Table A, page 89, gives the same rates, with 20:1 over 60 mph. 20:1 serves any posted speed up to 65 mph.
2. Where the 15 ft offset cannot be met, place the first section at the approach end parallel to the road and install an authorized temporary crash cushion at the approach end. The approach zone is then at least 60 ft (45 mph or less) or 100 ft (over 45 mph).
3. A taper that stops short of 15 ft, for want of room, still needs the crash cushion of step 2. Put at least 20 ft of barrier in a straight line with the crash cushion, parallel to the edge of the traveled way, staked with 4 stakes per K-rail section (source 4, B.6(4), page 90).
4. Keep the space behind the K-rail clear, because K-rail moves when hit (skill k-rail, source 3 there). Keep about 2 ft between the K-rail and a drop-off, such as a bridge deck edge; with less, attach the K-rail to the deck (skill k-rail).
5. Put the K-rail on a level, firm base. Where the ground beside the lane falls away, build a pad to the lane grade under the taper. No source read for this skill gives the cross slope K-rail may stand on; the pad is the agent's choice and is marked "not designed".
6. A sloping terminal panel is not an end treatment: "The sloping terminal panel is no longer an acceptable end-treatment" (source 2, Appendix A, page 9).

## The departure end

- Place a departure zone at least 60 ft long beyond the end of the work area (source 3, 12-3.20C(1), page 172). For K-rail that is 3 sections; laid to whole sections from the last section's end, it is often 4.
- On a two-way road the trailing end also faces traffic and is treated as an approach end: a taper with a crash cushion (source 2, Appendix A, page 10; source 3, 12-4.03C, page 204, for falsework openings, crash cushions at the departing end when less than 6 ft from a lane).
- No source read for this skill gives a rule for the departure end on a one-way road beyond the 60 ft departure zone.

## Type K, MASH and crash cushions

- "Do not install Type K temporary railings on projects advertised after December 31, 2026" (source 3, 12-3.20C(2)(c)(iii), page 174). Bridge Design Memo 13.1 lets projects advertised before January 1, 2027 keep Type K (source 2, page 3). Type K is the only system exempted from MASH TL-3 (source 3, 12-3.20A(4)(a), page 166). So state the advertise date the model assumes; after December 31, 2026 the run needs a MASH temporary barrier.
- Crash cushions, temporary barriers and end treatments on projects advertised on or after January 1, 2027 must be MASH 2016 (Caltrans memo of May 7, 2026, source 5).
- Standard Plan T2, "Temporary Crash Cushion, Sand Filled (Shoulder Installations)", defines array TS14: 14 sand modules, 13,200 lb in all, for 45 mph or more, on shoulders 8 to 15 ft wide, with traffic on one side only; it is tested under NCHRP 350, not MASH (source 1). On a shoulder narrower than 8 ft, T2 Note 6 calls for another approved cushion.
- The Caltrans list "Caltrans Approved MASH Temporary Crash Cushions" (XLSX dated 20261009, source 5) holds ABSORB-M, ABSORB-RZ, ArmorBuffa, Big Sandy, Energite III Modified sand barrels, QUASH, REACT M, SLED, SmartPod and Tau-XR. TAU-II, QuadGuard, Smart Cushion and ABSORB 350 are not on it.
- ABSORB-M, TL-3: Caltrans approval letter of 7 December 2023, for temporary installations (source 7). Vendor sheets give about 21 ft (6.40 m) effective length, 7.22 m from nose plate to transition strap, 24 in (0.61 m) wide and 42 in (1.07 m) high (source 8). Its width equals the K-rail base, so it sits in line with the run on a narrow shoulder. Check these numbers against the Lindsay installation manual before relying on them; it was not read for this skill.
- Model the crash cushion as its envelope, where the authoring tool's library has no crash cushion.

## Bridge barriers

A bridge barrier is not K-rail. It is the permanent barrier of a bridge, a vehicular barrier railing, whose primary function is "to retain and redirect errant vehicles" (source 9, Index 208.10(1)(a), page 200-42). For general use next to traffic, source 9 lists concrete barriers such as Type 836 and Type 842, TL-4 systems that satisfy MASH 2016 (Index 208.10(3)(a), page 200-43).

- Put a bridge barrier on every deck edge that a vehicle can drive off. Where the two directions of a divided highway cross on two decks that stand apart over an open median, each deck takes a bridge barrier on both edges, the median edge included. The author's "the bridge barrier needs to be on all bridges and both sides" means both edges of each deck; an agent that read it as the two outside edges of the bridge left the median edges open.
- Source 9 says that a bridge median 36 ft wide or less on a multilane divided highway should be decked (Index 208.3, page 200-41). An open median narrower than that, on an existing bridge, is a condition to model, not a design to copy.
- Where the bridge's own barrier is not in the model, add a generic, permanent barrier as a simplified envelope along the deck edge, as light as possible: the author's words are "a simplified barrier for edge of roadway bridge to represent in the lowest weight MB possible". Name it as simplified and not a detail of the bridge, and put it in the spatial structure of its bridge, such as a storey of the bridge's building.
- A temporary barrier on a bridge deck is not the bridge barrier. A run of K-rail stands on a bridge deck when its work area begins at or near the bridge end, because its approach end needs its taper, its parallel length and its crash cushion upstream of the work area. It stands inboard of the bridge barrier, about 2 ft from the deck edge or the edge barrier (step 4 of the approach end). When the author asks why temporary barrier stands on a bridge, name the work area it protects and the rule that puts its approach end there.
- The ends of a bridge barrier need a treatment of their own. No source read for this skill gives the rule. A web search on 2 December 2026 showed that source 4 treats the ends of bridge railings under structure approaches. Read that part before designing the end of a bridge barrier, and add the rule here with its page.

## Steps

1. Find every run of temporary barrier and its two ends. For each end, say what it faces: approaching traffic, departing traffic, or construction traffic only, such as a haul road. The direction of travel comes from the plans.
2. Measure, from the model, the end's offset from the lane edge and the room beyond it: the lane, the shoulder, a drop-off or deck edge, walls, forms, kickers and haul roads. Measure the ground across the taper, not only under the line, because a taper moves the K-rail off the lane's grade.
3. Take the posted speed and the advertise date from the record, or ask the author.
4. Approach end: taper to 15 ft at the rate for the speed. Where the room ends first, taper as far as the room allows, then run at least 20 ft straight and parallel, and put the crash cushion at the end. Departure end: 60 ft departure zone.
5. Build each end as one change that one undo takes back. Move existing sections and keep their GlobalIds; add sections as copies of a neighbouring section, so that they keep its stakes and property sets. A section's placement has its origin at the start of its base centre line, its z axis along the chord and its x axis across, horizontal.
6. Model the crash cushion as an IfcImpactProtectionDevice with the predefined type CRASHCUSHION and a box of its envelope, named with the product, its MASH status and its envelope. Model a pad as an IfcEarthworksFill named "not designed".
7. Read back every changed section and check: the joints between sections (about 51 mm), the clearance from the base to the lane edge, to a drop-off or edge barrier (2 ft), to kicker feet and to the haul road, and any element whose top lies above the K-rail base.
8. Report what each end faces, the rule applied with its source and page, the changes made, what was read back, and what is not designed. Do not save the model unless the author says so.

## Check before answering

Before reporting an end, check that each end names what it faces, that each rule names its source and page, that an approach end short of 15 ft has a crash cushion, that the departure zone is at least 60 ft, that the MASH status and the advertise date are stated, and that every new or moved section was read back from the model. Before reporting the barriers on a bridge, check that each deck edge a vehicle can drive off has a permanent bridge barrier, and that no temporary barrier is reported as one.

## Sources

1. Caltrans. Standard Plans, 2024 edition, sheets T1A, T1A1, T1B, T2, T3A, T3B, T5 and Revised Standard Plan RSP T3G2. Read on 1 December 2026. https://dot.ca.gov/-/media/dot-media/programs/design/documents/2024-standard-plans-locked-a11y.pdf
2. Caltrans. Bridge Design Memo 13.1, Temporary Barrier Systems, December 2025, with Appendix A, Memo to Designers 14-19, April 1990. Read on 1 December 2026. https://dot.ca.gov/-/media/dot-media/programs/engineering/documents/bridgedesignmemos/13/202512bdm1301-a11y.pdf
3. Caltrans. Standard Specifications, 2025 edition, sections 12-3.20 and 12-4.03C. Read on 1 December 2026. https://dot.ca.gov/-/media/dot-media/programs/design/documents/2025_stdspecs.pdf
4. Caltrans. Traffic Safety Systems Manual, April 2025, Appendix B. Read on 1 December 2026. https://dot.ca.gov/-/media/dot-media/programs/safety-programs/documents/safety-devices/20250404-tssm-a11y.pdf. The PDF is 13.2 MB, and WebFetch refuses a file over 10 MB, so download it with curl and extract its text with pdftotext. On Windows, pdftotext cannot open a path over 260 characters; copy the file to a short path first.
5. Caltrans. MASH implementation memos of 23 December 2016 and 7 May 2026, and the list "Caltrans Approved MASH Temporary Crash Cushions" (XLSX, 20261009), on the Caltrans MASH page. Read on 1 December 2026.
6. Caltrans. California Manual on Uniform Traffic Control Devices, 2014 edition, Revision 8, sections 6F.85 and 6F.86; 2026 edition, sections 6M.02 and 6M.05. Read on 1 December 2026.
7. Caltrans. ABSORB-M approval letter, 7 December 2023. https://dot.ca.gov/-/media/dot-media/programs/safety-programs/documents/mash/ABSORB-M-Approval-Letter-12-07-2023-a11y.pdf
8. Lindsay, ABSORB-M product information sheet (https://getbarricades.com/wp-content/uploads/2018/07/absorb-m-product-information-august-2019.pdf), and CSP Pacific, ABSORB-M crash cushion (https://www.csp.co.nz/products/absorbm-crash-cushion), vendor pages, read through a web search on 1 December 2026, not in full.
9. Caltrans. Highway Design Manual, Chapter 200, edition of July 2, 2018 with the changes of March 20, 2020, Index 208.3 and Index 208.10. Read in its text on 2 December 2026. https://dot.ca.gov/-/media/dot-media/programs/design/documents/chp0200-032020.pdf. The current Chapter 200, of September 29, 2023 (chp0200-092923-a11y.pdf), is over 10 MB and was not read; a web search of its manual change transmittal shows that it added MASH 2016 bridge rails and deleted Concrete Barrier Type 80 and Type 80SW.

The facts of sources 1 to 6 were read by a search agent on 1 December 2026; the page numbers are its reading. Re-read a page before relying on it in a deliverable.
