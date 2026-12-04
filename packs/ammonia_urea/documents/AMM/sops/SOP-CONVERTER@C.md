# Standard operating procedure: Converter, Ammonia synthesis plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| SOP-CONVERTER | C | 2025-08-20 | Demo Fertilizers, Technical Department | Operations, approved by Production Manager |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| C | 2025-08-20 | Periodic review and update |

## 1. Purpose and scope

This procedure covers start-up, normal operation, shutdown and the most likely abnormal situations of the Converter unit of the Ammonia synthesis plant (AMM). The unit comprises:

| Equipment | Description | Key control |
|---|---|---|
| R-501 | Synthesis converter, three adiabatic catalyst beds in series (bed 1: 6.69 m3, bed 2: 9.63 m3, bed 3: 15.2 m3) | Bed inlet temperatures `TIC-301`, `TIC-302`, `TIC-303` |
| TV-301 | Bed 1 quench valve | Driven by `TIC-301.OP` |
| TV-302 | Bed 2 quench valve | Driven by `TIC-302.OP` |
| TV-303 | Bed 3 quench valve | Driven by `TIC-303.OP` |

R-501 receives converter feed from recycle compressor K-402 via interchanger E-503. Part of the feed is preheated in the feed/effluent preheater H-502 and enters bed 1. The remainder is cold quench gas injected ahead of each bed through TV-301, TV-302 and TV-303. The design quench split is 0.230, 0.139 and 0.127 of the feed for beds 1 to 3; the rest passes through H-502. The converter effluent goes back through the hot side of H-502 and then to the steam generator H-501.

This procedure assumes that the synthesis loop is pressurised and that recycle compressor K-402 can circulate. Heat-up of cold catalyst, catalyst reduction, and loop pressurisation and depressurisation are covered by their own site procedures. Equipment in neighbouring units (K-401, K-402, H-502, H-501, E-503, H-583, V-502) is operated to its own SOPs. This document lists only the conditions the converter needs from them.

## 2. Safety and prerequisites

### 2.1 Hazards specific to R-501

- **High-pressure hydrogen and synthesis gas.** Converter inlet pressure is about 207 barg (`PI-201`). A leak at a flange or instrument connection on R-501 or the quench lines can ignite on its own. A hydrogen flame is almost invisible in daylight.
- **Ammonia.** Converter effluent contains about 26 mol% NH3 (`AI-301`). Ammonia is toxic and corrosive. Any leak from the outlet piping toward H-501 releases ammonia together with flammable gas.
- **High temperature.** Catalyst bed temperatures run at about 450 to 460 degC. The outlet piping and the shell nozzles of R-501 are hot enough to cause severe burns.
- **Pyrophoric catalyst.** The reduced iron catalyst in R-501 reacts violently with air and with oxygen-containing gases. Never admit air to R-501. Keep the catalyst under synthesis gas or nitrogen at all times. Vessel opening and catalyst handling are done only under a dedicated catalyst-handling procedure.
- **Catalyst poisons.** CO, CO2 and H2O in the makeup gas (`AI-103`) temporarily deactivate the catalyst, bed 1 first. Severe or repeated exposure can lead to converter instability (see 6.1 and 6.2).
- **Thermal instability.** Because H-502 feeds the effluent heat back to the bed 1 inlet, R-501 can oscillate or extinguish if bed inlet temperatures are not held under control (see 6.2).

### 2.2 Permits and PPE

- Any work on R-501, TV-301, TV-302, TV-303 or their instruments needs a permit to work. Breaking into a pressure boundary also needs a line-breaking certificate with positive isolation and depressurisation confirmed.
- Hot work within the converter area needs a hot work permit and continuous gas testing.
- Minimum PPE in the converter area: flame-resistant coveralls, safety helmet, safety glasses, gloves, safety footwear, a personal gas monitor covering hydrogen and ammonia, and an escape respirator suitable for ammonia.
- Field operators approaching R-501 during start-up or upsets work in pairs and keep the control room informed by radio.

### 2.3 Interlocks and protective systems

Before start-up, the shift supervisor confirms that the following are healthy, with no bypasses in place unless authorised under the site override procedure:

- recycle compressor K-402 trip and loop isolation logic
- makeup gas isolation at K-401 / FV-101
- loop overpressure protection (relief devices in service, isolation valves locked open)
- converter area fixed gas and fire detection.

### 2.4 Conditions required in neighbouring units

