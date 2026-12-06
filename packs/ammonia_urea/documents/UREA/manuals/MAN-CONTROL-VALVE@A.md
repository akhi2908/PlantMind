# Control valve operation and maintenance manual, Urea plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| MAN-CONTROL-VALVE | A | 2024-03-15 | Demo Fertilizers, Technical Department | OEM documentation, reviewed by Reliability Engineering |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| A | 2024-03-15 | First issue |

## 1. Scope and description

### 1.1 Scope

This manual covers the operation and maintenance of the eight automatic control valves in the Urea plant (plant code UREA), equipment class control valve (ISO 14224 class VA). The unit SOPs cover the full start-up and shutdown sequences. The controller tuning is in the control loop documentation. This manual deals with the valve assembly, its positioner and actuator, and how valve faults show up on the DCS tags.

| Valve | Service | Controller | Unit | Criticality |
|---|---|---|---|---|
| FV-102 | Fresh NH3 from T-100 to the HP carbamate condenser E-202 | FIC-102 (cascade from AIC-201 and FI-101) | nh3_supply | Medium |
| FV-301 | HP steam to the HP stripper E-201 | FIC-301 | hp_synthesis | Medium |
| LV-301 | Stripper bottoms let-down, E-201 to E-501 | LIC-301 | hp_synthesis | Medium |
| PV-401 | LP steam export from the condenser steam drum D-401 | PIC-201 | hp_synthesis | Medium |
| FV-502 | Process water to the LP carbamate condenser in E-501 | FIC-502 | lp_recirculation | Low |
| LV-601 | Urea solution from T-601 to the vacuum evaporator E-701 | LIC-601 | evaporation | Medium |
| TV-701 | LP steam to the vacuum evaporator E-701 | TIC-701 | evaporation | Medium |
| PV-701 | Vacuum system valve on the vacuum evaporator E-701 | PIC-701 | evaporation | Medium |

### 1.2 Function of each valve in the process

**FV-102 (fresh NH3).** FV-102 meters liquid NH3 from storage T-100 into the HP carbamate condenser E-202. FIC-102 does not have a fixed setpoint. Its setpoint is set every scan from the CO2 flow FI-101, multiplied by the design NH3/CO2 ratio and by the AIC-201 output (50 % equals the design ratio). FV-102 is therefore the final element of the reactor N/C control. Any error at FV-102 reaches the reactor R-201 as an N/C error. AIC-201 sees that error only after the analyser sample delay.

**FV-301 (stripper steam).** FV-301 sets the HP steam flow (about 20 bar a) to the shell of the HP stripper E-201. The stripper steam duty sets how much carbamate is decomposed in E-201. FIC-301 is a fixed-flow loop and is not ratioed to load.

**LV-301 (stripper bottoms let-down).** LV-301 holds the level in the bottom of E-201 (LIC-301). It lets the stripper bottoms down from synthesis pressure (about 140 bar) to the LP decomposition section in E-501 (about 4 bar). This is the most severe service in the class. The full synthesis-to-LP pressure drop is taken across the trim, and the fluid flashes as it passes through. The fluid is a hot, corrosive urea-carbamate-water solution that can solidify if it cools.

**PV-401 (condenser steam export).** PV-401 exports LP steam from the HP condenser steam drum D-401. PIC-201 uses PV-401 to control synthesis pressure, and its action is direct. Opening PV-401 lowers the pressure and temperature in D-401. More carbamate then condenses in E-202 and synthesis pressure falls. PV-401 is in clean saturated LP steam service, but it is the final element of the synthesis pressure control.

**FV-502 (process water).** FV-502 meters process water to the LP carbamate condenser in E-501 under FIC-502. The water absorbs the decomposed gas as carbamate solution, which drains to T-501. FV-502 is in mild service. Its accuracy affects the water returned to the synthesis with the carbamate recycle.

**LV-601 (evaporator feed).** LV-601 holds the level in T-601 (LIC-601) and feeds urea solution to the vacuum evaporator E-701. The downstream side is at deep vacuum, so the solution flashes at the valve outlet. Urea can crystallise in the valve if the solution cools.

**TV-701 (evaporator steam).** TV-701 throttles LP steam to E-701 under TIC-701, which holds the melt temperature. The melt temperature sets the melt water content (AI-701) and the biuret formation (AI-702).

**PV-701 (evaporator vacuum).** PV-701 holds the evaporator pressure under PIC-701, and its action is direct. A rising evaporator pressure opens PV-701 further towards the vacuum system. PV-701 handles low-pressure water vapour that carries NH3 and urea fines.

