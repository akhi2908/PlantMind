# Vessel operation and maintenance manual, Urea plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| MAN-VESSEL | A | 2024-03-15 | Demo Fertilizers, Technical Department | OEM documentation, reviewed by Reliability Engineering |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| A | 2024-03-15 | First issue |

## 1. Scope and description

This manual covers the three vessels of the Urea plant (UREA) in equipment class VE:

| Item | Service | Unit | Criticality |
|---|---|---|---|
| D-401 | HP condenser LP steam drum | hp_synthesis | Medium |
| T-501 | Carbamate tank | lp_recirculation | Medium |
| T-601 | Urea solution tank | evaporation | Medium |

All three are static pressure-retaining or liquid-holding equipment. None of them has rotating parts, but each one sets a boundary condition for the equipment around it. D-401 sets the cold-side temperature of the HP carbamate condenser E-202. T-501 is the suction buffer for the carbamate recycle pump LV-501. T-601 is the buffer between the LP section and the vacuum evaporator E-701.

### 1.1 D-401 HP condenser LP steam drum

D-401 is the steam drum on the cooling side of the HP carbamate condenser E-202. In E-202 the stripper gas from the HP stripper E-201, the fresh NH3 from FV-102 and the carbamate recycle form carbamate. The heat of formation, 117 kJ per mol, boils water on the cold side, and D-401 separates the steam. The LP steam leaves D-401 through the export valve PV-401 to the site LP steam system. Its flow is measured on `FI-401`.

The pressure in D-401 sets its saturation temperature, and that temperature sets the driving force for condensation in E-202. The process design gives the relationship:

- condensed carbamate is proportional to UA × (T_cond − T_drum)
- T_drum is the saturation temperature at the D-401 pressure, about 146 degC at the design drum pressure of 4.5 bar a

The synthesis pressure controller PIC-201 therefore controls the synthesis loop by acting on PV-401, the D-401 steam export valve. Opening PV-401 lowers the pressure and temperature in D-401. More carbamate then condenses in E-202 and synthesis pressure falls. D-401 is the final heat sink of the HP synthesis loop.

Typical construction for this service:

- A carbon steel horizontal or vertical pressure vessel designed to the pressure vessel code for steam service.
- Natural-circulation downcomer and riser connections to the shell side of E-202.
- Steam separation internals: baffles, cyclones or a demister pad at the steam outlet.
- A boiler feed water distribution pipe.
- Continuous and intermittent blowdown connections and a chemical dosing connection.
- Spring-loaded safety valves on the steam space.
- Drum level instruments, gauge glasses and level protection. These are not part of the tag list in this manual.
- External insulation.

### 1.2 T-501 Carbamate tank

T-501 collects the carbamate solution from the LP decomposer and carbamate condenser E-501. In E-501 the stripper bottoms are let down through LV-301 to about 4 bar. The remaining carbamate decomposes there, and the gas is condensed with process water from FV-502 (`FIC-502`). The resulting carbamate solution runs to T-501.

The variable-speed carbamate recycle pump LV-501 takes suction from T-501 and returns the solution to the HP section through the HP scrubber to E-202. The recycle flow is measured on `FI-501`. LIC-501 holds the level in T-501 by setting the speed of LV-501.

Typical construction for this service:

- An austenitic stainless steel vessel in urea grade, because carbamate solution is highly corrosive to carbon steel and to stainless steel that has lost its passive layer.
- A vent connection to the LP absorption system.
- Steam tracing or a jacket, with insulation, to keep the solution above its crystallisation temperature.
- An LP-section relief device.
- A pump suction nozzle with a vortex breaker.
- A level transmitter with purged or heated process connections.
- Drain and flushing connections for process water or steam condensate.

### 1.3 T-601 Urea solution tank

T-601 receives the urea solution (urea and water) from E-501 after the carbamate has been decomposed. It buffers the solution ahead of the vacuum evaporator E-701. The evaporator feed valve LV-601 takes flow from T-601 under level control by LIC-601. The feed to E-701 is measured on `FI-601`.

