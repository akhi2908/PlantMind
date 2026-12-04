# Pump operation and maintenance manual, Urea plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| MAN-PUMP | A | 2024-03-15 | Demo Fertilizers, Technical Department | OEM documentation, reviewed by Reliability Engineering |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| A | 2024-03-15 | First issue |

## 1. Scope and description

### 1.1 Scope

This manual covers operation and maintenance of the pumps (ISO 14224 class PU) in the urea plant (plant code UREA). One item is in scope:

| Equipment | Description | Unit | Criticality |
|---|---|---|---|
| P-501 | Carbamate recycle pump (variable speed) | LP recirculation (lp_recirculation) | High |

This manual does not cover the full start-up and shutdown sequence of the LP recirculation unit or the HP synthesis loop. Those are in the unit SOPs. Here you will find the equipment-specific information: what to watch on P-501, how P-501 interacts with its control loop and the HP synthesis loop, how to maintain it, and how to diagnose its common failure modes.

### 1.2 Duty of P-501 in the urea plant

P-501 returns the carbamate recovered in the LP section to the HP synthesis loop:

1. Stripper bottoms from the HP stripper E-201 are let down through LV-301 to the LP decomposer and carbamate condenser E-501. E-501 runs at about 4 bar.
2. In E-501 the remaining carbamate decomposes. The released NH3 and CO2 are condensed with process water (FIC-502) and flow to the carbamate tank T-501.
3. P-501 takes suction from T-501 and pumps the carbamate solution back into the HP section through the HP scrubber. It then joins the stripper gas and fresh NH3 in the HP carbamate condenser E-202. The recycle flow is measured by `FI-501`.

P-501 lifts the solution from about 4 bar in the LP section to the synthesis pressure of about 140 bar. The differential pressure is therefore in the order of 136 bar. Only this pump closes the mass balance of the recycle loop. If P-501 stops, carbamate accumulates in T-501 and the HP loop loses its recycle water and carbamate. For this reason P-501 is classed as high criticality.

The pump runs on variable speed. Its speed demand comes from the carbamate tank level controller LIC-501 (`LIC-501.OP`). P-501 therefore pumps whatever carbamate the LP section produces and holds the T-501 level at setpoint.

### 1.3 Design and construction typical for this service

Carbamate recycle service is demanding:

- **High head, moderate flow.** The design point is a few tens of t/h against about 136 bar differential. Recycle pumps for this duty are usually multistage, high-pressure centrifugal pumps of barrel (double-casing) design. Some plants use reciprocating plunger pumps. P-501 is speed-controlled by a variable-speed drive, normally an electric motor with a frequency converter.
- **Corrosive fluid.** Ammonium carbamate solution is strongly corrosive to carbon steel and attacks austenitic stainless steels unless they are kept passive. Wetted parts are normally urea-grade austenitic or duplex stainless steels: casing, impellers, diffusers, shaft sleeves, wear rings and seal faces.
- **Crystallisation.** Carbamate solution crystallises if it cools below its crystallisation point. Casing, suction and discharge lines are heat-traced or jacketed. Flushing connections with steam condensate or process water clear the pump before and after standstill.
- **Toxic and hot fluid.** The solution releases NH3 on leakage. Shaft sealing is normally a double (pressurised) or tandem mechanical seal with an external barrier or flush system. The barrier fluid is typically clean condensate, sometimes with a quench on the atmospheric side.
- **Reverse-flow protection.** A non-return valve on the discharge protects P-501 against reverse flow from the HP section on a trip. The discharge also has block valves for isolation.
- **Minimum flow.** A minimum-flow (recirculation) arrangement back to T-501 is normally provided. It protects the pump when the level controller turns P-501 down.

### 1.4 Main components of P-501

