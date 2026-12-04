# Standard operating procedure: Separation and purge, Ammonia synthesis plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| SOP-SEPARATION | C | 2025-08-20 | Demo Fertilizers, Technical Department | Operations, approved by Production Manager |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| C | 2025-08-20 | Periodic review and update |

## 1. Purpose and scope

This procedure covers start-up, normal operation, shutdown and abnormal situations for the Separation and purge unit of the Ammonia synthesis plant (AMM). The unit contains:

| Equipment | Description | Function |
|---|---|---|
| V-502 | Product separator | Separates condensed liquid ammonia from the loop gas leaving the water cooler H-583. The separator vapour returns to the recycle compressor K-402. Makeup gas from K-401 joins the loop at V-502. |
| LV-501 | Product level control valve | Lets liquid ammonia down from V-502 on level control (LIC-501). |
| FV-503 | Purge gas flow control valve | Removes a small, controlled purge of loop gas (FIC-503) to limit inerts. |

The loop H2/N2 ratio controller AIC-502 is measured at V-502 and trims the front-end air. It is covered here.

Process connections: H-583 → V-502 → K-402. Makeup gas from FIC-101 / K-401 enters at V-502.

This procedure does not cover the makeup compressor K-401, the recycle compressor K-402, the converter R-501 or the heat recovery train. Those units have their own procedures. This SOP refers to their tags only where they are needed for checks. The separation unit cannot be started or shut down on its own. It always runs as part of the synthesis loop start-up and shutdown.

Design basis for reference:

| Quantity | Design value |
|---|---|
| Separator conditions | 195.3 bar, 40.4 degC |
| Liquid NH3 product | 4,172 kmol/h (about 71 t/h), 0.969 mol fraction NH3 |
| Purge | 4.257 kmol/h |
| Makeup gas | 71 t/h, H2/N2 = 3.00, inerts 0.63 mol% |

## 2. Safety and prerequisites

### 2.1 Hazards specific to the Separation and purge unit

- **High pressure.** V-502 operates at about 198 barg. A loss of containment at flanges, instrument connections or the LV-501 and FV-503 bodies releases a high-energy jet of hydrogen-rich gas or liquid ammonia.
- **Toxic ammonia.** V-502 holds liquid ammonia and the loop gas contains about 13 mol% NH3 (`AI-503`). Liquid ammonia flashes on release, forms a dense cold cloud and causes severe burns to the eyes, skin and lungs. It also causes cold burns.
- **Flammable gas.** The loop gas and the purge gas are mainly hydrogen. Hydrogen leaks may ignite without a visible flame.
- **Gas blow-by through LV-501.** If the V-502 level is lost while LV-501 is open, high-pressure loop gas passes into the low-pressure product system downstream. That system is not designed for this gas flow and may be overpressured. Keeping a liquid seal in V-502 is the most important safety duty in this unit.
- **Liquid carry-over to K-402.** A high level in V-502 can carry liquid ammonia into the suction of the recycle compressor K-402 and damage the machine.
- **Inert gas.** Purge gas has a high CH4 + Ar content. Treat the purge line as an asphyxiation and flammability hazard.
- **Low-temperature embrittlement.** The product letdown downstream of LV-501 chills on flashing. Do not strike or apply load to frosted lines.

### 2.2 Permits and PPE

- Any work on V-502, LV-501, FV-503 or their instrument connections requires a permit to work, positive isolation, depressurisation, nitrogen purging and a gas test (H2 and NH3).
- Minimum PPE in the unit area: hard hat, safety glasses, flame-resistant clothing, gloves and a personal NH3 / H2 gas detector. Carry an escape respirator.
- For line breaking, sampling or draining of ammonia, wear a full-face respirator or air-supplied breathing apparatus, chemical suit and cold-resistant gloves. Have a standby person present.
- Analyzer sampling points for `AI-501`, `AI-503` and `AIC-502` carry loop gas at full pressure. Only trained personnel may work on the sample systems.

### 2.3 Interlocks and protections that must be healthy

Before start-up, confirm with the shift supervisor and the instrument technician that the following are tested and in service. Do not bypass any of them without a bypass authorisation.

