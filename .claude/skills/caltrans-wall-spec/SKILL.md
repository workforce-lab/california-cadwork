---
name: caltrans-wall-spec
description: "The spec this repository uses for job-built wall forms (the falsework of a retaining wall stem pour) on a Caltrans wall, each rule with its source, and one command that rebuilds the worked design for Retaining Wall 3: the IFC of the forms, the structural check, the figures and the design note. Use this skill whenever the user asks for wall forms, formwork or falsework for a retaining wall; names plywood panels, studs, walers, form ties, strongbacks or kickers; asks to reproduce, rebuild, re-run, change or check the RW3 wall design or the file merced_sr99_lexo_ifc43_rw3_wall_forms.ifc; asks how fast a wall can be poured, what pressure fresh concrete puts on a form, or whether a concrete mix, a temperature or a placing rate is acceptable; or wants the same design on another wall or another pour. Use it even when the user says only 'the wall design' or 'the Caltrans wall spec'."
---

# Caltrans wall spec

v0.1, 30 November 2026

Wall forms hold the fresh concrete of a retaining wall stem until it can stand. Forms drawn without their loads, or a pressure quoted without its source, give the user a model and numbers that nobody can check, and a tall form that fails does so with people beside it. This skill holds the spec for job-built wall forms on a Caltrans retaining wall, each rule with its source, and the scripts that rebuild the worked design for Retaining Wall 3 (RW3) of the MER99 corridor model.

The design note `rw3_wall_forms/README.md` is the record of that design: the wall as the model has it, the components and quantities, the full check, what the check found and what is not designed. Read it for a number. This skill does not repeat it.

## Rebuild the RW3 wall forms

1. Work in a clone of the repository, on a new branch (AGENTS.md).
2. From the root of the repository, run this with a Python that has numpy, scipy and matplotlib:

   ```
   python -I .claude/skills/caltrans-wall-spec/scripts/rebuild.py
   ```

3. Read the summary it prints. A good run ends with "every check passes" and exit code 0. For the inputs of 30 November 2026 it reports 1161 components, 0 clashing pairs, no element inside the concrete, a design pressure of 62 kPa, and a largest demand/capacity ratio of 0.89 (kicker pad, soil bearing).
4. Look at what changed with `git status` and `git diff --stat`. The command rewrites four files and nothing else:
   - `merced_sr99_lexo_ifc43_rw3_wall_forms.ifc`
   - `rw3_wall_forms/README.md`
   - `rw3_wall_forms/rw3_wall_forms_typical_section.png`
   - `rw3_wall_forms/rw3_wall_forms_3d.png`

The run takes about half a minute. `--no-figures` skips the two figures. `--work DIR` keeps the intermediate files in DIR, so the next run skips the reading of the 30 MB corridor file. `--verbose` shows the output of every step.

With unchanged inputs the IFC comes out byte for byte the same, because each GlobalId is derived from the component's place in the build. So a diff in the IFC always means a change in the design.

The scripts read `merced_sr99_lexo_ifc43_preliminary_r2.ifc` as text and never write it. That keeps the rule of AGENTS.md: an `*.ifc` file of this repository is not saved through an IFC library.

## Answer a question about placing the concrete

The pressure on the forms depends on how fast the concrete rises, how warm it is and what is in the mix. The forms are good for 62 kPa and no more, so "can we pour faster" and "can we use this mix" are questions about pressure. Answer them with the script, not from memory:

```
python -I .claude/skills/caltrans-wall-spec/scripts/placing_rate.py --temp 25 --cc 1.4 --rate 1.5
```

It prints the pressure by ACI 347R-14, whether it stays within the design pressure, and the fastest rate that does. `--help` explains the chemistry coefficient Cc. Self-consolidating concrete and concrete pumped from the base put the full liquid head on the form, about 200 kPa at the base of the tallest pour, so these forms do not apply to them. Say so whenever the question comes near it.

## The spec

