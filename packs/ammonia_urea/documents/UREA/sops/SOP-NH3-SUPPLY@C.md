# Standard operating procedure: NH3 storage and supply, Urea plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| SOP-NH3-SUPPLY | C | 2025-08-20 | Demo Fertilizers, Technical Department | Operations, approved by Production Manager |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| C | 2025-08-20 | Periodic review and update |

## 1. Purpose and scope

This procedure covers start-up, normal operation, shutdown and abnormal situations for the NH3 storage and supply unit of the urea plant. The unit has two parts:

- **T-100 NH3 storage.** Receives NH3 product from the ammonia plant, measured by `FI-104`. Inventory is indicated by `LI-100`. The design storage capacity is 40,000 t.
- **FV-102 fresh NH3 control valve.** Controlled by `FIC-102`. It meters fresh NH3 from T-100 to the HP carbamate condenser E-202.

`FIC-102` runs in cascade. In AUTO, its setpoint `FIC-102.SP` is recalculated every DCS scan (10 s) as:

> `FIC-102.SP` = design NH3/CO2 ratio × `FI-101` (fresh CO2 to the HP stripper) × trim from `AIC-201.OP`

- At `AIC-201.OP` = 50 %, the trim corresponds to the design ratio.
- The design fresh feeds are 52.0 t/h NH3 to 67.2 t/h CO2. This is about 0.77 t NH3 per t CO2, or about 2.0 mol/mol.
- At commissioning, `FIC-102.SP` was 52.2 t/h against `FI-101` at 67.3 t/h.
- A load change on CO2 compressor K-101 moves the NH3 flow at once.
- The reactor outlet N/C analyser `AIC-201` (setpoint 2.95 mol/mol) trims the ratio slowly (integral time 4000 s).

This procedure does not cover:

- the ammonia plant rundown to T-100;
- the internal operation of the HP synthesis loop (E-201, E-202, R-201);
- CO2 compressor K-101.

These are referenced only where they set conditions for this unit.

## 2. Safety and prerequisites

### 2.1 Hazards specific to the NH3 storage and supply unit

| Hazard | Where | Consequence |
|---|---|---|
| Toxic, corrosive anhydrous NH3 | T-100, NH3 transfer lines, FV-102 and its flanges, sample and drain points | Severe eye, skin and respiratory injury. A toxic cloud can drift across the site. |
| Liquid NH3 flashing on release | Any opening of FV-102 piping, drains, vents | Cold burns. Rapid formation of a dense, ground-hugging vapour cloud. |
| High-pressure NH3 delivery to the synthesis loop | Downstream of FV-102 into E-202 at about 140 bar synthesis pressure | Backflow or a leak at high pressure if isolations are not correct. |
| Wrong NH3/CO2 ratio | FV-102 to E-202 | Reactor N/C off target. Lower CO2 conversion, upset synthesis pressure `PIC-201.PV` and reactor temperatures `TI-201` to `TI-203`. |
| Overfilling or emptying T-100 | T-100 | Loss of containment. Or loss of NH3 supply, forcing a urea plant load cut or trip. |

### 2.2 Permits and PPE

- Any work that opens NH3 containment needs a hot or cold work permit with line-break authorisation. Examples: FV-102 maintenance, instrument work on `FI-104`, `LI-100` or the `FIC-102` transmitter, and drain or vent operations. The equipment must be isolated, depressurised and purged before it is opened.
- Minimum PPE in the T-100 and FV-102 area:
  - safety glasses;
  - helmet;
  - flame-retardant coveralls;
  - an escape respirator rated for NH3, carried at all times.
- For line breaks, sampling or draining, add the following:
  - a full-face respirator, or breathing air as specified on the permit;
  - NH3-resistant gauntlets;
  - a face shield;
  - a chemical suit as specified on the permit.
- Before entering the area, confirm the wind direction, the escape route and the location of the nearest safety shower and eyewash.

