# Standard operating procedure: Heat recovery and cooling, Ammonia synthesis plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| SOP-HEAT-RECOVERY | C | 2025-08-20 | Demo Fertilizers, Technical Department | Operations, approved by Production Manager |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| C | 2025-08-20 | Periodic review and update |

## 1. Purpose and scope

This procedure covers start-up, normal operation, shutdown and abnormal situations for the Heat recovery and cooling unit of the Ammonia synthesis plant (AMM). The unit takes the hot effluent from the synthesis converter R-501, recovers its reaction heat, and cools it so that ammonia condenses in the product separator V-502.

The hot effluent passes through the following equipment in series:

| Order | Equipment | Duty | Cold-side / service fluid |
|---|---|---|---|
| 1 | H-502 Feed/effluent preheater | Cools converter effluent, preheats converter feed to bed 1 | Loop gas from E-503 to R-501 |
| 2 | H-501 Steam generator | Cools effluent, raises LP steam at about 144 degC | Boiler feed water / LP steam |
| 3 | E-503 Interchanger | Cools effluent, heats recycle gas from K-402 | Loop gas from K-402 |
| 4 | H-583 Water cooler (tube bundle) | Cools effluent and condenses ammonia before V-502 | Cooling water, 700 t/h design at 15.0 degC supply |

The unit has no control loops of its own. All its tags are indications. The heat balance is set by the converter (R-501, quench loops `TIC-301`, `TIC-302`, `TIC-303`), the recycle compressor K-402 (`SIC-201`) and the cooling water system.

This procedure applies to panel operators, field operators and shift supervisors. It does not replace the converter, compressor, separator or steam system procedures. Read it together with them.

## 2. Safety and prerequisites

### 2.1 Hazards specific to the heat recovery and cooling unit

- **High-pressure hydrogen, nitrogen and ammonia.** The gas side of H-502, H-501, E-503 and H-583 operates at loop pressure, around 200 barg (`PI-201` baseline 207.1 barg, `PI-501` baseline 198.2 barg). A leak releases a flammable, toxic jet. Hydrogen flames are almost invisible in daylight.
- **High temperature.** The H-502 hot-side inlet is at converter outlet temperature, about 450 degC (`TI-332` baseline 451.6 degC). The H-502 and H-501 piping, flanges and shells can cause severe burns. Flange leaks can appear during temperature transients.
- **Hydrogen and nitriding service.** The hot-gas sections of H-502 and H-501 are exposed to hydrogen and ammonia at high temperature. Avoid rapid heating or cooling, and respect the heating and cooling rates in the equipment data sheets.
- **Steam and hot water.** H-501 raises LP steam. Low water on the steam side, with hot gas still flowing, can overheat and damage the tubes. Admitting cold feed water to a dry, hot H-501 can cause thermal shock.
- **Gas leak into cooling water.** A tube leak in the H-583 tube bundle forces high-pressure loop gas and ammonia into the cooling water, because the gas side is at much higher pressure than the water side. This can carry ammonia and hydrogen to the cooling tower and over-pressurise the cooling water return piping.
- **Liquid ammonia.** Ammonia condenses in H-583 and its outlet line to V-502. Draining or opening these lines releases toxic liquid and vapour.

### 2.2 Permits and PPE

- Any intrusive work on the unit requires a permit to work with positive isolation from the loop. Isolation must cover the gas side, cooling water side and steam/BFW side as applicable, with a line-break permit. Hot work and confined space entry need separate permits.
- Minimum PPE in the unit area: flame-resistant clothing, safety helmet, safety glasses, gloves, safety footwear, hearing protection, a personal NH3/H2 gas monitor and an ammonia escape respirator.
- For line breaks, sampling or draining on the gas or ammonia side, add a chemical suit and face shield or full-face respirator according to the site ammonia handling rules.
- Wear heat-resistant gloves near H-502 and H-501.

### 2.3 Interlocks and systems that must be healthy