| Component | Function | Main wear or failure points |
|---|---|---|
| Pump casing (barrel) and inner casing | Pressure containment | Corrosion, gasket leaks |
| Rotor: shaft, impellers, balance drum or disc | Develops head, balances axial thrust | Erosion, corrosion, imbalance, balance-device wear |
| Wear rings and throttle bushings | Limit internal recirculation | Clearance growth leads to capacity loss |
| Radial and thrust bearings, lube oil system | Carry rotor loads | Bearing wear, oil contamination |
| Mechanical seals with barrier or flush system | Seal shaft against process | Face wear, crystallisation on faces, barrier loss |
| Coupling | Transmits drive torque | Misalignment, element wear |
| Variable-speed drive (motor and frequency converter) | Sets speed from `LIC-501.OP` | Drive trips, overheating |
| Suction strainer | Protects pump from debris and crystals | Blockage leads to low NPSH |
| Discharge non-return valve and minimum-flow line | Reverse-flow and low-flow protection | Passing or sticking check valve |
| Heat tracing and flushing connections | Prevent crystallisation | Tracing failure leads to blockage |

## 2. Instrumentation and protection

### 2.1 Tags associated with P-501

The DCS tag directly assigned to P-501 is `FI-501`. The tags of the carbamate tank level loop and the neighbouring units are used with it to judge P-501 performance. The LP recirculation tags are on DCS node NODE-B; the HP synthesis tags are on NODE-A.

| Tag | Measures | Normal value (commissioning baseline) |
|---|---|---|
| `FI-501` | Carbamate recycle from P-501 to the HP scrubber | 36.3 t/h (normal band 34.6 to 38.0) |
| `LIC-501.PV` | Carbamate tank T-501 level | 50.0 % (normal band 49.5 to 50.5) |
| `LIC-501.SP` | Carbamate tank T-501 level setpoint | 50.0 % |
| `LIC-501.OP` | P-501 speed demand from LIC-501 | No baseline given; record the running value |
| `LIC-501.MODE` | LIC-501 mode (0 MAN, 1 AUTO) | 1 (AUTO) in normal operation |
| `FIC-502.PV` | Process water to the LP carbamate condenser E-501 | 20.6 t/h (normal band 20.1 to 21.1) |
| `FI-301` | Stripper bottoms from E-201 to the LP section | 156.0 t/h (normal band 151.9 to 160.5) |
| `FIC-301.PV` | HP steam to the HP stripper E-201 | 67.2 t/h (normal band 66.0 to 68.4) |
| `PIC-201.PV` | Synthesis pressure (P-501 discharge side) | 139.0 barg (normal band 138.7 to 139.3) |
| `AIC-201.PV` | Reactor outlet N/C ratio | 2.95 mol/mol (normal band 2.94 to 2.96) |

P-501 has no DCS tags for these quantities:

- vibration
- bearing temperature
- seal barrier pressure or level
- discharge pressure
- drive power or current

Read them from local gauges, the seal system instruments, the motor control centre or frequency converter display, and portable condition-monitoring equipment. Section 4 describes how to use them.

### 2.2 Alarms typical for this service

No alarm limits are given in this manual. The configured values are in the DCS alarm database and the safeguarding documentation. Typical alarms for a carbamate recycle pump are:

| Alarm | Purpose |
|---|---|
| T-501 level high (`LIC-501.PV`) | P-501 is not keeping up with carbamate production, or P-501 has tripped |
| T-501 level low (`LIC-501.PV`) | Risk of loss of suction head and cavitation in P-501 |
| Recycle flow low (`FI-501`) | P-501 below minimum flow, loss of capacity or tripped |
| Deviation between `LIC-501.PV` and `LIC-501.SP` | Level control not holding, often the first sign of a P-501 problem |
| Seal barrier pressure or level abnormal (local or panel) | Seal leakage or barrier system fault |
| High bearing temperature, high vibration (local or machine monitoring panel) | Bearing or rotor problem |
| Drive fault | Frequency converter or motor protection operated |

### 2.3 Trips and protective functions

The following functions are typical for this service. The safeguarding documentation gives the actual set of trips on P-501.

