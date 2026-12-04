# Vessel operation and maintenance manual, Urea plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| MAN-VESSEL | A | 2024-03-15 | Demo Fertilizers, Technical Department | OEM documentation, reviewed by Reliability Engineering |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| A | 2024-03-15 | First issue |

## 1. Scope and description

### 1.1 Equipment covered

This manual covers the three items in the Urea plant (UREA) that belong to the vessel equipment class (ISO 14224 class VE):

| Equipment | Service | Unit | Criticality |
|---|---|---|---|
| D-401 | HP condenser LP steam drum | HP synthesis loop (hp_synthesis) | Medium |
| T-501 | Carbamate tank | LP recirculation (lp_recirculation) | Medium |
| T-601 | Urea solution tank | Evaporation (evaporation) | Medium |

None of these vessels contains a reaction, internals that transfer heat, or rotating parts. Each one provides holdup, phase separation or buffer capacity between two process steps. How well each vessel performs depends on its level and pressure instrumentation and on the control loops built on that instrumentation.

### 1.2 D-401 HP condenser LP steam drum

D-401 is the steam drum on the shell (steam) side of the HP carbamate condenser E-202. Carbamate formation in E-202 releases heat, and that heat boils water on the steam side. The steam-water mixture rises to D-401. Steam separates in the drum and leaves through the export valve PV-401 to the site LP steam system. Water returns to E-202 by natural circulation. Boiler feedwater makes up the steam exported.

The design drum pressure is 4.5 bar a, with a saturation temperature of about 146 degC. The drum pressure sets the temperature of the boiling water on the steam side of E-202. The drum pressure therefore controls how much carbamate condenses in E-202, and through that the synthesis pressure. PIC-201 holds synthesis pressure by moving PV-401:

- When PV-401 opens, the D-401 pressure and temperature fall, more carbamate condenses in E-202, and the synthesis pressure falls.
- When PV-401 closes, the opposite happens.

D-401 is therefore an active part of the synthesis pressure control. It is not just a utility drum.

Typical construction for D-401 is a horizontal carbon steel pressure vessel with:
- riser and downcomer nozzles to E-202
- a primary separator and a demister (wire mesh or vane pack) at the steam outlet
- a feedwater distribution pipe
- a continuous blowdown connection
- an intermittent blowdown connection
- pressure safety valves
- level gauges and level transmitters
- vent and drain connections

### 1.3 T-501 Carbamate tank

T-501 collects the carbamate solution formed in the LP decomposer and carbamate condenser E-501. In E-501, the gas from LP decomposition (at about 4 bar) is absorbed and condensed in process water supplied under FIC-502.

The carbamate recycle pump P-501 draws from T-501 and returns the solution to the HP section through the HP scrubber; the flow is measured on FI-501. LIC-501 holds the T-501 level by adjusting P-501. The T-501 holdup buffers the difference between the carbamate formed in the LP section and the carbamate returned to the HP loop.

Ammonium carbamate solution is highly corrosive, particularly when oxygen-deficient. It crystallises if it cools or becomes too concentrated. T-501 is normally built in austenitic stainless steel of urea grade. Its nozzles and level instrument connections are designed to resist plugging: heat-traced and steam-jacketed where needed, with flushing connections. Typical T-501 components are:
- the shell and heads
- inlet and pump-suction nozzles
- a vortex breaker at the P-501 suction
- a vent to the LP absorption system
- level instrumentation
- flushing and drain connections
- heat tracing or a heating coil

### 1.4 T-601 Urea solution tank

T-601 receives the urea-water solution from the LP section after carbamate decomposition in E-501. T-601 buffers this solution ahead of the vacuum evaporator E-701. LIC-601 holds the T-601 level by moving the evaporator feed valve LV-601, and the feed flow is measured on FI-601.

T-601 decouples the synthesis and LP sections from the evaporator. A short evaporator disturbance is absorbed by the T-601 level and does not travel back to the synthesis loop.

Urea solution crystallises if it cools below its saturation temperature. It also slowly forms biuret when held hot for a long time. T-601 is typically:
- an atmospheric or low-pressure stainless steel tank
- insulated, with steam heat tracing or a heating coil
- fitted with a vent and a level transmitter
- fitted with an overflow or high-level protection
- fitted with drain and flushing connections

