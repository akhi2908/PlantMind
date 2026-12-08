## Reason for request

Condition monitoring opened a case on K-101 at 14:10 for suspected CO2 compressor capacity loss. The pattern suggests K-101 is delivering less CO2 at the same guide-vane opening. PIC-100 is opening the guide vanes (`FV-101.POS`) to hold the suction header, and suction pressure `PIC-100.PV` is rising. CO2 is being vented at `FI-103`, and fresh CO2 to the stripper at `FI-101` is down. CO2 arriving from the ammonia plant at `FI-100` has not fallen, so this does not look like a supply cut.

Alarms raised downstream so far:
- 14:10: HP stripper, `FI-301`
- 14:20: HP condenser LP steam drum, `FI-401` and `PI-401`
- 14:20: Carbamate recycle pump, `FI-501`
- 14:30: Vacuum evaporator, `FI-701` and `FI-702`
- 14:30: Urea solution tank, `FI-601`

At case opening, vent flow `FI-103` was trending up slowly, with roughly 2364 h to its action limit of 12.48 t/h. There is no immediate trip risk, but rates are being lost now.

## Scope of work

1. Check the CO2 balance with the panel operator: compare `FI-100` against `FI-101` plus `FI-103`. Note `FV-101.POS` against `PIC-100.OP`.
2. Check the guide-vane actuator, positioner and linkage on K-101. Confirm that the actual vane angle matches the indicated position across its stroke.
3. Inspect the suction strainer and filter for blockage and record the differential pressure.
4. Check the interstage coolers for fouling or poor cooling, comparing water and gas temperatures with the local gauges.
5. Check the recycle and blow-off valves for passing, using a temperature or acoustic check.
6. Walk down K-101 for vibration, noise, seal leaks and any change in lube oil condition.
7. Record all findings and advise whether a planned shutdown inspection of the internals is needed.

## Safety and isolation

Work under a permit. CO2 is an asphyxiation hazard, so carry a gas monitor near the vent and low points. Online checks only, unless the shift supervisor agrees to an isolation. Any work on the vane actuator needs control room agreement first.

## Notes for the technician

Coordinate with the panel operator before stroking or touching FV-101. Report findings to the planner before the end of shift.
