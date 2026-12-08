## Reason for request

Condition monitoring opened a case at 03:07 for suspected catalyst poisoning by oxygenates on R-501 (confidence 0.58). Makeup gas oxygenates on `AI-103` are rising at about +5.79 per day and were already at the action limit of 7.057 when the case opened.

Two control loop alarms on the converter quench valves came in with the case:
- 03:07: `TIC-302.OP` at its low limit (TV-302).
- 03:11: `TIC-301.OP` at its low limit, and `TV-301.POS` not following the controller output (TV-301).

The pattern to check for is a fall in bed 1 temperature rise and lower converter outlet ammonia on `AI-301`, with loop pressure rising. This needs confirming before the oxygenates are blamed. The valve behaviour on TV-301 also needs to be explained separately.

## Scope of work

1. Trend `AI-103`, `AI-101` and `AI-102` against `TIC-301.PV`, `TI-311` and `TI-312`. Confirm whether the bed 1 temperature rise has dropped.
2. Trend `AI-301`, `PI-201` and `PI-501` for a drop in conversion and a rise in loop pressure.
3. Check `AI-103` with operations and the lab: confirm the calibration and take a grab sample of the makeup gas.
4. Walk down TV-301: compare stroke against demand, and check the positioner, air supply and linkage.
5. Check TV-302 against `TIC-302.OP` and `TV-302.POS`.
6. Review the bed 2 and bed 3 profiles on `TIC-302.PV`, `TI-321`, `TI-322`, `TIC-303.PV` and `TI-331` to see whether the temperature load has shifted downstream.

## Safety and isolation

The synthesis loop is at high pressure and contains H2 and NH3. Any field work on the quench valves needs a permit, with operations agreeing before the loops are put in MAN. No breaking of containment without a full isolation plan. Wear the PPE required for the ammonia area.

## Notes for the technician

Coordinate with the panel operator before stroking TV-301 or TV-302. Report the readings you find; do not adjust the controller setpoints.