- V-502 high and high-high level protection, which protects K-402 from liquid carry-over.
- V-502 low and low-low level protection, which closes the product letdown to prevent gas blow-by.
- Synthesis loop high-pressure protection and the V-502 pressure relief devices. Confirm the relief devices are lined up and not isolated.
- Loop emergency shutdown and depressurisation system.
- Fixed NH3 and H2 gas detectors in the separator area.

### 2.4 Conditions in neighbouring units

| Unit / equipment | Required condition before V-502 is put in service |
|---|---|
| Water cooler H-583 | Cooling water in service. `TI-405` close to the baseline of 14.1 degC, design 15.0 degC nominal supply. |
| Recycle compressor K-402 | Ready to run or running, with its suction lined up from V-502. |
| Makeup gas, K-401 / FV-101 | `FIC-101` available. Makeup H2/N2 (`AI-101`) close to 3.00. Makeup oxygenates (`AI-103`) low and steady. |
| Converter R-501 | Heated up and ready for, or carrying, reaction under the converter procedure. |
| Product system downstream of LV-501 | Lined up, with spare capacity to receive about 71 t/h of liquid ammonia. |
| Purge gas destination downstream of FV-503 | Lined up and able to accept purge gas. |
| DCS NODE-B | All V-502, LV-501, FV-503 and AIC-502 tags reading with good quality. |

## 3. Start-up procedure

Start-up of V-502 follows the synthesis loop start-up. The loop is assumed to be pressurised with synthesis gas, K-402 is circulating and R-501 is being brought on line under the converter procedure.

| Step | Action | Expected response / check |
|---|---|---|
| 3.1 | Walk down V-502, LV-501 and FV-503. Check that drains and vents are closed and blinded, isolation valves around LV-501 and FV-503 are open, bypass valves are closed, and the level gauge and transmitter are in service. | Line-up matches the P&ID. No leaks. |
| 3.2 | Confirm all unit tags read with good quality on the DCS. | `PI-501`, `TI-501`, `LIC-501.PV`, `AI-501`, `AI-503`, `AIC-502.PV`, `LV-501.POS`, `FI-502` and `FIC-503.PV` are not bad or frozen. Analyzer values update about every 5 minutes. |
| 3.3 | Stroke-check LV-501 and FV-503 while V-502 is still empty of liquid and the product and purge isolation valves are closed. Use `LIC-501.OP` and `FIC-503.OP` in MAN at 0, 25, 50 and 0 %. | `LV-501.POS` follows `LIC-501.OP` within a few seconds. FV-503 moves in the field as demanded. Finish with both valves closed. |
| 3.4 | Put `LIC-501.MODE` = 0 (MAN) with `LIC-501.OP` = 0 %. Open the product isolation valves downstream of LV-501. | `LV-501.POS` = 0 %. `FI-502` reads zero. |
| 3.5 | Confirm `LIC-501.SP` = 50.0 % and `FIC-503.SP` = 43.0 kg/h. | Setpoints at commissioning values. |
| 3.6 | Confirm the water cooler H-583 is in service. | `TI-405` near 14.1 degC. `TI-404` falling towards 27.2 degC as the loop gas cools. |
| 3.7 | As the converter lights off, monitor ammonia condensation. | `AI-503` rises. `TI-406` rises as the cooler takes up the latent heat. `LIC-501.PV` begins to rise. |
| 3.8 | **HOLD POINT.** Let the V-502 level build with LV-501 closed. Do not open LV-501 until a visible level is confirmed on the field gauge and on `LIC-501.PV`. | Field gauge and `LIC-501.PV` agree. |
| 3.9 | When `LIC-501.PV` approaches 50 %, put `LIC-501.MODE` = 1 (AUTO). | `LIC-501.OP` opens LV-501 gradually. `LV-501.POS` tracks `LIC-501.OP`. `FI-502` increases. `LIC-501.PV` holds near 50 %. |
| 3.10 | Check the product system downstream of LV-501 for pressure, temperature and flashing. | Product system pressure stable and within its limits. No sign of gas in the product line. |
| 3.11 | Put `FIC-503.MODE` = 0 (MAN). Open FV-503 slowly with `FIC-503.OP` until purge flow is established. | `FIC-503.PV` rises smoothly. The purge destination accepts the flow. |
| 3.12 | Put `FIC-503.MODE` = 1 (AUTO) with `FIC-503.SP` = 43.0 kg/h. | `FIC-503.PV` settles at 43.0 kg/h, within the 41.4 to 44.6 band. |
| 3.13 | Keep `AIC-502.MODE` = 0 (MAN) while the loop composition settles. Watch `AIC-502.PV` over several analyzer cycles. | `AIC-502.PV` moves towards 3.4 mol/mol. Makeup `AI-101` stays near 3.00. |
| 3.14 | **HOLD POINT.** Do not put AIC-502 in AUTO until all three conditions are met: makeup flow `FIC-101.PV` is steady at its setpoint, `AIC-502.PV` is reading with good quality, and the value is within 3.28 to 3.56 mol/mol. Then set `AIC-502.SP` = 3.40 and put `AIC-502.MODE` = 1 (AUTO). | `AIC-502.OP` moves slowly. The loop is slow, so allow at least one hour before judging the response. |
| 3.15 | Raise makeup to the normal rate under the makeup gas procedure. Monitor the V-502 pressure. | `PI-501` settles in the 193.6 to 204.6 barg band, typically near 198.2 barg. `PI-201` sits about 9 bar above `PI-501`. |
| 3.16 | **HOLD POINT, start-up complete.** Confirm the steady-state values in the table below and complete the Section 4 checklist. Report to the shift supervisor. | All values within their normal bands. |

