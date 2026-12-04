# Standard operating procedure: Evaporation, Urea plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| SOP-EVAPORATION | C | 2025-08-20 | Demo Fertilizers, Technical Department | Operations, approved by Production Manager |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| C | 2025-08-20 | Periodic review and update |

## 1. Purpose and scope

This procedure covers start-up, normal operation, shutdown and abnormal situations for the Evaporation unit of the Urea plant (UREA). The unit receives urea solution from the LP decomposer and carbamate condenser E-501, holds it in the urea solution tank T-601, and concentrates it in the vacuum evaporator E-701 to a urea melt of 99.7 wt% for the finishing section.

The procedure applies to the following equipment and control loops:

| Equipment | Description | Controller |
|---|---|---|
| T-601 | Urea solution tank | LIC-601 (level) |
| LV-601 | Evaporator feed valve | LIC-601 output |
| E-701 | Vacuum evaporator | TIC-701 (melt temperature), PIC-701 (pressure) |
| TV-701 | Evaporator LP steam valve | TIC-701 output |
| PV-701 | Evaporator vacuum valve | PIC-701 output |

Design and commissioning operating point for E-701:

| Quantity | Value |
|---|---|
| Urea solution feed (`FI-601`) | 140.0 t/h |
| LP steam to E-701 (`FI-701`) | 49.3 t/h |
| Melt temperature (`TIC-701.PV`) | 140.0 degC |
| Evaporator pressure (`PIC-701.PV`) | 36.6 mbar a (design 37 mbar a) |
| Melt to finishing (`FI-702`) | 92.1 t/h (design 91.9 t/h) |
| Melt concentration (`AI-701`) | 99.7 wt% |
| Melt biuret (`AI-702`) | 0.80 wt% |

The water left in the melt follows Raoult's law for urea and water: x_water = P_evap / Psat_water(T_evap). A higher melt temperature or a deeper vacuum (lower `PIC-701.PV`) gives a drier melt. Biuret is proportional to the melt's residence time in E-701 and roughly doubles for every 10 K rise in melt temperature. These two relationships govern most operating decisions in this unit.

This procedure does not cover the HP synthesis loop, the LP recirculation unit or the finishing section, except where their condition affects the Evaporation unit.

## 2. Safety and prerequisites

### 2.1 Hazards specific to the Evaporation unit

- **Hot urea melt.** E-701 and the melt lines to finishing run at about 140 degC. Urea melts at about 133 degC, so the melt runs only a few kelvin above its freezing point. Melt contact causes severe burns. Melt that cools in a line or a dead leg solidifies and blocks it, and a blocked line that is reheated can rupture if it is heated in the middle before the ends.
- **Ammonia.** The urea solution in T-601 and the vapours from E-701 carry dissolved NH3 and NH3 from biuret formation. Expect NH3 at drains, sample points and the vacuum system vent. Opening any part of the unit can release NH3.
- **LP steam and condensate.** TV-701 supplies LP steam to the E-701 heater. Steam and condensate lines are hot and under pressure.
- **Vacuum.** E-701 runs at about 37 mbar a. Air in-leakage at flanges, glands and instrument connections degrades the vacuum. Never open E-701 or its vapour line to atmosphere while under vacuum.
- **Crystallisation in T-601 and feed lines.** Urea solution crystallises if it cools. Steam tracing and jacketing on T-601, LV-601 and the feed line must stay in service whenever they contain solution.

### 2.2 Permits and PPE

- Work on E-701, T-601, the melt lines or the vacuum system requires a permit to work with positive isolation, draining and NH3 gas testing.
- Line-breaking on melt or solution lines requires a line-break permit. Confirm the line is drained, depressurised and at atmospheric pressure before breaking.
- Minimum PPE in the unit: hard hat, safety glasses, flame-retardant coveralls, safety boots and a personal NH3 detector. Carry an escape respirator.
- For melt sampling, drain operations and work near melt lines, add a face shield, heat-resistant gloves and a heat-resistant apron.

### 2.3 Interlocks and systems that must be healthy

Before start-up, confirm with the control room and the instrument technician that:

- The protective trips and alarms for E-701 and T-601 listed in the site interlock register are healthy, tested and not bypassed. Any bypass needs the shift supervisor's written approval.
- All transmitters in the unit read with good quality on DCS NODE-B: `LIC-601.PV`, `FI-601`, `TIC-701.PV`, `PIC-701.PV`, `FI-701`, `FI-702`, `AI-701`.
- The melt concentration analyser `AI-701` is in service, and the laboratory is ready to analyse biuret (`AI-702`).
- LV-601, TV-701 and PV-701 stroke fully and smoothly. Their positions must follow `LIC-601.OP`, `TIC-701.OP` and `PIC-701.OP`.

### 2.4 Conditions in neighbouring units

- **LP recirculation (E-501):** in operation or ready to send urea solution to T-601.
- **Finishing:** ready to receive melt, and agreed on how off-specification melt will be handled during start-up.
- **LP steam header:** available at normal pressure.
- **Vacuum system and cooling water:** available, and the vacuum condensers have cooling water flowing.
- **Steam tracing:** in service on T-601, the feed line, E-701 and the melt lines to finishing.

## 3. Start-up procedure

These steps assume E-701 is empty, clean and closed, that all isolations are removed, and that the HP synthesis loop and the LP recirculation unit are starting or running.

### 3.1 Preparation

1. Confirm all prerequisites in section 2 are met. Record the permit cancellations in the shift log.
2. Put LIC-601 in MAN (`LIC-601.MODE` = 0) and set `LIC-601.OP` to 0 %. Confirm LV-601 is closed.
3. Put TIC-701 in MAN (`TIC-701.MODE` = 0) and set `TIC-701.OP` to 0 %. Confirm TV-701 is closed and `FI-701` reads zero.
4. Put PIC-701 in MAN (`PIC-701.MODE` = 0) and set `PIC-701.OP` to 0 %. Confirm PV-701 is closed.
5. Set `LIC-601.SP` to 50.0 %, `TIC-701.SP` to 140.0 degC and `PIC-701.SP` to 36.6 mbar a.
6. In the field, walk the line from E-501 to T-601, through LV-601 to E-701, and on to finishing. Confirm block valves are in their operating position, drains are closed and the steam tracing is warm along the whole route.

### 3.2 Fill T-601

7. Confirm urea solution is arriving from E-501. `LIC-601.PV` should rise steadily.
8. Check the level in the field against `LIC-601.PV` once the level is in the visible range.
9. **Hold point:** do not start feed to E-701 until `LIC-601.PV` is near 50 % and the vacuum is established (step 12).

### 3.3 Establish vacuum on E-701

10. Start the vacuum system according to its own operating instruction.
11. Open PV-701 in small steps with `PIC-701.OP`. Confirm `PIC-701.PV` falls from atmospheric pressure.
12. When `PIC-701.PV` approaches 36.6 mbar a, put PIC-701 in AUTO (`PIC-701.MODE` = 1). Confirm `PIC-701.PV` settles in the band 36.0 to 37.2 mbar a with `PIC-701.OP` steady and not at a limit.
13. **Hold point:** if `PIC-701.PV` cannot reach the setpoint with PV-701 well open, check for air in-leakage and confirm the vacuum system performance before going further.

### 3.4 Start feed and heating

14. Open LV-601 slowly with `LIC-601.OP` to start feeding solution to E-701. Confirm `FI-601` rises.
15. Open TV-701 in small steps with `TIC-701.OP` as soon as feed reaches E-701. Confirm `FI-701` rises and `TIC-701.PV` begins to rise.
    - Raise steam with the feed.
    - Do not heat E-701 hard with little or no liquid in it.
16. Raise feed and steam together until `TIC-701.PV` approaches 140.0 degC.
17. Put TIC-701 in AUTO (`TIC-701.MODE` = 1). Confirm `TIC-701.PV` follows `TIC-701.SP` and holds within 139.6 to 140.4 degC.
18. Put LIC-601 in AUTO (`LIC-601.MODE` = 1). Confirm `LIC-601.PV` holds near 50.0 % and `FI-601` follows the supply from E-501.

### 3.5 Melt quality and release to finishing

19. Watch `AI-701`. The analyser samples every 5 minutes, holds its value between samples and has about 2 minutes of sample delay, so allow several samples before judging the trend.
20. **Hold point:** inform the finishing control room that the melt is off-specification until `AI-701` reads 99.7 wt% for at least three consecutive samples. Handle off-specification melt according to the agreed finishing arrangement.
21. Confirm `FI-702` rises in proportion to the feed. At full feed, `FI-702` should be near 92.1 t/h, or roughly two thirds of `FI-601`.
22. Take a melt sample for biuret. The result (`AI-702`) arrives about 1.5 hours after sampling. Confirm it is near 0.80 wt%.
23. Record the start-up and the first steady readings of all checklist tags (section 4) in the shift log.

