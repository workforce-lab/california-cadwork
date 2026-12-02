---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

I exported a corridor from Civil 3D to IFC. The file has no IfcMapConversion, no IfcSite, the IfcBuilding gives 0 for both reference elevations, and the lowest ground point is exactly z = 0. How high above sea level is the road in this model? The plans' profile shows the road about 48 m higher than the model's z values.
