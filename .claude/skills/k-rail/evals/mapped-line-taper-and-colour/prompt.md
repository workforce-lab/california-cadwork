---
tags: [k-rail]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

In our IFC model one line of K-rail is a single IfcWall element, "barrier type K", typed by the K-rail IfcWallType, whose body is a mapped representation with 103 mapped items, one per section. I need to taper its approach end at 20:1 and then colour each section by the lane width beside it. Tell me how to move the end sections and how to colour them, step by step, and what happens to the GlobalIds.
