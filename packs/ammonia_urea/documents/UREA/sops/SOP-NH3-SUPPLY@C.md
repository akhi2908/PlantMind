# Standard operating procedure: NH3 storage and supply, Urea plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| SOP-NH3-SUPPLY | C | 2025-08-20 | Demo Fertilizers, Technical Department | Operations, approved by Production Manager |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| C | 2025-08-20 | Periodic review and update |

## 1. Purpose and scope

This procedure covers start-up, normal operation, shutdown and abnormal situations for the NH3 storage and supply unit of the urea plant (plant code UREA). The unit has two jobs:

- **T-100 NH3 storage** receives liquid NH3 product from the ammonia plant (AMM). The incoming flow is `FI-104` and the inventory is `LI-100`. Design capacity is 40,000 t. Surplus NH3 is exported to ships; the ship loading flow is `FI-105`. When `LI-100` reaches about 80 %, a ship loads 15,000 t at about 600 t/h for about 25 h. This is normal operation. With no ship loading, `FI-105` shows a few t/h of instrument noise and offset, not zero: a ship is loading only when `FI-105` is above about 100 t/h.
- **FV-102 Fresh NH3 control valve** feeds fresh NH3 from T-100 to the E-202 HP carbamate condenser, under flow control by FIC-102.

FIC-102 runs as a ratio cascade:

- Its setpoint, `FIC-102.SP`, is recalculated every DCS scan (10 s) from three things: the fresh CO2 flow `FI-101`, the design NH3/CO2 ratio, and the output of the reactor N/C analyser controller `AIC-201.OP`.
- At `AIC-201.OP` = 50 % the fresh NH3 is at the design ratio.
- A change in CO2 load therefore moves the NH3 flow immediately. AIC-201 then trims the ratio slowly to hold the reactor outlet N/C at 2.95 mol/mol.

**Design and baseline flows**

| Stream | Design basis | Commissioning baseline |
|---|---|---|
| Fresh NH3 to E-202 | 52.0 t/h | 52.2 t/h |
| Fresh CO2 to E-201 | 67.2 t/h | 67.3 t/h |
| NH3 into T-100 from AMM | – | 70.8 t/h |

At baseline the ammonia plant delivers more NH3 than the urea plant consumes, so T-100 fills slowly.

**Not covered by this procedure:**

- Operation of the ammonia plant.
- The NH3 transfer and pressurising equipment between T-100 and FV-102. Follow its own procedures.
- The HP synthesis loop. This procedure refers to it only where it interacts with the NH3 supply.

## 2. Safety and prerequisites

### 2.1 Hazards specific to the NH3 storage and supply unit

- **Toxic gas.** Anhydrous NH3 is toxic and corrosive to eyes, skin and lungs. A liquid release flashes and forms a dense, cold, toxic cloud that can travel along the ground. T-100 holds a very large inventory (design 40,000 t). Any leak at T-100 or on the line to FV-102 is a major-hazard event.
- **Cold burns.** Liquid NH3 boils far below ambient temperature. Contact with liquid or with uninsulated cold piping causes frostbite-type burns.
- **High pressure downstream of FV-102.** FV-102 discharges into E-202, which runs at synthesis pressure (`PIC-201.PV` baseline 139.0 barg). Treat the section from the NH3 feed system to E-202 as high-pressure toxic service.
- **Overfilling or emptying T-100.** `LI-100` changes slowly, but it changes continuously whenever the `FI-104` inflow and the FV-102 draw differ. Overfilling T-100 risks a liquid release. Emptying it stops the urea plant.
- **Off-ratio feed to the reactor.** Too little NH3 relative to CO2 leaves uncondensed CO2 in the HP loop. This raises synthesis pressure and reactor temperature and lowers conversion. Too much NH3 lowers conversion and loads the recirculation section. Both upset R-201 and E-202.

### 2.2 Permits and PPE

- Work on T-100, FV-102 or any NH3 line needs a permit to work under the site NH3 rules, with positive isolation and verified depressurisation and purging before breaking containment.
- Minimum PPE in the NH3 area: hard hat, safety glasses, flame-retardant coveralls, gloves and an escape respirator carried on the person.
- For sampling, draining, venting or line breaking, add a full-face respirator with NH3 cartridge or supplied air, chemical goggles, and a chemical-resistant suit and gloves.
- Know the location of the nearest safety shower, eyewash and wind indicator before starting work.
- Field work on live NH3 equipment is a two-person task. The control room must be told before work starts and when it ends.

