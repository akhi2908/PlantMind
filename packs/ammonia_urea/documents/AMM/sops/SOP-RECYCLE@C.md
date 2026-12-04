# Standard operating procedure: Recycle compression, Ammonia synthesis plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| SOP-RECYCLE | C | 2025-08-20 | Demo Fertilizers, Technical Department | Operations, approved by Production Manager |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| C | 2025-08-20 | Periodic review and update |

## 1. Purpose and scope

This procedure covers start-up, normal operation, shutdown and abnormal situations for the recycle compression unit of the ammonia synthesis plant (AMM). The unit consists of the recycle compressor K-402. K-402 takes separator vapour from V-502, together with makeup gas delivered by K-401. It raises the loop pressure by about 8.7 bar (design basis) and sends the gas through the interchanger E-503 and the preheater H-502 to the synthesis converter R-501.

K-402 sets the circulation rate of the whole synthesis loop. Converter feed flow `FI-201` is proportional to compressor speed `SIC-201.PV`. The pressure rise across K-402 varies with the square of speed, and the absorbed power `JI-201` varies with the cube of speed. A change in K-402 speed therefore changes converter space velocity, bed temperatures, conversion and loop pressure.

The procedure applies to:

- operation of the speed controller `SIC-201` from the DCS
- field checks on K-402: drive-end bearing, non-drive-end bearing and dry gas seal
- coordination with the makeup gas unit (K-401, `FIC-101`), the converter (R-501, `TIC-301`, `TIC-302`, `TIC-303`) and the separator (V-502, `LIC-501`)

The following are outside this procedure and are covered by their own documents:

- detailed converter heat-up and catalyst reduction
- lube oil and seal gas system maintenance
- driver and machine maintenance per the OEM manual

## 2. Safety and prerequisites

### 2.1 Hazards specific to K-402

| Hazard | Source | Control |
|---|---|---|
| High-pressure flammable gas | K-402 handles H2/N2 synthesis gas at about 200 barg (`PI-201` baseline 207.1 barg) | Leak-tight flanges, gas detection, no hot work without a permit and gas test |
| Toxic gas | Recycle gas contains about 13 mol% NH3 (`AI-503`) | Ammonia detection, escape set carried in the compressor house, respect windsock |
| Hydrogen fire | H2 flames are nearly invisible | Approach suspected leaks with a flame detector or a broom handle test, never by hand |
| Dry gas seal failure | Process gas release to vent or into the compressor house | Seal gas supply and seal leakage monitoring healthy before start |
| Rotating machinery | High-speed shaft, coupling | Guards fitted, no loose clothing, isolate and lock out before any intrusive work |
| Liquid ingress | Liquid NH3 carryover from V-502 if separator level is high | `LIC-501` in AUTO and level normal before start and during operation |
| Surge | Low flow at a given speed and pressure rise | Anti-surge protection in service, ramp speed in controlled steps |

### 2.2 Permits and PPE

- Work on K-402 requires a permit to work and a positive isolation certificate. Intrusive work also requires depressurisation and a nitrogen purge to a gas-free test result.
- Minimum PPE in the compressor house: flame-retardant coveralls, safety helmet, safety glasses, hearing protection, gloves and a personal H2/NH3 gas monitor.
- Carry an ammonia escape set when working on the compressor casing, seal panel or drains.

### 2.3 Protective systems that must be healthy before start

Confirm each item with the panel and field operators. Record any bypass on the bypass register with shift supervisor approval.

- K-402 trip system: overspeed, bearing temperature and vibration, lube oil pressure, and seal gas trips all reset and not bypassed.
- Anti-surge protection on K-402 in AUTO and tested per the OEM schedule.
- Dry gas seal: seal gas and separation gas supply available, primary vent leakage indication healthy.
- Lube oil system running, oil temperature and pressure within the OEM range, filters changed over if differential is high.
- Emergency shutdown push-buttons (DCS and local) functional.
- Converter quench controllers `TIC-301`, `TIC-302`, `TIC-303` available for AUTO operation.

### 2.4 Conditions in neighbouring units

