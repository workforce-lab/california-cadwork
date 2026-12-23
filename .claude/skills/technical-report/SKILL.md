---
name: technical-report
description: "How to develop a technical report, on a piece of construction work or on a research question, and how it differs from a publication, which is a technical report plus validation. Use this skill whenever the user asks for a technical report, a report of the work, a case study write-up, a report on an element, a wall or a phase, or a report to go in a paper's appendix, and before writing, revising or discussing any such report. Use it even when the user says only report, write-up or document the work. It gives the parts of the report after the standard ANSI/NISO Z39.18, what goes in each part, what the work is calculated from, and what stays out."
---

# Technical report

v0.3, 23 December 2026

A technical report presents a piece of work so that a reader can check it and repeat it: the scope, the method, the calculations and the results. The rules here are the author's, given on 8 and 23 December 2026, and the structure is that of the standard.

## A technical report and a publication

A publication is a technical report plus validation. The technical report, the validation analysis and the publication are parts of one product, and the publication is the final one. The skill cife-horseshoe, in the repository workforce-lab/scientist-skills, covers the publication, with its validation of power and generality. No skill covers the validation analysis yet.

- **Report; do not claim findings.** Nothing in a technical report has been validated, so it calls none of its results, records or observations a finding. A publication proposes findings and validates them.
- **Discuss, and say that the discussion is not validated.** The author's view of what the results mean belongs in the discussion. Put it there in place of leaving it out, because the claims of the later publication start there.
- **Keep what others published, what this work shows and what the author makes of it apart.** They go in the literature review, the results or observations, and the discussion. A reader can then tell a record from a view.
- **Name the measurement that would test each view.** It is where the validation analysis starts.

## Who the report is for

The technical report is handed to a lab technician, who is told to prep the experiment from it. The experiment protocol is a separate document, handed to a scientist, who conducts the experiment from it. Think of a play: the technical report is the stage set plan, and the protocol is the director's script.

So the report gives the technician everything needed to build the set: the inputs and where they are, the tools and their versions, the steps in order, how long each step takes, and what the finished set looks like. It does not say how the experiment is run; that is the protocol's.

## The standard

ANSI/NISO Z39.18-2005 (R2010), Scientific and Technical Reports: Preparation, Presentation, and Preservation (https://www.niso.org/publications/z39.18-2005-r2010). The Air Force Research Laboratory uses it as its guide for technical reports. Its full text was not read when this skill was written; the parts below are as the standard's public descriptions give them, read on 8 December 2026. Open the standard before relying on the wording of a part.

The report has three groups of parts:

- **Front matter:** cover, title page, abstract, table of contents, lists of figures and tables, and a foreword, preface or acknowledgments where they apply.
- **Body**, in this order:
  - **Summary.** The problem, the method, the main results and the conclusions, short enough to read alone.
  - **Introduction.** The subject, the purpose and the scope of the work. A report on a research question adds a literature review.
  - **Methods, assumptions and procedures.** What the work was calculated from and how, so that a reader can repeat it.
  - **Results and discussion.** What the calculations or the observations gave, and then what they mean, marked as not validated.
  - **Conclusions.** What the results show, within what was calculated or observed. A claim that needs validation stays in the discussion.
  - **Recommendations,** only when the work leads to an action.
  - **References.**
- **Back matter:** appendices, such as full tables, scripts and long calculations, then the list of symbols and abbreviations, and a glossary where needed.

A detail that a reader needs only to check the work goes in an appendix, not in the body.

## What the report is about

- The report is about the work and what it found to be right. It is not about what went wrong while the work was done.
- Every sentence, number, table and figure serves a part of the report. A fact that serves no part is a stray fact, however true; cut it (skill cife-horseshoe, Writing the paper).
- The hours each step takes go in the report, because the technician needs them to plan the prep and to reproduce the work.
- These stay out of the report: session logs, the agent's mistakes and corrections, the order in which files were made, file names that the method does not need, and tool trivia.
- Write it general. State the method so that it applies to any element of the kind, then give the case as the example.

## What the work is calculated from

The methods part names the inputs. For the plan, schedule and cost of a structure they are:

- the model, for the scope: the elements and their quantities;
- the network logic of the schedule network the planner designed;
- the applied resources: the production rates and the unit costs of labor, equipment and material;
- the contract plans and the specifications.

These rules hold for every calculation in the report:

- **Durations come from production:** quantity ÷ production rate. The schedule software gives the network logic only, not the durations.
- **Float is an output.** It comes from a critical path calculation on the durations from production. A float report, such as the TF-ES report, is an output of the schedule, never an input to the plan.
- **Cost comes from scope:** element quantity × production rate × unit costs of labor, equipment and material. Allocating a bid line to an element in proportion to its share is a lower-quality method and is not used.
- **A record known to be wrong is not an input.** The as-built or base schedule and the bid that won the job are records of what was done or offered, not of what the plan should be. Neither their dates, their float nor their amounts go into the report's results.

## Steps

1. **Fix the scope.** Name the work the report covers and its limits.
2. **List the inputs** as above, each with its source, and state each assumption.
3. **Calculate.** Quantities from the model; durations from production; the schedule from the network logic and those durations; float from the critical path calculation; cost from quantity, production and unit costs. Record the hours each step takes.
4. **Write the body** in the order of the standard. Write the methods and the results first, the conclusions next, and the summary and the introduction last.
5. **Move detail to the appendices:** full tables, scripts and long calculations.
6. **Cut the stray facts** (see above).

## Check before handing it over

- The body has the parts of the standard, in order, and recommendations only if the work leads to an action.
- Every result traces to an input named in the methods, and none is called a finding.
- Each view stands in the discussion, which says that it is not validated.
- No duration, float, date or amount was copied from a schedule, a float report or a bid; each was calculated.
- A technician could prep the experiment from the report alone: the inputs, the tools, the steps in order, the hours of each step, and the finished set are all given.
- The report does not say how the experiment is conducted; that is the protocol's.
- No sentence is about how the work went or what the agent got wrong.
- The word for concrete is placement, as the specifications say, never pour.