- All loop trips and interlocks protecting R-501, K-402 and the steam generator H-501 must be in service and not bypassed, as listed in the site interlock register. Bypasses require shift supervisor authorisation and a recorded bypass permit.
- The H-501 steam-side protection must be proven: steam drum level, low-level protection and safety valves.
- Safety relief valves on the gas, steam and cooling water sides must be in service with their isolation valves locked open.
- All temperature transmitters of the unit must show good quality and read plausibly: `TI-301`, `TI-401`, `TI-402`, `TI-403`, `TI-404`, `TI-405`, `TI-406`, and the flow transmitter `FI-401`.
  - `TI-401` to `TI-406` and `FI-401` are on DCS node NODE-B.
  - `TI-301` is on NODE-A.

### 2.4 Conditions in neighbouring units

- **Cooling water.** The cooling water system is running, with supply at or near the design temperature. Expect `TI-405` near 14.1 degC (band 13.1 to 15.8 degC).
- **Steam system.** Boiler feed water is available to H-501, and the LP steam header can accept steam (or the start-up vent route is available).
- **Recycle compression.** K-402 is ready to start, or is running, according to its own procedure.
- **Separator.** V-502 is ready to receive liquid, with `LIC-501` able to operate.
- **Converter.** R-501 is following the converter start-up or shutdown procedure. The heat load on this unit follows the converter exactly.

## 3. Start-up procedure

These steps assume the loop is depressurised or at standby pressure, with all equipment of the unit mechanically complete and isolations removed.

1. **Walk-down.** Field operator walks down H-502, H-501, E-503 and H-583. Confirm:
   - drains and vents are closed and plugged;
   - spectacle blinds are in the operating position;
   - relief valve isolations are locked open;
   - no permits remain open on the unit.
2. **DCS check.** Panel operator confirms that `TI-301`, `TI-401`, `TI-402`, `TI-403`, `TI-404`, `TI-405`, `TI-406` and `FI-401` are of good quality.
   - With no flow, temperatures should be close to ambient, or to the residual temperature of the equipment.
   - `FI-401` should read near zero.
3. **Line up cooling water to H-583.** Open the cooling water outlet valve fully first, then the inlet valve slowly. Vent air from the water-side high points.
   - Expected response: `TI-405` reads the supply temperature (normally 13.1 to 15.8 degC). `TI-406` falls to close to `TI-405`, because there is no heat load yet.
4. **HOLD POINT 1: cooling water established.** Do not admit gas to the loop until:
   - cooling water flow through H-583 is confirmed in the field;
   - `TI-406` is within a few degrees of `TI-405`.
5. **Prepare H-501 steam side.** Fill the steam generator H-501 with boiler feed water to normal working level, according to the steam system procedure. Line up the steam outlet to the start-up vent, or to the LP steam header as instructed. Confirm the level protection is in service.
6. **Pressurise and circulate.** The loop is pressurised with makeup gas (K-401, `FIC-101`), and K-402 is started according to the recycle compressor procedure. Gas now flows through E-503 and H-502 (cold side) to R-501, and back through the hot side of the unit.
   - Expected response: temperatures in the unit move together and settle near the gas temperature. `TI-404` follows `TI-405` closely.
7. **Monitor converter heat-up.** As R-501 is heated according to the converter start-up procedure, watch the hot-side temperatures follow the converter outlet `TI-332` in sequence: `TI-401`, then `TI-402`, then `TI-403`.
   - Keep heating rates within the equipment data sheet limits. If any hot-side temperature rises faster than allowed, ask the converter panel operator to slow the heat-up.
   - Check H-502 and H-501 flanges in the field for leaks as they pass through the heat-up range.
8. **HOLD POINT 2: before reaction light-off.** Confirm that:
   - the H-501 steam-side level is stable and in its normal range;
   - the steam outlet route is open;
   - cooling water to H-583 remains established.

   Report to the shift supervisor before the converter is brought to reaction conditions.
9. **Light-off and steam raising.** As the reaction starts in R-501, `TI-332` and `TI-401` rise and H-501 begins to raise steam.
   - Expected response: `FI-401` rises from zero as `TI-402` rises.
   - When steam quality and pressure are acceptable under the steam system procedure, transfer H-501 steam from the start-up vent to the LP steam header slowly.
10. **Watch the H-502 positive feedback.** As `TI-401` rises, the preheated feed `TI-301` also rises. This raises the bed 1 inlet temperature, which is held by `TIC-301` opening TV-301.
    - Confirm that `TIC-301` is in AUTO (`TIC-301.MODE` = 1) and that `TIC-301.PV` follows `TIC-301.SP` (306.0 degC).
    - Confirm that `TV-301.POS` moves toward its normal band (42.7 to 78.7 %).
    - If `TI-301` rises while `TV-301.POS` is approaching fully open, stop raising load and inform the shift supervisor.
