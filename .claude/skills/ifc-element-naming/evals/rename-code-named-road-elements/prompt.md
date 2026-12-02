---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

I have an IFC 4.3 road model exported from Lexocad. In building "Embankment 1950", storey "North ramp", four elements are all IfcBuildingElementProxy with ObjectType "New component 77": "G12-01" is the paved travel lane, "G14-01" is the paved strip to the right of the lane, "G16-01" is the earth slope from the edge of that strip down to the ground (Civil 3D called it daylight), and "North ramp lower" is the V-shaped drainage channel at the foot of that slope. Tell me the Name, IFC class and predefined type you would give each one, and what to do with the ObjectType. Write your answer to answer.md.