| Unit / equipment | Condition required before and during R-501 operation |
|---|---|
| K-402 recycle | Running, `SIC-201.PV` controllable to `SIC-201.SP`; normal 10,000 rpm, `FI-201` about 412 t/h |
| Loop pressure | `PI-201` stable; normal 202.6 to 213.5 barg |
| H-502 preheater | In service; `TI-301` and `TI-401` indicating healthy |
| H-501 steam generator | Water side in service and able to accept duty; `FI-401` indicating |
| V-502 separator | `LIC-501` in AUTO, `TI-501` near 40.6 degC |
| Makeup gas | `AI-103` within 1.33 to 2.43 ppm before makeup is admitted; `AI-101` near 2.99 |
| Loop ratio | `AIC-502` in AUTO at `AIC-502.SP` 3.40 mol/mol |
| DCS | NODE-A (converter instruments) healthy, no tags of R-501 or TV-301/302/303 in bad quality |

## 3. Start-up procedure

This section covers start-up from hot standby: the loop is pressurised, the catalyst in R-501 is still at reaction temperature, and K-402 is available. If the catalyst has cooled below the temperature at which bed 1 will light off, use the loop heat-up procedure first.

1. **Confirm prerequisites.** Check every item in sections 2.3 and 2.4 and record it on the start-up checklist. Confirm with the shift supervisor that the start-up may proceed.
2. **Check converter instrumentation.** Confirm that `TIC-301.PV`, `TI-311`, `TI-312`, `TIC-302.PV`, `TI-321`, `TI-322`, `TIC-303.PV`, `TI-331`, `TI-332` and `TI-300` all show good quality. The temperatures within each bed must read consistently with one another. A tag that is flat while its neighbours move is suspect; resolve it before continuing.
3. **Set the quench controllers to MAN.** Put `TIC-301.MODE`, `TIC-302.MODE` and `TIC-303.MODE` to 0 (MAN).
4. **Stroke-check the quench valves.** Make small moves on `TIC-301.OP`, `TIC-302.OP` and `TIC-303.OP` in turn. Confirm that `TV-301.POS`, `TV-302.POS` and `TV-303.POS` follow their demand within seconds. If a valve does not follow, stop and call instrument maintenance.
5. **Set initial quench positions.** Set TV-301, TV-302 and TV-303 to low openings. This sends most of the feed through H-502 and so conserves bed heat while circulation starts.
6. **Establish circulation.** Ask the recycle operator to bring K-402 to speed under the recycle compressor SOP. As `FI-201` rises, watch `TI-300`; it should settle toward about 234 degC once E-503 is warm. Watch the bed inlet temperatures: they will fall at first as cooler gas enters the beds.
7. **Hold point 1: catalyst still active.** `TIC-301.PV` and the bed 1 temperatures `TI-311` and `TI-312` must not keep falling. If bed 1 temperatures fall steadily with no sign of a temperature rise across the bed, reduce circulation and inform the shift supervisor. The catalyst may need reheating under the heat-up procedure.
8. **Admit makeup gas.** Admit makeup gas only after `AI-103` is confirmed within its normal band. The makeup operator brings `FIC-101` up under the makeup gas SOP.
9. **Watch bed 1 light off.** As reaction starts, `TI-311` rises and `TI-312` follows a few minutes later. `TI-332` rises as the temperature wave moves through the three beds; a wave takes about six minutes to cross all three. `AI-301` begins to rise, after an analyzer delay of about five minutes.
10. **Put `TIC-301` in AUTO.** Set `TIC-301.SP` to the current `TIC-301.PV`, then set `TIC-301.MODE` to 1 (AUTO). Raise `TIC-301.SP` toward 306.0 degC in small steps of a few degC. Wait for bed 1 outlet `TI-312` to settle before each further step.
    - A rise in bed inlet temperature first lowers the outlet temperature before raising it. Do not chase this initial dip with further setpoint changes.
    - Confirm that `TV-301.POS` follows `TIC-301.OP`.