### 2.3 Interlocks and systems that must be healthy

Before starting the NH3 supply, confirm the following through the shift supervisor and the site cause-and-effect documentation:

- All trips that close the fresh NH3 supply to E-202 are healthy and not bypassed. This includes the trips initiated by an HP synthesis or CO2 compressor K-101 shutdown.
- The T-100 high- and low-level protections and the tank pressure protection are in service.
- The NH3 gas detectors around T-100, FV-102 and the feed line are in service with no active faults.
- FV-102 has been stroke-tested. `FV-102.POS` follows `FIC-102.OP` across its range and closes fully at 0 %.

### 2.4 Conditions in neighbouring units

| Unit | Required condition |
|---|---|
| Ammonia plant (AMM) | In contact with the AMM control room. NH3 export to T-100 (`FI-104`) is running or its schedule is known. |
| T-100 inventory | `LI-100` is high enough for the planned run and has room for the expected AMM inflow. |
| HP synthesis loop | Prepared for feed introduction under its own start-up procedure. E-202, D-401 and R-201 are ready to receive NH3. |
| CO2 compression | K-101 is ready to deliver CO2 to E-201. `FI-101` is reading correctly. FIC-102 cannot ratio to a faulty CO2 flow signal. |
| Analyser | AIC-201 analyser is in service. Expect a sample-system delay of about 5 minutes. |

## 3. Start-up procedure

The hold points (**HOLD**) must be signed off by the panel operator before continuing. The order in which NH3 and CO2 are introduced to the HP loop is set by the HP synthesis start-up procedure. The steps below fit into that sequence.

1. **Confirm prerequisites.** Confirm that Section 2.3 and Section 2.4 are complete and that no permit is open on T-100, FV-102 or the NH3 feed line.
   - Record `LI-100`, `FI-104` and `FI-105`.
2. **Line up the NH3 supply from T-100 to FV-102.** Have the field operator line up the NH3 supply according to its own procedure, with FV-102 closed.
   - Field operator checks for leaks at flanges, valve glands and instrument connections, and confirms the gas detectors are clear.
3. **Put FIC-102 in MAN with FV-102 closed.**
   - Set `FIC-102.MODE` = 0 (MAN) and `FIC-102.OP` = 0 %.
   - Confirm `FV-102.POS` reads 0 % and `FIC-102.PV` reads zero flow.
4. **Put AIC-201 in MAN with its output at 50 %.**
   - Set `AIC-201.MODE` = 0 (MAN) and `AIC-201.OP` = 50 %, so that the ratio cascade starts at the design NH3/CO2 ratio.
   - Confirm `AIC-201.SP` is 2.95 mol/mol.
5. **HOLD – HP loop ready.** Shift supervisor confirms that the HP synthesis loop is ready for NH3 introduction and states the initial NH3 rate required.
6. **Open FV-102 slowly in MAN.**
   - Raise `FIC-102.OP` in small steps and let the flow settle after each step.
   - Confirm `FV-102.POS` follows `FIC-102.OP` and that `FIC-102.PV` rises smoothly.
   - Bring the flow to the rate set by the HP synthesis start-up procedure.
   - Watch `PIC-201.PV` and `TI-200` for the response of E-202.
7. **Check the inventory balance.** Confirm `LI-100` is steady or falling slowly as expected for the draw, and that there are no leaks or gas alarms in the field.
8. **Wait for CO2 feed.** Wait until CO2 is being fed to E-201 and `FI-101` is reading a steady, credible flow. Cross-check `FI-101` against `FI-100`; at baseline they agree within about 0.1 t/h.
9. **Check the cascade setpoint before switching.**
   - Before switching FIC-102 to AUTO, check that the ratio setpoint the cascade will compute is sensible. At `AIC-201.OP` = 50 %, `FIC-102.SP` should be about 0.78 × `FI-101` (baseline 52.2 t/h at 67.3 t/h CO2).
   - If the computed value differs greatly from the flow now going through FV-102, adjust `FIC-102.OP` in MAN towards it first.
