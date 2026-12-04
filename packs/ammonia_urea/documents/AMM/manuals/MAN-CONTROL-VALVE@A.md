# Control valve operation and maintenance manual, Ammonia synthesis plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| MAN-CONTROL-VALVE | A | 2024-03-15 | Demo Fertilizers, Technical Department | OEM documentation, reviewed by Reliability Engineering |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| A | 2024-03-15 | First issue |

## 1. Scope and description

This manual covers the six control valves in the ammonia synthesis loop (plant code AMM). They belong to ISO 14224 equipment class VA (control valve). Each valve is the final control element of one DCS loop. Each is a medium-criticality item, but a malfunction in any of them affects loop pressure, converter temperature or product quality within minutes.

| Valve | Service | Controller | Action | Position readback |
|---|---|---|---|---|
| FV-101 | Makeup gas from front end to the loop | FIC-101 | Reverse | None (diagnose from `FIC-101.PV`) |
| TV-301 | Cold quench gas to inlet of R-501 Catalyst bed 1 | TIC-301 | Direct | `TV-301.POS` |
| TV-302 | Cold quench gas to inlet of R-501 Catalyst bed 2 | TIC-302 | Direct | `TV-302.POS` |
| TV-303 | Cold quench gas to inlet of R-501 Catalyst bed 3 | TIC-303 | Direct | `TV-303.POS` |
| LV-501 | Liquid ammonia let-down from separator V-502 | LIC-501 | Direct | `LV-501.POS` |
| FV-503 | Inerts purge from the loop | FIC-503 | Reverse | None (diagnose from `FIC-503.PV`) |

### 1.1 FV-101 Makeup gas flow control valve

FV-101 sets the makeup gas flow (H2 and N2 with traces of CH4 and Ar) from the makeup gas compressor K-401 into the synthesis loop. The gas enters the loop at the separator V-502. The design rate is 71 t/h (8,219 kmol/h). FIC-101 is reverse acting: when flow falls below setpoint, `FIC-101.OP` rises and opens FV-101. FV-101 is in high-pressure hydrogen-rich gas service. Its construction is typically a globe or cage-guided body with a pneumatic actuator and positioner, rated for the full loop pressure, with body and trim materials selected for hydrogen service. Loop pressure settles where conversion balances makeup gas. Any change in the flow through FV-101 therefore appears directly in `PI-501` and `PI-201`.

### 1.2 TV-301 Bed 1 quench valve

TV-301 injects cold converter feed (quench gas, about 234 degC at `TI-300`) at the inlet of R-501 Catalyst bed 1. Together with the preheated gas from H-502, this sets the bed 1 inlet temperature held by TIC-301. The design quench fraction to bed 1 is 0.230 of converter feed. TIC-301 is direct acting: a rising bed inlet temperature opens TV-301. Opening TV-301 also sends less gas through the preheater H-502, which reduces the heat returned to the converter inlet. TV-301 typically has a high-pressure globe or angle body, a pneumatic spring-diaphragm or piston actuator, a smart positioner and graphite-based packing suited to hot hydrogen service at about 207 barg.

### 1.3 TV-302 Bed 2 quench valve

TV-302 injects quench gas between R-501 Catalyst bed 1 and Catalyst bed 2 to hold the bed 2 inlet temperature at the TIC-302 setpoint. The design quench fraction is 0.139 of converter feed. TIC-302 is direct acting: rising temperature opens TV-302. Construction is as for TV-301. TV-302 has a high-pressure body, a pneumatic actuator with positioner, high-temperature packing and materials suited to hydrogen and ammonia at converter feed temperature. Opening TV-302 also diverts gas away from H-502.

### 1.4 TV-303 Bed 3 quench valve

TV-303 injects quench gas between R-501 Catalyst bed 2 and Catalyst bed 3 to hold the bed 3 inlet temperature at the TIC-303 setpoint. The design quench fraction is 0.127 of converter feed. TIC-303 is direct acting. Construction is as for TV-301 and TV-302. Opening TV-303 also reduces flow through the preheater H-502.

### 1.5 LV-501 Product level control valve