Steady-state values to confirm at step 3.16:

| Tag | Expected value |
|---|---|
| `FI-502` | Close to `FIC-101.PV`, about 71 t/h |
| `TI-501` | Within 39.5 to 42.2 degC |
| `AI-503` | Within 13.2 to 13.8 mol% |
| `AI-501` | Trending towards 5.1 to 5.9 mol%. Inerts take many hours to build up after a start-up. |

## 4. Normal operations checklist

Complete once per shift and record the values in the shift log. If a reading is outside its range, take the action shown and record it.

| # | Item | Tag | Normal value / range | Action if outside |
|---|---|---|---|---|
| 1 | V-502 separator pressure | `PI-501` | 198.2 barg (193.6 to 204.6) | Compare with `PI-201`; the difference should be about 9 bar. Rising pressure means conversion is falling behind makeup. Check `TI-501`, `AI-501`, `AIC-502.PV` and the converter temperatures. See 6.1 and 6.3. Inform the supervisor if the trend continues. |
| 2 | V-502 separator temperature | `TI-501` | 40.6 degC (39.5 to 42.2) | Check H-583: `TI-404`, `TI-405`, `TI-406` and the cooling water supply. See 6.1. |
| 3 | V-502 level | `LIC-501.PV` | 50.0 % (49.6 to 50.4), SP 50.0 % | Compare with the field gauge glass. Check that LIC-501 is in AUTO and `LV-501.POS` tracks `LIC-501.OP`. See 6.2. |
| 4 | LIC-501 mode | `LIC-501.MODE` | 1 (AUTO) | Return to AUTO if there is no reason recorded for MAN. Inform the supervisor. |
| 5 | Product valve position | `LV-501.POS` | 49.4 % (48.3 to 50.6) | Compare with `LIC-501.OP`. A difference of more than a few percent, or a position that does not move while the demand changes, indicates a sticking valve. See 6.2. A slow drift in position at steady flow may mean trim wear or a changed downstream pressure; report to maintenance. |
| 6 | Liquid ammonia product flow | `FI-502` | 71.0 t/h (69.3 to 72.7) | Compare with makeup `FIC-101.PV`; over a shift the two should agree within about 2 t/h. A persistent mismatch means the loop inventory or level is changing, or a meter is in error. Inform the supervisor. |
| 7 | Purge gas flow | `FIC-503.PV` | 43.0 kg/h (41.4 to 44.6), SP 43.0 | Check `FIC-503.MODE` = 1 and that the PV follows the SP. Check whether `FIC-503.OP` is at a limit, and check the purge destination. |
| 8 | FIC-503 mode | `FIC-503.MODE` | 1 (AUTO) | Return to AUTO if there is no recorded reason. |
| 9 | Loop gas inerts | `AI-501` | 5.51 mol% (5.14 to 5.89) | Check makeup inerts `AI-102` (baseline 0.62 mol%). See 6.3. |
| 10 | Loop gas NH3 | `AI-503` | 13.4 mol% (13.2 to 13.8) | High: check `TI-501` and H-583 cooling (see 6.1). Low: check the converter outlet NH3 `AI-301` and the converter temperatures. |
| 11 | Loop gas H2/N2 ratio | `AIC-502.PV` | 3.41 mol/mol (3.28 to 3.56), SP 3.40 | Check `AIC-502.MODE` = 1 and whether `AIC-502.OP` is at a limit. Check makeup ratio `AI-101`. See 6.4. |
| 12 | AIC-502 mode | `AIC-502.MODE` | 1 (AUTO) | Return to AUTO only when the analyzer is healthy. Inform the supervisor. |
| 13 | Analyzer health | `AI-501`, `AI-503`, `AIC-502.PV` | Value updates about every 5 minutes with good quality | If a value is flat for longer than several sample cycles, call the analyzer technician. See 6.5. |
| 14 | Field round, V-502 area | Field | No NH3 odour or detector alarm. No frost on flanges. Gauge glass readable. No passing on the LV-501 or FV-503 bypass valves. | Report leaks immediately. Isolate and barricade if safe to do so. |

