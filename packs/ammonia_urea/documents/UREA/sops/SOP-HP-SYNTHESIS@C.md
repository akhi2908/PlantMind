# Standard operating procedure: HP synthesis loop, Urea plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| SOP-HP-SYNTHESIS | C | 2025-08-20 | Demo Fertilizers, Technical Department | Operations, approved by Production Manager |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| C | 2025-08-20 | Periodic review and update |

## 1. Purpose and scope

This procedure covers start-up, normal operation, shutdown and the response to abnormal situations for the HP synthesis loop of the urea plant (UREA). The loop converts NH3 and CO2 to urea at a synthesis pressure of about 139 barg (design 140.0 bar). It covers the following equipment:

| Equipment | Description | Main control |
|---|---|---|
| E-201 | HP stripper | `LIC-301` (bottom level), `FIC-301` (HP steam) |
| FV-301 | HP steam to stripper control valve | `FIC-301` |
| LV-301 | Stripper bottoms let-down valve | `LIC-301` |
| E-202 | HP carbamate condenser | `PIC-201` (synthesis pressure) |
| D-401 | HP condenser LP steam drum | via PV-401 |
| PV-401 | Condenser steam drum export valve | `PIC-201` |
| R-201 | Urea reactor (bottom, middle and top stages) | `AIC-201` (outlet N/C ratio) |

The process sequence is as follows:

1. Fresh CO2 from K-101 (`FI-101`) enters the bottom of E-201.
2. In E-201 the CO2 strips the R-201 effluent, which is heated by HP steam through FV-301.
3. The stripper gas goes to E-202. There it meets fresh NH3 from FV-102 (`FIC-102`) and the carbamate recycle from P-501 (`FI-501`), which arrives through the HP scrubber.
4. Carbamate condenses in E-202. The heat of condensation raises LP steam in D-401.
5. The E-202 outlet feeds R-201.
6. The E-201 bottoms are let down through LV-301 to E-501 in the LP recirculation unit.

Operation of K-101, the NH3 supply, LP recirculation and evaporation is covered in the SOPs for those units. This procedure refers to them only where they affect the HP synthesis loop.

## 2. Safety and prerequisites

### 2.1 Hazards specific to the HP synthesis loop

- **High pressure.** R-201, E-201 and E-202 operate at about 139 barg. Never open a flange, drain or vent on the HP synthesis loop until the section is depressurised, drained, flushed and isolated under permit.
- **Ammonia.** The process fluid contains free NH3. NH3 is toxic and causes severe eye and respiratory injury. Any leak from R-201, E-202 or the fresh NH3 line from FV-102 releases NH3 vapour.
- **Ammonium carbamate.** Carbamate solution is strongly corrosive. It solidifies when it cools, which blocks lines, instrument impulse legs and drains. Keep tracing in service on all HP lines while the HP synthesis loop contains carbamate.
- **Corrosion.** The HP equipment relies on a passive oxide layer. Do not run R-201, E-201 or E-202 with process liquid for long periods without CO2 flow, which carries the passivation air. Report any prolonged operation without CO2 to the shift supervisor.
- **Hot surfaces and steam.** Process temperatures reach about 187 degC in the bottom stage of R-201. The HP steam to E-201 is at 20 bar a. D-401 operates at about 3.5 barg and 146 degC.
- **Blocked-in liquid.** If R-201 is blocked in full and then heated, thermal expansion raises the pressure. Keep the pressure relief path in service whenever R-201 is blocked in.

### 2.2 Permits and PPE

- Any work on the HP synthesis loop requires a work permit, a confirmed isolation (positive isolation for line breaking) and gas testing for NH3.
- Minimum PPE in the HP synthesis area is hard hat, safety glasses, flame-retardant coveralls, safety shoes and gloves. Carry a personal NH3 detector and an escape respirator.
- For sampling, draining or line breaking, also wear a face shield, chemical-resistant gloves and a chemical suit. Use breathing apparatus where the permit requires it.

### 2.3 Interlocks and protection that must be healthy

Confirm the following with the control room and the instrument technician before start-up:

- The synthesis trip, which stops the CO2 and NH3 feeds to the HP synthesis loop, is tested and not bypassed.
- The overpressure protection on R-201, E-202 and D-401 is in service with no isolations closed.
- The `AIC-201` analyzer sample system is in service, heated, and giving fresh samples every 5 minutes.
- All NODE-A tags in this procedure show good quality.
- FV-301, LV-301 and PV-401 have been stroked. Confirm that `PV-401.POS` follows `PIC-201.OP` and that each valve moves in the correct direction.