### 2.3 Protections that must be healthy

The following must be healthy and not bypassed. Any bypass needs the site's override authorisation.

- NH3 gas detection around T-100 and the FV-102 area.
- The high-level and low-level protections on T-100.
- The emergency isolation of the NH3 supply to the HP synthesis loop.
- The trip of the fresh NH3 feed on loss of CO2 or on shutdown of the HP synthesis loop.

### 2.4 Conditions in neighbouring units before NH3 is fed

| Unit / equipment | Condition required |
|---|---|
| Ammonia plant (AMM) | Rundown to T-100 available, or agreed to be off. `FI-104` reading healthy. |
| CO2 compression, K-101 | Running with `PIC-100` in AUTO. `FI-101` healthy and delivering CO2 to E-201. |
| HP synthesis, E-202 / R-201 | Loop pressurised and ready for feed. `PIC-201` in AUTO and holding near 139.0 barg. |
| HP synthesis, AIC-201 | Analyser sampling and reading plausible values. `AIC-201` in MAN with `AIC-201.OP` at 50 % for start-up. |
| LP recirculation, P-501 | Carbamate recycle available, as required by the synthesis start-up procedure. |
| DCS | NODE-C and NODE-A communicating. No tags of this unit flagged bad. |

## 3. Start-up procedure

These steps cover introducing fresh NH3 from T-100 through FV-102 to E-202 after a shutdown of the urea plant. The ammonia plant may still be running into T-100.

1. **Confirm the permits are closed.** All permits on T-100, FV-102 and the NH3 transfer lines are signed off. Blinds are removed and line-up is complete per the isolation list.
2. **Check the T-100 inventory.** Read `LI-100`.
   - Confirm there is enough NH3 to start and run the urea plant until the ammonia plant rundown is steady. The commissioning inventory was 38.2 % (band 37.6 to 38.9 %).
   - Confirm T-100 has space to accept the ammonia plant rundown during the start-up.
3. **Check the ammonia plant supply.** Read `FI-104`.
   - If the ammonia plant is running, expect a flow near 70.8 t/h (band 69.1 to 72.5 t/h).
   - Agree the rundown plan with the ammonia plant control room.
4. **Check the instrument status.** Confirm that `FI-104`, `LI-100`, `FIC-102.PV`, `FV-102.POS` and `FI-101` show good quality and are not frozen. A stuck reading repeats the same value with good quality. Compare against a field indication where one is available.
5. **Stroke-check FV-102.** Use this step only if FV-102 has been maintained or isolated from the HP loop.
   - With the FV-102 isolations still closed, put `FIC-102` in MAN (`FIC-102.MODE` = 0).
   - Step `FIC-102.OP` to 0, 25, 50 and back to 0 %.
   - Confirm `FV-102.POS` follows each demand within seconds.
   - Leave `FIC-102.OP` at 0 %.
6. **Line up the NH3 path.** Open the manual isolations from T-100 to FV-102 and from FV-102 to E-202. FV-102 stays closed (`FIC-102.OP` = 0 %).
   - Confirm `FIC-102.PV` reads zero.
   - Confirm no NH3 alarms are active in the area.
7. **HOLD POINT: synthesis loop and CO2 ready.** Before any NH3 is fed, the shift supervisor confirms:
   - K-101 is delivering CO2, with `FI-101` steady and `PIC-100` in AUTO;
   - E-202 and R-201 are ready per the HP synthesis start-up procedure;
   - `PIC-201` is in AUTO.

   Never feed NH3 to E-202 without CO2 flow.
8. **Set the ratio trim.** Confirm `AIC-201` is in MAN (`AIC-201.MODE` = 0) with `AIC-201.OP` = 50 %, which is the design ratio.
9. **Start NH3 in MAN.** Open FV-102 slowly by raising `FIC-102.OP` in small steps. Bring `FIC-102.PV` towards about 0.77 × `FI-101` (t/h).
   - Watch `PIC-201.PV` and `TI-200` while opening.
   - Synthesis pressure and reactor inlet temperature respond as carbamate forms in E-202.
   - Do not open faster than the HP synthesis operator can follow.