LV-501 lets liquid ammonia down from the separator V-502 at about 198 barg to the downstream product system. It holds the separator level under LIC-501. LIC-501 is direct acting: rising level opens LV-501. The product flow is measured by `FI-502` (design about 71 t/h). This is a severe-service let-down valve. The liquid flashes across the trim, and dissolved inerts and H2 come out of solution. The valve body and trim are therefore typically designed for flashing service: multi-stage or anti-cavitation trim, hardened plug and seat, angle body with outlet sized for two-phase flow. LV-501 also protects the downstream system from gas blow-by. If V-502 is drained empty through LV-501, high-pressure loop gas can reach equipment rated for much lower pressure.

### 1.6 FV-503 Purge gas flow control valve

FV-503 removes a small continuous purge of loop gas, about 43 kg/h, to limit the build-up of CH4 and Ar. FIC-503 is reverse acting. The valve takes nearly the full loop pressure as pressure drop at very low flow. It is therefore a small valve with low-Cv, hardened trim, and it is sensitive to small amounts of erosion, debris and stiction. The purge gas contains H2, N2, NH3 and inerts, so packing leaks are both flammable and toxic.

### 1.7 Common components

Each valve in this class consists of:

- body and bonnet (pressure boundary), with flanged or welded end connections and body-bonnet gasket
- trim: plug, stem, seat ring, cage or stack (where fitted)
- stem seal: packing set, packing follower and gland or live-loaded packing flange
- actuator: spring-diaphragm or piston, yoke and stem connector
- positioner (smart digital or I/P with pneumatic positioner), position feedback linkage
- instrument air set: filter regulator, solenoid valve where a trip function is provided, tubing
- limit switches or position transmitter where fitted

## 2. Instrumentation and protection

### 2.1 Tags on the control valves

| Tag | Measures | Normal value (commissioning baseline) |
|---|---|---|
| `FIC-101.PV` | Makeup gas flow through FV-101 | 71.0 t/h (band 70.0 to 72.0) |
| `FIC-101.SP` | Makeup gas flow setpoint | 71.0 t/h |
| `FIC-101.OP` | FV-101 demand | No baseline value; steady with small movements |
| `FIC-101.MODE` | FIC-101 mode (0 MAN, 1 AUTO) | 1 (AUTO) in normal operation |
| `TIC-301.SP` | Bed 1 inlet temperature setpoint | 306.0 degC |
| `TIC-301.OP` | TV-301 demand | No baseline value; follows `TV-301.POS` |
| `TIC-301.MODE` | TIC-301 mode | 1 (AUTO) in normal operation |
| `TV-301.POS` | TV-301 position | 62.7 % (band 42.7 to 78.7) |
| `TIC-302.SP` | Bed 2 inlet temperature setpoint | 420.0 degC |
| `TIC-302.OP` | TV-302 demand | No baseline value; follows `TV-302.POS` |
| `TIC-302.MODE` | TIC-302 mode | 1 (AUTO) in normal operation |
| `TV-302.POS` | TV-302 position | 53.2 % (band 50.3 to 56.7) |
| `TIC-303.SP` | Bed 3 inlet temperature setpoint | 424.0 degC |
| `TIC-303.OP` | TV-303 demand | No baseline value; follows `TV-303.POS` |
| `TIC-303.MODE` | TIC-303 mode | 1 (AUTO) in normal operation |
| `TV-303.POS` | TV-303 position | 53.2 % (band 48.8 to 59.5) |
| `LIC-501.SP` | Separator V-502 level setpoint | 50.0 % |
| `LIC-501.OP` | LV-501 demand | No baseline value; follows `LV-501.POS` |
| `LIC-501.MODE` | LIC-501 mode | 1 (AUTO) in normal operation |
| `LV-501.POS` | LV-501 position | 49.4 % (band 48.3 to 50.6) |
| `FI-502` | Liquid ammonia flow through LV-501 | 71.0 t/h (band 69.3 to 72.7) |
| `FIC-503.PV` | Purge gas flow through FV-503 | 43.0 kg/h (band 41.4 to 44.6) |
| `FIC-503.SP` | Purge gas flow setpoint | 43.0 kg/h |
| `FIC-503.OP` | FV-503 demand | No baseline value |
| `FIC-503.MODE` | FIC-503 mode | 1 (AUTO) in normal operation |

### 2.2 Related process measurements

These tags belong to other equipment but are the controlled or affected variables for the valves.