## 5. Shutdown procedure

### 5.1 Normal shutdown

V-502 is shut down as part of the planned shutdown of the synthesis loop. Coordinate each step with the panel operator handling the makeup, recycle and converter units.

| Step | Action | Expected response / check |
|---|---|---|
| 5.1.1 | Before makeup is reduced, put `AIC-502.MODE` = 0 (MAN) and hold `AIC-502.OP` at its current value. | AIC-502 stops trimming. This prevents the controller winding up and upsetting the front-end air while the loop composition changes. |
| 5.1.2 | As makeup (`FIC-101.PV`) and conversion are reduced, keep LIC-501 in AUTO. | `FI-502` falls in line with makeup. `LIC-501.PV` stays near 50 %. `LV-501.POS` closes progressively. |
| 5.1.3 | Watch `PI-501` as the converter is brought off line. | Pressure behaviour follows the loop shutdown procedure. Do not use FV-503 to reduce loop pressure unless instructed by the loop shutdown procedure. |
| 5.1.4 | When ammonia condensation stops, shown by `AI-503` falling and `FI-502` near zero, put `LIC-501.MODE` = 0 (MAN) and set `LIC-501.OP` = 0 %. | `LV-501.POS` = 0 %. A liquid seal is retained in V-502. |
| 5.1.5 | Close the product isolation valves downstream of LV-501. | No flow on `FI-502`. Level in V-502 remains steady on `LIC-501.PV` and the field gauge. |
| 5.1.6 | Put `FIC-503.MODE` = 0 (MAN) and set `FIC-503.OP` = 0 %, unless the loop shutdown procedure requires the purge to stay open for depressurisation. Close the purge isolation valve when it is no longer required. | `FIC-503.PV` reads zero. |
| 5.1.7 | If V-502 is to be opened for maintenance, drain the remaining liquid ammonia to the closed ammonia recovery system under the drain procedure and permit. Then depressurise, purge with nitrogen and gas-test V-502 under the isolation procedure. | V-502 at atmospheric pressure, NH3 and H2 free, before any permit is issued. |
| 5.1.8 | Record the final values and the valve positions in the shift log. | |

### 5.2 Emergency shutdown

An emergency shutdown of the synthesis loop is started by the loop protective system or manually by the panel operator. Typical causes are a trip of K-401 or K-402, a converter excursion, high loop pressure or a major leak.