| Part | Spec | Sized by |
|---|---|---|
| Design pressure | 62 kPa on each face; liquid head for the top 2.63 m of the pour | ACI 347R-14 for a wall more than 4.2 m tall: Cc 1.2, Cw 1.0, concrete at 15 deg C, placed at 1.2 m/h |
| Pour | up to 8.53 m, the tallest stem of RW3 in the model; form 8.53 m high, seven rows of sheets | the model |
| Sheathing | 19 mm (3/4 in) Plyform Class I, sheets of 1.22 by 2.44 m, face grain across the studs | rolling shear between studs |
| Studs | 2x6 at 203 mm (8 in) | the span of the sheathing |
| Walers | two 2x8, 25 mm apart for the tie, at 610 mm (24 in); first row 305 mm above the footing | shear |
| Form ties | threaded rod system at 610 by 610 mm, safe working load 30 kN or more at a safety factor of 2, with 127 mm square plate washers | 23 kN on each tie |
| Strongbacks | two 2x12 at 2.44 m, 140 mm apart on spacer blocks | wind on the 2.44 m of form above the upper kicker |
| Kickers | 6x6 at 2.44 m on both faces, heads 3.05 m and 6.10 m above the footing, two 19 mm bolts at each head. Upper kickers laced at mid-length in both directions with 2x6 | wind of 0.96 kPa from either side; a kicker works in compression only, so each face has its own set |
| Kicker pads | 6x12 set square to the kicker, 1.22 m long under an upper kicker and 0.61 m under a lower one, two 2x4 stakes behind | soil bearing, assumed 72 kPa |
| Hold-downs | rod from the bottom waler to an anchor in the footing, 20 kN or more, at 1.22 m on each face | fresh concrete lifts the battered back form; a kicker that pushes also lifts |
| Lumber | Douglas Fir-Larch No. 2 | |

The inputs behind this table are the dictionary `P` in `scripts/rw3_design.py`. When the two differ, the script is right and this table is to be corrected.

## The rules behind the spec, and their sources

"Read" means the document was opened on 30 November 2026. "Recalled" means the value was not read from its source that day. Confirm a recalled value at its source before anyone relies on it, and keep calling it recalled until then.

- Pressure of fresh concrete on a wall: ACI 347R-14, Table 4.2.2.1b and eq. 4.2.2.1b(c), with the coefficients Cc and Cw of Tables 4.2.2.1a(b) and (c). The limits: slump of 175 mm or less, internal vibration no deeper than 1.2 m. Read.
- Bracing of a wall form: wind not less than 0.72 kPa, and not less than 1.5 kN per metre of wall at the top of the form: ACI 347R-14, 4.2.3.1 and 4.2.3.3. Read. The 0.96 kPa of the spec is an assumption above that minimum.
- Safety factor 2.0 for form ties, and for anchors that carry form weight, concrete pressure and wind: ACI 347R-14, Table 4.4. Read.
- Plyform Class I section properties and stresses, and the equations for bending, rolling shear and deflection: APA Form V345. Read.
- Timber: Caltrans bases falsework timber on the NDS, with a load duration factor of 1.25 for a load of about 7 days, shear by NDS 3.4.3, and posts by NDS 3.6 and 3.7: Caltrans Falsework Manual, chapter 5, sections 5-2.03 to 5-2.05, which names Standard Specifications 48-2.02B(3)(b). Read. The NDS 2018 design values in `rw3_design.py` are recalled.
- A second, stricter check uses the fixed timber stresses of earlier Caltrans falsework specifications (bending 1,500 or 1,800 psi, shear 140 psi, compression perpendicular to grain 450 psi). Recalled. They are not today's requirement: present them as a cross-check and never as the Caltrans rule.
- The user may call the forms falsework. Caltrans defines falsework as the temporary structures that support the permanent structure (Falsework Manual, 1-1.01, read); wall forms hold the fresh concrete instead. Use the user's word, and say "wall forms" once so that both are understood.

## Change the design

1. Change the inputs in `P` of `scripts/rw3_design.py`: the placing conditions (`T_c`, `R`, `Cc`), the design pressure (`p_design`), the member sizes (`stud`, `waler`, `sb`, `kicker`, `pad`), the spacings, the tie rating (`tie_swl`), the wind and the soil bearing (`q_soil`).
2. A change of a spacing, of the sheet size or of a kicker height also needs the counts in `build()` of `scripts/rw3_forms.py`: the rows of walers and ties, the 73 studs, the 24 tie columns and the lengths of the pieces are written out there for the 203 mm and 610 mm modules.
3. Run `rebuild.py`. It stops with a message when the design pressure is below what ACI 347R-14 gives for the placing conditions, and it ends with exit code 1 when a ratio passes 1.00, when two components clash or when a component reaches into the concrete.
4. Look at `rw3_wall_forms/rw3_wall_forms_typical_section.png` before reporting. The checks do not see a label that covers another, or a kicker that lands in the wrong place.
5. Correct the table of this skill and the line about the forms in the root `README.md` when their numbers change. The design note rewrites itself.

