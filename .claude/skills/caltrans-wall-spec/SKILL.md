---
name: caltrans-wall-spec
description: "Design, rebuild and check job-built wall forms (falsework) for a Caltrans retaining wall stem placement: the spec with its sources (ACI 347R-14 pressure, APA Plyform, NDS timber, Caltrans Falsework Manual), the command that rebuilds a design's IFC, structural check, figures and design note, the placing-rate check, and how the forms go into the wall's IFC storeys by face and placement. Use it whenever the user mentions wall forms, formwork or falsework for a wall; plywood, studs, walers, form ties, strongbacks or kickers; concrete pressure, placing rate, concrete temperature or mix on a form; or rebuilding, changing or splitting a wall-form design in an IFC model, even if they say only 'the wall design'."
---

# Caltrans wall spec

v1.4, 31 December 2026

Call a placing of concrete a placement. Section 51-1.03D of the 2026 Caltrans Standard Specifications is titled "Placing Concrete" and says "Place and consolidate concrete". Write placement in prose and in code: the project keys are `H_placement_max`, `wind_placement` and `placement_storey`. A project file written before v1.3 with `H_placement_max` or `wind_placement` must have those keys renamed.

Wall forms hold the fresh concrete of a retaining wall stem until it can stand. Forms drawn without their loads, or a pressure quoted without its source, give the user a model and numbers that nobody can check, and a tall form that fails does so with people beside it. This skill holds the spec for job-built wall forms on a Caltrans retaining wall, each rule with its source, the scripts that build a design of the forms for one placement of a wall in an IFC model, and which face, placement and zone of the wall's IFC spatial structure each form element goes in.

The skill holds the method. The specifics of one wall stay in the output's folder in `records/` at the root of the repository: its project file, `project.json`, and its design note, `README.md`. The project file names the source model and the output IFC, the elements of the wall, where the placement sits, the design values and the labels; `scripts/project.py` lists its keys. The root `README.md` says which designs the repository holds, and records the storeys and counts of the walls whose forms were placed. Read a design note for a number. This skill does not repeat it. Keep the specifics of a wall in its project file, not in the scripts, so that the scripts serve any wall.

## Rebuild a design

1. Work in a clone of the repository, on a new branch (AGENTS.md).
2. From the root of the repository, run this with a Python that has numpy, scipy and matplotlib, giving the project file of the design:

   ```
   python -I .claude/skills/caltrans-wall-spec/scripts/rebuild.py --project FOLDER/project.json
   ```

3. Read the summary it prints. A good run ends with "every check passes" and exit code 0. It reports the number of components, the clashing pairs, any element inside the concrete, the design pressure and the largest demand/capacity ratio with its check.
4. Look at what changed with `git status` and `git diff --stat`. The command rewrites four files and nothing else: the output IFC of the project file, and in the output folder `README.md` and the two figures the project file names.

The run takes about half a minute. `--no-figures` skips the two figures. `--work DIR` keeps the intermediate files in DIR, so the next run skips the reading of the source model. `--verbose` shows the output of every step.

With unchanged inputs the IFC comes out byte for byte the same, because each GlobalId is derived from the component's place in the build. So a diff in the IFC always means a change in the design.

The scripts read the source model as text and never write it. That keeps the rule of AGENTS.md: an `*.ifc` file of this repository is not saved through an IFC library.

## Answer a question about placing the concrete

The pressure on the forms depends on how fast the concrete rises, how warm it is and what is in the mix. The forms are good for their design pressure and no more, so "can we place it faster" and "can we use this mix" are questions about pressure. Answer them with the script, not from memory:

```
python -I .claude/skills/caltrans-wall-spec/scripts/placing_rate.py --project FOLDER/project.json --temp 25 --cc 1.4 --rate 1.5
```

It prints the pressure by ACI 347R-14, whether it stays within the design pressure, and the fastest rate that does. Without a project file, give `--height`. `--help` explains the chemistry coefficient Cc. Self-consolidating concrete and concrete pumped from the base put the full liquid head on the form, about 23.6 kPa for each metre of placement height, so job-built forms of this kind do not apply to them. Say so whenever the question comes near it.