10. **Transfer FIC-102 to AUTO.** When `FIC-102.PV` is within about 2 t/h of the calculated ratio flow, put `FIC-102` in AUTO (`FIC-102.MODE` = 1). Confirm that:
    - `FIC-102.SP` now tracks `FI-101`, at about 0.77 t NH3 per t CO2;
    - `FIC-102.PV` follows `FIC-102.SP` within about a minute (Kc 0.3, Ti 15 s);
    - `FV-102.POS` settles without cycling.
11. **Check the ratio.** Calculate `FIC-102.SP` / `FI-101`. It should be close to 52.2 / 67.3, about 0.776.
    - If the ratio is clearly wrong with `AIC-201.OP` at 50 %, put `FIC-102` back in MAN. Hold the flow and inform the shift supervisor.
    - The ratio calculation or the `FI-101` measurement is suspect.
12. **HOLD POINT: N/C analyser valid.** Wait until `AIC-201.PV` has given several consecutive valid samples. The analyser samples every 5 minutes with about 5 minutes sample delay. Allow at least 30 minutes after NH3 introduction.
    - Confirm the reading is plausible and trending towards 2.95 mol/mol (normal band 2.94 to 2.96).
13. **Put AIC-201 in AUTO.** Confirm `AIC-201.SP` = 2.95 mol/mol, then put `AIC-201` in AUTO (`AIC-201.MODE` = 1).
    - Expect `AIC-201.OP` to move only slowly, over tens of minutes.
    - `FIC-102.SP` shifts accordingly.
14. **Follow the load-up.** As K-101 raises CO2 towards design, confirm that `FIC-102.SP` and `FIC-102.PV` rise in proportion with `FI-101`.
    - At design load, expect `FIC-102.PV` near 52.2 t/h and `FV-102.POS` near 50.0 %.
15. **Check the T-100 balance.** Compare `FI-104` with `FIC-102.PV`.
    - At the commissioning baseline, the rundown (70.8 t/h) exceeds the urea plant draw (52.2 t/h). `LI-100` therefore rises slowly.
    - Agree the inventory plan with the ammonia plant and the shift supervisor.
16. **Record the start-up.** Log the time of NH3 introduction, the time of transfer to AUTO, and the values of `LI-100`, `FI-104`, `FIC-102.PV`, `FV-102.POS` and `AIC-201.OP` in the shift log.

## 4. Normal operations checklist

Complete once per shift. Record the reading, tick if normal, and record any action taken.

