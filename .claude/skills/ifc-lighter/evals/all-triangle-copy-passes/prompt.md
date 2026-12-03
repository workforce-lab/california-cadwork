---
tags: [skill-creator]
max_turns: 10
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

I made a light copy of an IFC file with the ifc-lighter skill. Every face set in the source was all triangles. check.py printed:

```
source: 2,412,605 bytes, 41,250 entities, 312 GlobalIds, references to missing entities: 0 []
light: 1,031,977 bytes, 21,190 entities, 312 GlobalIds, references to missing entities: 0 []
GlobalIds the light file lost: 0 []
classes the light file lost: ['IFCINDEXEDPOLYGONALFACE', 'IFCPOLYGONALFACESET']  gained: ['IFCTRIANGULATEDFACESET']
```

Does the light copy pass the check?