11. **Condensation starts.** As ammonia is produced, the cooler duty rises because of the latent heat of condensing ammonia.
    - Expected response: `TI-406` rises well above `TI-405` (baseline difference about 67 K). `TI-404` settles near 27.2 degC.
    - Confirm with the separator operator that the `LIC-501` level control is taking the liquid.
12. **Raise load.** Load is raised by the makeup and converter operators. Confirm at each load step that:
    - `FI-401` and `TI-402` rise together;
    - `TI-403` stays below about 120 degC;
    - `TI-404` does not rise faster than the load.
13. **HOLD POINT 3: steady state.** At full rate (`FIC-101.PV` near 71.0 t/h, `SIC-201.PV` near 10,000 rpm), confirm that every tag in the Section 4 checklist is within its normal band. Record the values as the start-up reference, then hand over to normal operation.

## 4. Normal operations checklist

Complete once per shift. Record the value read and initial each line. For items outside the normal range, record the action taken and inform the shift supervisor.

| # | Item | Tag | Normal value (range) | Action if outside |
|---|---|---|---|---|
| 1 | H-502 cold outlet (preheated converter feed) | `TI-301` | 355.7 degC (334.8 to 383.7) | Check `TIC-301.PV` is at SP and `TV-301.POS` is within 42.7 to 78.7 %. If low with `TV-301.POS` near closed, or high with `TV-301.POS` near fully open, inform supervisor (see 6.3). |
| 2 | H-502 hot outlet | `TI-401` | 398.4 degC (392.7 to 406.1) | Compare with converter outlet `TI-332` (451.6 degC). If both moved together, the cause is in the converter (see 6.3). If `TI-401` moved alone, suspect H-502 performance or the instrument. |
| 3 | H-501 gas outlet | `TI-402` | 299.1 degC (296.0 to 303.8) | If high with `FI-401` low, check the H-501 steam side and LP header pressure (see 6.2). |
| 4 | LP steam from H-501 | `FI-401` | 61.9 t/h (60.9 to 62.9) | If low, check H-501 steam-side level, BFW supply and header conditions. If high, check for a converter disturbance. Inform the steam system operator. |
| 5 | E-503 hot outlet | `TI-403` | 114.4 degC (112.9 to 116.5) | If high, check `TI-402` and the converter feed flow `FI-201` (412.0 t/h). A rise in `TI-403` raises the load on H-583. |
| 6 | H-583 gas outlet | `TI-404` | 27.2 degC (26.2 to 28.9) | If high, check `TI-405` and `TI-406` and the cooling water flow (see 6.1). Inform the separator operator. |
| 7 | Cooling water supply | `TI-405` | 14.1 degC (13.1 to 15.8) | If high, contact the cooling water / utilities operator and expect `TI-404` to rise. |
| 8 | Cooling water return | `TI-406` | 81.4 degC (80.1 to 82.8) | If high, suspect low cooling water flow. If low with `TI-404` high, suspect fouling of the H-583 tube bundle (see 6.1). |
| 9 | H-583 cooling water rise (cross-check) | `TI-406` minus `TI-405` | about 67 K (from baseline medians) | A falling difference with rising `TI-404` indicates loss of heat transfer. A rising difference indicates low water flow. |
| 10 | H-502 hot-side drop (cross-check) | `TI-332` minus `TI-401` | about 53 K (from baseline medians) | A gradual fall at constant load indicates loss of H-502 performance. Report to the process engineer. |
| 11 | Field check of H-502 and H-501 | (field) | No leaks, no abnormal noise or vibration, insulation intact | Report gas or steam leaks immediately (see 5.2 if significant). |
| 12 | Field check of H-583 cooling water return | (field) | No gas bubbles, no ammonia odour at return or cooling tower | Suspected tube leak: see 6.4. |
| 13 | Instrument health | All unit tags | Good quality, values changing normally | A value that is flat for a long time with good quality may be stuck. Compare with neighbouring tags (see 6.5). |

## 5. Shutdown procedure

### 5.1 Normal shutdown

The heat recovery unit shuts down with the loop. The converter and compressor procedures lead. This unit follows the falling heat load.