Because T-601 decouples the LP section from evaporation, short upsets in E-701 do not travel back into the LP recirculation, and the reverse also holds.

Typical construction for this service:

- A stainless steel vessel, insulated and steam-traced against crystallisation.
- A vent to the LP absorption or scrubbing system.
- Overflow and drain connections.
- A level transmitter on heated connections.
- Manholes for internal inspection.

## 2. Instrumentation and protection

### 2.1 Tags on the vessels

| Tag | Item | Measures | Normal value (commissioning baseline) |
|---|---|---|---|
| `PI-401` | D-401 | Condenser steam drum pressure | 3.49 barg (3.47 to 3.51) |
| `TI-401` | D-401 | Condenser steam drum temperature | 146.0 degC (145.8 to 146.2) |
| `FI-401` | D-401 | LP steam export from D-401 | 104.5 t/h (101.7 to 107.3) |
| `LIC-501.PV` | T-501 | Carbamate tank level | 50.0 % (49.5 to 50.5) |
| `LIC-501.SP` | T-501 | Carbamate tank level setpoint | 50.0 % |
| `LIC-501.OP` | T-501 | Speed demand to carbamate pump LV-501 | Not given; trend for reference |
| `LIC-501.MODE` | T-501 | LIC-501 mode (0 MAN, 1 AUTO) | 1 (AUTO) in normal operation |
| `LIC-601.PV` | T-601 | Urea solution tank level | 50.0 % (49.6 to 50.4) |
| `FI-601` | T-601 | Urea solution from T-601 to E-701 | 140.0 t/h (136.3 to 143.5) |

### 2.2 Related tags used with the vessels

| Tag | Relevance | Normal value |
|---|---|---|
| `PIC-201.PV` | Synthesis pressure, controlled through the D-401 export valve | 139.0 barg (138.7 to 139.3) |
| `PIC-201.OP`, `PV-401.POS` | Demand and position of PV-401, the D-401 steam export valve | 50.0 % (49.1 to 50.9) |
| `TI-200` | E-202 outlet, which is the reactor inlet temperature | 165.5 degC (165.3 to 165.8) |
| `FI-301` | Stripper bottoms to E-501, the main inflow to T-501 and T-601 | 156.0 t/h (151.9 to 160.5) |
| `FIC-502.PV` | Process water to E-501 | 20.6 t/h (20.1 to 21.1) |
| `FI-501` | Carbamate recycle by LV-501 from T-501 | 36.3 t/h (34.6 to 38.0) |
| `LIC-601.SP`, `LIC-601.OP`, `LIC-601.MODE` | T-601 level loop, acting on LV-601 | SP 50.0 % |
| `FI-702`, `AI-701` | Melt from E-701 | 92.1 t/h; 99.7 wt% |

### 2.3 Control loops acting on the vessels

| Loop | Measured | Final element | Action | Kc (% per %) | Ti (s) | SP |
|---|---|---|---|---|---|---|
| LIC-501 | T-501 level | LV-501 pump speed | Direct | 2.0 | 900 | 50.0 % |
| LIC-601 | T-601 level | LV-601 valve | Direct | 2.0 | 900 | 50.0 % |
| PIC-201 | Synthesis pressure | PV-401 on D-401 | Direct | 2.0 | 120 | 139.0 barg |

"Direct" action means a rising level increases pump speed or valve opening.

Both level loops are tuned slowly, with an integral time of 900 s. They act as averaging level controls, so the tanks absorb flow disturbances rather than pass them on. Expect T-501 and T-601 levels to move several percent during load changes and then return slowly to setpoint. This is the intended behaviour.

D-401 pressure has no controller of its own. It is the result of the PIC-201 action on PV-401 and of the conditions in the LP steam system downstream.

### 2.4 Alarms and protection typical for this service

This reference gives no alarm or trip limits. Use the limits held in the DCS alarm database and in the safeguarding documentation.

**D-401**
- High and low drum pressure alarms on `PI-401`.
- Low and low-low drum level protection. Loss of level on the cold side of E-202 removes the heat sink of the synthesis loop and exposes the condenser tubes.
- High drum level alarm, to protect against water carry-over into the LP steam system.
- Safety valves on the steam space, set at or below the design pressure of D-401.
- Boiler water and steam quality monitoring by sampling, including a check for process ammonia from an E-202 tube leak.