| Unit | Condition required before K-402 start |
|---|---|
| Separation (V-502) | Separator pressure `PI-501` stable. `LIC-501` in AUTO with `LIC-501.PV` near 50 %. No high level. |
| Makeup gas (K-401) | K-401 available. `FIC-101` controllable. Front end ready to supply makeup gas of the correct composition: `AI-101` near 3.00, `AI-103` low. |
| Heat recovery | Cooling water to H-583 in service: `TI-405` normal. H-501 steam side lined up. |
| Converter (R-501) | Converter ready for gas flow per the converter start-up procedure. Bed temperatures known and recorded. |

## 3. Start-up procedure

These steps assume the loop has been purged and is pressurised with synthesis gas, and that K-402 has been mechanically prepared per the OEM manual. The panel operator runs the DCS steps; the field operator confirms the local checks.

1. **Confirm prerequisites.** Confirm all items in sections 2.3 and 2.4 are met and all permits on K-402 are closed. Walk down K-402 and confirm:
   - suction and discharge isolation valves are in the start-up position
   - casing drains are closed after draining any liquid
   - guards are fitted.
2. **Check the lube oil and seal systems.** Confirm the following on the local panel:
   - lube oil running at normal pressure and temperature
   - seal gas and separation gas flowing to the K-402 dry gas seal
   - seal vent indication normal.

   **Hold point:** do not proceed until the field operator reports the K-402 lube oil and seal systems healthy.
3. **Record the initial readings.** Record `PI-501`, `PI-201`, `FI-201`, `JI-201` and `SIC-201.PV`. With K-402 stopped:
   - `FI-201` should read near zero
   - `PI-201` should read close to `PI-501`, because there is no pressure rise yet.
4. **Set the speed setpoint.** Set `SIC-201.SP` to the minimum governor speed given in the K-402 OEM manual.
5. **Start K-402** from the DCS or the local panel per the start permissive. Confirm:
   - `SIC-201.PV` rises and settles at `SIC-201.SP`
   - `JI-201` rises from zero
   - `FI-201` begins to show flow
   - `PI-201` rises above `PI-501`.

   The field operator checks for abnormal noise, vibration, bearing temperatures and seal vent readings.
6. **Hold at minimum speed** for the warm-up period specified by the OEM. **Hold point:** check the following before increasing speed:
   - drive-end and non-drive-end bearing temperatures stable
   - vibration within OEM limits
   - dry gas seal leakage normal
   - no liquid in casing drains.
7. **Prepare the converter.** Confirm with the converter operator that R-501 is ready for increasing flow. Put the quench controllers in AUTO per the converter procedure. Confirm that `TIC-301.PV`, `TIC-302.PV` and `TIC-303.PV` follow their setpoints.
8. **Raise speed in steps.** Increase `SIC-201.SP` in steps of no more than 500 rpm (5 % of the 10,000 rpm commissioning speed). After each step:
   - confirm `SIC-201.PV` follows `SIC-201.SP` at the controller rate limit, with no overshoot
   - confirm `FI-201` rises roughly in proportion to speed
   - confirm `JI-201` rises roughly with the cube of speed
   - wait for bed temperatures `TI-311`, `TI-321` and `TI-331` to stabilise. A temperature wave takes about six minutes to cross the three beds.

   Approximate expected values against speed, relative to the commissioning baseline:

   | Speed (% of 10,000 rpm) | `FI-201` (t/h) | Pressure rise `PI-201` − `PI-501` (bar) | `JI-201` (kW) |
   |---|---|---|---|
   | 80 % | about 330 | about 5.7 | about 1,390 |
   | 90 % | about 371 | about 7.2 | about 1,980 |
   | 100 % | about 412 | about 8.9 | about 2,718 |