| Tag | Relevance | Normal value |
|---|---|---|
| `TIC-301.PV` | Controlled by TV-301 | 305.9 degC (band 305.1 to 306.6) |
| `TIC-302.PV` | Controlled by TV-302 | 419.6 degC (band 414.0 to 420.0) |
| `TIC-303.PV` | Controlled by TV-303 | 423.9 degC (band 419.1 to 424.5) |
| `TI-301` | H-502 cold outlet; responds to total quench opening | 355.7 degC (band 334.8 to 383.7) |
| `TI-300` | Quench gas temperature at TV-301/302/303 inlet | 234.1 degC (band 232.1 to 237.3) |
| `LIC-501.PV` | Controlled by LV-501 | 50.0 % (band 49.6 to 50.4) |
| `PI-501` | Loop pressure; responds to FV-101 and FV-503 | 198.2 barg (band 193.6 to 204.6) |
| `AI-501` | Loop inerts; set by purge through FV-503 | 5.51 mol% (band 5.14 to 5.89) |
| `JI-101` | K-401 power; follows makeup flow through FV-101 | 19,958 kW (band 19,526 to 20,419) |

### 2.3 Controller settings

| Loop | Valve | Kc (% per eng. unit) | Ti (s) |
|---|---|---|---|
| FIC-101 | FV-101 | 0.3 | 15 |
| TIC-301 | TV-301 | 0.8 | 60 |
| TIC-302 | TV-302 | 0.8 | 60 |
| TIC-303 | TV-303 | 0.8 | 60 |
| LIC-501 | LV-501 | 2.0 | 900 |
| FIC-503 | FV-503 | 0.5 | 20 |

Do not change these settings to suppress a valve problem. Retuning a loop around a sticking valve hides the fault and usually makes the limit cycle slower and larger.

### 2.4 Alarms and trips typical for this service

The DCS alarm database and the cause and effect diagrams define the limits. The functions below are typical for this service.

- **Deviation alarm (PV versus SP)** on every loop. A sustained deviation with the controller in AUTO points to a valve that is saturated, sticking or not responding.
- **Output saturation alarm.** OP is at or near 0 % or 100 %. On TV-301, TV-302 and TV-303 this means converter temperature control is lost in one direction.
- **Position discrepancy alarm** on valves with a readback (TV-301, TV-302, TV-303, LV-501). Position differs from demand for longer than the stroking time. This alarm is the main early warning of stiction and actuator faults.
- **Mode change alarm and event.** Any loop leaving AUTO is logged. A valve left in MAN after an intervention is a common cause of drift.
- **Bad PV or readback quality.** Bad quality on all tags of one DCS node is a communications fault, not a valve fault. Loops FIC-101 are on NODE-C, TIC-301/302/303 on NODE-A, LIC-501 and FIC-503 on NODE-B.
- **Level protection on V-502.** A low-low level function typically closes LV-501 independently of LIC-501, to prevent gas blow-by into the product system. A high-high level function protects the recycle compressor K-402 from liquid carry-over.
- **Converter and loop protection.** Converter high-temperature or loop shutdown functions typically stop the makeup gas, acting on FV-101 or upstream of it. The fail action of TV-301, TV-302 and TV-303 is chosen to protect the catalyst. Confirm each valve's fail position (open, closed or last) and any trip solenoid on the valve datasheet and the cause and effect before any work.

## 3. Normal operation

### 3.1 What to watch on every valve

- Mode is AUTO (1). PV is within its baseline band and close to SP.
- On valves with a readback, position follows demand (`TV-30x.POS` against `TIC-30x.OP`, `LV-501.POS` against `LIC-501.OP`) without a persistent offset and without stepwise movement.
- Demand is not trending steadily toward 0 % or 100 %.
- Movement is smooth. A valve that moves only in jumps, or a PV that cycles with a regular period while SP is constant, needs investigation (section 5.1).

### 3.2 FV-101 Makeup gas flow control valve