## 2. Instrumentation and protection

### 2.1 Tags on the vessel items

| Tag | Item | Measures | Normal value (commissioning baseline) |
|---|---|---|---|
| `PI-401` | D-401 | Condenser steam drum pressure | 3.49 barg (band 3.47 to 3.51) |
| `TI-401` | D-401 | Condenser steam drum temperature | 146.0 degC (band 145.8 to 146.2) |
| `FI-401` | D-401 | LP steam export from the drum | 104.5 t/h (band 101.7 to 107.3) |
| `LIC-501.PV` | T-501 | Carbamate tank level | 50.0 % (band 49.5 to 50.5) |
| `LIC-501.SP` | T-501 | Carbamate tank level setpoint | 50.0 % |
| `LIC-501.OP` | T-501 | Demand to the carbamate recycle pump P-501 | Not given; watch trend |
| `LIC-501.MODE` | T-501 | LIC-501 mode (0 MAN, 1 AUTO) | 1 (AUTO) in normal operation |
| `LIC-601.PV` | T-601 | Urea solution tank level | 50.0 % (band 49.6 to 50.4) |
| `FI-601` | T-601 | Urea solution to the evaporator | 140.0 t/h (band 136.3 to 143.5) |

### 2.2 Related tags used for cross-checks

| Tag | Relevance | Normal value |
|---|---|---|
| `PIC-201.PV` | Synthesis pressure, controlled by PV-401 on D-401 | 139.0 barg |
| `PIC-201.OP`, `PV-401.POS` | D-401 export valve demand and position | 50.0 % (position) |
| `TI-200` | E-202 outlet / reactor inlet temperature | 165.5 degC |
| `FI-301` | Stripper bottoms to the LP section (feed to E-501, T-501 and T-601) | 156.0 t/h |
| `FIC-502.PV` | Process water to E-501 | 20.6 t/h |
| `FI-501` | Carbamate recycle from T-501 via P-501 | 36.3 t/h |
| `LIC-601.SP`, `LIC-601.OP`, `LIC-601.MODE` | T-601 level loop | SP 50.0 % |
| `FI-702`, `AI-701`, `AI-702` | Melt flow, concentration and biuret downstream of T-601 | 92.1 t/h, 99.7 wt%, 0.80 wt% |

The DCS nodes are:
- NODE-A for D-401 and the HP synthesis tags
- NODE-B for T-501, T-601 and the evaporation tags

A node communication fault marks every tag on that node bad at the same time. This affects the vessels on one node together and leaves the vessels on the other node unaffected.

### 2.3 Alarms and protection typical for this service

This plant reference gives no alarm or trip limits for these vessels. Take the configured limits from the DCS alarm database and the cause-and-effect diagrams. Typical protection for each service is described below.

**D-401**
- Pressure safety valves on the drum, sized for the full condenser duty with the steam export blocked.
- High and low drum pressure alarms on `PI-401`.
- High and low drum level alarms. A low-low level trip or interlock protects E-202 against dry-out of the steam side. The drum level instrumentation is not part of the tag set listed here; refer to the P&ID.
- Alarm on loss of export flow (`FI-401`).
- Conductivity or NH3 detection on blowdown or condensate where fitted, to detect an E-202 tube leak.

**T-501**
- High and low level alarms on `LIC-501.PV`.
- A low-low level stop or permissive on P-501 to protect the pump against loss of suction.
- High level protection against carryover into the vent system.
- Temperature monitoring of the tank contents and heat tracing, because carbamate crystallises if it cools.

**T-601**
- High and low level alarms on `LIC-601.PV`.
- A high-high level alarm or overflow to a safe location.
- A low level alarm so that the evaporator feed and E-701 are not starved.
- Heat tracing or heating coil temperature supervision to prevent crystallisation.

Do not bypass any of these protections without the site's override authorisation procedure.

## 3. Normal operation

### 3.1 D-401: what to watch

Watch `PI-401`, `TI-401` and `FI-401` together with `PIC-201.PV` and `PV-401.POS`.