| Step | Action | Expected response / check |
|---|---|---|
| 5.2.1 | Confirm the loop protective system has acted. | Makeup to the loop is stopped (`FIC-101.PV` falling to zero). K-402 stops or runs as the trip logic requires. Check `SIC-201.PV`. |
| 5.2.2 | **Protect the liquid seal in V-502.** Put `LIC-501.MODE` = 0 (MAN) and set `LIC-501.OP` = 0 % as soon as condensation stops. Do not wait for the low level protection to act. | `LV-501.POS` = 0 %. `FI-502` falls to zero. `LIC-501.PV` stops falling. |
| 5.2.3 | If `LIC-501.PV` keeps falling with LV-501 closed, or `LV-501.POS` does not close, close the manual isolation valve downstream of LV-501 if this can be done safely. Inform the shift supervisor at once. | Gas blow-by into the product system is prevented. |
| 5.2.4 | Put `AIC-502.MODE` = 0 (MAN) and hold `AIC-502.OP`. | No trim changes are sent to the front end. |
| 5.2.5 | Put `FIC-503.MODE` = 0 (MAN). Set the purge as directed by the loop emergency procedure: closed, or used for controlled depressurisation. | |
| 5.2.6 | If the shutdown was caused by a leak in the separator area, keep personnel upwind and out of the area. Use the fixed gas detectors and follow the site emergency response plan. Depressurisation of the loop is the decision of the shift supervisor. | |
| 5.2.7 | Monitor `PI-501`, `TI-501` and `LIC-501.PV` until the loop is in a safe, stable state. Record the sequence of events. | |

## 6. Abnormal situations

### 6.1 High separator temperature on V-502 (poor cooling in H-583)

**What the operator sees:**

| Tag | Indication | Baseline |
|---|---|---|
| `TI-501` | Rising above 42.2 degC | 40.6 degC |
| `TI-404` | Rising above 28.9 degC | 27.2 degC |
| `TI-405` | May be high if the cause is warm cooling water | 14.1 degC |
| `TI-406` | May be high | 81.4 degC |
| `AI-503` | Rises, because a warmer separator leaves more NH3 in the vapour recycled to R-501 | 13.4 mol% |
| `PI-501` | Rises over the following tens of minutes as conversion falls | 198.2 barg |
| `FI-502` | Dips | 71.0 t/h |

**Immediate actions:**

1. Confirm the reading against `TI-404`. A rise in `TI-501` alone, with `TI-404` steady, points to an instrument fault.
2. Check the cooling water to H-583. If `TI-405` is high, ask the utilities operator about the cooling tower supply. In the field, check the H-583 cooling water valves for correct line-up and the supply and return pressures.
3. If `TI-405` is normal but the H-583 temperature difference has changed, suspect fouling of the H-583 tube bundle or reduced cooling water flow.
4. Watch `PI-501`. If it approaches the top of its normal band at 204.6 barg, inform the shift supervisor. Makeup reduction (`FIC-101.SP`) is a supervisor decision.

**Call the shift supervisor** if `TI-501` stays above 42.2 degC for more than 30 minutes or `PI-501` keeps rising. **Call maintenance** for suspected H-583 fouling or a cooling water valve fault.

### 6.2 V-502 level control failure (LIC-501 / LV-501)

**What the operator sees:**

- `LIC-501.PV` moving away from 50 %.
- `LV-501.POS` not following `LIC-501.OP`.
- `FI-502` out of line with `FIC-101.PV`.
- A sticking LV-501 shows as a position that stays fixed while the demand ramps, then a jump. The level cycles slowly around the setpoint.

**Immediate actions:**

1. Compare `LIC-501.PV` with the field gauge glass. If the transmitter is wrong, put `LIC-501.MODE` = 0 (MAN). Hold `LIC-501.OP` at the value that gives `FI-502` equal to makeup flow, and control the level from the gauge glass with a field operator in radio contact.
2. **Rising level** (risk of carry-over to K-402): confirm LV-501 is opening. If `LV-501.POS` does not respond, ask the field operator to check the valve and its air supply. Open the LV-501 bypass by hand only on the supervisor's instruction and with continuous level watch.
3. **Falling level** (risk of gas blow-by): put LIC-501 in MAN and reduce `LIC-501.OP`. Confirm `LV-501.POS` closes. If the level falls below the visible range of the gauge glass, close LV-501 fully and inform the supervisor immediately.
4. Do not return LIC-501 to AUTO until `LV-501.POS` follows `LIC-501.OP` and the level transmitter agrees with the gauge glass.

