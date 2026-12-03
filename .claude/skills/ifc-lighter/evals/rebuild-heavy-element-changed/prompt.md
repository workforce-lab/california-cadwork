---
tags: [skill-creator]
max_turns: 10
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

The source model FILE.ifc was re-exported after a change. Its length unit is IFCSIUNIT(*,.LENGTHUNIT.,$,.METRE.). The record of its light copy says the light copy was built with these commands, and that #120226 is the face set of the tree, which held 12 MB of the 32 MB export:

```
python -I .claude/skills/ifc-lighter/scripts/decimate_mesh.py SOURCE.ifc a.ifc 120226 10000
python -I .claude/skills/ifc-lighter/scripts/round_coords.py a.ifc b.ifc 4
python -I .claude/skills/ifc-lighter/scripts/triangulate.py b.ifc LIGHT.ifc
```

measure.py on the new export prints, for its heaviest elements:

```
Heaviest 3 elements: entity, class, name, building | storey, bytes
  #436111 IFCGEOGRAPHICELEMENT   Existing ground                Embankment 1950|Ground                  9.40 MB
      face set #436116 IFCPOLYGONALFACESET, point list #446613, 53,250 points, 104,960 faces
  #204297 IFCGEOGRAPHICELEMENT   Tree                           Hawk_Buffer|Tree                        0.62 MB
      face set #204301 IFCPOLYGONALFACESET, point list #338499, 5,412 points, 10,000 faces
  #357814 IFCGEOGRAPHICELEMENT   Hawk nest                      Hawk_Buffer|Bird                        0.44 MB
```

Rebuild the light copy. Which commands do I run?