| Check | Normal |
|---|---|
| `PI-401` | 3.49 barg, steady within a few hundredths of a bar |
| `TI-401` | 146.0 degC, consistent with saturation at the `PI-401` reading |
| `FI-401` | 104.5 t/h, follows plant load |
| `PV-401.POS` | About 50 %, well inside its travel |
| `PIC-201.PV` | 139.0 barg at setpoint |

`TI-401` and `PI-401` are a saturated pair. In normal operation they move together, and the baseline pairing (3.49 barg with 146.0 degC) is the reference. If the two separate, one of them is wrong. Section 5.1 describes how to confirm which one.

`FI-401` tracks the heat released by carbamate condensation in E-202. It rises and falls with:
- fresh CO2 (`FI-101`)
- fresh NH3 (`FIC-102.PV`)
- carbamate recycle (`FI-501`)

If `FI-401` falls while the plant load holds steady, check two things:
- whether more of the CO2 is passing uncondensed to the reactor R-201 (watch `TI-201`, which runs hotter when more gas reaches the reactor)
- whether E-202 is transferring less heat (fouling)

PIC-201 compensates for a fouled E-202 by opening PV-401, which lowers the D-401 pressure. A slow, sustained downward drift in `PI-401` with `PV-401.POS` creeping open is the normal signature of E-202 fouling. If PV-401 reaches full open, PIC-201 can no longer hold synthesis pressure. `PIC-201.PV` then rises and more condensation moves into the reactor.

D-401 has no level tag in this manual's set. Check the drum level at the local gauge glass on every operator round, and compare the local gauge with the DCS level indication.

### 3.2 T-501: what to watch

| Check | Normal |
|---|---|
| `LIC-501.PV` | 50.0 %, at `LIC-501.SP` |
| `LIC-501.MODE` | AUTO |
| `LIC-501.OP` | Steady, away from 0 % and 100 % |
| `FI-501` | 36.3 t/h |
| `FIC-502.PV` | 20.6 t/h at setpoint |

LIC-501 is a direct-acting, slow PI loop (Kc 2.0 % per %, Ti 900 s). A rising T-501 level speeds up P-501. The loop is tuned for averaging: it lets the T-501 level absorb disturbances and does not pass them straight back into the HP scrubber. Small, slow level swings are normal. A steady ramp in `LIC-501.OP` with the level held flat is not normal (see Section 5.3).

The carbamate returned on `FI-501` increases when the HP stripper E-201 decomposes less carbamate, for example at reduced stripper steam `FIC-301.PV` or at higher load. Expect `FI-501` to change after any change to the stripper steam or to the plant load.

The process water flow `FIC-502.PV` sets the water content of the carbamate:
- Too little water makes the solution concentrated and liable to crystallise in T-501, its level connections and the P-501 suction.
- Too much water raises the water returned to the synthesis loop (H/C ratio) and lowers reactor conversion.

Keep `FIC-502.SP` at the value set by process engineering.

### 3.3 T-601: what to watch

| Check | Normal |
|---|---|
| `LIC-601.PV` | 50.0 %, at `LIC-601.SP` |
| `LIC-601.MODE` | AUTO |
| `FI-601` | 140.0 t/h |
| `FI-702` | 92.1 t/h melt to finishing |

LIC-601 is also a direct-acting averaging loop (Kc 2.0 % per %, Ti 900 s). A rising T-601 level opens LV-601 and increases `FI-601`. The T-601 level absorbs short disturbances on either side of the tank.

Do not hold T-601 at a high level for long periods without reason. A long residence of hot urea solution raises the biuret content of the final melt. The laboratory value `AI-702` (baseline 0.80 wt%) shows such a rise only after a delay of more than an hour.

### 3.4 LP section mass balance check

The LP section balance gives a simple check on the level instruments of T-501 and T-601, using the commissioning baseline:

| In | t/h | Out | t/h |
|---|---|---|---|
| Stripper bottoms `FI-301` | 156.0 | Carbamate recycle `FI-501` | 36.3 |
| Process water `FIC-502.PV` | 20.6 | Urea solution `FI-601` | 140.0 |
| **Total** | **176.6** | **Total** | **176.3** |

