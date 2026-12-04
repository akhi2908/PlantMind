# Standard operating procedure: Makeup gas, Ammonia synthesis plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| SOP-MAKEUP | C | 2025-08-20 | Demo Fertilizers, Technical Department | Operations, approved by Production Manager |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| C | 2025-08-20 | Periodic review and update |

## 1. Purpose and scope

This procedure covers start-up, normal operation, shutdown and abnormal situations for the makeup gas unit of the ammonia synthesis plant (AMM). The unit includes:

| Equipment | Description | Criticality |
|---|---|---|
| K-401 | Makeup gas compressor (drive-end bearing, non-drive-end bearing, dry gas seal) | High |
| FV-101 | Makeup gas flow control valve, controlled by `FIC-101` | Medium |

K-401 compresses the H2/N2 makeup gas from the front end. The gas contains traces of CH4 and Ar. FV-101 meters it into the synthesis loop, where it joins the loop gas at the product separator V-502 and goes on to the recycle compressor K-402. The design makeup rate is 8,219 kmol/h (71 t/h) with H2/N2 = 3.00 and 0.63 mol% inerts.

The makeup gas flow sets the loop pressure. Every mole of NH3 formed removes one mole of gas, so the loop pressure settles where conversion in R-501 consumes the makeup gas. More makeup than the converter can convert raises the loop pressure. Less makeup lowers it. The makeup gas quality also matters directly:

- An H2/N2 ratio away from 3 accumulates in the loop.
- Inerts build up in the loop gas.
- Oxygenates (CO + CO2) temporarily poison the converter catalyst. Bed 1 is affected first and most.

This procedure covers K-401 only from the control room and process side. For the mechanical start-up and shutdown of K-401, use the compressor vendor (OEM) operating manual: lube oil, seal gas, driver, run-up and trip testing. This procedure refers to that manual where needed. For the synthesis loop, converter and separator, use their own SOPs.

## 2. Safety and prerequisites

### 2.1 Hazards specific to the makeup gas unit

| Hazard | Where | Control |
|---|---|---|
| Hydrogen release: wide flammable range, invisible flame, ignites easily | K-401 casing joints, dry gas seal vent, FV-101 packing, flanges, instrument connections | Gas detection in service, no ignition sources, portable H2 detector carried, hot-work permits only with gas test |
| High pressure: the loop operates at about 198 to 207 barg | K-401 discharge, FV-101 and downstream piping | Never loosen fittings under pressure. Isolate, depressurise and confirm zero pressure before breaking containment. |
| Asphyxiation from nitrogen and hydrogen | Seal vents, purge points, enclosed areas around K-401 | Do not enter enclosed areas without an oxygen check. Keep vents routed to safe locations. |
| Rotating equipment and noise | K-401 and driver | Guards in place, hearing protection, no approach to couplings when running |
| Hydrogen embrittlement and high-temperature hydrogen attack | Pressure parts of K-401 and FV-101 | Inspection to the maintenance programme. Report any weeping or crack indications at once. |
| Ammonia back-flow from the loop | Makeup line at V-502 when K-401 is stopped and depressurised | Confirm positive isolation before opening the makeup line |

### 2.2 Permits and PPE

- Any work on K-401 or FV-101 needs a work permit, isolation certificate and gas test. Maintenance on hydrogen-containing equipment needs a confirmed nitrogen purge and positive isolation (spades or double block and bleed).
- Minimum PPE in the K-401 area: flame-resistant clothing, safety helmet, safety glasses, gloves, safety shoes, hearing protection and a personal H2 detector. Carry an escape respirator because of the ammonia hazard from the loop.

### 2.3 Protection systems that must be healthy before start-up

Confirm each of the following with the panel operator and instrument technician. Use the K-401 trip list in the OEM manual and the plant protection documentation.

