## Summary
Day shift steady on the urea plant. One setpoint change on synthesis pressure at 12:00. Abnormal reading on the condenser steam drum (PI-401) cleared at 14:30. No trips, no load changes.

## Operator actions
- 12:00: `PIC-201.SP` lowered from 140 barg to 139 barg. Panel operator trimmed synthesis pressure while `PI-401` on D-401 was reading abnormal, to ease the HP condenser and steam drum side. `PIC-201` stayed in AUTO and `PV-401` followed.

## Alarms and abnormal readings
- Abnormal reading on D-401 HP condenser LP steam drum, `PI-401`. Flagged on the board before 12:00 and watched through the late morning. Field round on D-401 found nothing visible at the drum.
- 14:30: `PI-401` back in its normal band. Cleared.

## Maintenance
None. No work orders raised or closed on the plant this shift.

## Handover
- `PIC-201.SP` is at 139 barg, not the usual 140 barg. It was left there at handover. Night shift and the shift supervisor to decide whether to return it to 140 barg once `PI-401` has held steady.
- Keep an eye on `PI-401`, `TI-401` and `FI-401` on D-401, and on `PV-401.POS`. If `PI-401` goes abnormal again, log the time and raise it with the shift supervisor.
- Check `TI-200` and reactor temperatures `TI-201`/`TI-202`/`TI-203` after any pressure setpoint change.