- `FIC-101.PV` holds at 71.0 t/h (band 70.0 to 72.0) with `FIC-101.SP` at 71.0 t/h.
- FV-101 has no position readback. Judge its health from the relation between `FIC-101.OP` and `FIC-101.PV`. Use `JI-101` as a cross-check, since K-401 power follows makeup flow.
- Makeup flow changes appear in loop pressure (`PI-501`, `PI-201`) within minutes. They also change product rate at `FI-502` once conversion settles. An oscillating `FIC-101.PV` therefore also shows as a cycle on loop pressure.
- At start-up, FV-101 opens as the front end and K-401 come on line. Raise `FIC-101.SP` in steps agreed with the front end. Put FIC-101 in AUTO as soon as flow is stable. At shutdown, FV-101 closes on the loop trip or is ramped closed in MAN. Confirm closure from `FIC-101.PV` falling to zero.

### 3.3 TV-301 Bed 1 quench valve

- `TIC-301.PV` holds at 305.9 degC (band 305.1 to 306.6) against `TIC-301.SP` 306.0 degC. `TV-301.POS` normally sits around 62.7 %, within a wide band of 42.7 to 78.7 %, because TV-301 absorbs most of the preheat variation from H-502.
- TV-301 works against a positive feedback. More quench means less gas through H-502 and a cooler `TI-301`. Changes in bed 1 inlet temperature travel through the beds as a slow wave, about six minutes across all three beds. An increase in inlet temperature first lowers the outlet temperature before raising it. Small, smooth valve movements are essential. A sticking TV-301 can drive the converter into a sustained temperature cycle.
- During converter heat-up, keep TIC-301 in MAN with TV-301 positioned as the start-up SOP requires. Transfer to AUTO only when `TIC-301.PV` is close to `TIC-301.SP` and the bed temperatures `TI-311` and `TI-312` are steady. At shutdown, follow the converter SOP. Do not stroke TV-301 rapidly while the catalyst is hot.

### 3.4 TV-302 Bed 2 quench valve

- `TIC-302.PV` holds at 419.6 degC (band 414.0 to 420.0) against `TIC-302.SP` 420.0 degC. `TV-302.POS` is about 53.2 % (band 50.3 to 56.7).
- TV-302 sees the outlet of R-501 Catalyst bed 1 (`TI-312`). Any disturbance from bed 1, including a TV-301 cycle, reaches TIC-302 a few minutes later. When TV-302 moves outside its narrow band, check TV-301 and bed 1 first.
- Opening TV-302 reduces gas through H-502, so it slightly lowers `TI-301` and adds load on TV-301.
- Start-up and shutdown notes are as for TV-301. Transfer TIC-302 to AUTO only after TIC-301 is stable in AUTO.

### 3.5 TV-303 Bed 3 quench valve

- `TIC-303.PV` holds at 423.9 degC (band 419.1 to 424.5) against `TIC-303.SP` 424.0 degC. `TV-303.POS` is about 53.2 % (band 48.8 to 59.5).
- TV-303 is the last quench point. Its action sets the bed 3 profile (`TI-331`) and the converter outlet temperature `TI-332`. This in turn sets the heat recovered in H-502 and H-501 (`FI-401`).
- Transfer TIC-303 to AUTO after TIC-302 is stable.

### 3.6 LV-501 Product level control valve

- `LIC-501.PV` holds at 50.0 % (band 49.6 to 50.4). `LV-501.POS` is about 49.4 % (band 48.3 to 50.6) and `FI-502` about 71.0 t/h (band 69.3 to 72.7).
- LIC-501 is tuned slowly (Ti 900 s) to give a steady product flow. A level cycle on V-502 is therefore slow, and it may take tens of minutes to recognise.
- In steady operation the product flow at `FI-502` matches the makeup flow at `FIC-101.PV` on a mass basis. A persistent mismatch with steady level points to a measurement problem.
- At start-up, keep LIC-501 in MAN with LV-501 closed until liquid ammonia has built a level in V-502. Open LV-501 gradually and transfer to AUTO near setpoint. Never drain V-502 to a low level through LV-501. At shutdown, close LV-501 before the level is lost, and confirm tight shut-off because loop gas is behind it.

### 3.7 FV-503 Purge gas flow control valve

- `FIC-503.PV` holds at 43.0 kg/h (band 41.4 to 44.6) against `FIC-503.SP` 43.0 kg/h. The purge rate sets loop inerts at `AI-501`, normally 5.51 mol% (band 5.14 to 5.89).
- Most inerts leave dissolved in the liquid product. The purge trims the inerts level, and changes in FV-503 flow act on `AI-501` over hours.
- FV-503 has no position readback. Judge its health from `FIC-503.OP` against `FIC-503.PV`.
- At start-up, purge is normally established after the loop is at pressure. At shutdown, close FV-503 with the loop isolation.

