---
name: plan-levels
description: "The three levels of a construction plan: level 1, Bluesky, the project with no constraints; level 2, Constraints, the constraints on how the project is built, added but not solved; level 3, Baseline, the plan that solves the constraints to meet the owner's objectives and goes with the bid. It says which level a model, a schedule or a text is at, how a plan moves from one level to the next, and what a text held at one level may hold. Use this skill whenever the user says bluesky, blue sky, constraints level, baseline level, plan level or level 1, 2 or 3 plan; whenever an agent writes or edits a text that describes a model or a schedule held at one level, such as a repository's README or AGENTS.md; and whenever an agent adds a solution to a constraint, such as traffic control, K-rail, formwork, falsework, shoring or a haul road, to a model held at level 1 or 2. Use it even when the user does not name a level."
---

# Plan levels

v0.2, 3 December 2026

A construction plan is built up in three levels. The author gave them on 2 December 2026, in these words:

- "Level 1 plan: Bluesky -- everything on project has no constraights"
- "Level 2 plan: Constraigts -- constraights such as weather, traffic, birds, community, etc -- whatever constraigts how project is built is added but not solved for"
- "Level 3 plan: Baseline -- solves for constraignts to meet owners objectives and is submitted with the bid tender"

The three names are the author's terms. No published source was read for this skill.

| Level | Name | What it holds | What it solves |
|---|---|---|---|
| 1 | Bluesky | the project as if nothing constrained how it is built | nothing |
| 2 | Constraints | the project, with every constraint on how it is built added: weather, traffic, birds, the community and the like | nothing: the constraints are shown, not solved |
| 3 | Baseline | the project, with a plan that solves the constraints to meet the owner's objectives | the constraints; this plan goes with the bid |

## Moving between levels

- **Level 1, Bluesky,** is the schedule of the project's activities, named by AROW (skill ifc-element-naming), with no constraints. The author said it is "easy enough as thta is just the AROW without constraights".
- **Level 1 to level 2:** add the constraints. The author said: "the adding constraights usually means adding milestones to represent those constraights".
- **Level 2 to level 3:** solve the constraint milestones one at a time, from the first, with the Goodson skills such as the TFES report. Skill constraints-to-baseline gives the steps.

## A constraint and its solution

A constraint belongs to level 2, and its solution belongs to level 3. Nesting birds near a work area are a constraint (level 2); a buffer zone drawn around them shows the constraint. Traffic that must keep moving past a wall is a constraint (level 2); the K-rail, the lane shift and the flaggers that keep it moving are a solution (level 3). The author also names the traffic control at a retaining wall and the formwork as level 3: "do not mention baseline level like RW traffic control, formwork, etc".

A skill holds a general method, not one project's solution, so a skill is not level 3 content of a model.

## A text held at one level

A text that describes a model or a schedule, such as a repository's README, is held at one level. It holds what that level holds and nothing from a higher level, so that its reader can produce the next level without being given it.

- **Level 1:** the existing site, the proposed work and its activities, with no constraints.
- **Level 2:** the existing site, the proposed work and the constraints on how it is built. Show each constraint; do not solve it.
- **Level 3:** the plan that solves the constraints, with its solutions.

When the reader of a text is to produce the next level, name that level as the objective. When an agent does work above the level a text is held at, keep that work out of the text. Where the work's record and files go is the user's decision; ask.

## Steps

1. Before writing a text that describes a model or a schedule, name the level it is held at. Take the level from the project, such as its AGENTS.md or README, or ask the user.
2. Sort each item in the text: an existing condition or proposed work, which is in at every level; a constraint, which is in from level 2, shown and not solved; or a solution to a constraint, which is in at level 3 only.
3. Write the items the text's level holds. Leave out the items above it, and tell the user which items were left out and why.

## Check before answering

Before handing over a text held at one level, check that it gives nothing from a higher level, that each constraint in a level 2 text is shown and not solved, and that the text names the next level as the objective when its reader is to produce that level.