The default placing values, `TYPICAL` in `scripts/design.py`, are the values of one worked design, not values from a standard; the root `README.md` names the design and gives the values. A project file overrides them. For a project, look up the mix, the temperature and the placing rate, put them in its project file, and recalculate the pressure with `placing_rate.py`.

## The spec

| Part | Spec | Sized by |
|---|---|---|
| Design pressure | the pressure of fresh concrete on each face; liquid head down to the depth where it reaches the design pressure | ACI 347R-14 for a wall more than 4.2 m tall, from the mix (Cc, Cw), the concrete temperature and the placing rate |
| Placement | one placement of the stem: whole plywood sheets along the wall and up the form, for the tallest placement of the wall | the model |
| Sheathing | Plyform Class I, face grain across the studs | rolling shear between studs |
| Studs | dimension lumber at a close spacing | the span of the sheathing |
| Walers | doubled, a gap between the two members for the tie | shear |
| Form ties | threaded rod system through both faces, rated at a safety factor of 2, with square plate washers | the pressure on the tributary area of a tie |
| Strongbacks | doubled, on spacer blocks, with a gap for the kicker heads | wind on the form above the upper kicker |
| Kickers | timbers on both faces at two heads, two bolts at each head; upper kickers laced at mid-length in both directions | wind from either side; a kicker works in compression only, so each face has its own set |
| Kicker pads | timber set square to the kicker, two stakes behind | soil bearing, an assumption to verify on site |
| Hold-downs | rod from the bottom waler to an anchor in the footing, on each face | fresh concrete lifts the battered back form; a kicker that pushes also lifts |
| Lumber | Douglas Fir-Larch No. 2 | |

The sizes, spacings, ratings and assumptions of a design are in `design` of its project file, and its design note gives them with the check. When the project file and a design note differ, rebuild: the note is written from the project file.

## The rules behind the spec, and their sources

"Read" means the document was opened on 30 November 2026. "Recalled" means the value was not read from its source that day. Confirm a recalled value at its source before anyone relies on it, and keep calling it recalled until then. Open a source before naming it as the rule, because a value recalled from memory can carry the label of a rule that the current source no longer holds.

- Pressure of fresh concrete on a wall: ACI 347R-14, Table 4.2.2.1b and eq. 4.2.2.1b(c), with the coefficients Cc and Cw of Tables 4.2.2.1a(b) and (c). The limits: slump of 175 mm or less, internal vibration no deeper than 1.2 m. Read.
- Bracing of a wall form: wind not less than 0.72 kPa, and not less than 1.5 kN per metre of wall at the top of the form: ACI 347R-14, 4.2.3.1 and 4.2.3.3. Read. A design wind above that minimum is an assumption of the project.
- Safety factor 2.0 for form ties, and for anchors that carry form weight, concrete pressure and wind: ACI 347R-14, Table 4.4. Read.
- Plyform Class I section properties and stresses, and the equations for bending, rolling shear and deflection: APA Form V345. Read.
- Timber: Caltrans bases falsework timber on the NDS, with a load duration factor of 1.25 for a load of about 7 days, shear by NDS 3.4.3, and posts by NDS 3.6 and 3.7: Caltrans Falsework Manual, chapter 5, sections 5-2.03 to 5-2.05, which names Standard Specifications 48-2.02B(3)(b). Read. The NDS 2018 design values in `design.py` are recalled.
- A second, stricter check uses the fixed timber stresses of earlier Caltrans falsework specifications (bending 1,500 or 1,800 psi, shear 140 psi, compression perpendicular to grain 450 psi). Recalled. They are not today's requirement: present them as a cross-check and never as the Caltrans rule.
- Caltrans defines falsework as the temporary structures that support the permanent structure (Falsework Manual, 1-1.01, read); wall forms hold the fresh concrete instead. When the user calls the forms falsework, use that word, and say "wall forms" once so that both are understood.

## Change the design

