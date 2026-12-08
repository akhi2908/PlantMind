## Summary
Steady shift on the synthesis loop. V-502 level control ran in manual from 07:12 to 10:48. There was one abnormal reading on the product separator during the manual period. LIC-501 is back in auto and the loop is stable at handover.

## Operator actions
- 07:12: LIC-501 put from AUTO to MAN. The panel operator took manual control of LV-501 to hold the V-502 level steady by hand while checking the level response on the board.
- 10:48: LIC-501 returned from MAN to AUTO. V-502 level was back near setpoint and steady, so control was handed back to the controller.

## Alarms and abnormal readings
- 09:10: Abnormal readings on Product separator V-502. LIC-501.PV was away from setpoint and PI-501 moved with it. This came after the manual valve change on LV-501. The level was brought back toward setpoint by hand. The readings cleared before LIC-501 went back to auto.

## Maintenance
None.

## Handover
- Watch LIC-501.PV against LIC-501.SP and LV-501.POS now that the loop is back in auto. Confirm it holds setpoint without hunting.
- Keep an eye on PI-501 for any repeat swing alongside the level.
- If the level wanders again, call the shift supervisor before taking LIC-501 to manual.
- Rest of the loop normal, no open alarms at handover.