9. **Watch the converter during the ramp.** If any bed inlet controller saturates, stop the ramp. A saturated controller shows as `TV-301.POS`, `TV-302.POS` or `TV-303.POS` at 0 % or 100 %. Also stop the ramp if bed outlet temperatures (`TI-312`, `TI-322`, `TI-332`) fall continuously. Hold speed until the converter operator confirms the beds are stable. Do not raise flow faster than the converter can hold its inlet temperatures. Too much flow on a weak converter can extinguish the reaction.
10. **Bring up the makeup gas.** Coordinate with the makeup gas operator as converter conversion builds. Raise `FIC-101.SP` towards 71.0 t/h and keep the loop pressure `PI-501` steady. Loop pressure settles where conversion balances makeup.
11. **Reach normal speed.** Set `SIC-201.SP` to 10,000 rpm. Confirm the following, and hold for 30 minutes:

    | Tag | Expected (normal band) |
    |---|---|
    | `SIC-201.PV` | 9,990 to 10,010 rpm |
    | `FI-201` | 401.6 to 421.3 t/h |
    | `JI-201` | 2,672 to 2,766 kW |
    | `PI-201` | 202.6 to 213.5 barg, about 9 bar above `PI-501` |

12. **Final walkdown.** The field operator records bearing temperatures, vibration and seal leakage readings on the K-402 log sheet. **Hold point:** the shift supervisor signs off the start-up when all readings are in their normal range.

## 4. Normal operations checklist

Complete once per shift. Readings come from the DCS unless marked "field". Compare each reading against the commissioning baseline.

| Item | Tag | Normal value or range | Action if outside |
|---|---|---|---|
| K-402 speed | `SIC-201.PV` | 10,000 rpm (9,990 to 10,010) | Compare with `SIC-201.SP`. If PV does not follow SP, see 6.2. |
| K-402 speed setpoint | `SIC-201.SP` | 10,000 rpm | If changed from 10,000 rpm without a recorded instruction, query the previous shift and the shift supervisor. |
| K-402 absorbed power | `JI-201` | 2,718 kW (2,672 to 2,766) | Check speed and `FI-201`. High power at normal speed and flow points to a mechanical problem. See 6.3. |
| Converter inlet pressure | `PI-201` | 207.1 barg (202.6 to 213.5) | Check `PI-501`. If both have moved together, the cause is a loop conversion change: inform the converter/separation operator. If only the pressure rise has changed, see 6.3. |
| Converter feed flow | `FI-201` | 412.0 t/h (401.6 to 421.3) | Check speed. Low flow at normal speed points to a restriction or an instrument fault. See 6.3 and 6.5. |
| K-402 pressure rise (calculated) | `PI-201` minus `PI-501` | About 8.9 bar (design 8.7 bar) | A change at constant speed needs investigation. See 6.3. |
| Separator level feeding K-402 suction | `LIC-501.PV` | 50.0 % (49.6 to 50.4) | High level risks liquid carryover to K-402. Inform the separation operator immediately. |
| K-402 drive-end bearing (field) | – | Temperature and vibration within OEM limits, steady compared with the last shift | A rising trend means you inform maintenance and increase monitoring. |
| K-402 non-drive-end bearing (field) | – | Temperature and vibration within OEM limits, steady compared with the last shift | As for the drive-end bearing. |
| K-402 dry gas seal (field) | – | Seal gas supply normal, primary vent leakage steady | A rising leakage trend means you inform maintenance. See 6.4. |
| K-402 lube oil (field) | – | Level, pressure and temperature normal, filter differential acceptable | Top up or change over the filter per the OEM manual. Inform maintenance if abnormal. |
| Compressor house (field) | – | No gas alarms, no unusual noise or smell | Gas alarm: evacuate and follow the emergency response plan. |

## 5. Shutdown procedure

### 5.1 Normal shutdown

A planned stop of K-402 stops circulation through R-501. Agree the timing with the shift supervisor, the makeup gas operator and the converter operator before starting.

1. **Brief the team.** Agree the sequence and inform the front end that makeup gas demand will fall.
2. **Reduce makeup gas.** Reduce `FIC-101.SP` in steps, and keep `PI-501` steady as conversion falls. Do not let loop pressure rise. Conversion drops as recycle flow drops, so continued makeup at the same rate will raise loop pressure.
3. **Reduce K-402 speed.** Lower `SIC-201.SP` in steps of no more than 500 rpm. After each step:
   - confirm `SIC-201.PV`, `FI-201`, `JI-201` and the `PI-201` − `PI-501` difference fall as expected (table in section 3, step 8)
   - confirm the converter operator holds the bed inlet temperatures with `TIC-301`, `TIC-302` and `TIC-303`.