## Another wall, or another pour

The scripts build one pour of RW3. They are not a general tool, so say what has to be adapted instead of promising the same result on another wall. They assume:

- The elements #7390 (stem), #8832 (footing) and #384518 (excavated ground) of `merced_sr99_lexo_ifc43_preliminary_r2.ifc`: `IDS` in `rebuild.py` and the constants at the top of `rw3_forms.py`. Entity numbers change when the file is rebuilt, so check each with `grep -n '^#7390=' FILE.ifc` first.
- A unit that starts at the point `O` of `scripts/rw3_geo.py`, on the exposed face at the top of footing, on a straight stretch of wall with one footing level. `rw3_forms.py` prints the straightness of the stretch as "frame resid".
- The section of RW3: a vertical exposed face, a battered back face and a corbel over a 45 degree chamfer, which `Site` in `rw3_forms.py` measures from the stem's mesh.
- Ground with a bench in front and a cut slope behind, on which `geometry()` in `rw3_design.py` sets the feet of the kickers.

A shorter stem of RW3 takes the same spacings with fewer rows, because the check is made for the tallest pour. The table of stem heights by footing step is in the design note.

## What to say with a result

- Give the status in these words or close to them: "This is a preliminary design for teaching. No registered engineer has checked or sealed it, and it is not for construction." Tall wall forms are temporary works that people stand beside, so the user has to know what the design is before using it.
- Name the assumptions that carry the result: the mix, the temperature and the placing rate; the wind; the soil bearing under the pads; the cut slope under the kickers of the fill side.
- Name what is not designed: the stop-ends, the work platform, the form liner, the anchors. The list is in the design note under "Not designed here".
- Give the largest ratio with its check, and say when a capacity is an assumption or a supplier's rating and not a material strength.
- For the IFC, follow the skills `ifc-layer-structure-type` (storeys and classes, which is how elements are turned off in the viewer) and `origin-point-ifc` (z values come from the model, not from the plans).

## How an agent got it wrong

On 30 November 2026 the agent that made this design labelled the fixed timber stresses as the rule of Caltrans Standard Specifications 48-2.02B(3)(b), from memory. Only when it opened the Falsework Manual did it find that Caltrans bases falsework timber on the NDS. The check was right either way, but the label would have sent a reader to a rule that is no longer there. Open the source before naming it.

The same day, the horizontal ties ran 5 mm into the walers of the battered face, because the waler pair had been centred on the face of the concrete and not on the tie. `rw3_check.py` found it; the drawing did not show it. Run the rebuild after every change of geometry.

## Check before answering

Before handing over a result, check that `rebuild.py` ended with "every check passes", or that the answer says which check failed. Check that the answer carries the status, the assumptions and what is not designed; that each number comes from the design note or from the output of a script, not from memory; that a recalled source is still called recalled; and that `git status` shows the corridor file unchanged. A list of rules does not check the answer; this step does.

## Sources

1. ACI Committee 347, Guide to Formwork for Concrete, ACI 347R-14, excerpt of ACI University: https://www.concrete.org/Portals/0/Files/PDF/CEU-347R-14.pdf
2. APA, Concrete Forming Design/Construction Guide, Form V345: https://www.apawood.org/guides-tools-training/technical-document-library/technical-guides/concrete-forming-designconstruction-guide/
3. Caltrans, Falsework Manual, chapter 1 (June 2022) and chapter 5 (September 2023): https://dot.ca.gov/programs/engineering-services/manuals/falsework-manual
4. American Wood Council, National Design Specification for Wood Construction, 2018, with its Supplement. Not opened for this skill.
5. `rw3_wall_forms/README.md` and `Contract_Plans_Merced_Rte_99.pdf` in this repository.
