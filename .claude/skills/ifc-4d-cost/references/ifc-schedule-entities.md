# IFC4 schedule and cost entities

The entities `write_schedule.py` writes, with their attributes in the order of the IFC4 schema (also IFC4X3). Read this when you edit a schedule in an IFC file by hand, check what the script wrote, or add an entity the script does not write. Source: the IFC4 ADD2 TC1 schema of buildingSMART; IFC4.3 ADD2 keeps the same attributes for these entities and adds values to some enumerations.

## How they link

```
IfcProject ──IfcRelDeclares──> IfcWorkSchedule, IfcCostSchedule

IfcWorkSchedule <──IfcRelAssignsToControl── IfcTask (summary, or each activity)
IfcTask (summary) ──IfcRelNests──> IfcTask (activities)
IfcTask (activity) ──IfcRelNests──> IfcTask (work units, in work order)
IfcTask ── TaskTime ──> IfcTaskTime
IfcTask ──IfcRelSequence (+ IfcLagTime)──> IfcTask
IfcProduct (elements) ──IfcRelAssignsToProcess──> IfcTask

IfcCostSchedule <──IfcRelAssignsToControl── IfcCostItem (one per activity, plus unscheduled)
IfcCostItem (activity) ──IfcRelNests──> IfcCostItem (cost lines)
IfcCostItem ── CostValues ──> IfcCostValue ── AppliedValue IfcMonetaryMeasure
IfcTask, IfcProduct ──IfcRelAssignsToControl──> IfcCostItem (activity)

IfcProduct <──IfcRelDefinesByProperties── IfcPropertySet ──> IfcPropertySingleValue
IfcUnitAssignment ──> IfcMonetaryUnit
```

An IfcRelAssignsToControl reads "these objects are controlled by this control": RelatedObjects are the tasks or elements, RelatingControl is the schedule or cost item. An IfcRelAssignsToProcess reads "these objects are worked on by this process": RelatedObjects are the elements, RelatingProcess is the task.

## Attributes in order

`$` is unset, `*` is derived. Dates are ISO 8601 date-times as strings (`'2027-03-01T08:00:00'`), durations ISO 8601 durations (`'P5D'`).

### IfcWorkSchedule (14)

1. GlobalId 2. OwnerHistory 3. Name 4. Description 5. ObjectType 6. Identification 7. CreationDate (required) 8. Creators 9. Purpose 10. Duration 11. TotalFloat 12. StartTime (required) 13. FinishTime 14. PredefinedType (`.ACTUAL.`, `.BASELINE.`, `.PLANNED.`, `.USERDEFINED.`, `.NOTDEFINED.`)

### IfcTask (13)

1. GlobalId 2. OwnerHistory 3. Name 4. Description 5. ObjectType 6. Identification 7. LongDescription 8. Status 9. WorkMethod 10. IsMilestone (required, `.T.`/`.F.`) 11. Priority 12. TaskTime 13. PredefinedType (among them `.CONSTRUCTION.`, `.DEMOLITION.`, `.DISMANTLE.`, `.INSTALLATION.`, `.LOGISTIC.`, `.MOVE.`, `.REMOVAL.`, `.RENOVATION.`, `.USERDEFINED.`, `.NOTDEFINED.`)

The script writes the P6 activity ID in Identification, the task's `note` in LongDescription, and `.CONSTRUCTION.`. For removal work, change the type to `.DEMOLITION.` or `.REMOVAL.` by hand.

### IfcTaskTime (20)

1. Name 2. DataOrigin (`.MEASURED.`, `.PREDICTED.`, `.SIMULATED.`, `.USERDEFINED.`, `.NOTDEFINED.`) 3. UserDefinedDataOrigin 4. DurationType (`.ELAPSEDTIME.`, `.WORKTIME.`, `.NOTDEFINED.`) 5. ScheduleDuration 6. ScheduleStart 7. ScheduleFinish 8. EarlyStart 9. EarlyFinish 10. LateStart 11. LateFinish 12. FreeFloat 13. TotalFloat 14. IsCritical 15. StatusTime 16. ActualDuration 17. ActualStart 18. ActualFinish 19. RemainingTime 20. Completion

IfcTaskTimeRecurring adds a 21st, Recurrence; the script does not write it.

### IfcRelSequence (9)

