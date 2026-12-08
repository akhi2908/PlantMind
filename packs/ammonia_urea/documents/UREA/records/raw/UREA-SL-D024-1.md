## Summary
Night shift steady on the urea plant. One synthesis pressure setpoint change at 00:00. PI-401 drum pressure alarm at 01:20 after the change. No trips, no work orders.

## Operator actions
- 00:00: PIC-201.SP raised from 139 barg to 140 barg. Panel operator moved synthesis pressure up one bar on the shift supervisor's instruction. PIC-201 stayed in AUTO, and PIC-201.PV followed the new setpoint on the board.

## Alarms and abnormal readings
- 01:20: Abnormal reading alarm on D-401 HP condenser LP steam drum, PI-401. It came in after the 00:00 PIC-201.SP change. Panel operator checked PI-401, PV-401.POS and FI-401 on the board. Field operator walked down D-401 and saw no leaks or relief valve lifting. The alarm had not cleared at handover.

## Maintenance
None.

## Handover
- PIC-201.SP is now 140 barg. Check that PIC-201.PV holds at setpoint.
- The PI-401 alarm on D-401 is still standing. Watch PI-401, PV-401.POS and FI-401 together. Tell the shift supervisor if PI-401 keeps moving away from normal.
- Keep an eye on TI-200 and the reactor temperatures TI-201, TI-202 and TI-203 while the plant settles at the new pressure.
- If PI-401 does not settle, consider whether to keep the 140 barg setpoint, and check with the shift supervisor before reverting.
