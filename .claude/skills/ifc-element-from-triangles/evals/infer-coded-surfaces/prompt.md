---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

My road model came out of Civil 3D through Lexocad, and three elements are IfcBuildingElementProxy named only with codes. Measured from their triangles: "K28-01" is one triangle with two identical corners. "K32-01" is 124 triangles, about 8,400 m2, mean slope 8 degrees, no vertical faces, and at every triangle center the roadway, the ground and the lanes lie 5 to 7 m below it, with nothing named above. "K18-01" is 6 triangles, all vertical, running across the east end of the bridge at the height of the bridge's substructure. The model already has "Embankment" (IfcEarthworksFill EMBANKMENT) and "Abutment wall" (IfcWall STANDARD). The bounding box of K32-01 is 8.3 m tall. Tell me what each element is, its Name and IFC class, how thick K32-01 is, and what you would do with K28-01. Write your answer to answer.md.