## 4. Normal operations checklist

Complete this checklist once per shift and record the values in the shift log. Confirm the controller modes before you read the values: `LIC-601.MODE`, `TIC-701.MODE` and `PIC-701.MODE` should all be 1 (AUTO).

| Item | Tag | Normal value or range | Action if outside |
|---|---|---|---|
| T-601 level | `LIC-601.PV` | 50.0 % (49.6 to 50.4) | Check that LIC-601 is in AUTO and that `LIC-601.OP` is not at 0 % or 100 %. Compare the supply from E-501 with `FI-601`. See 6.5. |
| Urea solution feed to E-701 | `FI-601` | 140.0 t/h (136.3 to 143.5) | A change normally follows the plant load. If the load is unchanged, check LV-601 and the T-601 level. Inform the shift supervisor of a sustained change. |
| Melt temperature | `TIC-701.PV` | 140.0 degC (139.6 to 140.4) | Check that TIC-701 is in AUTO and that `TIC-701.OP` is not saturated. Check the LP steam supply. See 6.3. |
| Evaporator pressure | `PIC-701.PV` | 36.6 mbar a (36.0 to 37.2) | Check that PIC-701 is in AUTO and the position of `PIC-701.OP`. Check the vacuum system and cooling water. See 6.2. |
| LP steam to E-701 | `FI-701` | 49.3 t/h (48.0 to 50.8) | Compare with the feed rate. High steam at normal feed suggests heater fouling or a wet feed. Low steam with low `TIC-701.PV` suggests a steam supply problem. |
| Melt to finishing | `FI-702` | 92.1 t/h (89.8 to 94.5) | Compare with `FI-601`. A low ratio of melt to feed points to a wetter feed. Inform finishing of any change. |
| Melt concentration | `AI-701` | 99.7 wt% | Check `PIC-701.PV` and `TIC-701.PV` first. Confirm the analyser is updating every 5 minutes. See 6.1. |
| Melt biuret (lab) | `AI-702` | 0.80 wt% (0.77 to 0.82) | Check the melt temperature and the feed rate. Low load gives a longer residence time and more biuret. See 6.4. |

Notes for the checklist:

- **NODE-B outages.** All tags in this unit are on DCS NODE-B. If every tag shows bad quality at once, treat it as a NODE-B communication outage, not a process upset. Check E-701 and T-601 locally and inform the instrument technician.
- **Frozen readings.** A reading that has not changed at all over several minutes while related tags are moving may be stuck. Cross-check it against the related tags and a field gauge before acting on it.
- **Single spikes.** A single-sample spike on one tag, with no response on the related tags, is not a process event. Record it but do not act on it.
- **Valve outputs.** Record the controller outputs `LIC-601.OP`, `TIC-701.OP` and `PIC-701.OP` as well. A slow drift in output at a constant load is an early sign of heater fouling, falling vacuum system capacity or valve wear.

## 5. Shutdown procedure

### 5.1 Normal shutdown

A normal shutdown of the Evaporation unit follows the reduction and stop of the HP synthesis loop and the LP recirculation unit.

1. Inform the finishing control room of the planned shutdown and the expected time melt flow will stop.
2. As synthesis load is reduced, keep LIC-601, TIC-701 and PIC-701 in AUTO. Confirm `FI-601`, `FI-701` and `FI-702` fall together and `TIC-701.PV` stays at 140.0 degC.
3. At reduced load the melt spends longer in E-701, so biuret rises. Request an extra biuret sample (`AI-702`) during prolonged low-rate operation.
4. When the supply from E-501 stops, decide with the shift supervisor how much solution to leave in T-601:
   - If T-601 is to be emptied, put LIC-601 in MAN and keep feeding E-701 with `LIC-601.OP` until `LIC-601.PV` reaches its lowest working level.
   - If solution is to be held in T-601, confirm that the steam tracing and heating on T-601 stay in service.