## 4. Maintenance

### 4.1 Preventive maintenance intervals

| Task | Interval |
|---|---|
| Valve signature test (stroke, deadband, stiction) from the DCS | 6 months |
| Packing inspection and adjustment | 12 months |
| Positioner calibration | 12 months |
| Trim and seat inspection | 4 years, at turnaround |

### 4.2 Inspection and condition monitoring

Condition monitoring is mostly done from the DCS and the positioner diagnostics. This allows work to be planned before a valve degrades control.

**Online DCS checks (all six valves)**
- Trend demand against readback for TV-301, TV-302, TV-303 and LV-501 over several hours.
  - A healthy valve gives a straight-line plot of POS against OP with a small hysteresis loop.
  - A widening loop or a staircase shape indicates rising friction or deadband.
- For FV-101 and FV-503, plot OP against PV.
  - A smooth curve is healthy.
  - Triangular OP with square-wave PV indicates stiction.
- Watch the long-term trend of position at normal throughput.
  - A slow drift of `LV-501.POS` upward at constant `FI-502` indicates trim wear or a change in pressure drop.
  - A drift of `FIC-503.OP` upward at constant `FIC-503.PV` indicates partial plugging or erosion changing the trim characteristic.

**Positioner diagnostics (smart positioners)**
- Review drive signal, supply pressure, travel deviation, cycle count and travel accumulation.
- A rising drive signal needed for the same travel indicates increasing friction (packing, guiding or actuator).
- Run signature tests (actuator pressure against travel) during outages or when bypassed. Compare friction, bench set and seat load with the previous signature.

**Field inspection**
- Check packing glands for leakage with a portable H2 and NH3 detector. TV-301, TV-302, TV-303 and FV-101 are hydrogen-rich. LV-501 and FV-503 also carry ammonia.
- Check bonnet and flange joints for leaks, and the actuator for air leaks.
- Check the condition of the instrument air filter regulator and drain it.
- Check linkage and feedback arm tightness, and stem condition (scoring, deposits).
- On LV-501, listen for and check vibration and noise downstream. These are typical signs of flashing damage or loose trim.

### 4.3 Isolation and safety precautions

- **Hydrogen at high pressure.** The loop operates around 200 barg. Treat all six valves as high-pressure flammable gas service.
  - Isolation needs positive isolation (double block and bleed or spades) per the site permit system.
  - Depressurise and purge with nitrogen to a confirmed gas-free condition before breaking containment.
- **Ammonia.** LV-501 and FV-503 contain liquid and gaseous ammonia. Use the PPE and gas testing that the ammonia permit requires. Drain the valve body and the trapped volume between the blocks to the closed system. LV-501 can hold liquid that flashes when the body is opened.
- **Hot service.** TV-301, TV-302 and TV-303 operate at quench gas temperature (about 234 degC at `TI-300`). Allow cooling before opening.
- **Quench valves cannot normally be isolated with the converter on line.**
  - Online work on TV-301, TV-302 and TV-303 is limited to positioner, air supply and external adjustments.
  - Put the controller in MAN and agree a fixed position with the panel operator before the work starts.
  - Any loss of air or signal drives the valve to its fail position, which changes the bed inlet temperature directly.
- **Bypass operation.** Where a manual bypass is provided (check the P&ID), control by bypass is a manned operation.
  - LV-501 on bypass needs continuous level watch on `LIC-501.PV` to avoid gas blow-by.
  - FV-101 on bypass needs continuous watch of loop pressure.
- **Stored energy.** Before removing the actuator or yoke, vent the actuator, isolate instrument air, and release spring compression with the manufacturer's tools.
- **Stroke testing on line.** Agree the test with the panel before any stroke test or step test. Make steps in MAN, small (fractions of a percent to a few percent), and one at a time. Return to the original OP before handing back.

### 4.4 Acceptance criteria after work

Before returning a valve to service, confirm the following and record them on the work order.