1. K-401 shutdown system is reset, with no bypasses active unless covered by an authorised override permit.
2. K-401 bearing temperature and vibration protection on the drive-end and non-drive-end bearings is in service.
3. Dry gas seal monitoring (primary vent flow and pressure, separation gas supply) is in service. Seal gas and separation gas supplies are available.
4. Compressor anti-surge protection is in service, as specified by the OEM.
5. Area hydrogen gas detection around K-401 is in service with no faults.
6. All unit tags on DCS node NODE-C show good quality: `FIC-101.PV`, `JI-101`, `AI-101`, `AI-102`, `AI-103`. The makeup gas analyzers `AI-101`, `AI-102` and `AI-103` are calibrated and their sample systems are flowing.

### 2.4 Conditions required in neighbouring units

- **Front end:** delivering on-specification gas. The methanator and the CO2 removal are in normal operation. The front end must be ready to follow makeup demand and accept H2/N2 trim from `AIC-502.OP`.
- **Recycle compressor K-402:** running at its operating speed, `SIC-201.PV` following `SIC-201.SP` (baseline 10,000 rpm). Converter feed `FI-201` is established.
- **Synthesis converter R-501:** at reaction temperature, with `TIC-301`, `TIC-302` and `TIC-303` in AUTO. Bed inlets are near setpoints 306.0, 420.0 and 424.0 degC.
- **Product separator V-502:** `LIC-501` in AUTO and the cooling water to H-583 in service (`TI-405` near 14.1 degC).
- **Purge FV-503:** `FIC-503` available in AUTO.
- **Loop H2/N2 controller:** `AIC-502` available.

## 3. Start-up procedure

This procedure assumes the synthesis loop is pressurised and circulating on K-402, with R-501 at reaction temperature.

Take the timing of the checks from the instruments and the process:

- The analyzers update every 5 minutes and have a sample delay of about 4 minutes.
- A temperature change takes about 6 minutes to cross the three converter beds.
- Do not make the next change until the effect of the last one is visible.

1. **Confirm the prerequisites.** Confirm all items in Section 2 are complete and signed off. Inform the front-end panel operator and the shift supervisor that the makeup gas start-up is beginning.

2. **Set up FIC-101 in manual.** Put `FIC-101` in MAN (`FIC-101.MODE` = 0) and set `FIC-101.OP` to 0 %. Confirm `FIC-101.PV` reads zero flow.

3. **Start K-401.** Start K-401 locally to the OEM manual, with suction from the front end and FV-101 closed. Expected response: `JI-101` rises to the running-on-recycle level. Confirm the following locally:
   - no abnormal noise or vibration
   - bearing temperatures stable
   - dry gas seal vent readings normal
   - no H2 alarms

4. **Hold point 1: makeup gas quality.** Before any gas enters the loop, wait until each analyzer has given at least two consecutive samples (about 10 minutes) inside the commissioning band:

   | Tag | Required |
   |---|---|
   | `AI-101` H2/N2 ratio | 2.99 to 3.01 mol/mol |
   | `AI-102` inerts | 0.60 to 0.66 mol% |
   | `AI-103` oxygenates | 1.33 to 2.43 ppm |

   Do not admit gas while `AI-103` is above its band. Oxygenates poison the R-501 catalyst within about an hour, and the catalyst needs several hours to recover. If `AI-103` is high, ask the front end to correct it and keep FV-101 closed.

5. **Open FV-101 in manual.** Open FV-101 slowly with `FIC-101.OP` in small increments. Confirm the following:
   - `FIC-101.PV` begins to rise.
   - `JI-101` rises with the flow.
   - The separator pressure `PI-501` responds.

6. **Transfer FIC-101 to AUTO.** When `FIC-101.PV` is stable, set `FIC-101.SP` equal to `FIC-101.PV` and put `FIC-101` in AUTO (`FIC-101.MODE` = 1). Confirm the transfer is bumpless and `FIC-101.PV` follows `FIC-101.SP`.

7. **Raise the makeup flow in steps.** Raise `FIC-101.SP` in steps toward 71.0 t/h. Hold each step for at least 10 minutes. During each hold, confirm all of the following:
   - `FIC-101.PV` follows `FIC-101.SP` and `FIC-101.OP` is not at 0 % or 100 %.
   - `PI-501` and `PI-201` settle and do not keep rising. A steady rise means the makeup exceeds what R-501 converts. Stop raising the flow and consult the shift supervisor.
   - The bed temperatures in R-501 respond smoothly and `TIC-301`, `TIC-302` and `TIC-303` hold their setpoints: `TI-311`, `TI-312`, `TI-321`, `TI-322`, `TI-331`, `TI-332`.
   - `AI-301` (converter outlet NH3) rises toward 26.1 mol%.