### 1.3 Design and construction typical for this service

All eight valves are globe-type (straight-through or angle) control valves with pneumatic actuators and smart electro-pneumatic positioners. The datasheet for each valve gives the actual body type, trim, characteristic and fail action. Check the datasheet before any work that depends on fail position.

| Valve | Typical construction features |
|---|---|
| FV-102 | High-pressure globe body. Trim selected for liquid NH3 at high differential pressure, often multi-stage to avoid cavitation. Packing rated for toxic service, usually low-emission. |
| FV-301 | Globe body in HP steam rating. Hardened trim against wire-drawing at low lift. Graphite packing. |
| LV-301 | Angle body discharging downwards into an expanded outlet. Hardened or ceramic trim and urea-grade stainless or duplex wetted parts for flashing carbamate. Steam jacket or tracing. Flushing connection for condensate. |
| PV-401 | Globe or rotary body in LP steam rating. Graphite packing. |
| FV-502 | Standard globe body in stainless steel. PTFE or graphite packing. |
| LV-601 | Globe or angle body in urea-grade stainless. Steam jacketed or traced. Flushing connection. Outlet sized for flashing into vacuum. |
| TV-701 | Globe or butterfly body in LP steam rating. |
| PV-701 | Large-bore butterfly or globe body. Leak-tight packing so that air cannot enter the vacuum system. Materials suited to wet NH3-bearing vapour. |

### 1.4 Components

Each valve assembly consists of:

- **Body and bonnet**, with bolted or pressure-seal bonnet joint and gaskets.
- **Trim**: plug, seat ring, cage or guide, and stem. The trim sets the flow characteristic and takes the pressure drop.
- **Stem packing** and gland follower, with live-loading where fitted.
- **Actuator**: spring-and-diaphragm or piston type, with the spring setting the fail position.
- **Positioner**: smart electro-pneumatic. It takes the controller output (e.g. `FIC-301.OP`) and positions the stem against a feedback linkage.
- **Position readback**: only FV-102 (`FV-102.POS`) and PV-401 (`PV-401.POS`) have a position readback on the DCS. On the other valves, stem position is visible only locally or through the positioner diagnostics.
- **Instrument air set**: filter-regulator, tubing and gauges. Some valves also have a solenoid valve, limit switches or a handwheel.
- **Heating**: steam jacket or tracing on LV-301 and LV-601.

## 2. Instrumentation and protection

### 2.1 Tags associated with the control valves

Normal values are the commissioning baseline (median, with the 5–95 % band in brackets). The baseline does not include controller outputs (`.OP`). Judge an output against its own recent history and against the other valves in the same service.