### 2.4 Conditions in neighbouring units before start-up

| Unit | Condition required |
|---|---|
| CO2 compression | K-101 ready to start or running on vent. `PIC-100` in AUTO at `PIC-100.SP` 0.49 barg. Ammonia plant supplying CO2 (`FI-100`). |
| NH3 supply | Sufficient inventory in T-100 (`LI-100`; baseline 38.2 %). FV-102 stroked. `FIC-102` available for cascade from `AIC-201`. |
| LP recirculation | E-501 able to receive stripper bottoms. Process water on `FIC-502`. T-501 at working level on `LIC-501`. P-501 ready to deliver recycle to E-202. |
| Evaporation | T-601 able to receive urea solution on `LIC-601`. |
| Utilities | HP steam (20 bar a) available at FV-301. Boiler feed water available for D-401. LP steam header able to accept export from D-401. |

## 3. Start-up procedure

These steps assume the HP synthesis loop is empty or blocked in, and that all prerequisites in Section 2 are met. Confirm the start-up plan, including reduced-load rates, with the shift supervisor before starting.

### 3.1 Preparation

1. Check that all HP drains and vents on R-201, E-201 and E-202 are closed. Confirm that all tracing on HP lines and instrument legs is in service.
2. Fill D-401 with boiler feed water to its normal working level. Put `PIC-201` in MAN (`PIC-201.MODE` = 0) and set `PIC-201.OP` so that PV-401 is partly open. Confirm `PV-401.POS` follows `PIC-201.OP`.
3. Put `FIC-301` in MAN with FV-301 closed. Warm up and drain the HP steam line to FV-301.
4. Put `LIC-301` in MAN with LV-301 closed.
5. Put `AIC-201` in MAN. Set `AIC-201.OP` to 50 %, which corresponds to the design NH3/CO2 ratio. Confirm that `FIC-102.SP` will be calculated from `FI-101` and the `AIC-201` output.

**Hold point 1:** The shift supervisor confirms that line-up, utilities and the neighbouring-unit conditions are complete.

### 3.2 Heating and pressurising

6. Open FV-301 slowly in MAN to warm E-201. Watch for water hammer and condensate. When the line is warm and drained, put `FIC-301` in AUTO at a reduced setpoint. Confirm `FIC-301.PV` follows `FIC-301.SP`.
7. Ask the LP recirculation operator to start carbamate recycle with P-501 at reduced rate. Confirm flow on `FI-501` and a stable `LIC-501.PV`.
8. Ask the CO2 compression operator to route CO2 from K-101 to E-201 at reduced rate. Confirm `FI-101` rises and `FI-103` (header vent) falls.
9. Introduce fresh NH3 by putting `FIC-102` in cascade under the ratio. Confirm `FIC-102.PV` follows `FIC-102.SP` and that `FIC-102.SP` tracks `FI-101`.
10. Watch `PIC-201.PV` rise as the HP synthesis loop fills and carbamate forms in E-202. Raise pressure gradually by adjusting `PIC-201.OP` in MAN:
    - Opening PV-401 lowers `PI-401` and `TI-401`. More carbamate then condenses in E-202 and synthesis pressure falls.
    - Closing PV-401 has the opposite effect.
11. As carbamate condenses in E-202, confirm that `FI-401` rises and that `TI-200` and the R-201 temperatures `TI-201`, `TI-202` and `TI-203` rise steadily. During heat-up, `TI-201` (bottom stage) should read highest.

**Hold point 2:** Before increasing load, `PIC-201.PV` must be stable near 139.0 barg, R-201 temperatures must be rising without step changes, and there must be no leaks on the HP synthesis loop.

### 3.3 Establishing level and controls

12. When the E-201 bottom level appears on `LIC-301.PV`, open LV-301 in MAN to start flow to E-501. Confirm `FI-301` shows flow. Coordinate with the LP recirculation operator.
13. When `LIC-301.PV` is near 50 %, put `LIC-301` in AUTO with `LIC-301.SP` = 50.0 %. Confirm `LIC-301.PV` holds the setpoint.
14. Put `PIC-201` in AUTO with `PIC-201.SP` = 139.0 barg. Confirm:
    - `PIC-201.PV` holds 139.0 barg;
    - `PV-401.POS` settles away from its limits, near 50 % at full load;
    - `PI-401` is near 3.49 barg.