At steady state the totals agree within the flow measurement accuracy, and both tank levels stay flat. A persistent imbalance with a flat level indicates one of two things:
- the level instrument is not reading the true level, or
- one of the flow meters is biased.

### 3.5 Start-up and shutdown notes specific to the vessels

The unit SOPs cover the full sequence. The vessel-specific points are listed below.

**D-401**
- Fill the drum and the E-202 steam side with boiler feedwater to normal level before E-202 receives any process heat.
- Vent air from the drum during warm-up.
- Raise the drum pressure gradually. Keep PV-401 closed or in manual until the drum is near its normal pressure, then hand pressure control to PIC-201.
- On shutdown, keep the drum level and the feedwater supply in service until the E-202 process side is cooled or drained. Releasing the drum pressure quickly while the process side is still hot causes a large and sudden fall in synthesis pressure.

**T-501**
- Put the heat tracing in service and confirm it is warm before carbamate is introduced.
- Start the process water `FIC-502` before the LP section receives gas, so that the first carbamate formed is dilute.
- On a planned shutdown, pump T-501 down as far as the low-level protection allows. Flush T-501, P-501 and the level connections with process water or condensate. A shut-down T-501 left full of cold carbamate will crystallise.

**T-601**
- Put the heat tracing in service before filling.
- On a stop longer than a short interruption, keep T-601 heated or drain and flush it with condensate. Flush the LV-601 line and the level connections as well.

## 4. Maintenance

### 4.1 Preventive maintenance intervals

| Task | Interval |
|---|---|
| Level instrument cross-check (gauge glass against transmitter) | Weekly |
| Demister differential pressure review | Monthly |
| Internal visual inspection | 4 years, at turnaround |

### 4.2 Inspection methods

**D-401 (carbon steel steam drum)**
- Perform internal visual inspection of the shell, heads, welds, nozzles, demister, feedwater distributor and separators. Look for corrosion, oxygen pitting, deposits and erosion at the riser entries.
- Measure wall thickness by ultrasonic testing at fixed, marked locations, and compare against previous readings.
- Perform wet fluorescent magnetic particle testing of the internal welds and nozzle welds where specified by the inspection plan.
- Inspect the demister for damage or plugging. A damaged demister causes water carryover in the exported steam.
- Remove, test and recertify the pressure safety valves according to the statutory inspection scheme.
- Check the level gauge glasses and level instrument bridles for scale and blockage.

**T-501 (carbamate service, stainless steel)**
- Perform internal visual inspection for general corrosion, pitting, intergranular attack at welds and crevice corrosion under deposits. Pay particular attention to the liquid-vapour interface, the vent nozzle and the stagnant zones.
- Measure wall thickness by ultrasonic testing at marked points. Measure ferrite content and perform dye penetrant testing on welds where the inspection plan calls for it.
- Inspect the level instrument nozzles and the P-501 suction nozzle and vortex breaker for crystal build-up.
- Check the heat tracing or heating coil for leaks and for cold spots.

**T-601 (urea solution, stainless steel)**
- Perform internal visual inspection for corrosion, deposits and crystal build-up on walls and nozzles.
- Measure wall thickness by ultrasonic testing at marked points.
- Inspect the heating coil or tracing and the insulation, and check the vent for blockage.

**External inspection (all three vessels)**
- Check insulation and cladding condition.
- Inspect for corrosion under insulation, in particular at insulation damage, at supports and at nozzles on D-401.
- Check foundation bolts and supports.
- Inspect earthing.

### 4.3 Condition monitoring between shutdowns

| Item | Monitored parameter | What a change indicates |
|---|---|---|
| D-401 | `PI-401` trend at constant `PIC-201.PV` and load | A slow fall with `PV-401.POS` opening indicates E-202 fouling. |
| D-401 | `TI-401` against `PI-401` saturation pairing | Separation indicates transmitter bias or a non-condensable build-up. |
| D-401 | `FI-401` against plant load | A fall at steady load indicates reduced condenser duty or a meter fault. |
| D-401 | Blowdown and steam quality (laboratory) | NH3 or a raised pH and conductivity indicate an E-202 tube leak. Raised silica or solids indicate a feedwater problem. |
| T-501 | `LIC-501.OP` against `FI-501` | An increasing pump demand for the same flow indicates suction restriction or crystallisation. |
| T-501, T-601 | LP mass balance (Section 3.4) | A persistent imbalance indicates level or flow instrument drift. |
| T-601 | `LIC-601.OP` against `FI-601` | A change in this relationship indicates LV-601 trim wear or partial blockage. |
| All | Thermographic survey of heat tracing and insulation | Cold spots show where crystallisation risk is high. |
| All | Corrosion coupons or probes where fitted | Show the corrosion rate trend. |