| Tag | Measures | Normal value |
|---|---|---|
| `FIC-102.PV` | Fresh NH3 flow through FV-102 to E-202 | 52.2 t/h (50.9 to 53.5) |
| `FIC-102.SP` | NH3 flow setpoint (from FI-101 and AIC-201) | 52.2 t/h (51.2 to 53.2) |
| `FIC-102.OP` | FV-102 demand | – |
| `FIC-102.MODE` | FIC-102 mode (0 MAN, 1 AUTO) | AUTO, cascade |
| `FV-102.POS` | FV-102 position readback | 50.0 % (49.1 to 51.0) |
| `FIC-301.PV` | HP steam flow through FV-301 to E-201 | 67.2 t/h (66.0 to 68.4) |
| `FIC-301.SP` | HP steam flow setpoint | 67.2 t/h |
| `FIC-301.OP` | FV-301 demand | – |
| `FIC-301.MODE` | FIC-301 mode | AUTO |
| `LIC-301.PV` | E-201 bottom level (controlled by LV-301) | 50.0 % (49.6 to 50.4) |
| `LIC-301.SP` | E-201 bottom level setpoint | 50.0 % |
| `LIC-301.OP` | LV-301 demand | – |
| `LIC-301.MODE` | LIC-301 mode | AUTO |
| `FI-301` | Stripper bottoms flow through LV-301 | 156.0 t/h (151.9 to 160.5) |
| `PIC-201.PV` | Synthesis pressure (controlled by PV-401) | 139.0 barg (138.7 to 139.3) |
| `PIC-201.SP` | Synthesis pressure setpoint | 139.0 barg |
| `PIC-201.OP` | PV-401 demand | – |
| `PV-401.POS` | PV-401 position readback | 50.0 % (49.1 to 50.9) |
| `PI-401` | D-401 drum pressure | 3.49 barg (3.47 to 3.51) |
| `TI-401` | D-401 drum temperature | 146.0 degC (145.8 to 146.2) |
| `FI-401` | LP steam export through PV-401 | 104.5 t/h (101.7 to 107.3) |
| `FIC-502.PV` | Process water through FV-502 | 20.6 t/h (20.1 to 21.1) |
| `FIC-502.SP` | Process water setpoint | 20.6 t/h |
| `FIC-502.OP` | FV-502 demand | – |
| `FIC-502.MODE` | FIC-502 mode | AUTO |
| `LIC-601.PV` | T-601 level (controlled by LV-601) | 50.0 % (49.6 to 50.4) |
| `LIC-601.SP` | T-601 level setpoint | 50.0 % |
| `LIC-601.OP` | LV-601 demand | – |
| `LIC-601.MODE` | LIC-601 mode | AUTO |
| `FI-601` | Urea solution through LV-601 | 140.0 t/h (136.3 to 143.5) |
| `TIC-701.PV` | Melt temperature (controlled by TV-701) | 140.0 degC (139.6 to 140.4) |
| `TIC-701.SP` | Melt temperature setpoint | 140.0 degC |
| `TIC-701.OP` | TV-701 demand | – |
| `TIC-701.MODE` | TIC-701 mode | AUTO |
| `FI-701` | LP steam through TV-701 | 49.3 t/h (48.0 to 50.8) |
| `PIC-701.PV` | Evaporator pressure (controlled by PV-701) | 36.6 mbar a (36.0 to 37.2) |
| `PIC-701.SP` | Evaporator pressure setpoint | 36.6 mbar a |
| `PIC-701.OP` | PV-701 demand | – |
| `PIC-701.MODE` | PIC-701 mode | AUTO |

The FIC-102, FIC-301, LIC-301 and PIC-201 tags are on DCS node NODE-A or NODE-C. The FIC-502, LIC-601, TIC-701 and PIC-701 tags are on NODE-B. If a whole node goes bad, every tag on it goes bad together. That is a communication fault, not a valve fault.

### 2.2 Alarms typical for this service

The alarm database holds the limits. The following alarm types apply to this class:

- **Controller deviation (PV minus SP)** on every loop. This is the first indication that a valve can no longer follow its demand.
- **Output saturation**: an alarm when the controller output stays at or near fully open or fully closed. Saturation of `PIC-201.OP`, `TIC-701.OP` or `FIC-301.OP` means the valve has run out of capacity. Saturation of `LIC-301.OP` or `LIC-601.OP` near closed can mean a passing valve.
- **Position deviation (demand minus readback)** on FV-102 and PV-401. This compares `FIC-102.OP` with `FV-102.POS` and `PIC-201.OP` with `PV-401.POS`. A sustained difference indicates a sticking, seized or disconnected valve, or a failed readback.
- **Mode change**: an alarm on any loop leaving AUTO. A loop left in MAN will not respond to load changes.
- **Process alarms that the valve protects**: E-201 bottom level high and low (LIC-301.PV), synthesis pressure high (PIC-201.PV), T-601 level high and low (LIC-601.PV), and evaporator pressure high (PIC-701.PV).
- **Positioner diagnostic alarms**, where the positioners are connected to an asset management system. Typical alarms are high friction, supply pressure low, travel deviation and drive signal saturation.

### 2.3 Protective functions

The safety instrumented system and the relief devices provide plant protection, not these control valves. The protective functions relevant to this class are:

- **Fail position on loss of air or signal.** Each actuator spring drives the valve to its fail position as given on the datasheet. Know the fail position before isolating air to any valve.
- **Trip closure.** The interlock system may close valves through solenoid valves, where fitted. This applies especially to FV-102 (NH3 into the HP loop) and LV-301 (loss of liquid seal from the HP stripper to the LP section). The cause-and-effect chart defines the trip actions.
- **Loss of liquid seal at LV-301.** If the level in E-201 is lost while LV-301 is open, HP gas blows through to the LP section, which runs at about 4 bar. Treat a passing or stuck-open LV-301 at low LIC-301.PV as a high-priority condition.

## 3. Normal operation

### 3.1 What to watch

For each valve, compare the controller output with the measured process variable, and with the position readback where one exists.