- **Low-low T-501 level trip.** Stops P-501 before it runs dry or cavitates heavily.
- **High-high vibration or high-high bearing temperature trip.** Where machine protection is installed.
- **Seal system trip.** On loss of barrier pressure, so that carbamate and NH3 do not escape to atmosphere.
- **Drive protective trips.** Overcurrent, motor winding temperature, converter fault.
- **Minimum-flow protection.** Recirculation to T-501 keeps P-501 above its minimum continuous flow.
- **Discharge non-return valve.** A mechanical protection, not an isolation. It prevents reverse rotation and backflow from the HP section after a trip.

A P-501 trip upsets the HP synthesis loop. The recycle to E-202 stops, the T-501 level rises and the water and carbamate balance of the synthesis shifts. Follow the unit SOP for loss of carbamate recycle. Load usually has to be reduced or the synthesis shut down if P-501 cannot be restarted quickly.

## 3. Normal operation

### 3.1 What to watch on P-501

During each shift, check on the DCS:

- **`FI-501`** steady within 34.6 to 38.0 t/h at design load.
- **`LIC-501.PV`** within 49.5 to 50.5 % of the 50.0 % setpoint, with `LIC-501.MODE` in AUTO.
- **`LIC-501.OP`** steady. Note the value with the corresponding `FI-501`. The ratio of recycle flow to speed demand is the main DCS indicator of P-501 hydraulic condition (see 5.3).
- **`FIC-502.PV`** at about 20.6 t/h. Process water is part of the liquid P-501 must pump.

During the field round on P-501, check:

- bearing housing temperature by hand-held instrument, and vibration and noise compared with the previous round
- lube oil level and condition
- seal barrier or flush system pressure and level, and any visible leakage or NH3 smell at the seals
- discharge pressure on the local gauge
- heat tracing in service on casing, suction and discharge
- no carbamate crystals at flanges, drains or vents
- motor and frequency converter showing normal current, with no alarms

### 3.2 How P-501 interacts with the level loop

LIC-501 is a direct-acting PI controller (Kc 2.0 % per %, Ti 900 s). If the T-501 level rises, `LIC-501.OP` rises, P-501 speeds up and `FI-501` increases. The controller is tuned slowly so that it averages out small inflow changes. As a result:

- At steady state, `FI-501` equals the liquid flow into T-501. That flow is the condensed carbamate from E-501 plus the process water from FIC-502.
- A slow drift in `LIC-501.OP` with constant `FI-501` and constant level means P-501 needs more speed for the same flow. This is the typical capacity-loss signature.
- Because Ti is long, a sudden loss of P-501 capacity first shows as a level rise in T-501. `LIC-501.OP` follows over several minutes.
- If `LIC-501.OP` reaches 100 % and the level still rises, P-501 is at maximum speed and cannot keep up. Act at once (see 5.3).

### 3.3 How P-501 interacts with the HP synthesis loop

The recycle flow is set by upstream conditions, not by P-501:

- **Stripper efficiency.** More carbamate left in the E-201 bottoms means more decomposition in E-501 and a larger recycle through P-501. A drop in HP steam (`FIC-301.PV`) or a higher plant load raises `FI-501`.
- **Throughput.** `FI-301` (156.0 t/h at baseline) sets the amount of stripper bottoms reaching the LP section.
- **Process water.** A higher `FIC-502.PV` raises both the recycle flow and the water returned to the reactor. More water lowers equilibrium conversion in R-201.

On the discharge side, P-501 works against the synthesis pressure `PIC-201.PV` (139.0 barg). A rise in synthesis pressure reduces the flow P-501 delivers at a given speed, and the level controller compensates. A change in recycle flow changes the NH3, CO2 and water entering E-202. This can move the reactor N/C ratio (`AIC-201.PV`). AIC-201 trims the fresh NH3 slowly and its analyzer has a sample delay, so a step in `FI-501` may show as an N/C deviation some minutes later.

### 3.4 Start-up notes specific to P-501

The unit SOP gives the full sequence. For P-501:

1. **Heat tracing.** Confirm heat tracing is in service and the casing, suction and discharge lines are warm. A cold P-501 can contain crystallised carbamate.
2. **Seal system.** Confirm the seal barrier or flush system is in service at its operating pressure before any process liquid enters the pump.
3. **Lube oil.** Check lube oil level, and any auxiliary oil pump.
4. **Flush and prime.** Flush the pump with condensate or process water as specified, then fill and vent it from T-501. Do not start P-501 with gas in the casing.
5. **Level.** Confirm the T-501 level is high enough for suction head and the suction strainer is clean.
6. **Minimum-flow path.** Confirm the minimum-flow line is open, and the discharge block valve is set as the SOP requires.
7. **Start.** Start with `LIC-501.MODE` in MAN and a low `LIC-501.OP`. Raise speed until the discharge pressure exceeds synthesis pressure and `FI-501` begins to register forward flow through the non-return valve.
8. **Transfer to AUTO.** When `FI-501` is stable and the T-501 level is controlled, put LIC-501 in AUTO.
9. **First hour.** Check vibration, bearing temperature and seal behaviour locally during the first hour of operation.

### 3.5 Shutdown notes specific to P-501

1. Reduce the recycle with the plant as the SOP sets out. Put LIC-501 in MAN before stopping P-501, so the controller does not wind up.
2. After stopping, confirm `FI-501` falls to zero and that the discharge non-return valve holds. The discharge pressure gauge should not stay at synthesis pressure on a depressurised pump once it is isolated, and the shaft must not rotate in reverse.
3. Flush P-501 and its suction and discharge lines with condensate or process water before the solution cools. Keep heat tracing on until flushing is complete.
4. Keep the seal barrier system in service until the pump is depressurised and drained.

## 4. Maintenance

### 4.1 Preventive maintenance intervals

| Task | Interval |
|---|---|
| Vibration and bearing temperature route | Monthly |
| Mechanical seal and flush plan check | Daily round |
| Lube oil change | 4,000 operating hours |
| Performance check against the pump curve (flow, head, power) | 6 months |
| Overhaul (impeller, wear rings, bearings, seal) | 24,000 operating hours or by condition |

### 4.2 Inspection methods and condition monitoring for P-501

P-501 has only one DCS tag (`FI-501`). Its condition is therefore tracked by combining DCS trends with local measurements.

**Hydraulic performance (from DCS)**

- Trend `FI-501` against `LIC-501.OP` over weeks. At similar load and synthesis pressure, the flow delivered per percent of speed demand should stay constant.
- Record the values at a reference condition: design load, `PIC-201.PV` about 139.0 barg, `FIC-502.PV` about 20.6 t/h. Compare later readings at the same condition.
- A rising speed demand for the same `FI-501` indicates internal wear (see 5.3).

**Vibration**

- Measure overall velocity and acceleration spectra on all bearing housings, in horizontal, vertical and axial directions, with a portable analyzer or the installed monitoring system.
- Always measure at the same points and at a recorded speed. P-501 runs at variable speed, so compare readings at similar speeds.
- Assess against the OEM limits and ISO 20816 (or ISO 10816) evaluation zones.
- Look for bearing defect frequencies, running-speed harmonics (unbalance, misalignment) and vane-pass components (hydraulic problems).

**Bearing temperature and lubrication**

- Measure bearing housing temperature with a contact probe or thermography, and note the trend.
- Sample the lube oil for water, particles and wear metals.
- Carbamate or NH3 in the oil indicates seal leakage on the bearing side.

**Seal system**

- Log barrier or flush pressure, reservoir level and the top-up quantity.
- A rising top-up rate means leakage to the process or to atmosphere (see 5.2).

**Drive**

- Log motor current or power from the frequency converter at the reference condition.
- More power per t/h of `FI-501` at the same discharge pressure indicates a loss of hydraulic efficiency.

**Visual and thickness checks**

- Inspect for carbamate deposits, external corrosion and tracing faults.
- During shutdowns, check wall thickness at suction and discharge nozzles and in the casing where accessible.

**Data quality**

Before acting on a `FI-501` trend, check that it is real process data:

- An outage on node NODE-B marks all LP section tags bad at once.
- A stuck reading repeats the same value with good quality. Compare with `LIC-501.PV` and `LIC-501.OP`, which should still move.
- A single-sample spike that returns at once is not a pump event.

### 4.3 Isolation and safety precautions for work on P-501

Carbamate solution is hot, corrosive and releases NH3. P-501 is connected to the synthesis loop at about 140 bar. Observe the following for any work on P-501:

1. **Plan for the plant impact.** The asset register lists one carbamate recycle pump, P-501. Any work that requires P-501 to be isolated stops the carbamate recycle. Coordinate it with an HP synthesis shutdown or other operating arrangement defined in the unit SOP.
2. **Positive isolation from the HP side.** Close the discharge block valve and the minimum-flow valve, and use double block and bleed or spades as the permit requires. Do not rely on the discharge non-return valve for isolation.
3. **Isolate the suction from T-501.** Close and secure the suction valve.
4. **Electrical isolation.** Isolate the motor at the switchgear and lock the frequency converter out. Prove zero energy before work starts.
5. **Depressurise and drain.** Drain to the closed drain or recovery system, not to grade.
6. **Flush.** Flush with condensate or process water until the drains run clean, to remove carbamate and NH3. Crystals left in the casing will block the pump and release NH3 when disturbed.
7. **Seal system.** Depressurise and isolate the seal barrier or flush system before removing the seal.
8. **Gas test.** Test for NH3 at the work location before opening the pump and during work.
9. **Personal protective equipment.** Wear chemical-resistant gloves, face shield and protective clothing. Have respiratory protection suitable for NH3 available or worn as the permit requires. Know the location of the nearest safety shower.
10. **Heat tracing.** Isolate heat tracing on the parts being worked on. Allow hot parts to cool before handling.
11. **Lifting.** The barrel casing and rotor of a high-pressure multistage pump are heavy. Use approved lifting points and the OEM rotor-handling fixtures.

### 4.4 Acceptance criteria after work on P-501

Return P-501 to service only when all of the following are met:

| Check | Acceptance |
|---|---|
| Alignment of drive and pump | Within OEM tolerances, checked after the pump is connected to its piping and after the run-in |
| Seal system | Barrier or flush pressure stable at operating value, no visible leakage at the seals, no abnormal top-up |
| Casing and flange joints | No leaks at operating pressure, gas test clear for NH3 |
| Vibration | Within OEM limits and the acceptable zone of ISO 20816, no new spectral components compared with the last good reading |
| Bearing temperature | Stabilised and consistent with previous good operation |
| Hydraulic performance | `FI-501` against `LIC-501.OP` back to the recorded reference relationship at similar load and `PIC-201.PV` |
| Level control | `LIC-501.PV` held at the 50.0 % setpoint within the normal band 49.5 to 50.5 % with LIC-501 in AUTO |
| Non-return valve | Holds against synthesis pressure on stop, no reverse rotation |
| Heat tracing and insulation | Restored and in service |
| Records | Measured clearances, replaced parts and run-in readings entered in the maintenance system |

## 5. Failure modes and troubleshooting

### 5.1 Bearing wear on P-501

**Mechanism.** The radial and thrust bearings of P-501 degrade from fatigue, lubricant contamination (water, process liquid, particles), loss of lubrication, misalignment or high axial thrust. High axial thrust results from balance-drum or balance-disc wear. Carbamate leaking past the inboard seal into the bearing housing accelerates the damage.

**Early symptoms.** The early signs do not show on the DCS. Look for:

- rising vibration on the bearing housing, first in the high-frequency (acceleration) range and later as running-speed harmonics
- rising bearing temperature
- abnormal noise
- discoloured or contaminated lube oil

`FI-501` and `LIC-501.OP` stay normal until the damage is advanced.

**How to confirm.**

1. Take a vibration spectrum. Compare with previous readings at a similar speed and look for bearing defect frequencies.
2. Measure housing temperature on both bearings.
3. Take an oil sample for wear metals and water.
4. Check axial displacement, where measured. Rising axial movement points to thrust-bearing or balance-device problems.