5. Put LIC-601 in MAN and close LV-601 (`LIC-601.OP` = 0 %). Confirm `FI-601` reads zero.
6. Put TIC-701 in MAN and reduce `TIC-701.OP` as E-701 empties. Keep enough steam to hold the remaining melt molten while it drains to finishing.
7. When `FI-702` falls to zero and E-701 is drained, close TV-701 (`TIC-701.OP` = 0 %). Confirm `FI-701` reads zero.
8. Flush E-701 and the melt lines to finishing with hot condensate according to the site flushing instruction. This dissolves residual urea before it solidifies.
9. Put PIC-701 in MAN and close PV-701 (`PIC-701.OP` = 0 %). Stop the vacuum system according to its own instruction.
10. Break vacuum on E-701 in a controlled way through the designated vent. Confirm `PIC-701.PV` rises to atmospheric pressure.
11. Keep the steam tracing in service on any line that still contains solution or melt.
12. Record the final readings, the T-601 level and the flushing completed in the shift log.

### 5.2 Emergency shutdown

Shut down the Evaporation unit immediately in any of these cases:

- a melt or solution leak, or an NH3 release
- fire in the unit
- loss of LP steam that cannot be restored
- a total loss of vacuum
- a trip of the upstream synthesis or LP sections that stops the supply to T-601, where the supervisor decides the evaporator must stop
- a request from finishing to stop melt flow at once

1. Raise the alarm according to the site emergency plan. For a leak or NH3 release, evacuate the area upwind and isolate from a safe position.
2. Put LIC-601 in MAN and close LV-601 (`LIC-601.OP` = 0 %). Confirm `FI-601` falls to zero.
3. Put TIC-701 in MAN and close TV-701 (`TIC-701.OP` = 0 %). Confirm `FI-701` falls to zero.
4. Inform the finishing control room that melt flow has stopped.
5. Put PIC-701 in MAN. Leave PV-701 open until the steam to E-701 is off, then close it (`PIC-701.OP` = 0 %). Do not admit air to E-701 while hot vapour is still being drawn off.
6. Watch `TIC-701.PV`. Melt freezes at about 133 degC, so drain E-701 and the melt lines before the temperature falls toward that value, provided it is safe to do so. If draining is not possible, keep the steam tracing in service and inform the shift supervisor that the melt may solidify.
7. Watch `LIC-601.PV`. If E-501 is still sending solution, T-601 is now accumulating it. Inform the shift supervisor of the time left before T-601 is full, so the upstream sections can reduce or stop.
8. Inform the shift supervisor and record the event, the time and the actions taken in the shift log.

## 6. Abnormal situations

### 6.1 Low melt concentration at E-701

**What you see**
- `AI-701` falls below 99.7 wt%.
- Depending on the cause, one or more of these goes with it:
  - `PIC-701.PV` above 37.2 mbar a
  - `TIC-701.PV` below 139.6 degC
  - `FI-601` above 143.5 t/h, or a wetter feed (a lower ratio of `FI-702` to `FI-601`)

**Immediate actions**
1. Confirm the reading is real. Check that `AI-701` is updating every 5 minutes and is not stuck. Allow for its sample delay of about 2 minutes.
2. Check `PIC-701.PV`. A loss of vacuum is the most common cause, because the water left in the melt is proportional to the evaporator pressure. If the pressure is high, go to 6.2.
3. Check `TIC-701.PV` and `TIC-701.OP`. If the temperature is low and TV-701 is fully open, the heater is short of steam or fouled. Go to 6.3.
4. Check `FI-601`. If the feed has risen beyond what E-701 can handle, ask the shift supervisor about reducing the plant load. T-601 can buffer only a short-term surplus.
5. Do not raise `TIC-701.SP` to dry the melt. Every 10 K roughly doubles biuret. Raise it only on the shift supervisor's instruction and request a biuret sample afterwards.
6. Inform finishing that the melt is off-specification.

**Escalation**
- Call the shift supervisor if `AI-701` stays below 99.7 wt% for more than three consecutive analyser samples.
- Call the instrument technician if the analyser disagrees with the process conditions, for example normal pressure and temperature but low `AI-701`.

### 6.2 Loss of vacuum at E-701

**What you see**
- `PIC-701.PV` rises above 37.2 mbar a.
- `PIC-701.OP` drives towards 100 %.
- `AI-701` falls after a short delay. `TIC-701.PV` may rise slightly, because water boils off less readily at the higher pressure.