1. Inform the steam system and cooling water operators that the loop is being shut down, and that LP steam from H-501 will fall to zero.
2. As the makeup and converter load is reduced, confirm that the unit temperatures fall in sequence: `TI-401`, then `TI-402`, then `TI-403`, then `TI-404`. Confirm that `FI-401` falls with `TI-402`.
   - Check that the cooling rates stay within the equipment data sheet limits.
   - Ask the converter operator to slow the load reduction if H-502 or H-501 cools too fast.
3. As `FI-401` approaches the minimum steam rate acceptable to the LP header, transfer H-501 steam to the start-up vent according to the steam system procedure. Maintain the H-501 water level throughout. Never let H-501 run with low water while hot gas still flows through it.
4. Keep cooling water flowing through H-583 for the whole shutdown.
   - Expected response: `TI-406` falls toward `TI-405` as condensation stops.
   - Confirm with the separator operator that V-502 level is under control.
5. When K-402 is stopped and the converter has cooled, according to their own procedures:
   - isolate the H-501 steam outlet;
   - keep H-501 filled, or drain and preserve it as instructed for the planned outage length.
6. Keep cooling water on H-583 until `TI-404` is close to `TI-405` and the loop is depressurised or held at standby pressure. Isolate the cooling water only if maintenance or an extended shutdown requires it.
7. For maintenance, depressurise, purge and isolate the gas side according to the loop depressurisation procedure. Positively isolate each item before issuing permits. Record the final readings of all unit tags in the shift log.

### 5.2 Emergency shutdown

Emergency shutdown of this unit follows a loop trip (converter, K-402 or makeup trip), or a major leak in the unit.

1. **On a loop trip:** confirm on the DCS that K-402 has stopped (`SIC-201.PV` falling) and that the heat load has collapsed.
   - Expected response: `FI-401` falls quickly. `TI-401` and `TI-402` begin to fall slowly, because metal and catalyst heat is still being released.
2. **Protect H-501.** Keep boiler feed water to H-501 and maintain steam-side level. Divert steam to the start-up vent if the LP header cannot accept it.
   - Do not allow H-501 to boil dry.
   - If the level has been lost, do not admit cold feed water to a hot dry unit. Inform the shift supervisor and follow the steam system procedure.
3. **Keep cooling water on H-583.** Do not isolate cooling water after a trip. Residual hot gas and ammonia vapour must still be cooled.
4. **Major gas or ammonia leak in the unit:**
   - raise the alarm and initiate the loop emergency depressurisation according to the site emergency procedure;
   - evacuate the area upwind;
   - do not attempt to isolate a burning or large hydrogen or ammonia leak at the source unless it is safe and authorised by the shift supervisor;
   - account for all personnel.
5. **Major cooling water side leak or gas in cooling water:** follow 6.4.
6. Once the loop is safe and depressurised:
   - record the tag history around the trip;
   - inspect H-502 and H-501 flanges for leaks caused by the rapid temperature change before any restart;
   - restart according to Section 3, with all hold points.

## 6. Abnormal situations

### 6.1 Loss of cooling in H-583 (high cooling water temperature, low cooling water flow or fouling)

**What the operator sees:**
- `TI-404` rises above 28.9 degC.
- Separator temperature `TI-501` rises above its band (39.5 to 42.2 degC).
- Loop NH3 `AI-503` rises and separator pressure `PI-501` drifts up. Liquid product `FI-502` falls.

**Diagnosis from the H-583 temperatures:**

| Pattern | Likely cause |
|---|---|
| `TI-405` high | Warm cooling water supply |
| `TI-405` normal, `TI-406` high | Low cooling water flow through H-583 |
| `TI-405` normal, `TI-406` low, `TI-404` high | Fouling of the H-583 tube bundle (loss of heat transfer) |

**Immediate actions:**
1. Field operator checks that the H-583 cooling water valves are fully open, the water side is vented, and the cooling water supply pressure is available.
2. Contact the utilities operator about the supply temperature or flow.
3. Inform the separator and converter operators. A warmer separator recycles more ammonia, which lowers conversion and raises loop pressure.

**Escalate:** call the shift supervisor if:
- `TI-404` continues to rise; or
- `PI-501` moves above its normal band (193.6 to 204.6 barg).