**Typical causes.**

- Lube oil contaminated by water or carbamate.
- Low oil level.
- Misalignment after maintenance or from pipe strain.
- Worn balance device raising thrust load.
- Prolonged operation far from the best efficiency point, either at low flow on minimum recirculation or at maximum speed.

**Corrective action.**

- Raise monitoring frequency and correct oil condition at once (change oil, find the water or carbamate source).
- Check alignment and pipe strain.
- Plan bearing replacement for the next opportunity when vibration or temperature trends upward.
- If the trend accelerates, or local alarms reach trip levels, reduce plant load and stop P-501 in a controlled way according to the unit SOP.

### 5.2 Seal leakage on P-501

**Mechanism.** The mechanical seals of P-501 lose sealing through:

- seal face wear
- crystallisation of carbamate on the faces after a cold standstill or loss of flushing
- elastomer damage from heat or chemical attack
- thermal distortion
- loss of barrier pressure

Leakage can go inward (barrier fluid into the process) or outward (carbamate and NH3 to atmosphere or into the bearing housing).

**Early symptoms.**

- A change in barrier or flush flow, or in the top-up of the barrier reservoir. Higher consumption indicates leakage across the inboard faces.
- A rising reservoir level or pressure indicates process leaking into the barrier system.
- NH3 smell near the pump, drips or white carbamate deposits at the seal gland.
- Carbamate or NH3 in the bearing lube oil.
- With a large leak, loss of capacity: `FI-501` falls for the same `LIC-501.OP`, or `LIC-501.OP` rises to hold `FI-501` and the T-501 level.

**How to confirm.**

1. Check the seal system gauges and reservoir level and record the top-up rate.
2. Gas test around P-501 with a portable NH3 detector.
3. Inspect the gland and drain for deposits.
4. Analyse the barrier fluid for NH3 or urea if a sample point exists.

**Typical causes.**

- Start-up without flushing after a cold standstill.
- Loss of heat tracing.
- Barrier system out of service or at too low a pressure.
- Running P-501 dry or cavitating, which damages seal faces.
- High vibration from a bearing or alignment problem.
- End of seal life.

**Corrective action.**

- Restore barrier pressure and flushing.
- If leakage to atmosphere is confirmed, cordon off the area, keep personnel out of the NH3 hazard zone and follow the site gas release procedure.
- A small, stable leak may be held under increased monitoring until a planned stop.
- A growing leak, or any leak with a toxic exposure risk, requires a controlled shutdown of P-501 and the recycle according to the unit SOP.
- Replace the seal cartridge, and find the root cause before restarting.

### 5.3 Capacity loss of P-501

**Mechanism.** P-501 delivers less flow or head than expected at a given speed. Causes include:

- internal recirculation through worn wear rings, throttle bushings or balance device
- impeller erosion or corrosion
- partial blockage of the suction strainer or impeller passages by crystals or debris
- gas in the suction
- a passing minimum-flow valve recirculating part of the flow back to T-501

**Early symptoms on the tags.** The level controller hides the loss at first by raising speed:

- `LIC-501.OP` trends slowly upward while `FI-501` and `LIC-501.PV` stay at their normal values (36.3 t/h and 50.0 %).
- Drive power per t/h of `FI-501` rises at the same `PIC-201.PV`.
- When the speed margin is used up, `LIC-501.OP` reaches 100 %, `LIC-501.PV` rises above its normal band 49.5 to 50.5 % and `FI-501` falls below 34.6 t/h.
- In the HP loop, less recycle reaches E-202. The water and carbamate balance shifts and `AIC-201.PV` may move from 2.95 mol/mol while AIC-201 trims the fresh NH3.

**How to confirm.**

1. Rule out a change in duty before blaming P-501:
   - A higher `PIC-201.PV` raises the head P-501 must deliver.
   - Lower `FIC-301.PV` or higher `FI-301` increases the carbamate reaching the LP section.
   - Higher `FIC-502.PV` increases the liquid to be pumped.