Before using a trend for any decision, check the tag quality and the timestamps. Historian records may contain:
- stuck readings that repeat with good quality
- single-sample spikes
- periods marked bad during DCS node communication outages

These are not process events.

### 4.4 Isolation and safety precautions

**General**
- Work only under a permit to work.
- Isolate by positive isolation (blinds or removed spool pieces) on every process, steam, feedwater, process water, vent and drain connection before vessel entry.
- Valve isolation alone is not acceptable for entry.
- Lock out the heat tracing and any heating coil supply.

**D-401**
- Depressurise through the normal vent. Confirm zero pressure on the local gauge as well as on `PI-401`.
- Cool down and drain the drum.
- Isolate E-202 on the steam side. If E-202 tube integrity is in doubt, treat the drum water as possibly contaminated with NH3 and carbamate.
- Consider the hot surfaces and the residual steam.

**T-501**
- Carbamate solution releases NH3 and CO2 when depressurised or heated. NH3 is toxic. Carbamate causes chemical burns.
- Drain to the designated recovery system.
- Flush with process water or condensate until the flush water is clear and close to neutral.
- Gas-test for NH3 and oxygen before entry and continuously during work.
- Wear the specified chemical protective equipment and carry escape respirators when breaking containment.

**T-601**
- Hot urea solution causes burns and solidifies in lines.
- Drain hot, then flush with condensate.
- Gas-test for NH3 before entry, because residual carbamate and NH3 may be present.

**Confined space**
- Apply full confined-space entry rules: atmospheric testing, a standby attendant, a rescue plan and ventilation for all three vessels.

**Pressure safety valves**
- Remove pressure safety valves from D-401 only when D-401 is isolated and depressurised.
- Never operate D-401 with a pressure safety valve isolated.

### 4.5 Acceptance criteria after work

- All inspection findings are dispositioned by the inspection engineer. Wall thickness is above the minimum required thickness on the vessel data sheet.
- Any repair welding is done to an approved procedure. On stainless steel in carbamate and urea service, verify the ferrite content and corrosion resistance of the weld to the specification. Pressure-test according to the code where required.
- All blinds are removed and recorded on the isolation register.
- All gaskets are new and bolting is tightened to the specified torque.
- Pressure safety valves are refitted with valid test certificates, and their inlet and outlet isolations are locked open.
- Level instruments are calibrated and checked against the local gauge at two levels at least. Pressure and temperature transmitters are checked against a reference.
- Heat tracing is proven warm along its full length before process fluid is introduced into T-501 or T-601.
- Leak test at start-up: no leaks at flanges and manways at operating conditions, and a hot bolt retorque where specified.
- First hours in service:
  - D-401: `PI-401` and `TI-401` back to their saturated pairing.
  - T-501 and T-601: `LIC-501.PV` and `LIC-601.PV` holding at setpoint in AUTO.
  - The LP mass balance in Section 3.4 closes.

## 5. Failure modes and troubleshooting

### 5.1 Transmitter bias or drift

**Mechanism.** A level, pressure or temperature transmitter on D-401, T-501 or T-601 reads consistently high or low. Typical mechanisms are:
- zero shift
- loss of fill fluid in a remote seal
- partial blockage or crystals in an impulse line or level nozzle
- condensate leg changes on a differential-pressure level
- density change of the process fluid against the calibration density

Carbamate and urea service are particularly prone to crystal build-up in level connections, which shifts the reading slowly.

**Early symptoms on the tags.**
- *D-401:*
  - `PI-401` and `TI-401` no longer agree with the saturated pairing of the baseline (3.49 barg with 146.0 degC), while `FI-401`, `PIC-201.PV` and `PV-401.POS` are unchanged.
  - A biased `PI-401` does not move the process, because PIC-201 controls the synthesis pressure, not the drum pressure. It misleads the operator only.