| # | Item | Tag | Normal value or range | Action if outside |
|---|---|---|---|---|
| 1 | NH3 rundown from the ammonia plant to T-100 | `FI-104` | 70.8 t/h (69.1 to 72.5 t/h) | Ask the ammonia plant control room for the reason and the expected duration. If low, check the T-100 inventory trend (§6.2). If high, check the space in T-100 (§6.1). |
| 2 | T-100 inventory | `LI-100` | 38.2 % (37.6 to 38.9 %) | Check the trend over the last 24 h against the difference between `FI-104` and `FIC-102.PV`. Inform the shift supervisor and agree a plan with the ammonia plant (§6.1, §6.2). |
| 3 | Fresh NH3 flow to E-202 | `FIC-102.PV` | 52.2 t/h (50.9 to 53.5 t/h) at design CO2 load | Check that `FIC-102.PV` follows `FIC-102.SP`. If the CO2 load has changed, the flow should have changed in proportion with `FI-101`. If it has not, see §6.3 and §6.4. |
| 4 | Fresh NH3 flow setpoint | `FIC-102.SP` | 52.2 t/h (51.2 to 53.2 t/h) at design CO2 load | Check that `FIC-102.SP` / `FI-101` ≈ 0.776 with `AIC-201.OP` near 50 %. If not, see §6.4. |
| 5 | FV-102 position | `FV-102.POS` | 50.0 % (49.1 to 51.0 %) | Compare with `FIC-102.OP`. A mismatch or a valve near fully open or fully closed: see §6.3. |
| 6 | FIC-102 mode | `FIC-102.MODE` | 1 (AUTO) | If in MAN, find out why from the shift log and the board operator. Return to AUTO only when the cause is cleared (§3 step 10). |
| 7 | N/C trim output | `AIC-201.OP` | Near 50 % (design ratio) | A steady drift away from 50 % means the fresh NH3/CO2 ratio is being corrected for a reason. Inform the HP synthesis operator (§6.4). |
| 8 | Reactor outlet N/C | `AIC-201.PV` | 2.95 mol/mol (2.94 to 2.96) | Check that the analyser is updating (a new value every 5 minutes). If off target, see §6.4. |
| 9 | Field round, T-100 and FV-102 | none | No NH3 smell, no frost or ice on flanges, no gas alarms | Report any leak at once (§5.2, §6.5). |
| 10 | Unit mass balance | `FI-104`, `FIC-102.PV`, `LI-100` | `LI-100` trend consistent with `FI-104` − `FIC-102.PV` | An inconsistent trend suggests a measurement fault or an unaccounted loss. Inform the shift supervisor and request an instrument check. |

## 5. Shutdown procedure

### 5.1 Normal shutdown

A normal shutdown of the NH3 supply to E-202 follows the planned shutdown of the HP synthesis loop and CO2 compressor K-101. The ammonia plant may continue running into T-100.

1. **Agree the plan.** Agree the shutdown timing with the shift supervisor, the HP synthesis operator and the ammonia plant control room. In particular, agree where the ammonia plant rundown `FI-104` goes while the urea plant is down. Confirm that T-100 has the space, from `LI-100`.
2. **Freeze the N/C trim.** Put `AIC-201` in MAN (`AIC-201.MODE` = 0) and leave `AIC-201.OP` at its current value.
   - During the load reduction the analyser lags the process.
   - If left in AUTO, it can drive the ratio away from design.
3. **Reduce load with CO2.** Keep `FIC-102` in AUTO while K-101 reduces CO2 per the HP synthesis shutdown procedure.
   - Confirm that `FIC-102.SP` and `FIC-102.PV` fall in proportion with `FI-101`.
   - Confirm that `FV-102.POS` closes accordingly.
4. **Stop the NH3 feed.** When the HP synthesis operator calls for the NH3 stop, put `FIC-102` in MAN (`FIC-102.MODE` = 0) and set `FIC-102.OP` = 0 %.
   - The NH3 stop normally comes at or before the CO2 stop.
   - Confirm `FV-102.POS` reads 0 % and `FIC-102.PV` falls to zero.
5. **Isolate.** Close the manual isolations between FV-102 and E-202 and between T-100 and FV-102.
   - If maintenance is planned, drain, depressurise and purge the line section under a permit, to a safe destination.
6. **Monitor T-100.** With the urea plant draw at zero, `LI-100` rises at the full `FI-104` rate.
   - Log `LI-100` and `FI-104` and set a check interval with the shift supervisor.
   - If the ammonia plant must reduce rate or divert, agree it in good time.
7. **Record.** Log the stop time and the final values of `LI-100`, `FI-104` and `FV-102.POS`.

### 5.2 Emergency shutdown

Stop the fresh NH3 feed to E-202 immediately in any of these cases:

- an NH3 leak or gas alarm at T-100, FV-102 or the NH3 lines;
- a trip of K-101 or loss of CO2 (`FI-101` falling fast);
- an emergency shutdown of the HP synthesis loop;
- an instruction from the shift supervisor.