2. Compare `FI-501` against `LIC-501.OP` with the recorded reference at a similar condition.
3. Check the local discharge pressure, the suction strainer differential and the drive power.
4. Check that the minimum-flow valve is closed or at its normal position.
5. Cross-check `FI-501` itself. A drifting flow transmitter can look like a capacity loss. With the T-501 level steady, the pump outflow must equal the inflow to T-501, so a mass balance over the LP section (`FI-301`, `FIC-502.PV`, urea solution leaving to T-601) shows whether the `FI-501` reading is plausible.

**Typical causes.**

- Wear ring and bushing wear over time.
- Erosion or corrosion of the impellers.
- Suction strainer blocked by carbamate crystals.
- Low T-501 level or a solution near its boiling point in the suction, which causes gas and cavitation.
- Passing minimum-flow or check valve.

**Corrective action.**

- Clean the suction strainer if its differential is high. This can only be done with P-501 isolated, so plan it with the HP loop.
- Correct the T-501 level and check suction conditions.
- Close a passing recirculation valve.
- If wear is confirmed, plan an overhaul with replacement of wear rings, bushings and, if needed, impellers and balance device.
- Until then, monitor `LIC-501.OP` margin closely and limit plant load so that P-501 keeps speed reserve.

### 5.4 Cavitation and loss of suction on P-501

**Mechanism.** The available suction head at P-501 falls below what the pump requires. Vapour forms in the impeller eye and collapses further in, eroding the impeller and causing vibration. Common reasons are:

- low T-501 level
- blocked suction strainer
- a hot solution close to boiling
- gas carried over from E-501

**Symptoms.**

- Erratic `FI-501` and an unsteady `LIC-501.OP`.
- Crackling noise at the pump.
- Broadband high-frequency vibration.
- Fluctuating local discharge pressure.
- In severe cases, seal damage (see 5.2).

**Confirmation and action.**

1. Check `LIC-501.PV` against its normal band and the strainer differential pressure.
2. Check E-501 operation and process water flow (`FIC-502.PV`), since too little water leaves the solution near its vapour point.
3. Restore level and suction conditions.
4. Do not run P-501 for long periods in cavitation.

### 5.5 Crystallisation and blockage of P-501

**Mechanism.** Carbamate solution crystallises in P-501 or its lines when it cools. This happens with heat tracing out of service, a stopped pump left unflushed, or stagnant sections such as the minimum-flow line and instrument connections.

**Symptoms.**

- P-501 does not deliver flow on start-up: `FI-501` stays at zero while speed rises.
- The rotor is hard to turn by hand.
- High drive current.
- Blocked drains and instrument impulse lines.

**Confirmation and action.**

1. Check tracing temperatures and flushing records.
2. Do not force the start.
3. Steam out or flush the pump and lines with hot condensate as the SOP describes, until the rotor turns freely.
4. Repair the tracing.

### 5.6 Discharge non-return valve failure on P-501

**Mechanism.** The non-return valve on the P-501 discharge passes or sticks. A passing valve allows backflow from the synthesis loop at about 139 barg into a stopped P-501. This can cause reverse rotation, overpressure of the suction side and a release through the seals.

**Symptoms.**

- `FI-501` reading near zero or erratic with P-501 stopped.
- Reverse rotation after a trip.
- Suction pressure rising.
- T-501 level rising faster than expected after a stop.
- Seal leakage after stops.

**Confirmation and action.**

1. Close the discharge block valve at once after any trip where backflow is suspected.
2. Inspect and repair the valve at the next opportunity.
3. Test closure as part of the post-maintenance acceptance (see 4.4).

### 5.7 Drive faults on P-501

**Mechanism.** The motor or frequency converter trips or limits output, for example on overcurrent, overtemperature or a converter fault.

**Symptoms.**

- `FI-501` falls sharply while `LIC-501.OP` continues to rise.
- The T-501 level rises.
- A drive fault is shown locally or at the switchgear.