8. **Hold point 2: loop composition.** When `FIC-101.SP` reaches 71.0 t/h, confirm the following:
   - `AIC-502.PV` is near 3.40 mol/mol. Put `AIC-502` in AUTO when the loop ratio is steady.
   - `AI-501` is moving toward 5.51 mol% and `FIC-503` is in AUTO at its setpoint.
   - `PI-501` is within 193.6 to 204.6 barg.

9. **Final checks.** Confirm the following:
   - `JI-101` is within 19,526 to 20,419 kW at 71 t/h.
   - The product flow `FI-502` is approaching the makeup flow (baseline 71.0 t/h).
   
   Record the start-up in the shift log and complete the first Section 4 checklist.

## 4. Normal operations checklist

Complete this checklist once per shift. When you read an analyzer, confirm that its value has updated within the last sampling cycle (about 5 minutes). An analyzer that holds exactly the same value for much longer may be stuck.

| # | Item | Tag | Normal value or range | Action if outside |
|---|---|---|---|---|
| 1 | Makeup gas flow | `FIC-101.PV` | 71.0 t/h (70.0 to 72.0) | Check `FIC-101.MODE` is AUTO and `FIC-101.PV` follows `FIC-101.SP`. If PV deviates with SP unchanged, go to 6.4. |
| 2 | Makeup flow setpoint | `FIC-101.SP` | 71.0 t/h unless changed by instruction | Confirm any change is authorised and logged. |
| 3 | FIC-101 mode | `FIC-101.MODE` | 1 (AUTO) | Find out why the loop is in MAN. Return it to AUTO if the reason is cleared. |
| 4 | FV-101 demand | `FIC-101.OP` | Steady, well away from 0 % and 100 % | Saturated or cycling output: go to 6.4. |
| 5 | K-401 power | `JI-101` | 19,958 kW (19,526 to 20,419) | Compare with `FIC-101.PV`. If the power is out of band at normal flow, go to 6.5. |
| 6 | Makeup H2/N2 ratio | `AI-101` | 2.99 mol/mol (2.99 to 3.01) | Inform the front end. Check `AIC-502` is in AUTO. Go to 6.2. |
| 7 | Makeup inerts | `AI-102` | 0.62 mol% (0.60 to 0.66) | Inform the front end. Watch `AI-501` and `PI-501`. Go to 6.3. |
| 8 | Makeup oxygenates | `AI-103` | 1.85 ppm (1.33 to 2.43) | Inform the front end and the shift supervisor at once. Go to 6.1. |
| 9 | Loop pressure (effect of makeup) | `PI-501` | 198.2 barg (193.6 to 204.6) | Check that makeup flow and quality are normal. Follow the synthesis loop SOP. |
| 10 | K-401 local round | (local) | No leaks, no abnormal noise, vibration or bearing temperature, seal vents normal | Report to the shift supervisor. Raise a maintenance notification. |

## 5. Shutdown procedure

### 5.1 Normal shutdown

A normal shutdown of the makeup gas unit (K-401 and FV-101) is done in coordination with the front end and the synthesis loop. With no makeup, the converter keeps consuming loop gas and the loop pressure falls. Decide with the shift supervisor beforehand whether the loop will be held on circulation or shut down.

1. Inform the front-end panel operator and the shift supervisor. Agree the rate at which the makeup will be reduced.

2. Put `AIC-502` in MAN and hold `AIC-502.OP` at its current value. As the makeup falls, the loop ratio no longer responds to the trim, and the controller would wind up.

3. Reduce `FIC-101.SP` in steps, holding each step for at least 10 minutes. At each step, confirm the following:
   - `FIC-101.PV` follows `FIC-101.SP`.
   - `JI-101` falls.
   - `PI-501` and `PI-201` fall steadily.
   - `TIC-301`, `TIC-302` and `TIC-303` keep the R-501 bed inlets at their setpoints.
   
   If the bed temperatures begin to swing or fall, hold the makeup rate. Stabilise R-501 to the converter SOP before continuing. The converter can oscillate or extinguish if the pressure falls too fast.

