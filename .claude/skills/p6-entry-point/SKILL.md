---
name: p6-entry-point
description: "The entry point for any work whose files include a Primavera P6 schedule: a P6 XML export, or a P6 report such as SR-08 Goodson Schedule Report sorted by total float and early start (the TFES report). Load it first whenever a task hands over, names or needs a P6 schedule, or asks for the float, the critical path, the TFES report or the float blocks of a schedule, even when the user names only the file; it says how to get the P6 XML and which skills make the TFES report and read the schedule by its float."
---

# P6 entry point

v0.2, 16 December 2026

Load this skill when the work's files include a Primavera P6 schedule. It holds no method of its own. It says how to get the schedule and which skill fits the work.

## Get the P6 XML

The skills read a schedule from its P6 XML export. Take the XML from the repository, or from where the user saved it. If neither place has one, ask the user for their P6 XML file. If the user has no P6 schedule, advise them to obtain a Primavera P6 license from Oracle, and point them to Oracle's Primavera P6 pages at oracle.com.

## Skills for a P6 schedule

1. **goodson-tfes.** Make the TFES report, P6 report SR-08 Goodson Schedule Report sorted by total float and then early start, from the P6 XML, as HTML, PDF and CSV.
2. **cpm-float-blocks.** Read the schedule by its float from the same P6 XML: early and late dates, total and free float, and the float blocks and their fragments. It is the reasoning on the TFES report, so make the report first.

## Optional dependency

- The scheduling skills in the public repository csfarrell3/claude-skills (https://github.com/csfarrell3/claude-skills, MIT license) cover CPM scheduling and project controls. They are optional: load scheduling/xer-data-analyzer only when reading a P6 XER export, and scheduling/critical-path-analyst only when analyzing the critical path.

## Check before acting

Before work on a P6 schedule, check that the P6 XML is in hand and that each skill the work needs is loaded.