**Confirmation and action.**

1. Read the fault log in the converter.
2. Check whether high current results from a mechanical cause (bearing failure, crystallisation, rubbing) before resetting.
3. Restart P-501 only after the cause is found, and follow the unit SOP for loss of recycle meanwhile.

### 5.8 Troubleshooting table for P-501

| Symptom | Possible causes | Checks |
|---|---|---|
| `LIC-501.OP` rising slowly, `FI-501` and `LIC-501.PV` normal | Internal wear, partial strainer blockage, passing minimum-flow valve, higher synthesis pressure | `PIC-201.PV` trend, strainer differential, minimum-flow valve position, drive power per t/h |
| `LIC-501.PV` above normal band with `LIC-501.OP` at 100 % | P-501 capacity exhausted, more carbamate from the LP section, higher `FIC-502.PV` | `FI-501` against reference, `FIC-301.PV`, `FI-301`, `FIC-502.PV` |
| `FI-501` falls sharply, level rising | P-501 trip, drive fault, seal system trip, low-low level trip | Pump running status, drive fault log, seal system, local alarms |
| `FI-501` erratic, `LIC-501.OP` unsteady | Cavitation, gas in suction, low T-501 level | `LIC-501.PV`, strainer differential, noise and vibration at P-501, E-501 operation |
| `FI-501` flat with good quality while `LIC-501.OP` moves | Stuck transmitter reading | Compare with level and speed trends, check transmitter locally |
| All LP section tags bad at the same time | Node NODE-B communication outage | DCS system status, confirm P-501 running locally |
| Rising bearing vibration or temperature, flow normal | Bearing wear, lube contamination, misalignment, high axial thrust | Vibration spectrum, oil sample, alignment, axial position |
| Barrier fluid consumption rising | Inboard seal leakage to process | Barrier pressure and reservoir trend, seal inspection |
| NH3 smell or deposits at seal | Outboard seal leakage | Gas test, gland inspection, barrier pressure |
| No flow on start-up, high current | Crystallised carbamate, closed valve, air-bound casing | Tracing temperatures, valve line-up, venting, rotor turns by hand |
| Reverse rotation or pressure rise after stop | Passing discharge non-return valve | Close discharge block valve, inspect check valve |
| `AIC-201.PV` deviating after a recycle change | Step change in `FI-501` shifting the HP loop balance | `FI-501` trend, `LIC-501.OP`, AIC-201 output response |

## 6. Spare parts and consumables

Critical spares for P-501 follow from its high criticality and from its role as the only listed carbamate recycle pump. Long-lead items should be agreed with the OEM and held according to the site spares policy.

**Rotating element and internals**

- Complete spare rotor (cartridge or bundle) for the barrel pump, balanced and ready to install, to shorten the shutdown on major failure
- Impellers, diffusers, wear rings, throttle bushings and balance drum or disc with its sleeve, in the original urea-grade material
- Shaft sleeves and keys

**Bearings and lubrication**

- Radial and thrust bearings, complete sets
- Bearing housing seals and oil deflectors
- Lube oil of the grade specified by the OEM, and oil filter elements where fitted

**Sealing**

- Mechanical seal cartridges for both ends, complete, and seal repair kits (faces, elastomers, springs)
- Seal barrier or flush system spares: filters, check valves, level and pressure gauge parts
- Casing, cover and nozzle gaskets and O-rings in materials suitable for carbamate service

**Valves and piping items**

- Discharge non-return valve internals (disc or plate, seat, hinge or spring)
- Suction strainer elements and gaskets
- Minimum-flow valve trim and packing

**Drive**

- Flexible coupling element set and coupling bolts
- Frequency converter spare modules recommended by the manufacturer (power modules, control boards, cooling fans)
- Motor bearings

**Consumables**

- Steam condensate or process water supply for flushing (utility, not stored)
- Alignment shims
- Thread lubricant and anti-seize compounds compatible with stainless steels
- Heat tracing repair materials
- Personal protective equipment for NH3 and carbamate work