| Check | Acceptance |
|---|---|
| Full stroke, 0-25-50-75-100 % and back | Readback (or local indicator) matches demand within the datasheet tolerance in both directions |
| Small-step response (step size per datasheet, typically 0.5 to 1 % of travel) | Valve moves on every step in both directions, no overshoot or lost steps |
| Dead band and hysteresis | Within the datasheet or positioner manufacturer's limit; no worse than the previous signature |
| Stroking time | Within the datasheet value, open and close |
| Fail action | On loss of air and signal, valve goes to its specified fail position |
| Seat leakage (after trim work, shop test) | Meets the specified leakage class for the valve |
| Packing and joints | No detectable leak on gas test at operating pressure |
| Positioner | Calibrated, diagnostics baseline saved, configuration backed up |
| DCS | Readback matches demand in the DCS; mode returned to AUTO with bumpless transfer; PV settles within its baseline band |

For TV-301, TV-302 and TV-303, also observe the converter for at least one full temperature wave after the return to AUTO, and preferably longer. Confirm no sustained cycle on `TIC-301.PV`, `TIC-302.PV`, `TIC-303.PV` and `TI-332`.

## 5. Failure modes and troubleshooting

### 5.1 Valve stiction

**Mechanism.** Static friction in the packing, guiding or actuator is larger than dynamic friction. When the controller output changes, the stem does not move until the actuator force overcomes the static friction. It then jumps past the required position. The controller's integral action winds the output the other way, and the cycle repeats. The result is a self-sustained limit cycle with constant setpoint and no process disturbance.

**Early symptoms on the tags.**
- **TV-301, TV-302, TV-303.** `TIC-30x.OP` ramps steadily while `TV-30x.POS` stays flat, then `TV-30x.POS` moves in a step.
  - `TIC-30x.PV` cycles around setpoint with a roughly square or saw-tooth shape, lagged by the temperature measurement.
  - On TV-301 the cycle passes to `TI-311`, `TI-312` and then to TIC-302 and TIC-303. It can also modulate `TI-301` through the preheater.
  - Small sticking is often first seen as a stepped `TV-30x.POS` trend.
- **LV-501.** `LV-501.POS` moves in steps while `LIC-501.OP` ramps. `FI-502` shows matching step changes. `LIC-501.PV` cycles slowly around 50 % with a long period, because of the slow LIC-501 tuning.
- **FV-101.** `FIC-101.OP` has a triangular shape and `FIC-101.PV` has a square-wave shape around 71.0 t/h. A related cycle appears on `JI-101` and on loop pressure `PI-501`.
- **FV-503.** `FIC-503.OP` is triangular and `FIC-503.PV` jumps between values on either side of 43.0 kg/h. Small low-Cv purge valves are especially prone to this.

**How to confirm.**
1. Check that SP has been constant and that no upstream disturbance explains the cycle. For quench valves, confirm that feed (`FI-201`), pressure (`PI-201`) and `TI-300` are steady.
2. Plot POS against OP (or PV against OP for FV-101 and FV-503). A parallelogram-shaped loop with flat sections indicates stiction. Smooth elliptical loops indicate tuning or process oscillation.
3. Put the controller in MAN. The cycle should stop within a few periods if the valve is the cause. A converter that keeps oscillating with the quench valves fixed has a process limit cycle, not a valve problem.
4. With panel agreement, make small single OP steps in MAN in both directions. Record the smallest step that produces movement. Compare with the datasheet and the last positioner signature.
5. Read positioner diagnostics: friction, drive signal, travel deviation.
6. Rule out instrument artifacts. A readback that repeats a value with good quality, or a single-sample spike, is not stiction. Cross-check with the PV and the field indicator.

**Typical causes.** Over-tightened or dry or degraded packing. Deposits on the stem (ammonium carbamate or salts are uncommon in this clean service, but debris and corrosion products are possible). Galling of plug guide or cage. Bent stem. Actuator diaphragm or piston seal friction. Undersized actuator. Low or unstable instrument air supply. Positioner deadband set too wide.

**Corrective action.**
- **Short term:** put the loop in MAN at a suitable fixed OP, with close monitoring, or use the bypass where provided and manned.
  - For TV-301, TV-302 and TV-303, keep the converter stable on manual quench positions and adjust in small steps.
  - Positioner-based friction compensation may be used temporarily if approved by the control engineer.