4. Reduce the purge with `FIC-503` as directed by the shift supervisor, to keep the loop inventory if the loop is to stay on circulation.

5. When the flow is low, put `FIC-101` in MAN and drive `FIC-101.OP` to 0 %. Confirm `FIC-101.PV` reads zero and `JI-101` drops to the running-on-recycle level.

6. Stop K-401 to the OEM manual. Confirm the following:
   - the machine runs down normally
   - lube oil and seal gas stay in service as required during coast-down
   - `JI-101` reads zero

7. Close the K-401 suction and discharge isolation valves and the makeup line isolation to V-502. Leave FV-101 closed with `FIC-101` in MAN.

8. If maintenance is planned, depressurise K-401 to the flare. Purge it with nitrogen until gas tests confirm it is free of hydrogen. Apply positive isolation before handing over under permit.

9. Record the shutdown in the shift log, including the final `PI-501` and the converter conditions.

### 5.2 Emergency shutdown

Make an emergency shutdown of the makeup gas unit in any of these cases:

- a confirmed hydrogen leak or fire at K-401 or FV-101
- severe vibration or a bearing failure on K-401
- dry gas seal failure
- a front-end trip

The K-401 shutdown system may also trip the machine automatically.

1. Trip K-401 from the control room or the local emergency stop, unless it has already tripped. Confirm `JI-101` falls to zero and `FIC-101.PV` falls to zero.

2. Put `FIC-101` in MAN and set `FIC-101.OP` to 0 %. This keeps FV-101 closed and stops uncontrolled flow when the machine is restarted. Put `AIC-502` in MAN.

3. Close the K-401 suction, discharge and makeup line isolations if it is safe to approach. In a fire or leak, close only the remotely operated isolations, if fitted, and keep personnel clear.

4. Inform the shift supervisor, the front end and the emergency response team if there is a leak or fire. Follow the site emergency plan.

5. Stabilise the synthesis loop to its SOP. Without makeup, `PI-501` and `PI-201` fall, conversion changes and the R-501 bed temperatures can swing. Watch `TIC-301.PV`, `TIC-302.PV`, `TIC-303.PV` and `TI-332` closely. Keep the quench controllers in AUTO. Do not let the converter extinguish without a decision from the shift supervisor.

6. Do not restart K-401 until the cause is found and corrected and the shift supervisor has authorised the restart. The restart then follows Section 3.

## 6. Abnormal situations

### 6.1 High oxygenates in makeup gas (`AI-103`)

**What the operator sees:**
- `AI-103` rises above 2.43 ppm.
- In the following hour, the bed 1 temperature rise in R-501 falls: `TI-311` and `TI-312` decrease relative to `TIC-301.PV`.
- `TV-301.POS` moves as `TIC-301` compensates.
- `AI-301` falls and `PI-501` rises, because conversion drops while makeup continues.

**Immediate actions:**
1. Confirm the reading. Check that the `AI-103` value is updating and its quality is good. If a single sample spikes and the next sample is normal, treat it as an artifact.
2. Inform the front end at once so they can correct methanator or CO2 removal performance.
3. Watch the converter temperatures and loop pressure. If `PI-501` approaches the top of its band, reduce `FIC-101.SP` only with the shift supervisor's agreement.
4. Expect the catalyst activity to recover over several hours once `AI-103` is back in band.

**Call:** Call the shift supervisor immediately for any confirmed `AI-103` excursion. Also call the shift supervisor if bed 1 temperatures fall or R-501 begins to oscillate.

### 6.2 Makeup gas H2/N2 ratio off-specification (`AI-101`)

**What the operator sees:**
- `AI-101` is outside 2.99 to 3.01 mol/mol.
- Hydrogen and nitrogen are consumed at exactly 3:1 in R-501, so the error accumulates in the loop. `AIC-502.PV` drifts away from 3.40 mol/mol over tens of minutes to hours.
- Conversion (`AI-301`) falls and `PI-501` rises.