**T-501**
- High and low level alarms on `LIC-501.PV`.
- A low-low level interlock that stops LV-501 to protect the pump against dry running and cavitation.
- A high-level alarm to warn of liquid carry-over into the vent system.
- A relief device on the vessel.
- Low temperature alarms on the tracing, where fitted, as crystallisation protection.

**T-601**
- High and low level alarms on `LIC-601.PV`.
- Low-low level protection of the evaporator feed. LV-601 closes, or the evaporator feed is stopped, so that E-701 does not run dry under steam.
- High-level or overflow protection.
- Tracing temperature monitoring.

## 3. Normal operation

### 3.1 D-401: what to watch

At normal load D-401 runs at about 3.49 barg (`PI-401`) and 146.0 degC (`TI-401`), and exports about 104.5 t/h of LP steam (`FI-401`). PV-401 sits near 50 % (`PV-401.POS`).

Watch the following on every round and on the DCS trends:

- **Pressure and temperature agree.** D-401 contains saturated steam and water, so `PI-401` and `TI-401` move together. The commissioning pair of 3.49 barg and 146.0 degC is the reference. A change in the relationship between them means an instrument fault or non-condensable gas in the steam space. It is not a process change.
- **The position of PV-401.** PIC-201 moves PV-401 to keep synthesis pressure at 139.0 barg.
  - If PV-401 drifts steadily open while load is unchanged, E-202 is transferring less heat (for example from fouling on the water side or a low circulation rate). The loop is compensating with a colder D-401.
  - If PV-401 reaches fully open, PIC-201 has no more control range. Synthesis pressure then rises, more gas condenses in the reactor R-201, and the bottom temperature `TI-201` rises above its normal 187.3 degC.
- **Steam export against load.** `FI-401` follows the heat released in E-202. For an unchanged CO2 feed (`FI-101` 67.3 t/h), `FI-401` should stay in its normal band. A fall in `FI-401` at constant load, together with rising synthesis pressure, means less condensation in E-202.
- **Drum level and water chemistry.** Watch these by local gauge and laboratory sampling, according to the water treatment programme.

The LP steam header pressure downstream of PV-401 directly affects D-401. A high header pressure reduces the flow PV-401 can pass. PIC-201 then opens PV-401 further, and the margin to fully open shrinks.

### 3.2 T-501: what to watch

T-501 level runs at 50.0 % in AUTO, with LV-501 delivering about 36.3 t/h (`FI-501`).

- **Recycle and stripper performance.** The recycle flow reflects how much carbamate leaves the HP stripper E-201 undecomposed. Stripper steam (`FIC-301`) is a fixed flow and is not ratioed to load. A higher plant load therefore means more carbamate in the stripper bottoms, a larger recycle on `FI-501` and a higher `LIC-501.OP`.
- **Pump margin.** Compare `LIC-501.OP` with the pump's normal operating point. A sustained increase in `LIC-501.OP` with no increase in `FI-501` points to pump wear or a suction restriction on LV-501, not to a vessel fault.
- **Process water.** `FIC-502` at about 20.6 t/h sets how much water condenses the carbamate. Too little water gives a concentrated solution that can crystallise in T-501 and its lines. Too much water carries water back to the synthesis, raising the H/C ratio and lowering conversion in R-201.
- **Tracing and temperature.** Confirm locally that the tracing on T-501, its suction line and the level instrument connections is in service.

### 3.3 T-601: what to watch

T-601 level runs at 50.0 % (`LIC-601.PV`), feeding about 140.0 t/h (`FI-601`) to E-701.