- **Field:** check the air supply and adjust the packing to the specified torque (not tighter). Check the linkage. Recalibrate the positioner.
- **Planned:** replace packing, inspect stem and guides, and replace the actuator diaphragm or seals. Then repeat the acceptance tests in 4.4.

### 5.2 Positioner, I/P or air supply failure

**Mechanism.** Loss or degradation of the pneumatic signal path between the DCS output and the actuator. Typical faults are a blocked filter, a regulator fault, a failed I/P, a positioner relay fault, a broken feedback linkage or a tubing leak.

**Symptoms.**
- `TV-30x.POS` or `LV-501.POS` stops following OP, drifts toward the fail position, or reads a constant offset.
- The controller winds OP to 0 or 100 % while PV deviates from SP.
- On FV-101 and FV-503, OP saturates without the expected PV response.
- A valve may hunt rapidly with small amplitude if the positioner gain or the feedback is faulty.

**Confirm.** Compare the local stroke indicator with the DCS readback. Check supply pressure and actuator pressure. Read the positioner alerts. Check the feedback arm.

**Correct.** Restore the air supply. Replace or recalibrate the positioner or I/P. Repair the linkage. Test the fail action before return to service.

### 5.3 Trim erosion, flashing and cavitation damage

**Mechanism.** High pressure drop across the trim with liquid ammonia (LV-501) or high-velocity gas (FV-503, FV-101) erodes the plug and seat. On LV-501, flashing ammonia produces two-phase high-velocity flow that wears the trim and the downstream body.

**Symptoms.**
- Rising `LV-501.POS` needed to pass the same `FI-502`.
- Rising `FIC-503.OP` for the same `FIC-503.PV`.
- Changed loop gain: control becomes sluggish at one end of travel and over-responsive at another.
- Increased noise or vibration at LV-501.
- Later, seat leakage (5.4).

**Confirm.** Trend position against flow over months at similar conditions. Inspect the trim at the next opportunity.

**Correct.** Replace the trim with hardened or anti-cavitation trim as specified. Inspect the downstream body and piping. Check that the operating point is within the sizing range.

### 5.4 Seat leakage (passing valve)

**Mechanism.** Damaged seat or plug, debris on the seat, or insufficient seat load prevents tight shut-off.

**Symptoms.**
- With LV-501 commanded closed, `LIC-501.PV` still falls or `FI-502` still shows flow. This is critical for gas blow-by protection.
- With FV-503 closed, flow persists at `FIC-503.PV`.
- With FV-101 closed, makeup flow persists.

**Confirm.** Command closed in MAN during a planned window and observe PV. Check the actuator seat load and bench set.

**Correct.** Lap or replace the seat and plug. Re-establish seat load. Shop leak test to the specified class.

### 5.5 Packing and body joint leakage

**Mechanism.** Packing relaxation, thermal cycling (TV-301, TV-302, TV-303), stem scoring or gasket degradation lets process gas escape.

**Symptoms.** Gas detection near the valve. Visible frost or odour at LV-501 and FV-503 from ammonia. A leak may coexist with reduced friction (and erratic control) if the gland was loosened.

**Confirm.** Portable gas test at the gland and the bonnet joint.

**Correct.** Treat as a hydrogen or ammonia leak under the site emergency procedure if significant. Tighten the gland only within the specified torque and only if the procedure permits doing so at pressure. Otherwise plan replacement of packing or gasket. Over-tightening converts a leak into stiction (5.1).

### 5.6 Valve saturation and incorrect sizing for the operating point

**Mechanism.** The process requirement moves the valve near fully open or fully closed, where control resolution and gain are poor.

**Symptoms.**
- `TV-301.POS` approaching either end of its wide normal band.
- `TIC-30x.OP` pinned at a limit with `TIC-30x.PV` away from SP.
- `FIC-503.OP` very low with erratic flow.

**Confirm.** Check whether a process change explains the new operating point: catalyst activity, preheater performance (`TI-301`, `TI-401`), throughput (`FI-201`) or purge requirement (`AI-501`).

**Correct.** Address the process cause. If the operating point has moved permanently, review valve sizing with process engineering.

### 5.7 Readback or measurement fault (not a valve fault)