15. Raise `FIC-301.SP` to 67.2 t/h. Confirm `FIC-301.PV` follows.
16. Increase CO2 load in steps with the CO2 compression operator. After each step, confirm:
    - NH3 follows through the ratio (`FIC-102.PV` tracks `FIC-102.SP`);
    - `PIC-201` and `LIC-301` hold their setpoints;
    - `FI-501` and `LIC-501.PV` stay stable.

### 3.4 N/C control

17. Check that `AIC-201.PV` updates every 5 minutes. Allow for the sample-system delay of about 5 minutes. Do not act on a single sample.
18. When `AIC-201.PV` has been within about 0.05 mol/mol of 2.95 for at least three consecutive samples, put `AIC-201` in AUTO with `AIC-201.SP` = 2.95 mol/mol. The loop trims slowly, so expect corrections over tens of minutes.

**Hold point 3:** The HP synthesis loop is declared in normal operation when every item in the Section 4 checklist is within its normal range and all controllers in the HP synthesis loop are in AUTO. Record the time in the shift log.

## 4. Normal operations checklist

Complete this checklist once per shift. Also check that `FIC-301.MODE`, `LIC-301.MODE`, `PIC-201.MODE` and `AIC-201.MODE` all read 1 (AUTO). Ranges below are the commissioning baseline.

| Item | Tag | Normal value (range) | Action if outside |
|---|---|---|---|
| E-201 bottom level | `LIC-301.PV` | 50.0 % (49.6 to 50.4) | Check that `LIC-301` is in AUTO and LV-301 is not at a limit. Compare with `FI-301`. See 6.4. |
| E-201 bottoms to LP section | `FI-301` | 156.0 t/h (151.9 to 160.5) | Compare with CO2 load (`FI-101`) and steam (`FIC-301.PV`). A high flow with normal load indicates poor stripping; see 6.3. Inform the LP recirculation operator. |
| HP steam to E-201 | `FIC-301.PV` | 67.2 t/h (66.0 to 68.4) | Check `FIC-301.SP` and `FIC-301.OP`. If the valve is near full open, check HP steam header supply. See 6.3. |
| Synthesis pressure | `PIC-201.PV` | 139.0 barg (138.7 to 139.3) | Check `PV-401.POS` and `PI-401`. See 6.1. |
| E-202 outlet / R-201 inlet temperature | `TI-200` | 165.5 degC (165.3 to 165.8) | Compare with `PIC-201.PV`. The condensing temperature rises about 1 K per bar of synthesis pressure. |
| D-401 pressure | `PI-401` | 3.49 barg (3.47 to 3.51) | Check `PV-401.POS` and LP steam header pressure. A falling drum pressure with PV-401 opening indicates loss of E-202 duty; see 6.1. |
| D-401 temperature | `TI-401` | 146.0 degC (145.8 to 146.2) | Compare with `PI-401`. It should track saturation temperature. If it does not, suspect the instrument. |
| LP steam export from D-401 | `FI-401` | 104.5 t/h (101.7 to 107.3) | Compare with load. Low export at normal load indicates reduced condensation in E-202. Check D-401 water level locally. |
| PV-401 position | `PV-401.POS` | 50.0 % (49.1 to 50.9) | A position trending toward full open indicates loss of E-202 heat transfer; see 6.1. A position trending toward closed indicates low load or a high LP header pressure. |
| R-201 outlet N/C ratio | `AIC-201.PV` | 2.95 mol/mol (2.94 to 2.96) | Check analyzer freshness, `AIC-201.OP` and `FIC-102`. See 6.2. |
| R-201 bottom stage temperature | `TI-201` | 187.3 degC (187.1 to 187.6) | High: more uncondensed CO2 is reaching R-201; check `PIC-201` and PV-401. Low: check N/C and load. |
| R-201 middle stage temperature | `TI-202` | 184.5 degC (184.2 to 184.7) | Compare with `TI-201` and `TI-203`. The profile should fall from bottom to top. |
| R-201 top (outlet) temperature | `TI-203` | 183.1 degC (182.8 to 183.3) | A low outlet temperature with a normal bottom temperature indicates reduced conversion or a high water ratio. Inform the shift supervisor. |