- *T-501:*
  - `LIC-501.PV` sits at setpoint, but `LIC-501.OP` and `FI-501` have moved to a new steady value with no change in feed.
  - With a high-reading transmitter, the real level is lower than displayed. P-501 is at risk of losing suction, which shows as an erratic or falling `FI-501`.
  - With a low-reading transmitter, the real level is higher than displayed, and the tank is at risk of overfilling.
- *T-601:*
  - `LIC-601.PV` holds at setpoint while the true inventory is different. This is seen as a mismatch with the local gauge, or as a change in `FI-601` against the upstream flows.

**How to confirm.**
1. Check the tag quality and trend. Rule out a stuck reading (a flat, repeating value with good quality) and isolated spikes.
2. *D-401:* compare `PI-401` with the local pressure gauge and `TI-401` with a local thermometer or a portable contact measurement. Check which instrument agrees with saturation at the other.
3. *T-501 and T-601:* compare the DCS level with the local level gauge or an independent level measurement.
4. Close the LP mass balance (Section 3.4) over a steady period. If the balance closes on the flow meters while the level drifts slowly in the field, the level transmitter is biased.
5. Have the instrument technician check the zero and span, the impulse lines and the seals.

**Typical causes.**
- Crystals or deposits in level nozzles or impulse lines.
- Failed heat tracing on impulse lines.
- Remote seal damage.
- Wrong density compensation.
- Ageing electronics.
- Calibration error after maintenance.

**Corrective action.**
1. For a level loop with a doubtful measurement, put the controller in MAN (`LIC-501.MODE` or `LIC-601.MODE` = 0). Hold the output at the last good value, control the level from the local gauge, and inform the shift supervisor.
2. Flush or steam out the level connections where they are designed for it.
3. Recalibrate or replace the transmitter, and check the impulse line tracing.
4. Return to AUTO only after the DCS reading agrees with the local gauge.
5. Record the correction for drift trending.

### 5.2 Feed quality upset

**Mechanism.** The fluid entering the vessel is off specification.
- *D-401:* poor boiler feedwater quality, such as dissolved oxygen, hardness, silica or oil. Or process contamination from an E-202 tube leak, with NH3 and carbamate entering the steam side.
- *T-501:* carbamate solution that is too concentrated (process water too low) or too dilute (process water too high). Or carbamate with a high content of undecomposed material because the HP stripper E-201 duty has fallen.
- *T-601:* urea solution that still contains carbamate or NH3 because decomposition in the LP section is incomplete. Or solution that is too dilute.

**Early symptoms on the tags.**
- *D-401:*
  - Rising conductivity and changing pH on blowdown and condensate laboratory results.
  - NH3 smell at drum vents.
  - Foaming and carryover. These appear as unsteady `FI-401` and a noisy drum level.
  - With an E-202 tube leak, `PIC-201.PV` may also fall unexpectedly.
- *T-501:*
  - `FI-501` rising with `LIC-501.OP` after a reduction in `FIC-301.PV` (less stripping, more carbamate to the LP section).
  - A change in `FIC-502.PV` away from setpoint.
  - Increasing pump demand for the same flow if crystals form.
  - Downstream, the reactor conversion changes. This is seen through `AIC-201.PV` and the reactor temperatures `TI-201`, `TI-202` and `TI-203` when more water is returned.
- *T-601:*
  - `AI-701` falls below 99.7 wt% at the same `TIC-701.PV` and `PIC-701.PV`, because the evaporator has more water or volatiles to remove.
  - `FI-701` (LP steam to the evaporator) rises.
  - `PIC-701.PV` becomes harder to hold if more non-condensables and NH3 reach the vacuum system.

**How to confirm.**
- Take grab samples from D-401 blowdown, the T-501 outlet and the T-601 outlet for laboratory analysis.
- Compare with the operating trend of `FIC-301.PV`, `FIC-502.PV` and `FI-301`.
- For a suspected E-202 tube leak, analyse the D-401 water for NH3 and urea.

