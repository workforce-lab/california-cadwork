---
name: plan-levels
description: "The three levels of a construction plan that the author teaches: level 1, Bluesky, the project with no constraints; level 2, Constraints, the constraints on how the project is built, added but not solved; level 3, Baseline, the plan that solves the constraints to meet the owner's objectives and goes with the bid. It says which level a model, a schedule or a repository is at, and what a student-facing README or AGENTS.md may and may not hold at that level. Use this skill whenever the user says bluesky, blue sky, constraints level, baseline level, plan level or level 1, 2 or 3 plan; whenever an agent writes or edits the README, AGENTS.md or any other text that students read in a model repository such as workforce-lab/california-cadwork; and whenever an agent adds a contractor's means and methods, such as traffic control, K-rail, formwork, falsework, shoring or a haul road, to a model that students receive. Use it even when the user does not name a level."
---

# Plan levels

v0.1, 2 December 2026

This is a copy of plan-levels v0.1 of workforce-lab/goodson-skills, kept in this repository so that a student who has only this repository can read it.

A construction plan is built up in three levels. The author gave them on 2 December 2026, in these words:

- "Level 1 plan: Bluesky -- everything on project has no constraights"
- "Level 2 plan: Constraigts -- constraights such as weather, traffic, birds, community, etc -- whatever constraigts how project is built is added but not solved for"
- "Level 3 plan: Baseline -- solves for constraignts to meet owners objectives and is submitted with the bid tender"

The three names are the author's terms for teaching. No published source was read for this skill.

| Level | Name | What it holds | What it solves |
|---|---|---|---|
| 1 | Bluesky | the project as if nothing constrained how it is built | nothing |
| 2 | Constraints | the project, with every constraint on how it is built added: weather, traffic, birds, the community and the like | nothing: the constraints are shown, not solved |
| 3 | Baseline | the project, with a plan that solves the constraints to meet the owner's objectives | the constraints; this plan goes with the bid |

## Moving between levels

- **Level 1, Bluesky,** is the schedule of the project's activities, named by AROW (skill arow in workforce-lab/california-cadwork), with no constraints. The author said it is "easy enough as thta is just the AROW without constraights", and on being asked, confirmed that this is level 1.
- **Level 1 to level 2:** add the constraints. The author said: "the adding constraights usually means adding milestones to represent those constraights".
- **Level 2 to level 3:** solve the constraint milestones one at a time, from the first, with the Goodson skills such as the TFES report. Skill constraints-to-baseline gives the steps.

## What the students have

The students receive a model at level 2, Constraints. In the author's words: "the students have only the constraights level model and inffer ffrom that abck to bluesky". From the level 2 model, the students work back to level 1, Bluesky, and then build their own level 3, Baseline. Level 3 is the objective the students produce: the author said "you should mention it: that is the objective to produce".

So a constraint is in the model the students get, and a solution to it is not. For example, nesting birds near a work area are a constraint (level 2); a buffer zone drawn around them shows the constraint. Traffic that must keep moving past a wall is a constraint (level 2); the K-rail, the lane shift and the flaggers that keep it moving are a solution (level 3).

## The README and AGENTS.md of a model repository

The README and AGENTS.md of a repository that students read describe the model at the level the students receive, level 2. The author said: "the reqadme and agents needs to be at the constraigts point, not the baseline point".

- Describe the existing site, the proposed work and the constraints: what is there, what is to be built, and what limits how it is built.
- Name the objective: the students produce the level 3 plan, Baseline, which solves the constraints to meet the owner's objectives and is submitted with the bid.
- Do not give the level 3 solutions in them, such as the traffic control at a retaining wall, the wall formwork, falsework, shoring or a haul road. The author said: "do not mention baseline level like RW traffic control, formwork, etc, whiche those skills are available, it is to the students to initiate them".
- The skills for level 3 work stay in the repository, in `.claude/skills/`, so that a student can start them. A skill holds a general method, not one project's solution, so a skill is not level 3 content of the model.
- When an agent does level 3 work for the author, keep it out of the README and AGENTS.md. Where its record and its files go is the author's decision; ask.

## Steps

1. Before writing text that students read, name the level of the model it describes. For a model that students receive, that is level 2 unless the author says otherwise.
2. Sort each item in the text: an existing condition or proposed work (in), a constraint (in, shown and not solved), or a means or method that solves a constraint (level 3, out).
3. Write the level 2 items. Leave out the level 3 items, and tell the author which items were left out and why.

## Check before answering

Before handing over a README, an AGENTS.md or other text that students read, check that it names level 3, Baseline, as the students' objective, that it gives no level 3 means or method, that each constraint in it is shown and not solved, and that the skills for level 3 work are still in the repository.
