---
tags: [skill-creator]
max_turns: 10
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

I made FILE_light.ifc from SOURCE.ifc with round_coords.py and triangulate.py, and it is still slow to open. measure.py printed this at the top:

```
FILE_light.ifc: 15,659,756 bytes, 289,144 entities

Entity classes by bytes (top 15)
  IFCPOLYLOOP                             73,549    3.50 MB
  IFCFACEOUTERBOUND                       73,549    2.96 MB
  IFCFACE                                 73,549    2.08 MB
  IFCCARTESIANPOINT                       33,601    1.83 MB
  IFCCARTESIANPOINTLIST3D                    244    1.20 MB
  IFCTRIANGULATEDFACESET                     229    1.07 MB
  IFCPROPERTYSINGLEVALUE                   9,030    0.64 MB
  IFCOPENSHELL                               196    0.57 MB
```

Every IfcPolyLoop has 3 points. Can I cut the IfcPolyLoop, IfcFaceOuterBound and IfcFace lines without losing anything? What would it save, and which commands do I run?
