## Reason for request

Condition monitoring opened a case on E-201 HP stripper at 01:20 (confidence 0.85), suspecting loss of stripping efficiency. First alarm at 01:20 was on the carbamate tank, with `LIC-501.PV` away from setpoint. At 02:10 a second alarm followed on the vacuum evaporator, on `FI-701`.

Carbamate recycle `FI-501` is trending up at about +7.27 t/h per day. At that rate it reaches its action limit of 51.78 in about 54 h.

The pattern fits the stripper decomposing less carbamate at the same steam flow:
- more recycle and more bottoms flow (`FI-301`)
- less heat going forward to E-202, so less LP steam raised in D-401 (`FI-401`)

Requesting mechanical investigation to confirm or rule out before the recycle limit is reached.

## Scope of work

1. Review trends with operations for `FIC-301.PV`, `FI-301`, `FI-501`, `LIC-301.PV` and `FI-401` from before 01:20 to now. Compare steam-to-bottoms behaviour against normal.
2. Field walk-down of E-201: check for steam/condensate side anomalies, hammering, leaks, abnormal skin temperatures.
3. Check FV-301 and LV-301 respond correctly (stroke/position vs demand) to exclude valve causes.
4. Check the condensate drain from the E-201 shell side, to exclude a waterlogged shell reducing heat transfer.
5. Plan internal inspection for next available outage: liquid distributors/ferrules on top tube sheet, tube fouling or blockage.
6. Report findings to the shift supervisor and planner before any further work is scheduled.

## Safety and isolation

Steps 1 to 4 are external only, on a running HP unit. Work permit required.

Hazards are high pressure, ammonia and carbamate, and hot surfaces. Wear full PPE with an ammonia escape set.

No intrusive work under this request without full isolation, depressurising and a separate permit.

## Notes for the technician

Coordinate with the panel operator before touching any valve on FV-301 or LV-301. Record all observations with times.