**Mechanism.** The transmitter or DCS reports a value that does not reflect the valve.

**Symptoms.**
- A readback that repeats exactly the same value with good quality while OP moves.
- An isolated single-sample spike.
- Bad quality on every tag of one DCS node at once (NODE-A, NODE-B or NODE-C).

**Confirm.** Compare with the field indicator and with the related PV. If `TIC-301.PV` responds normally to OP changes, TV-301 is moving even if `TV-301.POS` is frozen.

**Correct.** Raise an instrument or DCS work order. Do not stroke or repair the valve on the basis of a frozen readback alone.

### 5.8 Troubleshooting table

| Symptom | Possible causes | Checks |
|---|---|---|
| Regular cycle on PV with constant SP; OP triangular | Stiction (5.1), positioner deadband | POS against OP plot; cycle stops in MAN; small-step test; positioner friction |
| POS moves in steps while OP ramps (TV-301, TV-302, TV-303, LV-501) | Stiction, packing over-tightened, actuator friction | Packing torque, stem condition, diaphragm, air supply |
| Converter bed temperatures cycling | TV-301/302/303 stiction, or converter limit cycle from low inlet temperature, pressure or activity | Put the quench loop in MAN; if the cycle persists it is process; check `TI-301`, `PI-201`, `AI-103` |
| POS does not follow OP, PV deviates, OP saturated | Air supply loss, positioner or I/P failure, linkage broken | Local indicator, supply and actuator pressure, positioner alerts |
| Readback constant while OP moves, PV still responds | Frozen readback, transmitter fault | Field indicator; related PV response; tag quality |
| All tags on one node bad | DCS communications outage | Node status; not a valve fault |
| `LV-501.POS` rising for the same `FI-502` | Trim erosion, flashing damage, changed downstream pressure | Long-term trend, noise and vibration, trim inspection |
| Level in V-502 falls with LV-501 closed | Seat leakage on LV-501, bypass passing | Closed-valve test, bypass valve check |
| `FIC-503.OP` drifting up at constant flow | Partial plugging or erosion of FV-503 trim | Trend, trim inspection, upstream strainer if fitted |
| Loop pressure cycling with `FIC-101.PV` | FV-101 stiction | PV against OP plot for FIC-101; `JI-101` cycle |
| Gas detected at gland or bonnet | Packing or gasket leak | Gas test; leak procedure; packing torque |
| OP pinned at limit, PV away from SP | Saturation from process change, undersized valve | Process causes (activity, preheat, throughput, inerts), sizing review |

## 6. Spare parts and consumables

The following spares are typical for this class in high-pressure hydrogen and ammonia service. Hold them per valve model, matched to the valve datasheets. Quench valves TV-301, TV-302 and TV-303 can often share spares where the model and trim are identical; verify against the datasheets.

**Critical spares (long lead time, needed to restore control)**
- Complete trim sets (plug, stem, seat ring, cage or stack) per valve model. For LV-501, include hardened or anti-cavitation trim for flashing ammonia. For FV-503, include low-Cv hardened trim.
- Complete smart positioner, pre-configured or with configuration backup, one per positioner model.
- Actuator diaphragm or piston seal kits and spring sets.
- Stems, separately where trim sets are not stocked complete.

**Maintenance spares**
- Packing sets (graphite or specified high-temperature packing for TV-301, TV-302, TV-303; ammonia-compatible packing for LV-501 and FV-503), and live-loading spring sets where fitted.
- Body-bonnet gaskets and seal rings for the pressure rating (spiral-wound or ring-type joints as specified).
- Flange gaskets for the line connections.
- Bonnet and flange stud bolts and nuts, of material and grade suited to hydrogen service.
- Positioner feedback linkage kits and mounting kits.
- I/P converters and pneumatic relays where separate from the positioner.
- Instrument air filter regulators, filter elements and gauges.
- Solenoid valves and coils for valves with a trip function.
- Limit switches or position transmitters where fitted.

**Consumables**
- Packing lubricant and anti-seize compound compatible with the process and the packing material.
- Valve lapping compound for seat refurbishment.
- Instrument tubing and fittings, of the specified material and size.
- Leak detection fluid, and calibration gas for portable H2 and NH3 detectors.
- Tags and seals for valve and positioner configuration records.