| Valve | Healthy behaviour |
|---|---|
| FV-102 | `FV-102.POS` tracks `FIC-102.OP` closely. `FIC-102.PV` follows `FIC-102.SP` within the normal band. When FI-101 changes, `FIC-102.SP` moves at once and FV-102 follows within seconds. |
| FV-301 | `FIC-301.PV` steady at 67.2 t/h. `FIC-301.OP` steady, drifting only slowly with the HP steam supply pressure. |
| LV-301 | `LIC-301.PV` close to 50.0 %. `FI-301` about 156 t/h. `LIC-301.OP` moves smoothly with load. |
| PV-401 | `PV-401.POS` about 50 %. `PIC-201.PV` about 139.0 barg. `PI-401` about 3.49 barg and `TI-401` about 146 degC. `FI-401` about 104.5 t/h. |
| FV-502 | `FIC-502.PV` about 20.6 t/h with a quiet output. |
| LV-601 | `LIC-601.PV` close to 50.0 %. `FI-601` about 140 t/h. |
| TV-701 | `TIC-701.PV` about 140.0 degC. `FI-701` about 49.3 t/h. |
| PV-701 | `PIC-701.PV` about 36.6 mbar a. |

The level loops LIC-301 and LIC-601 are tuned with long integral times. Their outputs should therefore move slowly and smoothly. A level loop that cycles regularly, with a period of many minutes, is a stiction candidate. The flow loops FIC-102, FIC-301 and FIC-502 are fast, so a sticking valve shows there as a short-period oscillation.

### 3.2 Interaction with the rest of the process

**FV-102.** Errors at FV-102 shift the reactor N/C. The N/C analyser AIC-201 corrects them slowly because of its sample-system delay and its long integral time. FV-102 problems therefore show downstream as:
- movement of `AIC-201.PV` away from 2.95 mol/mol;
- changes in the reactor temperature profile `TI-201`, `TI-202` and `TI-203`, which are normally 187.3, 184.5 and 183.1 degC;
- changes in the carbamate recycle.

Do not "correct" an N/C swing by adjusting AIC-201 when FV-102 is the cause.

**FV-301.** The steam flow through FV-301 sets how much carbamate E-201 decomposes. Less steam leaves more carbamate in the stripper bottoms. The result is a higher load on the LP section in E-501, more process water demand and a larger carbamate recycle (`FI-501`, normally 36.3 t/h).

**LV-301.** LV-301 transfers E-201 bottoms to E-501. Swings in LV-301 pass straight to the LP section, to `LIC-501.PV` and, through E-501, to `LIC-601.PV`.

**PV-401.** PV-401 sets the D-401 drum pressure, and through it the condensation in E-202 and the synthesis pressure.
- Over a long run, `PV-401.POS` creeping open at constant load usually means the condenser E-202 is transferring less heat (fouling). That is not a valve fault.
- With PV-401 fully open, synthesis pressure rises and more of the gas condenses in R-201, so `TI-201` rises.

**LV-601.** LV-601 sets the feed to E-701. A sudden feed change upsets the melt temperature (TIC-701) and the evaporator pressure (PIC-701).

**TV-701.** A higher melt temperature gives a drier melt (`AI-701`, normally 99.7 wt%) but more biuret. Biuret roughly doubles for every 10 K. `AI-702` is normally 0.80 wt% and is a laboratory result that arrives several hours after sampling. An oscillating TV-701 therefore also costs product quality.

**PV-701.** A higher evaporator pressure gives a wetter melt at the same temperature. TIC-701 then adds steam to compensate.

### 3.3 Start-up notes specific to the valves

- **Stroke check.** Before introducing process fluid, stroke each valve from the DCS. Use the controller in MAN and move the output to closed, mid-travel and fully open. At each point confirm locally that the stem travel matches the demand. On FV-102 and PV-401, also confirm that the readback matches.
- **Warm the solidification-prone valves.** Confirm steam jacketing or tracing is in service and warm on LV-301 and LV-601 before urea solution is introduced. Flush the valve with condensate if it has been standing.
- **Warm the steam valves.** Drain condensate upstream of FV-301, TV-701 and PV-401. Open these valves slowly to avoid water hammer and wire-drawing of the trim at very low lift.
- **Put FV-102 in cascade correctly.** Put FIC-102 into cascade only after:
  1. `FI-101` is stable;
  2. AIC-201 is initialised with its output near 50 % (design ratio);
  3. the FIC-102 PV and SP have been checked to agree.
- **Bumpless transfer.** Move every loop from MAN to AUTO with PV close to SP, and confirm the output does not jump.