**Call the shift supervisor** immediately for any level outside the visible range, or for any manual bypass operation. **Call maintenance (instruments)** for a sticking LV-501, a positioner fault or a level transmitter disagreement.

### 6.3 Inerts build-up in the synthesis loop (high AI-501)

**What the operator sees:**

- `AI-501` slowly rising above 5.89 mol%.
- `PI-501` and `PI-201` rising at constant makeup.
- `AI-301` falling slightly.
- Possibly `AI-102` (makeup inerts) above its normal band of 0.60 to 0.66 mol%.

**Immediate actions:**

1. Check `AI-102`. Higher inerts in the makeup gas are the most common cause. Inform the front-end operator.
2. Check that `FIC-503.MODE` = 1 and that `FIC-503.PV` follows `FIC-503.SP`. Make sure FV-503 is not restricted, for example by a closed isolation valve, a plugged line or a valve stuck closed.
3. Check `TI-501`. A warmer separator dissolves fewer inerts in the product. Inerts leave the loop mainly dissolved in the liquid ammonia and only a small part leaves through the purge.
4. An increase of `FIC-503.SP` above 43.0 kg/h is made only on the shift supervisor's instruction. It wastes hydrogen and has a limited, slow effect on `AI-501`.

**Call the shift supervisor** if `AI-501` keeps rising over two consecutive checks or `PI-501` leaves its normal band.

### 6.4 Loop H2/N2 ratio deviation (AIC-502)

**What the operator sees:**

- `AIC-502.PV` outside 3.28 to 3.56 mol/mol, or drifting steadily away from `AIC-502.SP`.
- `AIC-502.OP` at or near 0 % or 100 %.
- Makeup ratio `AI-101` away from its normal band of 2.99 to 3.01.
- Loop pressure rising and conversion (`AI-301`) falling.

Hydrogen and nitrogen are consumed at exactly 3:1, so a small error in the makeup ratio builds up in the loop over hours.

**Immediate actions:**

1. Check that the `AIC-502.PV` analyzer is updating with good quality (see 6.5). If it is not, put `AIC-502.MODE` = 0 (MAN) and hold `AIC-502.OP`.
2. Check `AI-101`. If the makeup ratio is off and `AIC-502.OP` is at a limit, the front end cannot follow the trim. Inform the front-end operator.
3. AIC-502 is a deliberately slow loop. The analyzer updates every 5 minutes with about 4 minutes of sample delay. Do not make large manual changes. In MAN, change `AIC-502.OP` in small steps and wait at least several analyzer cycles between steps.

**Call the shift supervisor** if `AIC-502.PV` is outside its normal band, or `AIC-502.OP` stays at a limit for more than one hour.

### 6.5 Instrument or DCS faults on V-502, LV-501 and FV-503 tags

**What the operator sees:**

- **NODE-B communication outage:** all tags of this unit, together with the H-583 and H-501 tags, turn bad at the same time.
- **Stuck reading:** a single tag shows a perfectly flat value with good quality while related tags move. This is most often an analyzer (`AI-501`, `AI-503`, `AIC-502.PV`).
- **Spike:** a single-sample jump that returns on the next sample.

**Immediate actions:**

1. **NODE-B outage:**
   - Do not change setpoints or modes until the node returns.
   - Send a field operator to V-502 to watch the level gauge glass and to the product system to watch for unusual pressure.
   - Use NODE-C tags to watch the loop pressure (`PI-201`).
   - Inform the shift supervisor and the DCS technician at once.
2. **Stuck reading:**
   - Confirm it against related tags:

     | Suspect tag | Cross-check against |
     |---|---|
     | `AI-503` | `TI-501` |
     | `PI-501` | `PI-201` |
     | `FI-502` | `FIC-101.PV` and `LV-501.POS` |

   - If a controller PV is stuck, put that controller in MAN: LIC-501 or AIC-502.
3. **Spike:** no action is needed if the value returns at once. Record it if it repeats.

**Call maintenance (instruments or analyzers)** for any stuck or repeatedly spiking tag. **Call the shift supervisor** for any node outage, or whenever a controller has to be left in MAN.