4. **Check anti-surge as speed approaches minimum.** Confirm that the K-402 anti-surge protection responds as expected. Do not hold K-402 near the surge line.
5. **Stop K-402.** At minimum governor speed, with makeup gas stopped or at the minimum agreed with the front end, stop K-402 from the DCS. Confirm:
   - `SIC-201.PV` runs down to zero
   - `JI-201` falls to zero
   - `FI-201` falls to near zero
   - `PI-201` falls to `PI-501`.
6. **Confirm field conditions after the stop.** The field operator confirms that:
   - the K-402 rotor has stopped
   - lube oil continues to run for the post-run cooling time in the OEM manual
   - seal gas stays in service while the casing remains pressurised.
7. **Isolate if required.** If K-402 is to be isolated, close the suction and discharge isolation valves, then depressurise and purge per the isolation certificate. Keep the dry gas seal supplied until the casing is fully depressurised.
8. **Record the shutdown.** Record final readings and the converter bed temperatures in the shift log.

### 5.2 Emergency shutdown

Trip K-402 immediately in any of these cases:

- fire or a major gas release in the compressor house
- severe vibration or rubbing noise
- a bearing temperature rising rapidly past its trip value without a trip
- a major dry gas seal failure
- liquid in the K-402 suction or casing
- any condition in which the operator judges the machine unsafe.

1. **Trip K-402.** Operate the K-402 emergency shutdown push-button (local or DCS). Confirm `SIC-201.PV` and `JI-201` fall and `FI-201` falls to near zero.
2. **Cut makeup gas.** Immediately reduce makeup gas: put `FIC-101` in MAN and reduce `FIC-101.OP`, or trip K-401 per its procedure. Without recycle flow the converter makes almost no ammonia, so makeup gas will raise loop pressure quickly. Watch `PI-501`.
3. **Inform the converter operator.** With no flow, the converter beds hold their heat but the quench controllers have no effect. Put `TIC-301`, `TIC-302` and `TIC-303` in MAN at their current outputs, or follow the converter trip procedure.
4. **Check the separator.** Confirm that `LIC-501` holds the V-502 level and that `LV-501.POS` closes as liquid production stops.
5. **Report.** Inform the shift supervisor at once. For a release, follow the site emergency response plan, sound the alarm and keep people upwind.
6. **Restart conditions.** Do not restart K-402 until the cause is found, maintenance has inspected the machine if a mechanical cause is suspected, and the shift supervisor gives permission.

## 6. Abnormal situations

### 6.1 K-402 trip or loss of recycle flow

**What the operator sees:**

- `SIC-201.PV` running down to zero
- `JI-201` falling to zero
- `FI-201` falling to near zero
- `PI-201` falling to the `PI-501` value
- a K-402 trip alarm.

Over the following minutes, `AI-301` and the bed temperatures change as the converter loses flow, and `PI-501` begins to rise if makeup gas continues.

**Immediate actions:**

1. Reduce or stop makeup gas through `FIC-101` and inform the front end.
2. Put the converter quench controllers in MAN per the converter trip procedure.
3. Watch `PI-501` and keep it below its normal range limit.
4. Confirm the V-502 level `LIC-501.PV` stays under control.
5. The field operator checks K-402 for the trip cause (first-out indication) and confirms the lube oil and seal gas remain in service.

**Call:** the shift supervisor immediately. Call maintenance for any mechanical, bearing or seal trip cause.

### 6.2 Speed not following setpoint

**What the operator sees:** `SIC-201.PV` deviates from `SIC-201.SP` beyond the 9,990 to 10,010 rpm band. `FI-201` and `JI-201` move with the actual speed, not the setpoint.

**Immediate actions:**