10. **Put FIC-102 in AUTO.**
    - Set `FIC-102.MODE` = 1 (AUTO). `FIC-102.SP` is now set every scan from `FI-101` and `AIC-201.OP`.
    - Confirm that `FIC-102.PV` follows `FIC-102.SP` within about one minute without sustained oscillation, and that `FV-102.POS` stays within its travel and is not saturated at 0 % or 100 %.
11. **HOLD – ratio control proven.**
    - Make a small, agreed step in CO2 load and confirm that `FIC-102.SP` and `FIC-102.PV` follow `FI-101` in the same direction within one or two scans.
    - Shift supervisor signs off.
12. **Wait for stable N/C readings.** Watch `AIC-201.PV` for at least three consecutive analyser samples (about 15 minutes, allowing for the sample-system delay). The reading must be steady and credible near 2.95 mol/mol.
13. **Put AIC-201 in AUTO.**
    - Set `AIC-201.MODE` = 1 (AUTO).
    - Confirm `AIC-201.OP` moves only slowly; the integral time is long by design.
    - Over the following hour, confirm `AIC-201.PV` settles at 2.94 to 2.96 mol/mol and that the reactor temperatures `TI-201`, `TI-202` and `TI-203` approach 187.3, 184.5 and 183.1 degC.
14. **Raise to production rate.** Raise load according to the HP synthesis procedure. At full rate, confirm the following:
    - `FIC-102.PV` is 50.9 to 53.5 t/h.
    - `FV-102.POS` is 49.1 to 51.0 %.
    - `LI-100` trend matches `FI-104` minus `FIC-102.PV`, minus `FI-105` while a ship is loading.
15. **Record and hand over.** Record all values from Section 4 as the start-up reference and hand over to the shift.

## 4. Normal operations checklist

Complete once per shift and file with the shift log. Values are from the commissioning baseline.

| # | Item | Tag | Normal value or range | Action if outside |
|---|---|---|---|---|
| 1 | NH3 from ammonia plant to T-100 | `FI-104` | 70.8 t/h (69.1 to 72.5) | Confirm the AMM export rate with the AMM control room. Recalculate the time until `LI-100` reaches its working limits (Section 6.3). Inform the shift supervisor if the change is not planned. |
| 1a | NH3 export from T-100 to ships | `FI-105` | A few t/h (instrument noise) with no ship loading; about 600 t/h for about 25 h while a ship loads | A ship loads when `LI-100` reaches about 80 %. A reading above about 100 t/h with no ship scheduled: inform the shift supervisor. |
| 2 | T-100 NH3 inventory | `LI-100` | 38.2 % (37.6 to 38.9) at commissioning. Expect a slow trend, see note below. | Check the trend against `FI-104` minus `FIC-102.PV`. If the rate of change does not match the flows, suspect a measurement fault or loss of containment and inform the shift supervisor (Section 6.3). |
| 3 | Fresh NH3 flow to E-202 | `FIC-102.PV` | 52.2 t/h (50.9 to 53.5) | If `FIC-102.PV` deviates from `FIC-102.SP`, go to Section 6.1. If it is on setpoint but outside the band, check the CO2 load on `FI-101` and the trim on `AIC-201.OP`. |
| 4 | Fresh NH3 flow setpoint | `FIC-102.SP` | 52.2 t/h (51.2 to 53.2). About 0.78 × `FI-101` at `AIC-201.OP` = 50 %. | If the ratio to `FI-101` does not match `AIC-201.OP`, go to Section 6.2. |
| 5 | FV-102 position | `FV-102.POS` | 50.0 % (49.1 to 51.0). Must agree with `FIC-102.OP`. | If the position differs from `FIC-102.OP` or is near 0 % or 100 %, go to Section 6.1. |
| 6 | FIC-102 mode | `FIC-102.MODE` | 1 (AUTO) | If it is in MAN, find out why from the log or the shift supervisor. Return it to AUTO using Section 3, steps 9–10. |
| 7 | Reactor outlet N/C (effect of the NH3 supply) | `AIC-201.PV` | 2.95 mol/mol (2.94 to 2.96). `AIC-201.MODE` = 1. | If it is outside the band for more than two samples, go to Section 6.2. |
| 8 | NH3 area field round | – | No leaks, no NH3 odour, gas detectors clear, no frost on unexpected points of the FV-102 line | Report any leak to the shift supervisor at once. For a significant release, go to Section 5.2. |

