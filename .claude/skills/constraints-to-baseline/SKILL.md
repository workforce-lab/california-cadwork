---
name: constraints-to-baseline
description: "How to progress a construction schedule from the level 2 plan, Constraints, to the level 3 plan, Baseline: each constraint is a milestone, and the milestones are solved one at a time, from the first, ignoring the schedule past the milestone being solved until it is solved, with the TFES report and the float blocks as the tools. Use this skill whenever the user asks to solve the constraints of a schedule, to turn a constraints schedule into a baseline, to build the bid schedule or baseline from a schedule with constraint milestones, or to fix negative float at a milestone; whenever a P6 schedule holds milestones for constraints such as weather, traffic, birds or the community; and whenever a student starts the level 3 plan of the MER99 corridor model. Use it even when the user says only baseline, bid schedule or solve the milestones."
---

# Constraints to baseline

v0.1, 2 December 2026

This skill takes a schedule from the level 2 plan, Constraints, to the level 3 plan, Baseline. The skill plan-levels defines the three levels. The method is the author's, given on 2 December 2026.

## The method in the author's words

- "to go from constraight to baseline typically required using the goodson skills like TFES"
- "the adding constraights usually means adding milestones to represent those constraights"
- "the process of solving each milestone constraight then proceeds from first milestone and ignoring past that first milestone until it is solved for"

## The level 2 schedule

A level 2 schedule holds the activities of the project and one milestone for each constraint, tied into the logic. A constraint is anything that limits how the project is built, such as weather, traffic, birds or the community (skill plan-levels). In a Primavera P6 schedule, a milestone carries the constraint as a date constraint, such as Start On or After for the end of a bird nesting season, or Finish On or Before for a traffic window that closes. These two examples are the agent's; the constraint types are those that cpm-float-blocks models.

The milestones show the constraints. Nothing in the level 2 schedule solves them yet, so it can show negative float.

## Steps

1. **Get the schedule.** Take the P6 XML of the level 2 schedule, as step 1 of skill goodson-tfes says. Ask the user for it only when the repository and the user's computer have none.
2. **List the constraint milestones** in the order of their dates, the first first.
3. **Take the first milestone that is not solved.** Work only on the activities that lead to it. Ignore the schedule past that milestone, including the later milestones, until this one is solved.
4. **Read the float** with skill goodson-tfes (the TFES report, sorted by total float, then early start) and skill cpm-float-blocks (the float blocks). Negative float means "the schedule misses a constraint or the must-finish-by date" (skill goodson-tfes, step 3 of its workflow). Find the activities before the milestone that carry it.
5. **Solve the milestone.** Change the plan of the activities that lead to it, such as their sequence and logic, their durations, their crews and resources, or a means or method of construction, until no activity that leads to the milestone has negative float. Taking the date constraint off the milestone does not solve it: the constraint is a fact of the site. The test of "solved", no negative float up to the milestone, is the agent's reading of skill goodson-tfes; the author did not state it.
6. **Record the solution:** what was changed, and why, for that milestone. Then run the schedule again (F9 in P6) and export the XML again, so that the next reading is not of a stale schedule (skill goodson-tfes, step 4).
7. **Go to the next milestone** and repeat steps 3 to 6. A change made for a later milestone must not undo an earlier one: read the float of the earlier milestones again after each change.
8. **When every milestone is solved,** the schedule is the level 3 plan, Baseline, which meets the owner's objectives and is submitted with the bid (skill plan-levels).

## Check before answering

Before reporting a milestone as solved, check that the milestones were taken in order from the first, that no activity leading to the solved milestones has negative float in a fresh TFES report, that no date constraint was removed to get there, and that the record names what was changed for each milestone.