1. Check that the deviation is real. `FI-201` and `JI-201` should agree with the speed reading. If `SIC-201.PV` moves but `FI-201` and `JI-201` do not, suspect the speed measurement.
2. If speed is genuinely low, stop any setpoint change in progress. Ask the converter operator to watch bed temperatures closely, because lower flow raises conversion per pass and bed outlet temperatures.
3. If speed is genuinely high, check `JI-201` against the driver limit and check overspeed protection status. Be ready to trip K-402.
4. The field operator checks the driver, governor and control signal locally.

**Call:** the shift supervisor if the deviation persists for more than a few minutes. Call instrument and mechanical maintenance for governor or driver faults.

### 6.3 Power or pressure rise abnormal at normal speed

**What the operator sees:** at normal `SIC-201.PV`, one or more of the following:

- `JI-201` drifting above 2,766 kW, or below 2,672 kW
- `FI-201` outside 401.6 to 421.3 t/h
- the `PI-201` − `PI-501` difference changing from about 8.9 bar.

**Interpretation:**

| Pattern | Likely cause |
|---|---|
| `PI-201` and `PI-501` both higher, difference unchanged | Loop pressure rise from lower conversion, not a K-402 fault. Check `AI-301`, `TI-501`, `AI-501`, `AIC-502.PV` and `AI-103`, and inform the converter/separation operator. |
| `JI-201` rising, `FI-201` and pressure rise normal | Mechanical losses: bearing or seal distress, coupling problem. |
| `FI-201` low, pressure rise higher than normal | Restriction downstream: E-503, H-502 or a partly closed valve. Possible approach to surge. |
| `FI-201` low, `JI-201` and pressure rise normal | Possible `FI-201` instrument fault. See 6.5. |

**Immediate actions:**

1. The field operator checks bearing temperatures, vibration, seal leakage and valve line-up.
2. If mechanical readings are rising, reduce speed in steps in agreement with the converter operator and prepare for a controlled shutdown.
3. If the anti-surge protection is acting, do not reduce speed further. Investigate the flow restriction.

**Call:** maintenance for any rising bearing or vibration trend. Call the shift supervisor before changing speed.

### 6.4 Dry gas seal leakage high

**What the operator sees:** local or DCS seal leakage alarm on K-402, a rising primary vent indication, and possibly a gas detector alarm in the compressor house. Process tags `SIC-201.PV`, `JI-201`, `PI-201` and `FI-201` usually stay normal at first.

**Immediate actions:**

1. Confirm the seal gas supply is in service and clean, and the filter differential is normal.
2. Check the compressor house gas detectors. Restrict access and carry escape sets.
3. If leakage keeps rising or a gas alarm reaches the high level, carry out a normal shutdown (5.1). If leakage escalates rapidly, use the emergency shutdown (5.2).

**Call:** maintenance and the shift supervisor at the first alarm.

### 6.5 Instrument or DCS node fault on K-402 tags

**What the operator sees:**

- **Node outage:** all K-402 tags (`SIC-201.PV`, `JI-201`, `PI-201`, `FI-201`) are on the same DCS node as the makeup gas tags (`FIC-101`, `AI-101`, `AI-102`, `AI-103`, `JI-101`). A node communication failure marks all of them bad at the same time.
- **Stuck transmitter:** a single tag repeats a constant value with good quality while related tags move.
- **Spike:** an isolated single-sample spike that returns to normal on the next reading.

**Immediate actions:**

1. Cross-check against tags on other nodes and against field gauges:
   - `PI-501`, `TI-501` and `LIC-501.PV` for the loop
   - `TIC-301.PV` and `TI-332` for converter flow effects
   - the local speed indication and local pressure gauges on K-402.
2. Do not change `SIC-201.SP` or `FIC-101.SP` while their measurements are bad. Hold the plant steady.
3. Ignore a single-sample spike. A repeated flat value needs instrument checking.
4. If the K-402 node is lost and the machine condition cannot be confirmed locally, station the field operator at K-402. Be ready to shut down per 5.1.

**Call:** instrument maintenance for a stuck or drifting transmitter. Call the shift supervisor and the DCS engineer immediately for a node outage.