- **LP section balance.** Check the mass balance around E-501. Stripper bottoms plus process water (`FI-301` 156.0 t/h + `FIC-502.PV` 20.6 t/h, about 176.6 t/h) should equal carbamate recycle plus urea solution (`FI-501` 36.3 t/h + `FI-601` 140.0 t/h, about 176.3 t/h) when both tank levels are steady. A persistent gap of more than a few t/h with steady levels points to a flow measurement error.
- **Downstream effect.** The evaporator responds to the composition and flow of the feed from T-601. A change in `FI-601` at constant `FI-702` (92.1 t/h) means more water is arriving. E-701 then needs more LP steam (`FI-701` 49.3 t/h) to hold `TIC-701` at 140.0 degC and the melt at 99.7 wt% (`AI-701`).

### 3.4 Interaction with the loop

| Disturbance | D-401 | T-501 | T-601 |
|---|---|---|---|
| CO2 load increase (`FI-101` up) | More heat in E-202. `FI-401` rises; PIC-201 opens PV-401 | More recycle. Level rises; `LIC-501.OP` and `FI-501` rise | More solution. Level rises; `FI-601` rises |
| Stripper steam reduced (`FIC-301` down) | Less stripper gas, more carbamate in bottoms | Larger recycle | Composition changes; more carbamate reaches E-501 |
| LP header pressure rises | `PI-401` and `TI-401` rise; PV-401 opens further | Not affected | Not affected |
| E-701 upset | Not affected | Not affected | Level moves; LIC-601 absorbs the change |

### 3.5 Start-up notes specific to the vessels

**D-401**
1. Fill D-401 with conditioned boiler feed water to the normal start-up level before E-202 receives any process gas.
2. Warm up and vent non-condensables from the steam space.
3. Keep PIC-201 in MAN with PV-401 open enough to hold D-401 pressure below normal while the synthesis loop is pressurised.
4. Transfer PIC-201 to AUTO once synthesis pressure is near 139.0 barg and the `PI-401`/`TI-401` pair has settled near 3.49 barg and 146.0 degC.

**T-501**
1. Confirm the tracing is in service and the vessel and lines are warm.
2. Flush the suction line of LV-501 with process water.
3. Start LV-501 only once T-501 level is clearly above the low alarm.
4. Hold LIC-501 in MAN at a low speed until the LP section is stable, then transfer to AUTO with the setpoint at 50.0 %.

**T-601**
1. Confirm the tracing is in service.
2. Build level in T-601 before opening LV-601.
3. Transfer LIC-601 to AUTO only once E-701 has vacuum (`PIC-701` in AUTO) and steam is available.

### 3.6 Shutdown notes specific to the vessels

**D-401**
- During a synthesis block-in, keep D-401 level and pressure under control. D-401 is the heat sink for the inventory remaining in E-202.
- Do not depressurise D-401 quickly while E-202 contains carbamate. A fast drop in cold-side temperature can crystallise carbamate in the tubes.

**T-501**
- After the HP section is stopped, displace the carbamate from T-501, LV-501 and the recycle line with process water or steam condensate.
- Do not leave a stagnant carbamate solution in T-501. It crystallises when cold, and it attacks stainless steel when the passive layer is lost.

**T-601**
- Either drain T-601 or keep it heated with tracing in service.
- Flush LV-601 and the evaporator feed line.

## 4. Maintenance

### 4.1 Preventive maintenance intervals

| Task | Interval |
|---|---|
| Level instrument cross-check (gauge glass against transmitter) | Weekly |
| Demister differential pressure review | Monthly |
| Internal visual inspection | 4 years, at turnaround |

### 4.2 Inspection methods and condition monitoring

**D-401 HP condenser LP steam drum**
- **Statutory internal and external inspection** as a pressure vessel, by the site's authorised inspector.
- **Internal visual inspection:**
  - Check the shell, heads and nozzles for scale, deposits and oxygen pitting.
  - Check the steam separators and demister pad for damage or displacement, and the feed water distributor for erosion or blocked holes.
  - Check that blowdown connections are clear.