11. **Put `TIC-302` in AUTO.** Set `TIC-302.SP` to the current `TIC-302.PV`, switch to AUTO, then move `TIC-302.SP` toward 420.0 degC in small steps. Confirm that `TV-302.POS` follows `TIC-302.OP` and that `TI-321` and `TI-322` settle.
12. **Put `TIC-303` in AUTO.** Set `TIC-303.SP` to the current `TIC-303.PV`, switch to AUTO, then move `TIC-303.SP` toward 424.0 degC in small steps. Confirm that `TV-303.POS` follows `TIC-303.OP` and that `TI-331` and `TI-332` settle.
13. **Raise to full rate.** Raise makeup and circulation to normal rates under the makeup and recycle SOPs: `FIC-101.SP` 71.0 t/h and `SIC-201.SP` 10,000 rpm. Raise them in coordinated steps. After each step, confirm that all three TIC loops hold their setpoints and that no quench valve runs to fully open or fully closed.
14. **Check heat recovery.** Confirm that `TI-401`, `TI-402` and `FI-401` rise toward their baselines (about 398 degC, 299 degC and 61.9 t/h). This confirms that the effluent heat is being taken up by H-502 and H-501.
15. **Hold point 2: stable operation.** Hold steady for at least one hour with all three TIC loops in AUTO. During that hour, confirm:
    - `AI-301` is between 25.6 and 26.5 mol%
    - `TI-332` is between 448.7 and 454.8 degC
    - each `TV-30x.POS` is within its normal band.

    Then complete the section 4 checklist and hand over to normal operation.

## 4. Normal operations checklist

Complete once per shift. Record the value read, and initial any item outside range together with the action taken.

| # | Item | Tag | Normal value (range) | Action if outside |
|---|---|---|---|---|
| 1 | Converter feed (quench gas) temperature | `TI-300` | 234.1 degC (232.1 to 237.3) | Check E-503 duty via `TI-403` and the recycle flow `FI-201`. Inform the panel operator; a change in `TI-300` shifts all three quench valve positions. |
| 2 | Bed 1 inlet temperature | `TIC-301.PV` | 305.9 degC (305.1 to 306.6); SP 306.0 | Confirm `TIC-301.MODE` = AUTO and `TV-301.POS` follows `TIC-301.OP`. If the deviation persists, see 6.2 / 6.3. |
| 3 | Bed 1 middle temperature | `TI-311` | 457.3 degC (454.8 to 460.4) | Low: check `AI-103` for poisoning (6.1). High: check `AIC-502.PV` and the bed 1 inlet. Inform the supervisor if outside the band for more than one hour. |
| 4 | Bed 1 outlet temperature | `TI-312` | 457.0 degC (453.8 to 460.3) | As item 3. Compare with `TI-311`; a large difference between the two indicates an instrument fault or poor bed 1 activity. |
| 5 | Bed 1 quench valve position | `TV-301.POS` | 62.7 % (42.7 to 78.7) | Near fully open or fully closed means TIC-301 is losing control range. Check the H-502 temperatures `TI-301` and `TI-401` and inform the supervisor. |
| 6 | Bed 2 inlet temperature | `TIC-302.PV` | 419.6 degC (414.0 to 420.0); SP 420.0 | Confirm `TIC-302.MODE` = AUTO and `TV-302.POS` follows `TIC-302.OP`. See 6.3. |
| 7 | Bed 2 middle temperature | `TI-321` | 453.7 degC (450.5 to 457.1) | Check bed 1 outlet `TI-312` and the bed 2 inlet. Inform the supervisor if outside the band for more than one hour. |
| 8 | Bed 2 outlet temperature | `TI-322` | 453.7 degC (451.1 to 456.9) | As item 7. |
| 9 | Bed 2 quench valve position | `TV-302.POS` | 53.2 % (50.3 to 56.7) | A drift away from the band indicates a change in bed 1 outlet heat or in `TI-300`. Investigate the cause and do not adjust in manual. |
| 10 | Bed 3 inlet temperature | `TIC-303.PV` | 423.9 degC (419.1 to 424.5); SP 424.0 | Confirm `TIC-303.MODE` = AUTO and `TV-303.POS` follows `TIC-303.OP`. See 6.3. |
| 11 | Bed 3 middle temperature | `TI-331` | 451.7 degC (448.8 to 454.5) | Check bed 2 outlet `TI-322` and the bed 3 inlet. Inform the supervisor if outside the band. |
| 12 | Bed 3 quench valve position | `TV-303.POS` | 53.2 % (48.8 to 59.5) | As item 9. |
| 13 | Converter outlet temperature | `TI-332` | 451.6 degC (448.7 to 454.8) | Low: check activity, pressure and ratio (6.1, 6.5). High: check the bed inlets and `AI-503`. |
| 14 | Converter outlet NH3 | `AI-301` | 26.1 mol% (25.6 to 26.5) | Low: see 6.5. Confirm the analyzer is updating about every 5 minutes and is not stuck (6.4). |
| 15 | Quench controller modes | `TIC-301.MODE`, `TIC-302.MODE`, `TIC-303.MODE` | 1 (AUTO) | Any loop found in MAN: find out why, record it, and return it to AUTO with SP = PV when safe. |
| 16 | Quench controller setpoints | `TIC-301.SP`, `TIC-302.SP`, `TIC-303.SP` | 306.0 / 420.0 / 424.0 degC | Any other value must be authorised by the shift supervisor and recorded in the log. |
| 17 | Bed 1 temperature rise | `TI-312` minus `TIC-301.PV` | About 151 K | A falling rise indicates loss of bed 1 activity (6.1). |