Also record any tag that shows bad quality or a value that has not changed for an unusually long time. A stuck reading keeps good quality status, so look for a flat trend.

## 5. Shutdown procedure

### 5.1 Normal shutdown

1. Agree the shutdown timing with the shift supervisor, the CO2 compression operator, the NH3 supply operator and the LP recirculation and evaporation operators.
2. Put `AIC-201` in MAN and hold `AIC-201.OP` at its current value. During load reduction, the ratio from `FI-101` keeps NH3 in step with CO2.
3. Reduce CO2 to E-201 in steps with the CO2 compression operator. After each step, confirm:
   - `FIC-102.PV` falls with `FI-101`;
   - `PIC-201.PV` holds 139.0 barg, with PV-401 closing as condensation duty falls;
   - `LIC-301.PV` holds 50 % as `FI-301` falls.
4. Steam on `FIC-301` is a fixed flow, so at lower load E-201 decomposes a larger share of the carbamate. Reduce `FIC-301.SP` in steps with load. This avoids overheating the E-201 bottoms and limits the gas load on E-202.
5. At minimum load, stop fresh NH3 by putting `FIC-102` in MAN and closing FV-102. Then ask the CO2 compression operator to divert CO2 away from E-201.
6. Decide with the shift supervisor whether to block in the HP synthesis loop or to drain it:
   - **Block-in (short stop):** Close LV-301 with `LIC-301` in MAN. Put `PIC-201` in MAN and hold PV-401 in position to keep D-401 hot. Keep tracing in service. Monitor `PIC-201.PV` and `TI-201`, `TI-202` and `TI-203` hourly for pressure rise or cooling.
   - **Drain (long stop):** Reduce `FIC-301` and drain R-201, E-202 and E-201 to the LP section under controlled let-down through LV-301. Then flush with process water as directed by the shift supervisor. Never let carbamate cool in HP lines.
7. Stop the carbamate recycle from P-501 only when the LP recirculation operator confirms that no further recycle is needed.
8. Close FV-301 and put `FIC-301` in MAN. When E-202 no longer raises steam, isolate D-401 from the LP steam header, or keep it pressurised if the loop is blocked in.
9. Record final values of `PIC-201.PV`, `TI-201`, `TI-202`, `TI-203` and `PI-401` in the shift log.

### 5.2 Emergency shutdown

Use this procedure when there is a major leak, fire, a loss of containment of NH3, a failure of a high-criticality machine (K-101 or P-501), or a loss of HP synthesis loop control.

1. Activate the synthesis trip, or confirm that it has tripped. Confirm that fresh CO2 to E-201 has stopped (`FI-101` falls to zero, with the CO2 venting from the K-101 suction header on `FI-103`). Confirm that fresh NH3 has stopped (`FIC-102.PV` at zero, `FV-102.POS` closed).
2. Put `AIC-201` and `FIC-102` in MAN with outputs at minimum, so that the ratio cannot reopen FV-102.
3. Put `LIC-301` in MAN and close LV-301. This keeps the HP synthesis loop liquid in place and prevents HP gas breakthrough to E-501.
4. Put `FIC-301` in MAN and close FV-301.
5. Put `PIC-201` in MAN and hold PV-401 at its last position. This keeps D-401 under pressure and stops E-202 from cooling quickly.
6. For a leak or fire, isolate the affected section, sound the alarm, evacuate upwind and follow the site emergency plan. Do not approach an NH3 release without breathing apparatus.
7. Once the HP synthesis loop is safe, monitor `PIC-201.PV` and `TI-201`, `TI-202` and `TI-203` continuously. Keep tracing in service. Inform the shift supervisor of the time since trip. The decision to restart or drain must be made before the HP synthesis loop cools enough for carbamate to crystallise.

## 6. Abnormal situations

### 6.1 Synthesis pressure high: loss of E-202 condensing duty

**What the operator sees:**
- `PIC-201.PV` above 139.3 barg.
- `PV-401.POS` well above 50 % and trending toward full open.
- `PI-401` and `TI-401` lower than normal.
- `FI-401` low for the load.
- `TI-201` rising, because more uncondensed CO2 condenses in the bottom stage of R-201.

E-202 is transferring less heat, for example because of fouling, gas blanketing or a low water level in D-401. It therefore needs a colder drum to keep the same duty.