1. **Confirm the trip has acted.** Check that the fresh NH3 feed trip or emergency isolation has closed the NH3 supply to E-202:
   - `FV-102.POS` at 0 %;
   - `FIC-102.PV` at zero.

   If it has not, put `FIC-102` in MAN and set `FIC-102.OP` = 0 % at once.
2. **Freeze the N/C trim.** Put `AIC-201` in MAN so that its output does not wind up while there is no feed.
3. **Handle any NH3 release.**
   - Raise the alarm according to the site emergency plan.
   - Evacuate upwind and stop all work in the area.
   - Do not approach without the breathing protection required by the emergency plan.
   - Isolate the leak from a safe location if the isolation can be reached safely.
4. **Inform the ammonia plant.** Tell the ammonia plant control room that the urea plant draw has stopped.
   - If the leak is on T-100 or its inlet, request that the rundown `FI-104` be stopped or diverted.
5. **Monitor T-100.** Keep watching `LI-100` and `FI-104` until the situation is stable.
6. **Record.** Record the sequence of events, the tag values and the times for the incident report.

Do not restart the NH3 feed until the cause has been found and the shift supervisor has authorised a restart per §3.

## 6. Abnormal situations

### 6.1 T-100 inventory rising (ammonia plant makes more than the urea plant uses)

**What the operator sees**
- `LI-100` trends steadily upward above its normal band (37.6 to 38.9 %).
- `FI-104` is at or above 70.8 t/h while `FIC-102.PV` is at or below 52.2 t/h.
- Typical causes:
  - the urea plant running at reduced load, so `FI-101` and therefore `FIC-102.PV` are low;
  - the urea plant down;
  - the ammonia plant running above its normal rate.

**Immediate actions**
1. Confirm the trend is real. Check that `LI-100` is updating and that the rise matches `FI-104` − `FIC-102.PV`. As a guide, an imbalance of about 18 t/h is about 430 t/d, or roughly 1 % of the 40,000 t design storage per day.
2. Inform the ammonia plant control room and agree how many hours of space remain in T-100.
3. If the urea plant can raise load, coordinate a CO2 increase with the K-101 operator. FIC-102 follows automatically in AUTO. Do not raise `FIC-102` on its own in MAN, because this upsets the reactor N/C.

**When to escalate**
- Call the shift supervisor when `LI-100` leaves its normal band.
- Call the shift supervisor immediately if T-100 approaches its high-level protection, or if the ammonia plant cannot reduce rate.

### 6.2 T-100 inventory falling or NH3 supply from the ammonia plant lost

**What the operator sees**
- `FI-104` drops below 69.1 t/h, or to zero on an ammonia plant trip.
- `LI-100` trends downward because the urea plant draw `FIC-102.PV` now exceeds the rundown.

**Immediate actions**
1. Confirm with the ammonia plant control room whether the loss is real. Ask for the reason and the expected duration. A sudden zero on `FI-104` with no change elsewhere may be an instrument fault.
2. Calculate the hours of NH3 remaining in T-100 at the current `FIC-102.PV`.
3. Keep `FIC-102` in AUTO. The urea plant can continue on stored NH3.
4. If the outage will be long, agree with the shift supervisor a urea load reduction through K-101. FIC-102 reduces the NH3 flow in proportion.

**When to escalate**
- Call the shift supervisor at once on any loss of `FI-104`.
- Call the shift supervisor immediately if `LI-100` will reach the low-level protection before the ammonia plant recovers. A controlled urea plant shutdown (§5.1) is better than a low-level trip.

### 6.3 FV-102 not following demand or FIC-102 not reaching setpoint

**What the operator sees**
- One of the following:
  - `FIC-102.PV` stays away from `FIC-102.SP`;
  - `FIC-102.OP` winds towards 0 % or 100 %;
  - `FV-102.POS` does not follow `FIC-102.OP`.
- Possible causes:
  - a sticking or failed valve;
  - loss of instrument air;
  - a partly closed manual isolation;
  - low supply pressure from T-100.