**Immediate actions:**
1. Check that `AIC-502` is in AUTO and that `AIC-502.OP` is not saturated at 0 % or 100 %.
2. Ask the front end to confirm they are following the trim signal.
3. Compare `AI-101` with the trend of `AIC-502.PV`. If they disagree (for example `AI-101` steps while the loop ratio does not move), suspect an analyzer fault.

**Call:** Call the shift supervisor if `AIC-502.OP` is saturated or `AIC-502.PV` leaves 3.28 to 3.56 mol/mol. Call the analyzer technician if you suspect `AI-101` or `AIC-502.PV` of a fault.

### 6.3 High inerts in makeup gas (`AI-102`)

**What the operator sees:**
- `AI-102` rises above 0.66 mol%.
- The loop inerts `AI-501` rise slowly above 5.89 mol%.
- Conversion falls and `PI-501` and `PI-201` rise.
- `JI-101` may change slightly as the gas density changes.

**Immediate actions:**
1. Inform the front end.
2. Confirm `FIC-503` is in AUTO and `FIC-503.PV` follows its setpoint.
3. Raise `FIC-503.SP` only as directed by the shift supervisor. Increased purge loses hydrogen as well as inerts.

**Call:** Call the shift supervisor if `AI-501` or `PI-501` leaves its normal band.

### 6.4 Makeup flow not following setpoint, or FV-101 control problem (`FIC-101`)

**What the operator sees:** one or more of the following.
- `FIC-101.PV` deviates from `FIC-101.SP` outside 70.0 to 72.0 t/h at the normal setpoint.
- `FIC-101.OP` is saturated at 0 % or 100 %.
- `FIC-101.PV` cycles.
- `FIC-101.PV` repeats exactly the same value while `FIC-101.OP` moves. This indicates a stuck transmitter.

Changes in makeup flow show up as follows:
- `PI-501` rises with high flow and falls with low flow.
- `JI-101` moves with the flow.

**Immediate actions:**
1. Check that `FIC-101.MODE` is AUTO.
2. Check that `JI-101` moves consistently with `FIC-101.PV`. If `JI-101` and `PI-501` are steady while `FIC-101.PV` changes, suspect the transmitter.
3. If `FIC-101.PV` is unreliable, put `FIC-101` in MAN and hold `FIC-101.OP` at its last good value. Then control the makeup by watching `JI-101` and `PI-501`.
4. If FV-101 sticks or cycles, put `FIC-101` in MAN. Ask the field operator to check the valve locally for actuator air supply, positioner condition and stem movement.
5. If all NODE-C tags go bad together, this is a DCS node communication outage, which also affects the K-402 tags. Do not make changes based on the bad values. Use local indications and the NODE-A and NODE-B tags (`PI-501`, converter temperatures) until the node recovers.

**Call:** Call the instrument technician for any transmitter, positioner or valve fault. Call the shift supervisor if the loop pressure moves outside its normal band.

### 6.5 K-401 power abnormal, or bearing or dry gas seal concern

**What the operator sees:** one or more of the following.
- `JI-101` is outside 19,526 to 20,419 kW while `FIC-101.PV` is normal.
- `JI-101` trends steadily up or down at constant flow and composition.
- Local or OEM panel alarms on bearing temperature or vibration at the K-401 drive-end or non-drive-end bearing.
- Dry gas seal vent alarms.
- Area H2 detection alarms near K-401.

**Immediate actions:**
1. Compare `JI-101` with `FIC-101.PV` and `AI-102`. A power change that follows flow or gas composition is a process effect, not a machine fault.
2. Send the field operator to K-401 to check for noise, vibration, bearing temperatures, lube oil conditions and seal vent readings. The operator must carry a portable H2 detector.
3. For a confirmed H2 leak, a rising seal leakage trend or bearing values approaching the trip level, reduce the makeup flow with `FIC-101.SP` as agreed with the shift supervisor. Prepare for a normal shutdown (5.1).
4. If a trip level is reached or a leak is significant, carry out the emergency shutdown (5.2).

**Call:** Call the shift supervisor and rotating equipment maintenance for any confirmed abnormal power, vibration, bearing temperature or seal condition on K-401.