**Typical causes.**
- Feedwater treatment upset or deaerator malfunction.
- E-202 tube leak.
- Reduced stripper steam or a stripper upset.
- `FIC-502` measurement or valve fault.
- Load change faster than the LP section can follow.

**Corrective action.**
- *D-401:*
  - Increase blowdown within the water treatment guidelines.
  - Correct the feedwater treatment.
  - If an E-202 tube leak is confirmed, reduce load, divert the exported steam if it is contaminated, and plan a shutdown for E-202 repair.
- *T-501:*
  - Restore `FIC-502.PV` to its setpoint.
  - Restore the stripper steam to its normal value.
  - Check the heat tracing.
- *T-601:*
  - Restore the LP decomposition conditions.
  - Reduce the evaporator feed through the T-601 buffer if `AI-701` cannot be held at specification. Watch `AI-702` for biuret.

### 5.3 Stuck or frozen level reading

**Mechanism.** The transmitter or its signal path stops updating while showing good quality. In a level loop, the controller sees no error and keeps its output where it was. Alternatively, it ramps the output if the frozen value differs from the setpoint.

**Early symptoms on the tags.**
- `LIC-501.PV` or `LIC-601.PV` is perfectly flat, with none of the normal small fluctuations.
- If the frozen value is off setpoint, `LIC-501.OP` or `LIC-601.OP` ramps steadily in one direction. `FI-501` or `FI-601` follows that ramp.

**How to confirm.**
- Compare with the local gauge.
- Check that the related flows show normal noise while the level does not.

**Corrective action.**
1. Put the loop in MAN.
2. Hold the outlet flow to match the inflow, using the mass balance in Section 3.4.
3. Have the transmitter repaired, then return to AUTO.

### 5.4 Crystallisation and blockage

**Mechanism.** Carbamate in T-501 or urea in T-601 crystallises where the temperature falls below the saturation temperature of the solution. This happens most often at nozzles, level connections, stagnant branches, and the P-501 and LV-601 lines. The usual triggers are a failed heat-tracing circuit, damaged insulation, too little water in the carbamate, or a stop without flushing.

**Early symptoms on the tags.**
- Level readings that drift or become sluggish.
- `LIC-501.OP` rising for the same `FI-501`.
- `LIC-601.OP` rising for the same `FI-601`.
- Erratic pump flow.

**How to confirm.**
- Field check of the heat-tracing temperature and a thermographic survey.
- Local gauge comparison.
- Pump suction pressure check.

**Corrective action.**
1. Restore the heat tracing.
2. Flush the blocked connections with hot condensate or steam as the flushing arrangement allows.
3. On T-501, raise the process water within the limits set by process engineering.
4. Do not apply steam to a closed, liquid-filled section, because the trapped liquid will expand.

### 5.5 Corrosion and wall loss

**Mechanism.**
- *T-501 and T-601:* the stainless steel loses its passive layer in contact with carbamate. Active corrosion follows, together with intergranular attack at weld zones.
- *D-401:* oxygen pitting, or flow-accelerated corrosion at the riser and downcomer nozzles.

**Early symptoms.** There are no direct process tag symptoms. The signs are:
- rising corrosion coupon or probe readings
- metal content in the product
- discoloured blowdown from D-401
- external weeping at welds

**How to confirm.** Ultrasonic wall thickness measurement and internal inspection.

**Corrective action.**
- Evaluate the remaining life.
- Repair to an approved procedure.
- On T-501 and T-601, review the passivation conditions with process engineering.
- On D-401, review the feedwater oxygen control.

### 5.6 External leakage

**Mechanism.** Gasket failure at a flange or manway, a leaking instrument connection, or a weld defect.

**Symptoms.**
- NH3 smell or detector alarms near T-501.
- Crystal deposits at flanges on T-501 and T-601.
- Steam plumes at D-401.

**Corrective action.**
1. Assess the hazard and isolate the leak if it is safe to do so.
2. Repair under a permit to work.
3. Never hot-bolt a carbamate flange that is leaking. Isolate and drain the flange first.

### 5.7 Troubleshooting table