The supervisor decides on load reduction (`FIC-101.SP`). Call maintenance if fouling is suspected, so that cleaning can be planned.

### 6.2 Steam generator H-501 upset

**What the operator sees:**
- `FI-401` falls below 60.9 t/h while `TI-401` is normal.
- `TI-402` rises above 303.8 degC, followed by `TI-403` and then `TI-404`.
- An unexplained rise in `FI-401` with falling `TI-402` can indicate steam-side level or header pressure disturbances.

**Immediate actions:**
1. Check the H-501 steam-side level, BFW supply and LP header pressure with the steam system operator.
2. Restore BFW supply. If the LP header cannot accept steam, vent steam according to the steam system procedure rather than allowing pressure to rise.
3. Watch `TI-403` and `TI-404`. The extra heat left in the gas must be removed by E-503 and H-583.

**Escalate:**
- Call the shift supervisor immediately if the H-501 water level cannot be maintained. A dry steam generator with hot gas flowing requires a loop load reduction or trip.
- Call maintenance for suspected tube leaks. Signs include loss of water inventory with no visible external leak, or a change in loop gas analysis.

### 6.3 Converter heat release disturbance seen in H-502 (falling activity, oscillation)

**What the operator sees:**
- `TI-332`, `TI-401`, `TI-402` and `FI-401` all fall together. `TI-301` falls.
- TV-301 closes to hold `TIC-301.PV`, so `TV-301.POS` moves toward the bottom of its band.
- Causes include catalyst poisoning (makeup oxygenates `AI-103` above 2.43 ppm), a poor H2/N2 ratio (`AIC-502.PV` outside 3.28 to 3.56 mol/mol) or high inerts (`AI-501` above 5.89 mol%).
- Through the H-502 feedback, the converter may oscillate. `TI-301`, `TI-401` and the bed temperatures then cycle with a period of several minutes.

**Immediate actions:**
1. Confirm that `TIC-301`, `TIC-302` and `TIC-303` are in AUTO and at setpoint.
2. Inform the converter operator. Do not change quench valves from this unit.
3. Check `AI-103`, `AIC-502.PV` and `AI-501` with the makeup and separator operators.

**Escalate:** call the shift supervisor immediately if:
- `TV-301.POS` approaches fully closed and `TIC-301.PV` still falls below `TIC-301.SP` (the converter is losing heat and may extinguish); or
- cycling in `TI-301` and `TI-401` grows.

### 6.4 Tube leak in H-583 (gas into cooling water)

**What the operator sees:**
- Gas bubbles or ammonia odour at the H-583 cooling water return or at the cooling tower.
- Ammonia alarms near the cooling tower.
- Possibly unsteady `TI-406`, and an unexplained loss of loop inventory (makeup demand rising for the same `PI-501`).

**Immediate actions:**
1. Raise the alarm and keep personnel away from the cooling water return and the cooling tower area. Use the ammonia escape respirator if needed.
2. Inform the shift supervisor and the utilities operator at once.
3. Do not isolate cooling water while H-583 carries hot gas, unless the supervisor orders it as part of a loop shutdown.

**Escalate:** the shift supervisor decides on loop shutdown according to 5.1 or 5.2 and protection of the cooling water system. Maintenance is called to locate and plug the leaking tubes once the unit is isolated.

### 6.5 Instrument faults and DCS node outage

**What the operator sees:**
- **NODE-B outage:** `TI-401` to `TI-406` and `FI-401` all go bad quality together, and the unit loses most of its indications. `TI-301` (NODE-A) stays available.
- **Stuck reading:** a tag repeats one value with good quality while related tags move.
- **Spike:** a single-sample jump that returns at once.

**Immediate actions:**
1. During a NODE-B outage, make no load changes. Send the field operator to check the cooling water, the H-501 steam-side level and local indications. Monitor the unit through `TI-301`, `TI-332` and `TIC-301.PV` on NODE-A. Inform the shift supervisor and the instrument technician.
2. For a suspected stuck reading, check the tag against its neighbours:
   - `TI-402` against `FI-401`;
   - `TI-404` against `TI-501` and `TI-406`.

   Treat the tag as failed if it does not respond to changes seen on both sides. Raise a maintenance request for the instrument technician.
3. Ignore isolated single-sample spikes, but record them if they repeat.
