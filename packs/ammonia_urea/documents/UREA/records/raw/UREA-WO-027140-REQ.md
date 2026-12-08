## Reason for request

Condition monitoring opened a case on E-202 at 20:20 for suspected HP carbamate condenser fouling, confidence 0.70. The alarm at 20:20 reported abnormal readings on the HP carbamate condenser: `PIC-201.PV` away from setpoint, and `TI-200` also flagged.

The pattern matches fouling. Heat transfer drops, so `PIC-201` opens PV-401 further to hold synthesis pressure. That pulls the D-401 drum pressure and temperature down. The trend at case opening shows `PI-401` falling at about 0.192 per day. That puts it roughly 40 h from its action limit of 2.648.

Once PV-401 runs out of range, synthesis pressure will climb and the R-201 bottom will run hotter. We want this confirmed or ruled out before then.

## Scope of work

1. Trend review with the panel operator: `PIC-201.PV`/`.SP`/`.OP`, `PV-401.POS`, `PI-401`, `TI-401`, `FI-401`, `TI-200`, `TI-201`. Confirm the valve opening against the drum pressure fall.
2. Field check PV-401. Compare the actual stroke against `PV-401.POS` and rule out a sticking valve or a positioner fault.
3. Field check the `PI-401` and `TI-401` transmitters against local gauges and rule out an instrument drift.
4. Walk down D-401 and the E-202 shell side: drum level, blowdown, vents, steam traps and any visible leaks.
5. Calculate the condenser duty and heat-transfer trend from `FI-401`, `PI-401` and `TI-200`, together with process engineering.
6. Request lab samples of the drum water and boiler feed water to check for shell-side scaling or contamination.
7. Report the findings to process engineering for the cleaning or run-length decision. No internal inspection under this WO unless the unit is down.

## Safety and isolation

Work on the E-202 HP section and D-401 needs a permit. Hot steam and HP carbamate are present. Instrument and valve checks go through the panel with the controller mode agreed first. No breaking of HP containment while online.

## Notes for the technician

Contact the shift supervisor before touching PV-401 or any loop in `PIC-201`. Log readings with times in the completion notes.