Note on `LI-100`: with no ship loading, at baseline flows (`FI-104` 70.8 t/h in, `FIC-102.PV` 52.2 t/h out), T-100 gains about 18.6 t/h. That is roughly 1 % of the 40,000 t capacity per day. A rising `LI-100` at these flows is expected and is not an instrument fault.

## 5. Shutdown procedure

### 5.1 Normal shutdown

A normal shutdown of the FV-102 NH3 supply is always part of a planned HP synthesis shutdown. Follow the sequence in the HP synthesis shutdown procedure. T-100 normally stays in service and keeps receiving NH3 from the ammonia plant.

1. **Plan the T-100 inventory.**
   - Inform the AMM control room of the planned stop and its expected duration.
   - With no draw by the urea plant, T-100 fills at the full `FI-104` rate: about 0.18 % of capacity per hour at 70.8 t/h, or about 4 % per day.
   - Confirm with the shift supervisor that `LI-100` will stay within its working range for the length of the stop. If it will not, agree a reduction in AMM export or an alternative NH3 disposition.
2. **Freeze the ratio trim.** Before reducing load, set `AIC-201.MODE` = 0 (MAN) and leave `AIC-201.OP` at its current value. This prevents the analyser trim from acting on unrepresentative samples during the transient.
3. **Reduce load with FIC-102 in AUTO.**
   - As CO2 load is reduced, confirm that `FIC-102.SP` and `FIC-102.PV` fall in proportion to `FI-101`.
   - Confirm that `FV-102.POS` closes progressively and does not hit 0 % before CO2 is reduced to the final rate.
4. **Switch FIC-102 to MAN at the low-load point.** When the HP synthesis procedure calls for the NH3 feed to stop, set `FIC-102.MODE` = 0 (MAN).
5. **Close FV-102.**
   - Ramp `FIC-102.OP` to 0 % in steps, in step with the CO2 reduction required by the HP synthesis procedure.
   - Confirm `FV-102.POS` reads 0 % and `FIC-102.PV` reads zero flow.
6. **Isolate the NH3 feed line.**
   - Field operator isolates the NH3 feed line upstream of FV-102 according to its own procedure.
   - If the HP loop is to be depressurised, confirm the isolation holds against HP back-flow from E-202.
7. **Check for passing.** Watch `FIC-102.PV` for at least 15 minutes. Any reading above zero with FV-102 closed and isolated means passing or a transmitter zero error. Report it to maintenance.
8. **Monitor T-100 for the rest of the stop.** Continue the `FI-104` and `LI-100` checks from Section 4 every shift.

### 5.2 Emergency shutdown

Stop the fresh NH3 supply through FV-102 at once in any of these cases:

- a significant NH3 leak on the FV-102 feed line or at E-202;
- a trip of the HP synthesis loop;
- a trip of CO2 compressor K-101, with loss of `FI-101`, where the automatic trip has not already closed the NH3 supply.

1. **Close FV-102.**
   - Set `FIC-102.MODE` = 0 (MAN) and `FIC-102.OP` = 0 %.
   - Confirm `FV-102.POS` reads 0 % and `FIC-102.PV` falls to zero.
   - If FV-102 does not close, tell the field operator to close the upstream isolation immediately, provided this can be done safely.
2. **Freeze the ratio trim.** Set `AIC-201.MODE` = 0 (MAN) so its output does not wind up during the trip.
3. **Bring the HP synthesis loop to a safe state.** Inform the shift supervisor and follow the HP synthesis emergency shutdown procedure. Do not reintroduce NH3 without CO2, or CO2 without NH3.
4. **For an NH3 release:**
   - Raise the site alarm according to the site emergency plan.
   - Keep personnel upwind and out of the cloud.
   - Isolate the leak from a safe location only.
   - Do not enter the area without supplied-air breathing apparatus and a chemical suit.
5. **Inform the AMM control room.** Tell AMM that the urea plant draw has stopped and agree the AMM export rate based on the current `LI-100`.
6. **Record the event.** Record the time, `LI-100`, `FI-104` and the position of FV-102 in the shift log.