### 3.4 Shutdown notes specific to the valves

- When the synthesis section is shut down, the unit SOP closes LV-301 to keep the HP and LP sections separated. After the bottoms are drained, flush LV-301 and its outlet line with condensate so that carbamate and urea do not solidify in the trim.
- When the evaporator is stopped, flush LV-601 with condensate or drain it.
- Close FV-102 and hold it closed in MAN. Do not leave FIC-102 in cascade when FI-101 is zero.
- Before handing over the steam valves FV-301, TV-701 and PV-401 for work, confirm they are closed and that the downstream equipment is drained.

## 4. Maintenance

### 4.1 Preventive maintenance intervals

| Task | Interval |
|---|---|
| Valve signature test (stroke, deadband, stiction) from the DCS | 6 months |
| Packing inspection and adjustment | 12 months |
| Positioner calibration | 12 months |
| Trim and seat inspection | 4 years, at turnaround |

### 4.2 Inspection methods and condition monitoring

**Online condition monitoring from the DCS.** Use the historian to compare controller output, readback and process variable for each valve:

- **FV-102 and PV-401.** Plot `FIC-102.OP` against `FV-102.POS`, and `PIC-201.OP` against `PV-401.POS`. A healthy valve gives a straight line. A sticking valve gives a parallelogram-shaped plot, with output movement and no position change, followed by a jump.
- **Valves without readback (FV-301, LV-301, FV-502, LV-601, TV-701, PV-701).** Plot the controller output against the flow or process response: `FI-301` for LV-301, `FI-701` for TV-701, `FIC-301.PV` for FV-301, and `FIC-502.PV` for FV-502. Look for regular cycles in which the output ramps like a sawtooth while the process variable moves in steps.
- **Long-term drift.** Trend the long-term average output at constant load. A slow rise in `LIC-301.OP` or `LIC-601.OP` for the same flow points to trim erosion or partial blockage. A slow rise in `TIC-701.OP` or `PIC-201.OP` more often points to heat-exchanger fouling than to the valve.
- **Data quality.** The historian compresses data, so flat stretches and steps can be recording effects.
  - Before diagnosing a "stuck" valve, check whether the tag itself is stuck. A stuck tag repeats exactly the same value with good quality while related tags move.
  - Check whether a single-sample spike is an artifact.
  - Check whether all tags on the node went bad together.

**Positioner diagnostics.** Where the smart positioners are connected to the asset management system, record a valve signature (stem travel against actuator pressure) and compare it with the baseline signature taken at installation. A rise in friction, a change in bench set, or a rise in drive signal for the same position each indicates a developing problem.

**Field inspection.**
- Check packing for leaks or stains. Use NH3 detection at FV-102, and look for urea or carbamate crystals at LV-301 and LV-601.
- Check for steam plumes at FV-301, TV-701 and PV-401.
- Check the condition of the jacketing or tracing on LV-301 and LV-601. Cold spots lead to crystallisation.
- Check air supply pressure at the filter-regulator, air leaks at fittings, and that the feedback linkage is secure.
- Listen for abnormal noise. Cavitation or flashing noise at FV-102, LV-301 and LV-601 points to trim damage.

**Workshop inspection.** When a valve is removed:
- Inspect the trim for erosion, wire-drawing, cavitation pitting and corrosion. Pay particular attention to the LV-301 plug and seat and to the outlet body.
- Measure stem straightness and surface finish in the packing area.
- Inspect the actuator diaphragm or seals and the spring.

### 4.3 Isolation and safety precautions

- **NH3 (FV-102).** Liquid NH3 is toxic and flashes on release.
  1. Isolate upstream and downstream with double block and bleed.
  2. Depressurise and drain to a closed system.
  3. Purge with nitrogen and verify gas-free before breaking containment.
  4. Wear respiratory protection as required by the work permit.
- **High pressure and carbamate (LV-301).** The inlet of LV-301 is at synthesis pressure, about 140 bar. Carbamate solution is corrosive and solidifies when cool.
  1. Use positive isolation.
  2. Depressurise, drain and flush with condensate before opening.
  3. Expect hard deposits that can hold pressure trapped behind them.
  4. Open flanges with care and verify zero pressure at the bleed points.