- **Wall thickness** by ultrasonic measurement at fixed monitoring points, including the downcomer and riser nozzles.
- **Wet fluorescent magnetic particle testing** of welds where the inspection plan calls for it.
- **Safety valve testing and overhaul** per the relief device programme.
- **Condition monitoring in operation:**
  - Trend the relationship between `PI-401` and `TI-401`.
  - Track `PV-401.POS` against load as an indicator of E-202 heat transfer.
  - Track `FI-401` against CO2 load.
  - Review the laboratory boiler water and steam chemistry results, including conductivity, pH and ammonia.
  - Treat a rising ammonia or pH value in the D-401 water as a possible E-202 tube leak (see 5.5).

**T-501 Carbamate tank**
- **Internal visual inspection** for:
  - corrosion at the liquid line, weld seams and heat-affected zones;
  - signs of active corrosion (dull grey surface, grain attack);
  - crystalline deposits.
- **Wall thickness** by ultrasonic measurement at the bottom, liquid line and pump suction nozzle.
- **Dye penetrant testing** of welds and nozzle connections for stress corrosion cracking.
- **External checks:** confirm the tracing condition, insulation integrity and vent line freedom.
- **Condition monitoring in operation:**
  - Trend `LIC-501.OP` against `FI-501` to separate vessel and level instrument faults from pump faults.
  - Confirm the T-501 level on the local gauge against `LIC-501.PV` once per shift.

**T-601 Urea solution tank**
- **Internal visual inspection** for:
  - deposits and crystals at the liquid line;
  - corrosion at the vapour space and vent nozzle;
  - the condition of the inlet distributor and the outlet nozzle.
- **External checks:** confirm the tracing and insulation condition.
- **Condition monitoring in operation:**
  - Compare `LIC-601.PV` with the local gauge.
  - Check the E-501 mass balance (section 3.3).

### 4.3 Isolation and safety precautions

**General**
- Work under the permit-to-work system.
- Isolate by positive isolation (spades or blinds), not by control valves.
- Gas test before entry, and complete a confined space entry permit for any internal work.

**D-401**
1. Isolate the steam export downstream of PV-401, the boiler feed water supply, the blowdown and the dosing lines.
2. Depressurise D-401 and vent it to atmosphere through the drum vents.
3. Allow D-401 to cool before draining.
4. Treat D-401 water as potentially contaminated with ammonia if an E-202 tube leak is suspected. In that case gas test for ammonia before opening.
5. Do not isolate or drain D-401 while E-202 contains process fluid.

**T-501**
1. Displace and flush T-501, LV-501 and the lines with process water or steam condensate until the drained water is free of ammonia.
2. Isolate the vent connection to the LP absorption system.
3. Ammonia and CO2 can be released from residual carbamate and crystals during opening. Use breathing protection appropriate to the gas test result, and chemical protective clothing.
4. Isolate LV-501 electrically before work on the T-501 suction connection.

**T-601**
1. Drain and flush T-601 with condensate.
2. Isolate LV-601 and the inlet from E-501.
3. Ammonia can be released from residual solution. Gas test before entry.

**All vessels**
- Remove steam tracing from service and allow surfaces to cool before contact.

### 4.4 Acceptance criteria after work

**D-401**
- Pressure test after any pressure-part repair, to the code requirements, witnessed by the authorised inspector.
- Safety valves are reinstated with valid test certificates and set pressures confirmed.
- After return to service, `PI-401` and `TI-401` match the commissioning pair (3.49 barg and 146.0 degC) within the normal band at normal load.
- `FI-401` is within 101.7 to 107.3 t/h at normal load.
- `PV-401.POS` is near its 50 % baseline with PIC-201 in AUTO.
- Boiler water chemistry is within the programme limits.

**T-501**
- Leak test of all disturbed joints.
- Tracing is proven in service.
- The level transmitter is calibrated and compared with the local gauge at two levels.
- After start-up:
  - `LIC-501.PV` holds 50.0 % in AUTO within 49.5 to 50.5 %;
  - `FI-501` is within 34.6 to 38.0 t/h at normal load;
  - `LIC-501.OP` is in its pre-maintenance range.

**T-601**
- Leak test.
- The level transmitter is calibrated and compared with the local gauge.
- After start-up, `LIC-601.PV` holds 50.0 % within 49.6 to 50.4 %, and `FI-601` is within 136.3 to 143.5 t/h at normal load.