**Immediate actions**
1. Confirm PIC-701 is in AUTO and PV-701 is following `PIC-701.OP`.
2. Check the vacuum system in the field: motive steam (if steam ejectors are fitted), cooling water to the vacuum condensers, and the condensate drains from the condensers.
3. Check for air in-leakage at E-701 and the vapour line. Look for open vents and drains, loose flanges and instrument connections that have been disturbed.
4. If the pressure keeps rising, reduce the feed to E-701 to limit off-specification melt. Ask the shift supervisor to reduce the plant load, because T-601 will start to fill.
5. If the vacuum is lost completely, follow 5.2.

**Escalation**
- Call the shift supervisor at once if `PIC-701.PV` stays above the normal band with PV-701 fully open.
- Call maintenance for a vacuum system fault or a confirmed air leak.

### 6.3 Loss of LP steam or falling melt temperature at E-701

**What you see**
- `TIC-701.PV` falls below 139.6 degC.
- `TIC-701.OP` rises towards 100 %.
- `FI-701` either falls (a steam supply problem) or stays normal while the temperature still falls (heater fouling or a much wetter feed).
- `AI-701` falls.

**Immediate actions**
1. Confirm TIC-701 is in AUTO and TV-701 is following `TIC-701.OP`.
2. Check the LP steam header pressure with the utilities operator.
3. Check the heater condensate drainage in the field. Condensate backing up into the heater reduces heat transfer.
4. If `TIC-701.PV` keeps falling, reduce the feed to E-701 so the available steam can hold the melt temperature.
5. If the temperature approaches the melt freezing point (about 133 degC), stop the feed and drain E-701 according to 5.2 before the melt solidifies.

**Escalation**
- Call the shift supervisor if `TIC-701.PV` cannot be held at 140.0 degC.
- Call maintenance for TV-701 or condensate system faults.
- Report a slow rise in `FI-701` at constant feed and temperature to the process engineer as possible heater fouling.

### 6.4 High biuret in melt from E-701

**What you see**
- `AI-702` above 0.82 wt%.
- This is a laboratory result. It arrives about 1.5 hours after sampling, every 6 hours, so it reflects conditions from about 1.5 hours earlier.

**Immediate actions**
1. Check the trend of `TIC-701.PV` over the sample period. Melt running above 140.0 degC is the most likely cause, because every 10 K roughly doubles biuret. Confirm `TIC-701.SP` is 140.0 degC.
2. Check `FI-601` and `FI-702` over the same period. Low load means the melt stays longer in E-701, which raises biuret.
3. Check for a temperature transmitter fault. Compare `TIC-701.PV` with a local indication if one is available.
4. Request a repeat sample to confirm the result.

**Escalation**
- Inform finishing and the shift supervisor if the repeat sample confirms high biuret.
- Call the process engineer if biuret stays high while temperature and load are normal.

### 6.5 Level deviation in T-601

**What you see**

| Direction | Signs | Likely causes |
|---|---|---|
| Rising | `LIC-601.PV` above 50.4 % and climbing; `LIC-601.OP` at or near 100 % | The supply from E-501 exceeds what E-701 is taking. E-701 feed may have been reduced because of 6.1 to 6.3, or LV-601 may be stuck. |
| Falling | `LIC-601.PV` below 49.6 % and falling; `LIC-601.OP` near 0 % | The supply from E-501 has fallen, or a drain or bypass is open. |

**Immediate actions**
1. Confirm LIC-601 is in AUTO and that `FI-601` responds to `LIC-601.OP`. If it does not, suspect LV-601.
2. Rising level:
   - Confirm E-701 is not limited by vacuum or steam.
   - Inform the shift supervisor of the time left before T-601 is full, so the upstream load can be reduced.
3. Falling level:
   - Check the supply from E-501 with the LP recirculation operator.
   - Check T-601 drains in the field.
   - As the feed to E-701 falls, watch `TIC-701.PV`. Keep TIC-701 in AUTO so steam follows the reduced feed.
   - Request a biuret sample if low feed continues.
4. If LV-601 is stuck, put LIC-601 in MAN and control the level with the LV-601 bypass in the field according to the site instruction, in contact with the control room.

**Escalation**
- Call the shift supervisor if the level is still moving away from 50 % after the controller has saturated.
- Call maintenance for an LV-601 fault.
