# ALYN: working rules

## Structure / framing (AM01 and later projects)
- Always size columns from a rough calculation based on the spans, never a fixed size.
  Use tributary area (half the distance to the next support each way) x floor loads
  (RCC 12 kN/m2 per floor, 8 roof; steel floors 9 / 7) x 1.5, with 1.1 / 1.25 / 1.5
  for interior / edge / corner columns, IS 456 short column, M30 / Fe500.
  Modulate the size per column and step it down above the stilt. Keep the width at the
  wall thickness (230) so columns stay inside walls; vary only the length.
  If a column outgrows its wall piece, go up a grade / steel % before letting it into a room.
  Script: `AM01/tools/column_sizing.py`. Mark results as preliminary for the engineer of record.
- Set columns inside walls as far as possible; check them against the stilt parking bays
  (2.52 x 5.5 bays, 5.50 aisle, 2.40 clear under the F1 plate).
- Check framing on plan before modelling it in 3D.

## Files
- Coordinates in metres: X from the W building line, Y from the rear (N) building line.
- Drawings in `AM01/drawings/`, framing sheets in `AM01/framing/`, scripts in `AM01/tools/`.
