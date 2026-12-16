---
name: lexocad-bridge-falsework
description: Models the timber falsework under a bridge in a Lexocad road model from a falsework layout that an engineer has designed (bents, posts, bracing, sills, mats, caps, stringers, joists), as IFC elements on their own floor. Use when asked to add temporary structures or falsework under a bridge in Lexocad. It does not design the falsework or check its strength.
---

# Bridge falsework in a Lexocad road model (example)

This is an example skill. It shows what a skill for this task would hold. It has not been built or tested.

## Input
- A Lexocad road model with the bridge in it.
- The falsework layout from the engineer: the bent stations, the member sizes and the spacings.

## Steps
1. Add a building for the bridge with four floors: Foundations, Substructure, Superstructure and Falsework (temporary).
2. Place each falsework member from the layout: posts and bracing as IfcMember, and sills, caps, stringers and joists as IfcBeam. Name each member by its type and station.
3. Put every falsework member on the Falsework floor, so it can be counted, hidden or removed as one.
4. Check the model: count the members of each type against the layout, and check that no member passes through a pier or the deck.
5. Take a Lexocad screenshot of each bent line for the engineer to review.

## Limits
The skill models the layout it is given. It does not design the falsework or check its strength. Those checks need a structural engineer, or structural engineering software through an MCP connector.

## Lexocad issues and workarounds
- BuildingStorey.addElement() leaves the element in its old floor: use Element.setSpatialStructure(storey).