1. GlobalId 2. OwnerHistory 3. Name 4. Description 5. RelatingProcess (predecessor) 6. RelatedProcess (successor) 7. TimeLag (IfcLagTime) 8. SequenceType (`.START_START.`, `.START_FINISH.`, `.FINISH_START.`, `.FINISH_FINISH.`, `.USERDEFINED.`, `.NOTDEFINED.`) 9. UserDefinedSequenceType

### IfcLagTime (5)

1. Name 2. DataOrigin 3. UserDefinedDataOrigin 4. LagValue (`IFCDURATION('P2D')` or `IFCRATIOMEASURE(0.5)`) 5. DurationType

### IfcRelNests (6)

1. GlobalId 2. OwnerHistory 3. Name 4. Description 5. RelatingObject 6. RelatedObjects (ordered list)

The order of RelatedObjects is the order of the nested tasks, so the work units are listed in work order.

### IfcRelAssignsToProcess (8)

1. GlobalId 2. OwnerHistory 3. Name 4. Description 5. RelatedObjects 6. RelatedObjectsType 7. RelatingProcess 8. QuantityInProcess

### IfcRelAssignsToControl (7)

1. GlobalId 2. OwnerHistory 3. Name 4. Description 5. RelatedObjects 6. RelatedObjectsType 7. RelatingControl

### IfcCostSchedule (10)

1. GlobalId 2. OwnerHistory 3. Name 4. Description 5. ObjectType 6. Identification 7. PredefinedType (`.BUDGET.`, `.COSTPLAN.`, `.ESTIMATE.`, `.TENDER.`, `.PRICEDBILLOFQUANTITIES.`, `.UNPRICEDBILLOFQUANTITIES.`, `.SCHEDULEOFRATES.`, `.USERDEFINED.`, `.NOTDEFINED.`) 8. Status 9. SubmittedOn 10. UpdateDate

### IfcCostItem (9)

1. GlobalId 2. OwnerHistory 3. Name 4. Description 5. ObjectType 6. Identification 7. PredefinedType 8. CostValues 9. CostQuantities

### IfcCostValue (10)

1. Name 2. Description 3. AppliedValue (`IFCMONETARYMEASURE(5000.00)`) 4. UnitBasis 5. ApplicableDate 6. FixedUntilDate 7. Category 8. Condition 9. ArithmeticOperator 10. Components

The script writes the cost line's `kind` in Name, its `category` in Category, and its `basis` in Condition.

### IfcRelDeclares (6)

1. GlobalId 2. OwnerHistory 3. Name 4. Description 5. RelatingContext (the IfcProject) 6. RelatedDefinitions

### IfcPropertySet (5) and IfcPropertySingleValue (4)

IfcPropertySet: 1. GlobalId 2. OwnerHistory 3. Name 4. Description 5. HasProperties

IfcPropertySingleValue: 1. Name 2. Description 3. NominalValue 4. Unit

A monetary value takes the model's IfcMonetaryUnit as its Unit.

### IfcMonetaryUnit (1)

1. Currency (an ISO 4217 code, as a string in IFC4)

## Writing the text

- One entity to a line, `#n= IFCNAME(...);`, new entities numbered from the file's highest number up, inserted before the DATA section's `ENDSEC;`. Keep the file's line ends (CRLF or LF).
- Strings in single quotes; a quote is doubled (`''`) and a backslash doubled (`\\`); a character outside ASCII is `\X2\hhhh\X0\` (four hex digits) or `\X4\hhhhhhhh\X0\`.
- A real number always has a decimal point: `4.`, `4.0` and `1.5E-05` are valid; `4` and `1.5e-05` are not.
- An enumeration is upper case between dots: `.FINISH_START.`.
- A GlobalId is 128 bits written as 22 characters from `0-9A-Za-z_$`, most significant first. The script makes each one as a version 5 UUID from the plan's `guid_seed` and the entity's role, so they are the same on every run and differ between plans.

## Viewers

- Lexocad's IFC import reads the elements and their property sets but not IfcTask, IfcWorkSchedule or IfcCostItem. To see a schedule in Lexocad, attach a property set with the task, dates and cost to each element.
- The schedule and cost entities are the standard IFC4 ones, so a viewer or 4D tool that reads IFC4 processes can show them. Check in the tool the user will use before relying on it.