| Symptom | Possible causes | Checks |
|---|---|---|
| `PI-401` and `TI-401` no longer agree with saturation | Transmitter bias; non-condensables in D-401 | Local gauge and thermometer; vent check |
| `PI-401` drifting down, `PV-401.POS` opening, load steady | E-202 fouling | `FI-401` trend, `TI-201` trend; plan cleaning |
| `PV-401.POS` at 100 %, `PIC-201.PV` above setpoint | E-202 heat transfer limit reached; high load | `FI-401`, `TI-201`; reduce load |
| `FI-401` falls at steady load | Less condensation in E-202; meter fault | `TI-201` rising, `PIC-201.PV`, meter check |
| NH3 in D-401 water or exported steam | E-202 tube leak | Laboratory analysis; `PIC-201.PV` behaviour |
| D-401 steam carryover, noisy level | Foaming from poor feedwater; damaged demister; high level | Water chemistry; local gauge; demister inspection |
| `LIC-501.PV` flat, `LIC-501.OP` ramping | Stuck transmitter | Local gauge; put loop in MAN |
| `LIC-501.OP` high for normal `FI-501` | Crystals at P-501 suction; level bias | Heat tracing; local gauge; pump suction pressure |
| `FI-501` rising with `LIC-501.OP` | More carbamate from the stripper; process water high | `FIC-301.PV`, `FIC-502.PV`, `FI-301` |
| T-501 level rising, `LIC-501.OP` at 100 % | P-501 limited; feed above pump capacity | Pump condition; upstream flows |
| `LIC-601.PV` at setpoint but local gauge differs | Transmitter bias; plugged nozzle | Calibration; flush the connection |
| LP mass balance does not close | Level or flow meter bias | `FI-301`, `FIC-502.PV`, `FI-501`, `FI-601`; local gauges |
| `AI-701` low with normal `TIC-701.PV` and `PIC-701.PV` | Dilute or carbamate-bearing feed from T-601 | Grab sample at T-601; LP section conditions |
| `AI-702` rising | Long residence in T-601 or E-701; high temperatures | `LIC-601.PV` level; `TIC-701.PV` |
| All T-501 and T-601 tags bad together | NODE-B communication outage | DCS diagnostics; hold loops steady and use local gauges |
| All D-401 tags bad together | NODE-A communication outage | DCS diagnostics; use local gauges |

## 6. Spare parts and consumables

Hold the following critical spares for the vessel class. Match materials to the vessel data sheets: carbon steel for D-401, urea-grade stainless steel for T-501 and T-601.

**Pressure boundary**
- Manway gaskets, nozzle flange gaskets and instrument flange gaskets for each vessel, in the specified material.
- For T-501 and T-601, gaskets qualified for carbamate and urea service.
- Manway and flange bolting sets.

**Protection**
- Complete pressure safety valve spares for D-401: a valve or a cartridge, plus a soft-goods kit of seats, springs and gaskets.
- Test certificates on file for each spare.

**Level instrumentation**
- Spare level transmitters of each type in use, configured or ready to configure.
- Remote seal assemblies with capillaries for T-501 and T-601.
- Gauge glasses, mica shields and gauge glass gasket kits for D-401, T-501 and T-601.
- Level gauge isolation valves.

**Pressure and temperature instrumentation**
- Spare pressure transmitter for `PI-401`.
- Spare temperature element and thermowell gasket for `TI-401`.
- Local pressure gauges and thermometers.

**Flow measurement**
- Spare flow transmitter for `FI-401`.
- Flow element gaskets.

**Internals (D-401)**
- Demister pad or vane pack sections and their fixings.
- Feedwater distributor clamps and bolting.

**Heat tracing**
- Steam traps, tracer tubing, fittings and isolation valves for T-501 and T-601.
- Electrical tracing elements and controllers where electric tracing is installed.
- Insulation and cladding material.

**Valves on vessel connections**
- Vent, drain, flushing and blowdown valves in the vessel material.
- Packing sets for these valves.

**Corrosion monitoring**
- Corrosion coupons and coupon holders.

**Consumables**
- Ultrasonic couplant.
- Dye penetrant and magnetic particle testing materials.
- Thread lubricant suitable for stainless steel bolting.
- Flushing hoses and fittings.
- NH3 and oxygen gas-detector calibration gas.