**All vessels**
- Closure records are complete: internals checked, foreign material exclusion confirmed, and blinds removed and logged.

## 5. Failure modes and troubleshooting

### 5.1 Transmitter bias or drift

**Mechanism.** A level, pressure or temperature transmitter reads consistently high or low. Common causes are:
- calibration drift;
- a partly plugged impulse line or a crystallised process connection;
- a changed wet leg in a differential pressure level measurement;
- loss of seal fluid;
- ambient effects on the transmitter.

When the biased measurement feeds a controller, the controller moves the real process away from target while the indicated value stays on setpoint.

**Early symptoms on the tags**

| Item | Symptom | What the operator sees |
|---|---|---|
| T-501 | `LIC-501.PV` reads high | LIC-501 increases LV-501 speed. `LIC-501.OP` and `FI-501` rise briefly, then settle with the real level lower than indicated. The local gauge shows a lower level. Low suction margin on LV-501 can show as an unsteady `FI-501`. |
| T-501 | `LIC-501.PV` reads low | The real level in T-501 rises towards the vent. The local gauge reads higher than the DCS. |
| T-601 | `LIC-601.PV` reads high or low | The equivalent effect on `FI-601` and the real T-601 inventory. The local gauge disagrees with the DCS. |
| D-401 | `PI-401` biased | `PI-401` no longer agrees with `TI-401` at saturation, while `PIC-201.PV`, `PV-401.POS` and `FI-401` are unchanged. |
| D-401 | `TI-401` biased | `TI-401` disagrees with `PI-401`; all the other D-401 indications are steady. |
| D-401 | `FI-401` biased | `FI-401` moves away from its normal band at constant CO2 load (`FI-101`), steady `PIC-201.PV` and steady `PV-401.POS`. |

**How to confirm**
1. **Compare with an independent measurement.**
   - For T-501 and T-601, read the local gauge.
   - For D-401, check that `PI-401` and `TI-401` still agree with each other.
   - Check the E-501 mass balance in section 3.3, and the agreement of `FI-401` with load.
2. **Check that the reading is live.** Look for normal small noise. A value that repeats exactly with good quality is a stuck reading. A plugged impulse line or a frozen transmitter gives the same flat trend.
3. **Check for a communications fault.** If every tag on the same DCS node goes bad at the same time, the cause is a communications outage, not a transmitter fault. D-401 tags are on NODE-A; the T-501 and T-601 tags are on NODE-B.
4. **Isolated single-sample spikes** with an immediate return to normal are not process events. Do not act on them.
5. **Test the transmitter.** Zero-check it, or compare it in place with a calibrated test instrument.

**Typical causes**
- Crystallisation in the level connections of T-501 or T-601 after a tracing failure.
- Loss of purge on the level connections.
- Drift of the transmitter electronics.
- Condensate build-up or loss in impulse lines in the D-401 service.

**Corrective action**
1. For a biased level transmitter on T-501 or T-601, put the level loop (LIC-501 or LIC-601) in MAN. Hold `LIC-501.OP` or `LIC-601.OP` at its last good value, and control the level on the local gauge.
2. Restore the tracing or purge, flush the process connections, and recalibrate.
3. Return the loop to AUTO only after the reading agrees with the local gauge.
4. For D-401 instruments, which are indication only, raise a maintenance request, mark the tag as suspect in the shift log, and use the redundant pressure/temperature pair for monitoring until repaired.

### 5.2 Feed quality upset

**Mechanism.** The fluid entering one of the vessels is off its normal composition.

- **T-501** receives a carbamate solution whose strength depends on:
  - how much carbamate passed the HP stripper E-201 undecomposed, which rises with load because `FIC-301` is fixed;
  - the process water rate on `FIC-502`.
- **T-601** receives urea solution whose water and residual ammonia content depend on how well E-501 performs.
- **D-401** receives boiler feed water whose quality comes from the site water system.