- A rising `FIC-102.OP` with `FV-102.POS` lagging or stuck points to the valve. A valve that moves but gives too little flow points to the supply or the line-up.
- The HP synthesis loop responds:
  - Too little NH3 lowers the reactor N/C, and `AIC-201.PV` falls after its sample delay.
  - Too much NH3 raises it.

**Immediate actions**
1. Compare `FV-102.POS` with `FIC-102.OP` and check the field. Look for valve movement, instrument air supply and the isolation positions.
2. If FV-102 is cycling or unstable, put `FIC-102` in MAN and hold `FIC-102.OP` at the last good value. Check that `FIC-102.PV` is close to 0.77 × `FI-101`.
3. Put `AIC-201` in MAN while `FIC-102` is in MAN, to stop the trim winding up.
4. Inform the HP synthesis operator. Watch `PIC-201.PV`, `TI-201` and `AIC-201.PV`.

**When to escalate**
- Call maintenance (instruments) for any valve or positioner fault on FV-102.
- Call the shift supervisor if the NH3 flow cannot be held at the ratio required by `FI-101`. The CO2 load may have to be reduced to match the NH3 that can be delivered.

### 6.4 Wrong NH3/CO2 ratio from a measurement fault or the N/C trim

**What the operator sees**
- `FIC-102.SP` / `FI-101` departs from about 0.776, or `AIC-201.OP` drifts well away from 50 %.
- Possible causes:
  - `FI-101` reading wrongly: frozen, drifting, spiking or bad quality. `FIC-102.SP` is calculated from it, so a bad CO2 reading moves the NH3 flow with it.
  - `AIC-201.PV` frozen or giving implausible values. The analyser holds its value between samples, so a reading that has not changed for much longer than 5 minutes is suspect.
  - A communication outage on NODE-C or NODE-A, during which the node's tags are marked bad.
- Process symptoms in the HP loop develop over tens of minutes:
  - reactor N/C away from 2.95 mol/mol;
  - changes in `TI-201` to `TI-203`;
  - changes in `PIC-201.PV`.

**Immediate actions**
1. Check `FI-101` against the other CO2 flows. `FI-100` and `FI-101` should agree within a few t/h when the vent `FI-103` is near zero.
2. If `FI-101` is suspect, put `FIC-102` in MAN. Hold `FIC-102.OP` so that `FIC-102.PV` stays at the last correct ratio flow. Put `AIC-201` in MAN.
3. If `AIC-201.PV` is suspect, put `AIC-201` in MAN with `AIC-201.OP` at its last good value, or at 50 % if unsure. FIC-102 can stay in AUTO on the `FI-101` ratio.
4. During a DCS node outage, make no setpoint or mode changes based on bad-quality values. Verify flows and valve positions in the field where possible.

**When to escalate**
- Call maintenance (instruments) for a faulty `FI-101`, `FIC-102` transmitter or `AIC-201` analyser.
- Call the shift supervisor if the ratio cannot be confirmed, or if the HP synthesis loop shows a sustained N/C, temperature or pressure deviation.

### 6.5 NH3 leak or gas alarm at T-100 or FV-102

**What the operator sees**
- One or more of the following:
  - an NH3 gas detector alarm;
  - NH3 smell or visible vapour;
  - frost or ice on flanges or the valve body of FV-102.
- A large leak downstream of FV-102 may show as `FIC-102.PV` above normal with no rise in reactor N/C.
- A leak on T-100 may show as `LI-100` falling faster than `FI-104` − `FIC-102.PV` explains.

**Immediate actions**
1. Raise the alarm and follow the site emergency plan. Leave the area upwind and account for all personnel.
2. Stop the NH3 feed and isolate per §5.2.
3. Inform the ammonia plant control room and the HP synthesis operator.

**When to escalate**
- Inform the shift supervisor and the site emergency organisation immediately.
- Maintenance enters only under the emergency response and permit arrangements, with the required breathing protection.