## 5. Shutdown procedure

### 5.1 Normal shutdown

The normal shutdown takes R-501 to hot standby: the loop stays pressurised and the catalyst stays warm for a quick restart. For a full cool-down or depressurisation, continue under the loop cool-down procedure. Cooling and depressurisation rates are those set by the catalyst supplier and the vessel design.

1. Inform the shift supervisor, the front end, and the H-501 steam users that converter duty and LP steam (`FI-401`) will fall.
2. Keep `TIC-301`, `TIC-302` and `TIC-303` in AUTO while rate is reduced.
3. Reduce makeup gas (`FIC-101.SP`) and recycle speed (`SIC-201.SP`) in coordinated steps under their SOPs. After each step, confirm that all three bed inlet temperatures hold their setpoints. Watch the quench valves: as reaction heat falls, TV-301, TV-302 and TV-303 close progressively.
4. When any quench valve reaches fully closed, set that controller to MAN at its current output. The bed is no longer controllable by quench.
5. Stop makeup gas under the makeup gas SOP. `AI-301`, `TI-312`, `TI-322` and `TI-332` fall as reaction stops.
6. Reduce K-402 to the minimum circulation that keeps the bed temperatures falling slowly and evenly. Alternatively, stop circulation under the recycle compressor SOP to hold the catalyst hot.
7. With all three TIC loops in MAN, leave TV-301, TV-302 and TV-303 at low openings unless the supervisor instructs otherwise.
8. Monitor `TI-311`, `TI-321` and `TI-331` every 30 minutes during standby. Report any rise in a bed middle temperature to the shift supervisor.
9. Record the final positions and temperatures in the shift log.

### 5.2 Emergency shutdown

An emergency shutdown of R-501 follows a trip of K-402 or K-401, a loop isolation, or a major leak or fire in the converter area.

1. Confirm the trip on the DCS: `FI-201` falls toward zero on a K-402 trip; `FIC-101.PV` falls on a makeup trip.
2. Set `TIC-301.MODE`, `TIC-302.MODE` and `TIC-303.MODE` to MAN at once. With no flow, the controllers would otherwise drive the quench valves fully open or fully closed on misleading temperatures. Hold the outputs at their last values.
3. If makeup gas is still flowing after a K-402 trip, stop it under the makeup gas SOP. Do not admit makeup gas to a converter that has no circulation.
4. For a leak or fire: raise the alarm and evacuate non-essential personnel. Isolate and depressurise only under the loop emergency depressurisation procedure, at the rate it specifies. Never admit air to R-501.
5. Monitor `TI-311`, `TI-312`, `TI-321`, `TI-322`, `TI-331` and `TI-332` continuously. In stagnant gas the catalyst holds its heat for a long time. Report any bed temperature that rises above its normal band.
6. Inform the shift supervisor. Do not restart until the cause of the trip is known and the supervisor authorises restart under section 3.

## 6. Abnormal situations

### 6.1 Loss of bed 1 activity from oxygenates in the makeup gas

**What the operator sees.** `AI-103` rises above 2.43 ppm. Within about an hour, the R-501 bed 1 temperatures `TI-311` and `TI-312` fall and the bed 1 temperature rise narrows. `TV-301.POS` closes as `TIC-301` holds the bed 1 inlet. Later, `TI-332` and `AI-301` fall, and `PI-201` and `PI-501` rise because conversion falls at constant makeup.

**Immediate actions.**
- Inform the front end at once so the source of CO, CO2 or H2O can be found.
- Keep `TIC-301`, `TIC-302` and `TIC-303` in AUTO. Do not make large setpoint increases to compensate.
- Watch `TV-301.POS`. If it is approaching fully closed, see 6.2.