- **Steam (FV-301, PV-401, TV-701).** Isolate, drain and let the valve cool before work. HP steam at FV-301 needs double isolation. PV-401 is the steam export path from D-401, so removing it from service affects synthesis pressure control. Coordinate with operations so that synthesis pressure can be controlled by other means, or so that the HP section is down.
- **Vacuum (PV-701) and urea solution (LV-601).** Break vacuum before opening. Flush LV-601 to remove urea before dismantling.
- **Actuator stored energy.**
  1. Isolate the air supply and vent the actuator.
  2. Confirm the spring has driven the valve to its fail position.
  3. Never dismantle a spring-return actuator without the manufacturer's spring-compression procedure.
- **Process impact of manual operation.** Agree with the control room before putting any loop in MAN or stroking a valve on line.
  - FIC-102 in MAN breaks the NH3/CO2 ratio. A load change will then shift the reactor N/C.
  - LIC-301 in MAN removes level protection from E-201.
  - PIC-201 in MAN removes synthesis pressure control.

### 4.4 Acceptance criteria after work

Before returning a valve to service, confirm all of the following:

1. **Stroke test.** Full stroke, open and closed, with no hesitation. Stem travel equals rated travel. Stroke times are within the datasheet values.
2. **Calibration.** The positioner is calibrated so that local position agrees with demand at 0, 25, 50, 75 and 100 %. On FV-102 and PV-401, `FV-102.POS` and `PV-401.POS` also agree with demand at those points. Deadband, hysteresis and step response are within the limits on the valve datasheet or the manufacturer's specification. Record a new signature as the baseline.
3. **Seat leakage.** Seat leakage is within the leakage class on the datasheet. This matters most for LV-301 and FV-102, which hold back high pressure and toxic or corrosive fluid when closed.
4. **Packing.** Packing is tight under process conditions with no visible leak and no NH3 detected. Re-check the gland after the valve has reached operating temperature.
5. **Fail action.** The valve moves to its fail position on loss of air. Where a solenoid is fitted, the trip action has been tested.
6. **Heating.** On LV-301 and LV-601, the jacketing or tracing has been reconnected and proven warm.
7. **Loop check.** With process flowing, the loop holds SP in AUTO with no sustained oscillation, and a small setpoint change gives a clean response.

## 5. Failure modes and troubleshooting

### 5.1 Valve stiction

**Mechanism.** Static friction at the stem exceeds the dynamic friction, so the stem does not move until the actuator force builds up. It then jumps past the intended position. The controller's integral action keeps ramping the output while the valve is stuck. The result is a limit cycle that tuning cannot remove.

**Early symptoms on the tags.**
- **FV-102.** `FV-102.POS` stays flat while `FIC-102.OP` ramps, then jumps. `FIC-102.PV` shows a square or triangular wave about `FIC-102.SP`. This oscillation can be seen in `AIC-201.PV` and in `TI-201`.
- **PV-401.** `PV-401.POS` moves in steps against a ramping `PIC-201.OP`. `PIC-201.PV`, `PI-401`, `TI-401` and `FI-401` cycle together.
- **FV-301 and FV-502.** `FIC-301.OP` or `FIC-502.OP` shows a sawtooth while the corresponding PV moves in steps.
- **LV-301 and LV-601.** These show a slow, regular cycle in `LIC-301.PV` or `LIC-601.PV` and in `FI-301` or `FI-601`, with a sawtooth output. The cycle is often slow because the level loops have long integral times.
- **TV-701 and PV-701.** These show a cycling `TIC-701.PV` or `PIC-701.PV`. The cycle is then followed by a wider spread in `AI-701`.

**How to confirm.**
1. Rule out data artifacts first. Check that the pattern appears in more than one related tag and is not a compression or stuck-tag effect.
2. Check whether the oscillation stops when the loop is put in MAN. Get agreement from operations first. If the cycle stops in MAN, the cause is in the loop: the valve or the tuning. If it continues, the disturbance comes from elsewhere.
3. In MAN, make a series of small output steps in one direction, then reverse. Watch the readback, or the flow or level response where there is no readback. A valve that does not respond to the first steps and then jumps is sticking. The size of output change needed before movement gives the stick band.
4. Where available, run a positioner signature or friction test and compare it with the baseline.

**Typical causes.** Over-tightened or dry packing, including graphite packing after thermal cycling. Urea or carbamate crystals on the stem or guide in LV-301 and LV-601. Corrosion or galling of the stem or guide. A bent stem. An undersized actuator for the service pressure drop. Debris in the trim.