**Early symptoms on the tags**
- **T-501**
  - A rise in `FI-501` and `LIC-501.OP` at an unchanged CO2 load means a larger carbamate recycle.
  - In R-201, the reactor outlet N/C on `AIC-201.PV` and the temperature profile on `TI-201`, `TI-202` and `TI-203` move from their baselines. Normal values are 2.95 mol/mol and 187.3, 184.5 and 183.1 degC. These shifts indicate changed water or carbamate returning to the synthesis and a change in conversion.
- **T-601**
  - E-701 needs more steam (`FI-701` up) to hold `TIC-701` at 140.0 degC.
  - The ratio of `FI-702` to `FI-601` falls (more water per tonne of solution).
  - `AI-701` may sag below 99.7 wt% if the evaporator is at its steam limit.
- **D-401**
  - Off-specification boiler water chemistry results.
  - More frequent blowdown is needed.
  - Over time, a slow drift of `PV-401.POS` further open, as fouling on the E-202 water side reduces heat transfer.

**How to confirm**
1. Sample the carbamate solution at T-501, the urea solution at T-601, or the D-401 water and feed water, and compare with the laboratory specification.
2. Check upstream conditions: `FIC-301` against setpoint, `FIC-502` against setpoint, `LIC-301` in AUTO, and the current CO2 load on `FI-101`.

**Typical causes**
- A high plant load with stripper steam unchanged.
- A process water flow away from setpoint.
- An upset in E-501.
- Poor boiler feed water treatment.
- Contamination of D-401 by process fluid (see 5.5).

**Corrective action**
- Correct the upstream cause. Restore `FIC-502` and `FIC-301` to their setpoints, and stabilise E-501.
- On D-401, increase blowdown and correct the feed water treatment with the utilities department.
- Do not chase the tank level loops. They respond to the flow change correctly.

### 5.3 Crystallisation and plugging

**Mechanism.** Carbamate solution and concentrated urea solution crystallise when they cool below their crystallisation temperature. This happens when tracing fails, a line stagnates, or a pump or valve stops. Crystals block nozzles, level connections, LV-501 suction and LV-601.

**Symptoms**
- A flat or frozen `LIC-501.PV` or `LIC-601.PV`.
- `FI-501` falls while `LIC-501.OP` rises.
- `FI-601` does not respond to `LIC-601.OP`.

**Confirm.** Check the tracing temperature and the steam trap condition locally. Feel or survey the lines with a thermal camera for cold spots.

**Corrective action**
1. Restore the tracing.
2. Flush with hot process water or condensate.
3. Never apply mechanical force to a plugged line under pressure.

### 5.4 Internal corrosion

**Mechanism.** Carbamate attacks stainless steel when the passive layer is lost, for example through stagnant solution, oxygen deficiency or high temperature. On D-401, oxygen pitting and caustic attack result from poor water treatment.

**Symptoms**
- None on the DCS in the early stages.
- Later: metal content in the process samples, wall thinning found at inspection, or leaks.

**Confirm.** Ultrasonic thickness measurement, internal inspection and laboratory metals analysis.

**Corrective action**
- Repair under the inspection authority.
- Correct the operating cause: no stagnant carbamate, maintain passivation conditions in the LP section, and correct the feed water treatment for D-401.

### 5.5 E-202 tube leak into D-401

**Mechanism.** A leak in the E-202 tubes lets process fluid (NH3, CO2 and carbamate) enter the D-401 water side. The synthesis side is at about 140 bar, much higher than D-401, so all flow goes into D-401.

**Symptoms**
- Ammonia and higher pH and conductivity in the D-401 water and in the steam condensate downstream of PV-401.
- Possibly a small unexplained loss of synthesis inventory.

**Confirm**
- Laboratory analysis of D-401 water and of the LP steam condensate.
- Leak testing of E-202 at the next outage.

**Corrective action**
1. Increase D-401 blowdown.
2. Alert the steam system users, since the export steam may contain ammonia.
3. Plan a shutdown to locate and plug the leaking tubes in E-202.

### 5.6 Loss of heat transfer margin on D-401

**Mechanism.** Fouling or scaling on the water side of E-202, or reduced natural circulation from D-401, cuts the heat transferred. PIC-201 compensates by lowering the D-401 temperature through PV-401.