**Recovery.** Activity recovers over several hours once the gas is clean. Leave the bed temperatures to return to baseline without operator action.

**Escalate.** Call the shift supervisor if `AI-103` stays high or if `PI-201` approaches the upper end of its normal band; the supervisor decides on makeup rate reduction.

### 6.2 Converter oscillation or approach to extinction

**What the operator sees.** The R-501 bed temperatures cycle with growing amplitude or fall progressively.
- `TV-301.POS` runs to fully closed and the bed 1 inlet `TIC-301.PV` still falls below `TIC-301.SP`.
- `TI-301` and `TI-401` fall together.
- `TI-312`, `TI-322` and `TI-332` fall in sequence, each a few minutes behind the one before.
- `AI-301` falls.

Typical causes are low activity (6.1), low loop pressure, a quench controller left in MAN, or too large a setpoint change.

**Immediate actions.**
- Confirm that all three TIC loops on R-501 are in AUTO.
- Do not make large moves on `TIC-301.SP`. The inverse response makes the outlet fall first, which strengthens the swing.
- If TV-301 is fully closed and temperatures keep falling, ask the recycle operator to reduce `SIC-201.SP` in small steps. Less circulation reduces the heat leaving the beds.
- Keep makeup gas clean and steady.

**Escalate.** Call the shift supervisor immediately. If bed 1 temperatures continue to fall after circulation is reduced, the supervisor decides whether to stop makeup and go to hot standby (5.1).

### 6.3 Quench valve not following demand

**What the operator sees.** On TV-301, TV-302 or TV-303, the position `TV-30x.POS` does not follow `TIC-30x.OP`: it is fixed, moves in jumps, or lags by more than a few seconds. The matching bed inlet temperature cycles around its setpoint or holds away from it.

**Immediate actions.**
- Set the affected controller to MAN with its output at the actual valve position.
- Trim the affected bed inlet with small manual moves while watching the bed temperatures.
- Watch the other two TIC loops on R-501. A fixed quench valve changes the flow through H-502 and disturbs the other beds.

**Escalate.** Call instrument maintenance to check the positioner and actuator, and inform the shift supervisor. If TV-301 is the faulty valve and cannot be moved, treat the situation as 6.2.

### 6.4 Faulty converter temperature or analyzer reading

**What the operator sees.** Three patterns are possible:
- **A single tag is wrong.** One R-501 temperature (for example `TI-321`) is flat or shows a single spike while the temperatures either side of it move. Alternatively, `AI-301` has not changed for much longer than its normal five-minute update.
- **A whole DCS node is lost.** All converter tags (`TI-300`, all bed temperatures, `TIC-30x`, `TV-30x.POS`, `AI-301`) go bad quality at the same time.
- **A controller PV is wrong.** A fault on `TIC-301.PV`, `TIC-302.PV` or `TIC-303.PV` drives the matching quench valve against the true temperature.

**Immediate actions.**
- If a TIC PV is suspect, set that controller to MAN at its current output. Use the middle and outlet temperatures of the same bed and of the bed upstream to judge the true conditions.
- On a node outage, hold all process moves on R-501, K-402 and the makeup gas unless they are essential for safety. Use the field indications and the tags on the other DCS nodes (`FI-201`, `PI-201`, `TI-401`, `TI-402`, `PI-501`) to monitor the loop.

**Escalate.** Call instrument maintenance and inform the shift supervisor. Return controllers to AUTO only after the measurement has been confirmed good.

### 6.5 Low conversion with rising loop pressure

**What the operator sees.** On R-501, `AI-301` is below 25.6 mol% and `TI-332` is low in its band. `PI-201` and `PI-501` creep upward at steady makeup flow. Check the likely causes:

| Indication | Likely cause |
|---|---|
| `AI-501` above 5.89 mol% | Inerts build-up |
| `AIC-502.PV` away from 3.40 mol/mol | Poor H2/N2 ratio |
| `TI-501` / `TI-404` high, `AI-503` above 13.8 mol% | Warm separator |

**Immediate actions.**
- Confirm `AIC-502` and `FIC-503` are in AUTO.
- Check the cooling water supply temperature `TI-405` and the water cooler H-583.
- Keep the R-501 quench loops in AUTO at their normal setpoints.

**Escalate.** Inform the shift supervisor when `PI-201` approaches the upper end of its normal band; the supervisor decides on purge or makeup rate changes.