**Corrective action.**
- **Short term.** Adjust the packing only within the manufacturer's torque limits. Confirm the jacket or tracing is working on LV-301 and LV-601. Check the air supply. If the cycle is unacceptable, operators may hold the loop in MAN with close attention, observing the process impacts in 4.3.
- **Permanent.** Repack or replace the stem and guide. Clean crystallised deposits. Correct an undersized actuator. Do not try to hide stiction by detuning the controller. A slower loop still cycles, only with a longer period.

### 5.2 Trim erosion, cavitation and flashing damage

**Mechanism.** High-velocity flashing or cavitating flow removes metal from the plug, seat and outlet body. It is aggravated by corrosive carbamate. The most exposed valve is LV-301 (140 bar to 4 bar). LV-601 and FV-102 are also exposed, and FV-301 at low lift suffers wire-drawing.

**Early symptoms.**
- At the same flow and the same upstream conditions, the controller output slowly decreases. A larger flow area is needed less, so for LV-301 `LIC-301.OP` falls for the same `FI-301`.
- Loop gain rises and the loop becomes more oscillatory at low output.
- The valve is noisier in the field.
- In advanced stages the valve cannot shut off (see 5.3).

**Confirm.** Trend the output against flow over months. Listen and check vibration locally. Inspect the trim at the next opportunity.

**Corrective action.** Replace the trim. Consider harder trim materials or a staged trim if wear recurs. Inspect the downstream piping and body for wall loss.

### 5.3 Seat leakage (passing valve)

**Mechanism.** Erosion, deposits on the seat or a damaged plug stop the valve from shutting off.

**Symptoms.**
- With `LIC-301.OP` at or near closed, `LIC-301.PV` still falls and `FI-301` still shows flow.
- With LV-601 closed, `LIC-601.PV` still falls.
- With FV-102 commanded closed, `FIC-102.PV` stays above zero.
- With PV-401 closed, drum steam still leaves and `PI-401` cannot be raised.

**Confirm.** Command the valve closed with operations' agreement and check for residual flow. Measure the temperature downstream of steam valves.

**Action.** Lap or replace the seat and plug. Check the actuator bench set, because insufficient seating force can mimic a passing seat. Treat LV-301 leakage seriously because of the loss-of-seal risk described in 2.3.

### 5.4 External leakage (packing or body gasket)

**Mechanism.** Packing wear, loss of live-load or gasket relaxation lets process fluid escape. Possible releases are toxic NH3 at FV-102, hot carbamate and urea at LV-301 and LV-601, and steam at FV-301, PV-401 and TV-701. At PV-701 the leak runs the other way: air enters the vacuum system.

**Symptoms.**
- NH3 detection near FV-102.
- Crystal build-up at the LV-301 or LV-601 gland.
- Steam plume at steam valves.
- At PV-701, `PIC-701.OP` higher for the same evaporator pressure because the vacuum system has extra air load.

**Action.** Retighten the gland within limits, or repack. Replace gaskets. Treat any NH3 leak as an emergency under site procedures.

### 5.5 Positioner, actuator or air supply failure

**Mechanism.** Several faults stop the valve following its demand: positioner electronics or I/P drift, a broken or loose feedback linkage, a ruptured diaphragm or worn piston seals, low air supply pressure, or water or oil in the instrument air.

**Symptoms.**
- **FV-102 and PV-401.** A constant offset between demand and readback, or a readback that no longer moves.
- **All valves.** The controller output runs to a limit while the PV stays off SP, or the valve goes to its fail position without command. A slow response to large steps points to air leaks or an undersized air supply.

**Confirm.**
1. Check air supply pressure locally.
2. Check actuator pressure against demand.
3. Inspect the linkage.
4. Run a stroke test.

**Action.** Repair the air supply. Replace the diaphragm or seals. Recalibrate or replace the positioner and secure the linkage.

### 5.6 Blockage and solidification (LV-301, LV-601)

**Mechanism.** Carbamate or urea crystallises in a cold valve or one that has been standing, or scale builds up. Either restricts the flow area or locks the stem.

**Symptoms.**
- The level rises while the output rises: `LIC-301.PV` with `LIC-301.OP`, or `LIC-601.PV` with `LIC-601.OP`.
- The flow (`FI-301` or `FI-601`) does not increase with output.
- Often after a stop, or when tracing has failed.

**Action.**
1. Check jacket or tracing steam.
2. Flush with condensate per the unit SOP.
3. If the valve remains seized, isolate it and clean it.

### 5.7 Valve at capacity limit (not a valve fault)