**Symptoms**
- `PV-401.POS` creeps open at constant load.
- `PI-401` and `TI-401` fall below 3.49 barg and 146.0 degC.
- Once PV-401 is fully open, `PIC-201.PV` rises above 139.0 barg and `TI-201` rises.

**Corrective action**
- Review the water chemistry and blowdown.
- Check the LP steam header pressure downstream of PV-401.
- If the margin keeps shrinking, reduce load and plan cleaning of E-202 at the next outage.

### 5.7 Troubleshooting table

| Symptom | Possible causes | Checks |
|---|---|---|
| `LIC-501.PV` steady on setpoint but local gauge differs | Transmitter bias; plugged connection | Local gauge; zero check; tracing on level connections |
| `LIC-501.PV` flat, no noise | Stuck reading; crystallised connection | Trend detail; other NODE-B tags; tracing |
| T-501 level rising, `LIC-501.OP` high, `FI-501` low | LV-501 suction blocked or pump worn; crystallisation | Suction line temperature; pump condition; local gauge |
| `FI-501` and `LIC-501.OP` rising at constant `FI-101` | More carbamate from E-201; higher process water | `FIC-301` vs setpoint; `FIC-502` vs setpoint; sample T-501 |
| `LIC-601.PV` disagrees with local gauge | Transmitter bias; plugged connection | Local gauge; mass balance around E-501 |
| `FI-601` not following `LIC-601.OP` | LV-601 or line plugged; crystallisation | Tracing; LV-601 position locally |
| `FI-701` up, `AI-701` down at constant `FI-702` | Wetter feed from T-601 | Sample T-601; E-501 conditions |
| `PI-401` and `TI-401` no longer consistent | Transmitter bias; non-condensables in D-401 | Compare with baseline pair; vent steam space; calibrate |
| `PV-401.POS` creeping open at constant load | E-202 fouling; poor circulation; high LP header pressure | Water chemistry; header pressure; `FI-401` trend |
| `PIC-201.PV` above 139.0 barg with PV-401 fully open | Heat transfer limit in E-202; LP header back-pressure | `TI-201` trend; reduce load; LP header |
| Ammonia or high pH in D-401 water | E-202 tube leak | Laboratory analysis; condensate samples |
| All D-401 tags bad at once | NODE-A communication outage | DCS system diagnostics |
| All T-501 and T-601 tags bad at once | NODE-B communication outage | DCS system diagnostics |
| Single-sample spike, then normal | Instrument or historian artifact | No action; check for repetition |

## 6. Spare parts and consumables

### 6.1 D-401 HP condenser LP steam drum

- Safety valve spares: complete valves or trim sets, springs and seals for the D-401 safety valves.
- Gauge glass assemblies, mica shields and gaskets for the drum level gauges.
- Level transmitter and pressure transmitter of the same type as `PI-401`, as complete instruments or electronics.
- Temperature element and thermowell gasket for `TI-401`.
- Manway gaskets and studs/nuts in the correct material.
- Demister pad and steam separator internal fasteners.
- Blowdown valve trim and seats.
- Boiler water treatment chemicals per the water treatment programme.

### 6.2 T-501 Carbamate tank

- Level transmitter of the same type as on `LIC-501.PV`, with diaphragm seals in urea-grade stainless steel.
- Nozzle and manway gaskets in a material suitable for carbamate service.
- Vortex breaker and suction nozzle fasteners.
- Relief device spares.
- Steam tracing components: steam traps, tracer tubing and fittings.
- Insulation and cladding.

### 6.3 T-601 Urea solution tank

- Level transmitter of the same type as on `LIC-601.PV`, with process connection seals.
- Manway and nozzle gaskets.
- Steam tracing components: steam traps, tracer tubing and fittings.
- Insulation and cladding.

### 6.4 Consumables common to all three vessels

- Gaskets and bolting kits for each nozzle size and rating in service.
- Blinds and spades sized for the positive isolation points of each vessel.
- Ultrasonic couplant, dye penetrant and magnetic particle test consumables.
- Calibration seal fluids and purge fittings for the level instruments.