## 6. Abnormal situations

### 6.1 FIC-102 does not hold the fresh NH3 flow at setpoint

**What the operator sees:** One or more of the following.

- `FIC-102.PV` deviates from `FIC-102.SP` for more than one or two minutes.
- `FIC-102.OP` is driven to 0 % or 100 %.
- `FV-102.POS` does not agree with `FIC-102.OP`.
- `FIC-102.PV` oscillates.

Downstream effects follow: `PIC-201.PV` and the reactor temperatures `TI-201` to `TI-203` drift, and `AIC-201.PV` moves after the analyser delay.

**Immediate actions:**

1. **Check the valve.** Compare `FV-102.POS` with `FIC-102.OP`.
   - If they disagree, FV-102 is sticking or its actuator or positioner has failed.
   - Ask the field operator to check the valve air supply and positioner and whether the stem is moving.
2. **If FV-102 is wide open and the flow is still low:** the NH3 supply from T-100 is restricted. Possible causes:
   - an isolation valve not fully open;
   - a blocked strainer;
   - a problem with the NH3 feed system;
   - low `LI-100`.
   Check the line-up and `LI-100`.
3. **If the flow oscillates or the valve hunts:** put FIC-102 in MAN and hold `FIC-102.OP` at the last good value. Confirm `FIC-102.PV` stabilises near the required ratio to `FI-101` (about 0.78 × `FI-101` at `AIC-201.OP` = 50 %).
4. **While FIC-102 is in MAN:** adjust `FIC-102.OP` by hand for every change in CO2 load. FIC-102 does not follow `FI-101` in MAN.

**Escalate:**

- Call the shift supervisor if the NH3 flow cannot be held within 50.9 to 53.5 t/h at full rate, or if FIC-102 has to stay in MAN.
- Call maintenance (instruments) for any FV-102 position mismatch or a suspected `FIC-102.PV` transmitter fault.

### 6.2 Wrong NH3/CO2 ratio: setpoint does not follow CO2, or reactor N/C off target

**What the operator sees:** One or more of the following.

- `FIC-102.SP` no longer tracks `FI-101`. For example, `FI-101` changes and `FIC-102.SP` stays flat, or the reverse.
- The ratio `FIC-102.SP` / `FI-101` does not match `AIC-201.OP`.
- `AIC-201.PV` drifts out of 2.94 to 2.96 mol/mol.
- `AIC-201.OP` winds towards 0 % or 100 %.

Low N/C (NH3 short) shows as rising `PIC-201.PV` and hotter reactor temperatures. High N/C shows as lower reactor temperatures and a larger carbamate recycle (`FI-501`).

**Immediate actions:**

1. **Check that `FI-101` is credible.**
   - Compare it with `FI-100` and with the K-101 guide-vane position `FV-101.POS`.
   - A `FI-101` value that repeats exactly while `FI-100` moves is a stuck reading.
   - If `FI-101` is bad, put FIC-102 in MAN at a flow matching the true CO2 rate, then call maintenance.
2. **Check that `AIC-201.PV` is credible.**
   - The analyser updates every 5 minutes. A value that does not change at all over several samples, or a single isolated spike, points to an analyser or sample-system fault rather than a process change.
   - If the analyser is suspect, put AIC-201 in MAN and hold `AIC-201.OP` at its last good value.
3. **If both signals are good and N/C is still off:** check for a real process cause, such as an NH3 flow error at FV-102 (Section 6.1) or a CO2 load change. Leave AIC-201 in AUTO to trim. Do not make large manual changes to `AIC-201.OP`. The reactor responds over about 25 minutes of residence, plus the analyser delay.

**Escalate:**

- Call the shift supervisor if `AIC-201.PV` stays outside 2.94 to 2.96 mol/mol for more than three samples, or if `PIC-201.PV` moves outside 138.7 to 139.3 barg.
- Call maintenance for analyser or `FI-101` faults.

### 6.3 T-100 inventory moving towards a limit, or not matching the flows

**What the operator sees:**

- `LI-100` trending steadily up or down, faster than expected; or
- `LI-100` changing in a way that does not match `FI-104` minus `FIC-102.PV` (minus `FI-105` while a ship is loading). A fall of about 15,000 t over about 25 h with `FI-105` near 600 t/h is a shipment, not a loss.