1. Change the values in `design` of the project file: the placing conditions (`T_c`, `R`, `Cc`), the design pressure (`p_design`), the member sizes (`stud`, `waler`, `sb`, `kicker`, `pad`), the spacings, the sheets of the placement (`sheets_along`, `sheet_rows`, `back_sheet_rows`), the tie rows through both faces (`tie_rows`), the tie rating (`tie_swl`), the wind and the soil bearing (`q_soil`). With `"design_units": "in"`, the lengths listed in `IN_KEYS` of `scripts/design.py` are in inches.
2. The counts of studs, walers, ties, strongbacks, cleats and hold-downs follow from the unit and the spacings, and the splices from the stock length (`stock_len_ft`). The labels of the figures in `figures_text` of the project file are written for the design, so correct the ones that name a changed size or spacing.
3. Run `rebuild.py` after every change of geometry, because `check.py` finds clashes that the drawing does not show, such as a tie running a few millimetres into a waler. It stops with a message when the design pressure is below what ACI 347R-14 gives for the placing conditions, and it ends with exit code 1 when a ratio passes 1.00, when two components clash or when a component reaches into the concrete.
4. Look at the section figure before reporting. The checks do not see a label that covers another, or a kicker that lands in the wrong place.
5. Correct the line about the design in the root `README.md` when its numbers change. The design note rewrites itself.

## Another wall, or another placement

The scripts build one placement on a straight stretch of wall. For another wall, write a project file for it in a new folder at the root, from the keys in `scripts/project.py`, and say what has to be adapted instead of promising the same result. The method assumes:

- A stem, a footing and an excavated ground, each one element of the source model, named by entity number in `elements`. Entity numbers change when a file is rebuilt, so check each with `grep -n '^#NUMBER=' FILE.ifc` first.
- A unit that starts at `origin` in `site`, on the exposed face at the top of footing, on a straight stretch of wall with one footing level, along `direction`. `forms.py` prints the straightness of the stretch as "frame resid".
- A section with a vertical exposed face, a battered back face and a corbel over a 45 degree chamfer, which `Site` in `forms.py` measures from the stem's mesh.
- Ground with a bench in front and a cut slope behind, on which `geometry()` in `design.py` sets the feet of the kickers at the offsets in `site`.

A shorter placement of the same wall takes the same spacings with fewer rows, because the check is made for the tallest placement.

## IFC spatial structure of the forms

The forms are elements of the wall they hold, so they sit in the wall's Work area, named as skill ifc-element-naming says (rules 4 and 5): in the wall's own IFC building, with a storey for each face of the wall and a sub-storey of the face for each placement. The two faces go up at different times, so the storeys keep them apart for a schedule or a 4D model. This skill adds only which face an element belongs to and which kickers stand near a lane.

### The structure

In the building that holds the wall:

- A storey "Back face", for the form on the back face of the wall, the heel side.
- A storey "Front face", for the form on the front face, the exposed face.
- Under each face, a sub-storey for each placement, such as "Placement 1". A design of one placement has one.
- In the front face's placement, a zone for the kickers near the lane, named for the place in words, such as "Within 12 ft of the northbound lane" (section below).

Name each form element by its Object, with "Wall form" before it, as rule 7 of skill ifc-element-naming says for an element that is itself a resource: "Wall form stud 2x6", "Wall form kicker". The kind of element is its Object and its IFC class, not a storey: the IFC Type panel turns studs or kickers off by class (skill ifc-layer-structure-type).

### Which face an element belongs to

1. Take each element's world centre: its global placement applied to the centre of its local bounding box. A centre taken from the local box alone puts every element at the same place.
2. Take its offset y from the wall's front face line, y > 0 behind the face.
3. Take the stem mid-line as the mean offset of the form ties, in 2 m bins along the wall.
4. An element behind the mid-line belongs to the back face; in front of it, to the front face.
5. Form ties and top spreaders go with the front face, taken as the form set second, which closes the wall and takes the ties. This is a choice of the method, not a rule from a source; name it in the answer.

### Kickers within 12 ft of a lane