**Immediate actions:**
1. Confirm that `PIC-201` is in AUTO and that `PV-401.POS` follows `PIC-201.OP`.
2. Check the water level in D-401 locally, and check the LP steam header pressure.
3. If PV-401 is fully open and `PIC-201.PV` is still rising, reduce CO2 load with the CO2 compression operator. NH3 follows automatically through the ratio.
4. Check that the `FI-501` recycle is normal. A sudden increase raises the gas load on E-202.

**Escalation:** Call the shift supervisor if `PIC-201.PV` keeps rising with PV-401 at full open, or if `TI-201` keeps rising. Call maintenance if PV-401 does not follow its demand.

### 6.2 N/C ratio off target or analyzer fault

**What the operator sees:**
- `AIC-201.PV` outside 2.94 to 2.96 mol/mol, with `AIC-201.OP` moving away from about 50 %.
- `TI-201`, `TI-202` and `TI-203` shifting.

Excess NH3 lowers reactor temperatures. A low N/C ratio lowers conversion and raises the carbamate load on E-201.

**Immediate actions:**
1. Check that `AIC-201.PV` is updating every 5 minutes. A value that does not change for several sample cycles is a stuck analyzer, not a process change.
2. If you suspect the analyzer, put `AIC-201` in MAN and hold `AIC-201.OP` at its last good value. Near 50 % is the design ratio. The NH3/CO2 ratio from `FI-101` continues to protect against load changes.
3. Check that `FIC-102` is in cascade and that `FIC-102.PV` follows `FIC-102.SP`. Check that `FI-101` is reading correctly.
4. Make manual corrections to `AIC-201.OP` in small steps only. Wait at least 20 minutes between steps to allow for the R-201 residence time and the analyzer delay.

**Escalation:** Call the shift supervisor if the N/C ratio is outside the normal band for more than one hour. Call the instrument technician for an analyzer fault.

### 6.3 Reduced HP steam to E-201

**What the operator sees:**
- `FIC-301.PV` below 66.0 t/h, or `FIC-301.OP` near full open.
- `FI-301` above normal for the load, because more carbamate stays in the bottoms.
- Over time, a larger carbamate recycle on `FI-501` and a rising `LIC-501.PV` in the LP section.
- Less stripper gas reaching E-202, so `FI-401` falls.

**Immediate actions:**
1. Check `FIC-301.MODE` and `FIC-301.SP`, and check the HP steam header supply.
2. If steam cannot be restored, reduce CO2 load with the CO2 compression operator to match the available stripping duty.
3. Warn the LP recirculation operator to expect higher carbamate load and recycle.

**Escalation:** Call the shift supervisor if `FIC-301.PV` cannot be restored within 15 minutes. Call maintenance if FV-301 does not respond to its demand.

### 6.4 E-201 level control upset

**What the operator sees:**
- `LIC-301.PV` drifting away from 50 %, with LV-301 demand at a limit.
- `FI-301` either not following `LIC-301.OP` or swinging.

If the level is low, there is a risk of HP gas blowing through to E-501. If the level is high, liquid can carry over and stripping becomes poor.

**Immediate actions:**
1. If the level is low and falling, put `LIC-301` in MAN and close LV-301 in steps until the level recovers. Confirm the level on the local gauge.
2. If the level is high with LV-301 fully open, check E-501 back-pressure with the LP recirculation operator, and reduce load if needed.
3. If `FI-301` disagrees with the valve demand, suspect the valve or the transmitter.

**Escalation:** Call the shift supervisor immediately if the level falls below the visible range. Call maintenance for LV-301 sticking or erosion.

### 6.5 Loss of NODE-A indication

**What the operator sees:** All HP synthesis loop tags (`PIC-201`, `LIC-301`, `FIC-301`, `AIC-201`, `TI-200` to `TI-203`, and the D-401 tags) are marked bad at the same time.

**Immediate actions:**
1. Do not change any setpoints. Watch the HP synthesis loop from the field using local gauges for synthesis pressure, the E-201 level and D-401 pressure.
2. Watch the neighbouring units on NODE-B and NODE-C (`FI-101`, `FIC-102.PV`, `FI-501`, `LIC-501.PV`) for signs of upset.
3. If good-quality values do not return within a few minutes, or if the field readings show a deviation, stop the load and use the emergency shutdown procedure in 5.2.

**Escalation:** Inform the shift supervisor and the instrument technician immediately.