**Immediate actions:**

1. **Calculate the expected rate of change.** For T-100, 1 % of `LI-100` is about 400 t.
   - At baseline, the net +18.6 t/h is about +1 % per day.
   - With the urea plant stopped and AMM at 70.8 t/h, the rate is about +4 % per day.
   - With AMM stopped (`FI-104` at zero) and the urea plant at 52.2 t/h, the rate is about −3 % per day. From the commissioning inventory of 38.2 % (about 15,300 t), that is roughly 12 days of supply.
2. **If `LI-100` is rising towards its high working limit:**
   - Agree with the AMM control room and the shift supervisor to reduce AMM export (`FI-104`) or to raise urea production within the HP synthesis limits.
   - Do not raise the NH3/CO2 ratio to consume more NH3. The ratio is set by AIC-201 for reactor performance, not for inventory.
3. **If `LI-100` is falling towards its low working limit:** confirm the AMM status and the expected restart time. Plan a reduction in urea load so the inventory lasts until AMM export recovers.
4. **If the trend does not match the flows:**
   - Check `LI-100`, `FI-104`, `FI-105` and `FIC-102.PV` for stuck or frozen readings.
   - Send a field operator to check T-100 and the connected lines for a leak.
   - Unexplained loss of inventory must be treated as a possible leak until it is proven otherwise.

**Escalate:**

- Call the shift supervisor for any inventory forecast that reaches a working limit within the next two shifts.
- Call the supervisor immediately for any mismatch between the level trend and the flows.
- Call maintenance for a suspected `LI-100` or `FI-104` instrument fault.

### 6.4 Loss of DCS node NODE-C indications

**What the operator sees:** `FI-104`, `FI-105`, `LI-100` and all FIC-102 and FV-102 tags go to bad quality together. The CO2 compression tags `FI-100`, `FI-101`, `FI-103`, `PIC-100` and `FV-101.POS` go bad at the same time, because they are on the same node. The HP synthesis tags on NODE-A, such as `AIC-201.PV`, `PIC-201.PV` and `TI-201`, remain good.

**Immediate actions:**

1. **Do not change FIC-102 or AIC-201 from the console** while the node is bad.
2. **Watch the reactor through good signals.** Use `PIC-201.PV`, `TI-200`, `TI-201` to `TI-203` and `AIC-201.PV` to confirm the HP loop is steady. If these stay in their normal bands, the NH3 and CO2 feeds are steady.
3. **Station a field operator at FV-102** to report valve position and to watch for leaks and abnormal conditions.
4. **If `PIC-201.PV` or the reactor temperatures move out of their normal bands while NODE-C is unavailable,** inform the shift supervisor at once. Be prepared to carry out Section 5.2 from the field if instructed.
5. **When NODE-C returns, confirm before taking further action:**
   - `FIC-102.MODE` is unchanged;
   - `FIC-102.PV` agrees with `FIC-102.SP`;
   - `FIC-102.SP` agrees with `FI-101`;
   - `LI-100` is consistent with its value before the outage.

**Escalate:** Call the shift supervisor and the DCS/instrument technician immediately for any NODE-C outage.

### 6.5 NH3 leak at T-100 or on the FV-102 feed line

**What the operator sees:**

- NH3 gas detector alarm, field report of an NH3 odour or a visible white cloud, or frost on a flange or valve; or
- unexplained loss of `LI-100`, or a difference between `FIC-102.PV` and the expected NH3 consumption.

**Immediate actions:**

1. **Raise the alarm** according to the site emergency plan. Keep all personnel upwind and out of the area.
2. **For a leak on the FV-102 feed line:** carry out the emergency shutdown in Section 5.2 to stop the NH3 flow and isolate the line from a safe location.
3. **For a leak at T-100:**
   - Inform the AMM control room so NH3 export to T-100 (`FI-104`) can be stopped or diverted as the emergency plan requires.
   - Do not approach without supplied-air breathing apparatus and a chemical suit.
4. **Do not attempt to tighten flanges or glands on live NH3 equipment.**

**Escalate:** Call the shift supervisor immediately for any NH3 leak, however small. Maintenance work on the leak needs a permit and a positively isolated, depressurised and purged section.