Under Caltrans's Standard Specifications, falsework less than 12 ft from the edge of a traffic lane gets a temporary barrier if the Engineer, Caltrans's resident engineer for the contract, orders it. The skill k-rail gives the source, the barrier that the project may use, and the clear area width that the barrier keeps to falsework. Take the kicker parts whose box comes within 12 ft (3.658 m) of the lane's edge, or onto the lane, by the 8 world corners of each part's box, and put them in the zone. Find the lane by its Name in the model, and name the zone for the lane in words, not by a code. The selection is part by part, so a kicker's foot can be in the zone while some of its lacing is not.

### Steps

Run the scripts from the root of the repository.

1. Export from the model, read only, an index of the form elements: for each element its GlobalId, Name, storey, site, world centre and building.
2. `python -I .claude/skills/caltrans-wall-spec/scripts/split_inner_outer.py INDEX.json FACE.npy SITE OUT.json` writes each element's side: "inner" is the back face, "outer" the front face. FACE.npy is the wall's front face line, rows [x, y, z, top, s], and SITE is the name of the site that holds the wall.
3. In one change that one undo takes back, give the wall's building the two face storeys and their placement sub-storeys, and move the elements to them, looking each up by its GlobalId. Adding an element to a storey moves it out of its old one. Stop if a storey of that name already exists in the wall's building.
4. For the kickers, export the 8 world corners of each kicker part of the front face in the same way, save the lane's surface as an `.npz` of `verts` and `faces`, and run `python -I .claude/skills/caltrans-wall-spec/scripts/kickers_near_lane.py CORNERS.json LANE.npz 12 OUT.json`. Then, in one change, make the zone in the front face's placement and assign those parts to it.
5. Read back the element count of each face's placement and of the zone, and check that the building or storey the forms came from holds none.

Leave the old building or storey of the forms, now empty, in place; deleting it is a separate change.

## What to say with a result

- Give the status in these words or close to them: "This is a preliminary design for teaching. No registered engineer has checked or sealed it, and it is not for construction." Tall wall forms are temporary works that people stand beside, so the user has to know what the design is before using it. This holds for every result on the forms, the IFC spatial structure included.
- Name the assumptions that carry the result: the mix, the temperature and the placing rate; the wind; the soil bearing under the pads; the ground under the kickers.
- Name what is not designed. The list is in the design note under "Not designed here".
- Give the largest ratio with its check, and say when a capacity is an assumption or a supplier's rating and not a material strength.
- For the forms placed in the wall's storeys, name the face each element went to and the choice on ties and top spreaders.
- For the IFC, follow the skills `ifc-layer-structure-type` (storeys and classes, which is how elements are turned off in the viewer) and `origin-point-ifc` (z values come from the model, not from the plans).

## Check before answering

Before handing over a design, check that `rebuild.py` ended with "every check passes", or that the answer says which check failed. Check that the answer carries the status, the assumptions and what is not designed; that each number comes from the design note or from the output of a script, not from memory; that a recalled source is still called recalled; and that `git status` shows the source model unchanged.

Before reporting the forms placed in the wall's storeys, check that the face storeys sit in the wall's building, that the counts of the two faces add up to the form elements, that the building or storey they came from is empty, that the zone holds the parts the script selected, and that every storey and zone is named for its place (skill ifc-element-naming, rule 4).

A list of rules does not check the answer; this step does.

## Sources

1. ACI Committee 347, Guide to Formwork for Concrete, ACI 347R-14, excerpt of ACI University: https://www.concrete.org/Portals/0/Files/PDF/CEU-347R-14.pdf
2. APA, Concrete Forming Design/Construction Guide, Form V345: https://www.apawood.org/guides-tools-training/technical-document-library/technical-guides/concrete-forming-designconstruction-guide/
3. Caltrans, Falsework Manual, chapter 1 (June 2022) and chapter 5 (September 2023): https://dot.ca.gov/programs/engineering-services/manuals/falsework-manual
4. American Wood Council, National Design Specification for Wood Construction, 2018, with its Supplement. Not opened for this skill.