**Mechanism.** The process asks for more than the valve can pass. Examples:
- Condenser fouling drives PV-401 towards fully open.
- Evaporator heater fouling or low LP steam pressure drives TV-701 open.
- Low HP steam header pressure drives FV-301 open.

**Symptoms.**
- A rising average output at constant load, ending in saturation.
- The readback agrees with demand (FV-102, PV-401).
- The valve responds normally to small steps.

**Action.** Address the process cause. Do not replace a healthy valve.

### 5.8 Troubleshooting table

| Symptom | Possible causes | Checks |
|---|---|---|
| Regular oscillation in a flow loop (FIC-102, FIC-301, FIC-502) | Stiction; positioner fault; aggressive tuning | Plot OP against PV (and against `FV-102.POS` for FV-102); small-step test in MAN; positioner signature |
| Slow regular cycle in `LIC-301.PV` or `LIC-601.PV` | Stiction of LV-301 or LV-601; crystals on the stem | Sawtooth in `LIC-301.OP`/`LIC-601.OP` with stepped `FI-301`/`FI-601`; jacket or tracing temperature; step test |
| `AIC-201.PV` and `TI-201` swinging | FV-102 stiction or positioner fault; disturbance in FI-101 | `FIC-102.OP` against `FV-102.POS`; `FIC-102.PV` against `FIC-102.SP`; stability of `FI-101` |
| `PIC-201.PV`, `PI-401`, `FI-401` cycling together | PV-401 stiction or positioner fault | `PIC-201.OP` against `PV-401.POS`; step test with operations' agreement |
| `PV-401.POS` creeping open over weeks | E-202 fouling (not a valve fault); readback drift | Trend `PI-401` and `TI-401` against load; local position check |
| Demand and readback differ (FV-102, PV-401) | Linkage loose or broken; positioner calibration; stuck valve; failed readback; stuck tag | Local stem position; actuator pressure; check whether tag value repeats with good quality |
| Level falling with valve closed (LV-301, LV-601) | Seat leakage; output not reaching valve | Residual `FI-301`/`FI-601`; local position; seating force/bench set |
| Level rising with output high (LV-301, LV-601) | Blockage or solidification; air supply failure; seized stem | `FI-301`/`FI-601` response; tracing; air pressure; local stem movement |
| Output gradually lower for same flow | Trim erosion (LV-301, LV-601, FV-102, FV-301) | Long-term OP against flow trend; noise; trim inspection |
| `TIC-701.OP` high or saturated, `TIC-701.PV` below SP | LP steam supply low; heater fouling; TV-701 not opening | `FI-701` against output; local position; steam pressure upstream |
| `PIC-701.OP` higher than usual for the same pressure | Air ingress through PV-701 packing or elsewhere; vacuum system capacity | Packing inspection; leak test of vacuum system |
| `FIC-502.PV` erratic | FV-502 stiction; positioner; process water supply pressure | OP against PV pattern; supply pressure; step test |
| All tags on a node bad at the same time | DCS node communication outage | Check node status; not a valve fault |
| Single isolated spike on one tag | Recording artifact | Check related tags; no action on the valve |

## 6. Spare parts and consumables

Hold valve-specific spares against the datasheet and model number of each valve. Spares for LV-301, FV-102 and LV-601 deserve priority because of their severe service and their impact on the synthesis and evaporation sections.

**Critical spares (per valve type):**
- Complete trim set (plug, seat ring, cage or guide, stem) for LV-301, in the specified hardened or urea-grade material.
- Trim sets for LV-601 and FV-102.
- Packing sets: low-emission packing for FV-102, graphite packing for the steam valves, and packing suited to carbamate and urea service for LV-301 and LV-601.
- Body and bonnet gaskets, and seal rings for pressure-seal bonnets.
- Spare smart positioners of each model in use, pre-configured where possible, and their I/P modules.
- Actuator soft-goods kits: diaphragms, O-rings, piston seals.
- Feedback linkage kits and position-sensing parts, including the readback parts for FV-102 and PV-401.

**General spares:**
- Instrument air filter-regulators and gauges.
- Tubing and fittings.
- Solenoid valves and limit switches of the types in use.
- Bonnet and flange bolting in the specified material.
- Actuator springs for the most critical valves.
- Spare stems for LV-301 and LV-601.

**Consumables:**
- Packing lubricant compatible with the service, and anti-seize for bolting.
- Lapping compound for seat repairs.
- Leak detection fluid.
- Clean condensate for flushing LV-301 and LV-601.
