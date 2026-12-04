# Compressor operation and maintenance manual, Urea plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| MAN-COMPRESSOR | B | 2025-04-10 | Demo Fertilizers, Technical Department | OEM documentation, reviewed by Reliability Engineering |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| B | 2025-04-10 | First issue |

## 1. Scope and description

### 1.1 Scope

This manual covers the operation and maintenance of the compressor equipment class (ISO 14224 class CO) in the Urea plant (plant code UREA). The class has one item:

| Equipment | Description | Unit | Criticality |
|---|---|---|---|
| K-101 | CO2 compressor | co2_compression | High |

The unit SOPs define the full start-up, shutdown and emergency sequences for the CO2 compression unit and the HP synthesis loop. This manual covers the equipment-specific operating points, condition monitoring, maintenance practice and troubleshooting for K-101.

### 1.2 Function in the plant

K-101 takes CO2 from the ammonia plant's front end via the CO2 compressor suction header. It compresses the gas to synthesis pressure and delivers it to the bottom of the HP stripper E-201. There, the fresh CO2 strips the reactor effluent and then carries the stripped NH3 and CO2 to the HP carbamate condenser E-202.

K-101 has no flow controller. PIC-100 holds the suction header pressure by moving the compressor guide vanes FV-101, so K-101 takes whatever CO2 the ammonia plant sends. The CO2 arriving depends on the ammonia plant's load: reforming and shift give about 0.25 mol CO2 per mol of makeup H2 to the ammonia loop. If the suction header pressure rises above 1.8 bar a (about 0.8 barg), the header vents to atmosphere, measured by FI-103.

The fresh CO2 flow FI-101 also sets the fresh NH3 feed. FIC-102 takes its setpoint from the design NH3/CO2 ratio times FI-101, trimmed by the reactor outlet N/C controller AIC-201. Any change in K-101 delivery therefore changes the NH3 feed to E-202 at once.

### 1.3 Design basis

| Quantity | Design value |
|---|---|
| Fresh CO2 to the HP stripper | 67.2 t/h |
| Suction pressure | 1.5 bar a (about 0.49 barg) |
| Suction header vent | above 1.8 bar a |
| Maximum capacity | 110 % of design (about 74 t/h) |
| Delivery pressure | Synthesis pressure, about 140 bar, plus line and stripper losses |
| Urea production supported | 2,200 t/d |

### 1.4 Construction typical for this service

CO2 compressors for CO2-stripping urea plants are usually multistage centrifugal machines in two or more casings, driven by a steam turbine or an electric motor through a gearbox. Typical features are:

- **Inlet guide vanes** on the first stage. On K-101 these are the capacity element FV-101. The compressor's mass flow is proportional to its suction pressure and to the guide-vane opening, up to the maximum capacity.
- **Interstage coolers and knock-out drums.** These remove the heat of compression and the condensed water. The CO2 from the ammonia plant is water-saturated. Wet CO2 condensate is carbonic acid and attacks carbon steel, so interstage drums, drains and the wetted parts of the early stages are usually stainless steel.
- **Anti-surge protection.** This is a recycle from the discharge of each section back to its suction, controlled by the machine's own anti-surge system.
- **Lube and control oil system** with pumps, coolers, filters and an overhead or accumulator rundown supply.
- **Machine monitoring system** for shaft vibration, axial position and bearing temperatures, with alarm and trip functions.

### 1.5 Components

| Component | Description |
|---|---|
| Compressor bearings | Tilting-pad or sleeve radial journal bearings and a tilting-pad thrust bearing on each casing. They are lubricated from the lube oil system and fitted with temperature elements and non-contact vibration and axial position probes. |
| Compressor shaft seals | Dry gas seals (tandem arrangement typical) or labyrinth and oil seals at each shaft end. They limit CO2 leakage to atmosphere and keep oil out of the process. Dry gas seals use filtered seal gas, a separation (barrier) gas, and primary vent flow monitoring. |

## 2. Instrumentation and protection

### 2.1 DCS tags for K-101

All K-101 tags are on DCS node NODE-C. FI-104, LI-100 and the FIC-102 loop share that node.

| Tag | Measures | Normal value (commissioning baseline) |
|---|---|---|
| `FI-100` | CO2 from the ammonia plant into the suction header | 67.4 t/h (66.0 to 68.6) |
| `PIC-100.PV` | K-101 suction pressure | 0.49 barg (0.48 to 0.49) |
| `PIC-100.SP` | K-101 suction pressure setpoint | 0.49 barg |
| `PIC-100.OP` | Demand to the guide vanes FV-101 | Not given; follows FV-101.POS |
| `PIC-100.MODE` | PIC-100 mode (0 MAN, 1 AUTO) | 1 (AUTO) |
| `FV-101.POS` | K-101 guide-vane position (capacity) | 50.2 % (49.7 to 50.8) |
| `FI-101` | Fresh CO2 from K-101 to the HP stripper E-201 | 67.3 t/h (65.9 to 68.7) |
| `FI-103` | CO2 vented from the suction header | 0.40 t/h (0.00 to 1.50) |

### 2.2 Suction pressure control PIC-100

PIC-100 is a PI controller, direct acting, with gain 40 % per barg and integral time 60 s. It executes every 10 s DCS scan.

- A rise in suction pressure opens the guide vanes FV-101, and K-101 takes more gas.
- In AUTO, PIC-100 makes K-101 follow the ammonia plant's CO2 production.
- In MAN, the vanes hold position. Any change in CO2 arriving then shows up as a change in suction pressure, and the header vents if the pressure rises far enough.

### 2.3 Machine protection typical for this service

The K-101 machine monitoring system and the driver control panel hold the following functions. Their limits are set in the vendor's settings list and the site's safeguarding documents, not in the DCS tags above. Operators see them as common alarms and trip annunciations.

| Function | Purpose |
|---|---|
| Radial shaft vibration high / high-high | Bearing wear, unbalance, misalignment, rubbing, surge |
| Axial displacement high / high-high | Thrust bearing wear or failure |
| Bearing temperature high / high-high | Bearing distress, lube oil problem |
| Lube oil header pressure low / low-low | Loss of lubrication (start of standby pump, then trip) |
| Lube oil temperature high, filter differential pressure high | Cooler or filter problem |
| Seal gas supply differential pressure low | Loss of clean seal gas to the dry gas seals |
| Primary seal vent flow or pressure high | Primary dry gas seal leakage |
| Separation gas pressure low | Risk of oil migrating into the seals |
| Surge detection / anti-surge valve open | Operation at or near the surge line |
| Interstage knock-out drum level high-high | Protects the next stage from liquid |
| Overspeed (driver) | Driver protection |
| Discharge pressure high | Protects the delivery line, or a blocked outlet to E-201 |

### 2.4 Recommended DCS alarms on K-101 tags

These alarms give early warning before the machine protection acts. Where no limit is given in the reference, set the limit from operating experience around the commissioning baseline.

- **PIC-100.PV deviation from PIC-100.SP.** A sustained deviation means K-101 is not following the CO2 supply: guide vanes at a stop, capacity limit reached, or a vane actuator fault.
- **PIC-100.PV high, approaching the vent pressure (1.8 bar a, about 0.8 barg).**
- **FI-103 above the top of its normal band (1.5 t/h).** CO2 is being lost to atmosphere and urea production is reduced.
- **FV-101.POS well above its normal band at normal FI-101.** This indicates capacity loss (see 5.3).
- **Mismatch between PIC-100.OP and FV-101.POS.** The guide-vane actuator or positioner is not following demand.
- **PIC-100.MODE change from AUTO to MAN.**
- **FI-101 low or zero.** This is a K-101 trip or loss of supply. It also cuts the NH3 feed through the FIC-102 ratio.

### 2.5 Instrument data quality

Before acting on a K-101 tag, confirm that it is valid.

- **NODE-C outage.** During a NODE-C communication outage, every K-101 tag is marked bad, together with the NH3 supply tags. Verify the machine state locally and from the machine monitoring panel.
- **Stuck reading.** A tag repeating the same value with good quality is a stuck reading. Cross-check FI-101 against FI-100 and FV-101.POS.
- **Single-sample spikes.** An isolated spike is not a process event. Do not act on it.

## 3. Normal operation

### 3.1 Normal operating window for K-101

| Check | Normal |
|---|---|
| `PIC-100.MODE` | AUTO |
| `PIC-100.PV` | 0.48 to 0.49 barg, on setpoint |
| `FV-101.POS` | 49.7 to 50.8 % at design load |
| `FI-100` | 66.0 to 68.6 t/h |
| `FI-101` | 65.9 to 68.7 t/h |
| `FI-103` | 0.00 to 1.50 t/h |
| Mass balance | FI-101 + FI-103 close to FI-100, within meter tolerance (baseline 67.3 + 0.4 against 67.4 t/h) |
| Machine panel | Vibration, axial position, bearing temperatures, lube oil and seal gas readings steady and below alarm |

### 3.2 What to watch on each round and shift

1. **Mode and setpoint.** Confirm PIC-100 is in AUTO and PIC-100.SP is at 0.49 barg.
2. **Vane position against flow.** At design load, about 50 % guide-vane opening gives about 67 t/h. Trend the ratio FI-101 / FV-101.POS. A falling ratio at constant suction pressure is the first sign of capacity loss.
3. **Capacity margin.** The capacity margin is set by the maximum capacity of K-101 (about 74 t/h), not by the vane stop. Watch FI-101 approaching this value whenever the ammonia plant raises load.
4. **Vent.** FI-103 should stay low. Rising venting at a steady FI-100 means K-101 is not taking the gas.
5. **Downstream response.** FIC-102.SP should move with FI-101. AIC-201.PV should stay near 2.95 mol/mol, and PIC-201.PV near 139.0 barg.
6. **Local checks.** Check vibration, bearing temperatures, oil levels and pressures, seal gas supply and vent readings, and interstage drum drains. Listen for abnormal noise.

### 3.3 Interaction with the rest of the plant

- **Ammonia plant load.** FI-100 follows the ammonia plant's makeup gas rate. With PIC-100 in AUTO, FI-101 follows FI-100 within a few minutes. Urea production follows ammonia plant load without operator action, up to the K-101 capacity limit.
- **NH3 ratio.** FIC-102.SP is set every scan from FI-101 and the AIC-201 output, so a step in K-101 delivery moves the fresh NH3 feed immediately. A false FI-101 reading (stuck, spiking or bad) therefore disturbs the NH3 feed and the reactor N/C ratio. If FI-101 is suspect, place FIC-102 in a safe state per the HP synthesis SOP.
- **HP stripper E-201.** HP steam to E-201 (FIC-301) is a fixed flow, not ratioed to CO2. At reduced K-101 delivery, E-201 decomposes a larger share of the carbamate. At increased delivery, more carbamate passes to the LP section and the recycle FI-501 rises.
- **Synthesis pressure.** CO2 from K-101 that does not condense in E-202 goes to the HP gas space and to the reactor R-201. More CO2, or CO2 carrying more inerts, raises the duty on E-202. PIC-201 responds by opening PV-401.
- **Reactor temperatures.** A rise in uncondensed CO2 reaching R-201 shows first as a rise in TI-201.

### 3.4 Load changes

- Let PIC-100 handle load changes in AUTO. Do not move FV-101 in MAN to change urea production. Production is set by the CO2 the ammonia plant delivers.
- Before a planned ammonia plant load increase, confirm K-101 has capacity margin to about 74 t/h. Above that, the excess CO2 vents through FI-103.
- After a load change, check that AIC-201 returns to its setpoint. Fresh NH3 moves with CO2 at once, but the AIC-201 trim acts slowly.

### 3.5 Start-up notes specific to K-101

The CO2 compression and HP synthesis SOPs give the full sequence. For K-101:

1. Confirm the lube and control oil system is running, with oil at operating temperature and pressure, and the standby pump on auto-start.
2. Establish seal gas and separation gas to the shaft seals before turning the rotor and before any process gas pressure is applied.
3. Drain the interstage knock-out drums and the casing low points. Confirm there is no liquid in the suction line.
4. Start K-101 on full recycle with the anti-surge valves open. Bring it to operating speed through the critical speeds without dwelling. Check vibration and bearing temperatures at each step.
5. With PIC-100 in MAN, open FV-101 slowly while closing the recycle. Raise discharge pressure to above synthesis pressure before routing CO2 to E-201.
6. Confirm FI-101 rises and that FIC-102.SP follows it before NH3 is admitted per the synthesis SOP.
7. When PIC-100.PV is close to PIC-100.SP, transfer PIC-100 to AUTO. Confirm FI-103 falls to its normal band.

### 3.6 Shutdown notes specific to K-101

1. Reduce load in line with the HP synthesis SOP. A loss of CO2 cuts the fresh NH3 through the FIC-102 ratio.
2. Place PIC-100 in MAN and close FV-101 progressively, opening the recycle to keep K-101 out of surge. The suction header will vent the incoming CO2 through FI-103 until the ammonia plant reduces CO2 export.
3. Isolate the discharge to E-201 before K-101 runs down, to prevent backflow of HP process gas into K-101. Check that the discharge check valve has closed.
4. Keep lube oil and seal gas in service through the rundown and until the casing is depressurised and the bearings have cooled.
5. Drain the interstage drums. Wet CO2 left standing in carbon-steel parts of the system corrodes them.

### 3.7 Trip of K-101

A trip of K-101 shows as:

- FI-101 falling to zero;
- FIC-102.SP and FIC-102.PV falling with it;
- PIC-100.PV rising until the header vents;
- FI-103 approaching FI-100.

Follow the HP synthesis emergency procedure. Confirm on the machine panel which protection acted, and do not restart K-101 until the cause is found.

## 4. Maintenance

### 4.1 Preventive maintenance intervals

| Task | Interval |
|---|---|
| Vibration analysis and bearing temperature review (online monitoring) | Weekly |
| Lube oil sample analysis | 1 month |
| Dry gas seal panel check (primary vent flow and seal gas differential pressure) | Daily round |
| Journal and thrust bearing inspection | 16,000 operating hours |
| Coupling alignment check | 16,000 operating hours or after any machine move |
| Dry gas seal cartridge replacement | 48,000 operating hours or on seal alarm |
| Major overhaul (rotor, diaphragms, labyrinths) | 6 years, at turnaround |

### 4.2 Condition monitoring and inspection of K-101

Use the following methods on K-101 as part of the controlled maintenance plan.

- **Vibration monitoring.** Trend shaft vibration (overall and filtered at running speed) and axial position from the machine monitoring system. Use spectral analysis and orbit plots to separate unbalance (1x running speed), misalignment (2x, axial), oil whirl (sub-synchronous) and rubbing.
- **Bearing temperature trend.** A slow rise at constant load and oil temperature means bearing wear or an oil supply problem.
- **Lube oil analysis.** Check viscosity, water content, particle count, wear metals and oxidation. Water in the oil points to cooler leaks or steam ingress from a turbine driver.
- **Dry gas seal monitoring.** Trend primary vent flow or pressure, seal gas filter differential pressure and separation gas supply for each seal. A rising primary vent flow is the earliest sign of seal face wear.
- **Performance monitoring from DCS tags.**
  - Trend FI-101 / FV-101.POS at constant PIC-100.PV.
  - Check the mass balance FI-100 against FI-101 + FI-103.
  - Where driver power or steam consumption is available locally, trend power per tonne of CO2 delivered.
  - A falling flow per vane opening, or rising power per tonne, indicates internal fouling, wear or leakage.
- **Interstage coolers.** Trend cooler outlet temperatures and water-side pressure drop. Inspect for scaling and tube leaks.
- **Interstage drains.** Check drain traps and level gauges on each round. Carry-over of liquid into the next stage causes erosion and corrosion.
- **Major inspection.** At a major overhaul, open the casing. Inspect the impellers, diaphragms, labyrinths, balance piston and guide-vane linkage for fouling, erosion, corrosion and rubbing marks. Carry out NDT (dye penetrant or magnetic particle) on the impellers. Measure clearances against the vendor's data sheet.

### 4.3 Isolation and safety precautions for K-101

- **CO2 hazards.** CO2 is an asphyxiant and is heavier than air. It collects in pits, trenches, the compressor house basement and around the seal vents. Gas-test before entry and wear a personal CO2/O2 monitor. Treat the area around open casing joints as a potential oxygen-deficient space.
- **Isolation.**
  - Isolate K-101 from the suction header and from the delivery line to E-201 with positive isolation (spades or double block and bleed) as defined in the site isolation standard.
  - Confirm the delivery side is at atmospheric pressure. It can be back-pressured from the HP synthesis loop at about 140 bar.
  - Lock out the driver (steam turbine trip and isolation, or electrical isolation) and the lube oil pumps when the work requires it.
- **Depressurisation.** Depressurise slowly to the vent. Rapid expansion of CO2 cools the gas strongly and can form solid CO2 and ice in valves and drains, which can block them or release suddenly.
- **Purging.** Before opening K-101, purge it with nitrogen or air as specified in the work permit. Confirm the CO2 content at the opening points.
- **Corrosion products.** Wet CO2 condensate and deposits from the interstage drums can be acidic. Wear gloves and eye protection when draining and cleaning.
- **Rotor and seals.** Handle dry gas seal cartridges only per the vendor's instructions; they are precision assemblies and must not be dismantled on site. Lock the rotor against rotation before working on couplings.
- **Guide vanes FV-101.** Put PIC-100 in MAN and isolate the actuator's power or air supply before working on the linkage. The vanes can move suddenly on a control signal.

### 4.4 Acceptance criteria after work on K-101

Before returning K-101 to service, confirm all of the following and record the results.

1. **Mechanical.**
   - Alignment is within the vendor's tolerance, and the coupling is checked.
   - Bearing clearances and thrust float are within the vendor's data sheet.
   - All instrument probes are refitted and gapped.
2. **Seals.** The dry gas seal static leak test passes. Seal gas, separation gas and primary vent readings are within vendor limits at standstill and at running speed.
3. **Guide vanes.**
   - Stroke FV-101 from 0 to 100 % in MAN. FV-101.POS follows PIC-100.OP without hysteresis or sticking, and the vane indicator agrees locally.
   - The linkage moves freely.
4. **Protection.** Every machine trip and permissive affected by the work has been function-tested and signed off.
5. **Running test.**
   - Vibration, axial position and bearing temperatures settle below alarm limits and close to the pre-work trend.
   - There is no abnormal noise or oil or gas leakage.
6. **Performance.** At design load, with PIC-100 in AUTO and PIC-100.PV at 0.49 barg:
   - FI-101 is back within 65.9 to 68.7 t/h with FV-101.POS within 49.7 to 50.8 %, or the flow-per-opening trend is restored;
   - FI-101 + FI-103 agrees with FI-100;
   - FI-103 is within 0.00 to 1.50 t/h.

## 5. Failure modes and troubleshooting

### 5.1 Bearing wear on K-101

**Mechanism.** Wear or damage of the radial or thrust bearings of K-101 from:

- oil contamination;
- low oil flow or high oil temperature;
- misalignment;
- unbalance from fouled or eroded impellers;
- thrust overload, for example from surge or a worn balance piston labyrinth;
- electrical discharge from the driver.

**Early symptoms.**

- Rising shaft vibration and bearing temperature on the machine monitoring system.
- A change in axial position for thrust bearing wear.

The DCS process tags of K-101 (FI-101, FV-101.POS, PIC-100.PV) normally show nothing until the machine trips. Bearing wear is therefore found from the machine monitoring trends and the lube oil analysis, not from the process tags.

**How to confirm.**

- Run a vibration spectrum and orbit analysis.
- Compare bearing temperatures with the oil supply temperature and with the trend at the same load.
- Check the oil analysis for babbitt metals (tin, lead) and for water.
- Check the oil filter for debris.

**Typical causes.**

- Water or particles in the lube oil.
- A fouled lube oil cooler.
- Coupling misalignment after maintenance or from pipe strain.
- Rotor unbalance from deposits.
- Repeated surge events.

**Corrective action.**

- Correct the oil quality, oil supply temperature or filter condition.
- If vibration or temperature continues to rise, reduce load. Plan a controlled shutdown of K-101 before the trip limit is reached; a trip of K-101 cuts the fresh NH3 and upsets the HP synthesis loop.
- Replace the bearings and inspect the journals and thrust collar.
- Check alignment and rotor balance before restart.

### 5.2 Seal leakage on K-101

**Mechanism.** Wear or damage of the dry gas seal faces lets CO2 leak to the vent. Other routes are labyrinth wear or a damaged oil seal. Liquid or particles in the seal gas, reverse pressure, oil ingress from a failed separation seal and slow-roll operation are common causes of face damage.

**Early symptoms.**

- A change in seal gas flow or rising primary vent flow on the seal monitoring panel.
- CO2 detected around the seal vents or bearing housings.
- Oil carry-over into the seal, seen as oil in the seal vent lines.

On the DCS tags, a significant leak shows as loss of capacity:

- FI-101 falls below FI-100 − FI-103 beyond meter tolerance;
- FV-101.POS rises to hold PIC-100.PV at the same CO2 delivery.

**How to confirm.**

- Compare the primary vent readings of each seal with their trend and with the other seals.
- Check the seal gas filter differential pressure and the seal gas supply temperature. Seal gas must be above its dew point.
- Do a local gas test at the vents.
- Check the mass balance FI-100 against FI-101 + FI-103.

**Typical causes.**

- Wet or dirty seal gas.
- Loss of separation gas, letting oil into the seal.
- Pressure reversal during start-up or shutdown.
- Excessive slow-roll time.
- Seal face wear at end of life.

**Corrective action.**

- Restore clean, dry, superheated seal gas and separation gas.
- If primary vent flow keeps rising, plan the replacement of the seal cartridge at the next opportunity.
- Shut down K-101 before the secondary seal is loaded beyond its rating, as per the vendor's limits.
- Replace seal cartridges as complete units and return the removed ones to the vendor for repair.

### 5.3 Capacity loss on K-101

**Mechanism.** K-101 delivers less CO2 for the same suction pressure and guide-vane opening. Causes include:

- fouling or erosion of impellers and diaphragms;
- worn internal labyrinths (internal recirculation);
- a passing anti-surge recycle valve;
- interstage cooler fouling (high interstage temperatures);
- seal leakage;
- a guide-vane linkage that no longer moves the vanes fully.

**Early symptoms on the tags.**

- With PIC-100 in AUTO, FV-101.POS rises above its normal band (49.7 to 50.8 %) while FI-101 stays the same. The ratio FI-101 / FV-101.POS falls from its baseline of about 1.34 t/h per % at 0.49 barg.
- Power or steam consumption per tonne of CO2 delivered rises.
- When the remaining capacity is used up, PIC-100 can no longer hold the suction pressure. PIC-100.PV rises above PIC-100.SP and FI-103 rises above 1.5 t/h. FI-101 then stays below FI-100.

**How to confirm.**

- Check the mass balance FI-100 against FI-101 + FI-103. If FI-101 is low against FI-100 with low venting, look for an internal leak or a meter error. Cross-check FI-101 against the FIC-102 ratio and the reactor N/C.
- Compare PIC-100.OP with FV-101.POS, and check the local vane indicator against FV-101.POS.
- Check the anti-surge valve positions and whether a recycle line is warm.
- Check interstage temperatures and pressures for a section that is underperforming.
- Check seal vent readings (see 5.2).

**Typical causes.**

- Deposits from the CO2 supply (see 5.4).
- Erosion from liquid carry-over.
- A passing anti-surge valve.
- Fouled interstage coolers.
- Labyrinth wear after a rub.
- A slipped vane linkage.

**Corrective action.**

- Close or repair a passing recycle valve.
- Clean the interstage coolers and correct drain trap faults.
- Restore the guide-vane linkage.
- If the loss is internal, plan an overhaul.
- Until repaired, operate K-101 at its achievable capacity. Inform the ammonia plant that CO2 above this rate will vent.
- Do not leave PIC-100 wound up at a stop without informing the shift supervisor.

### 5.4 Feed quality upset on K-101

**Mechanism.** The CO2 from the ammonia plant arrives off-specification. Examples:

- higher inerts such as H2, N2 or CH4 from a CO2 removal upset;
- liquid or solvent carry-over from the CO2 removal unit;
- higher temperature or water content;
- traces of sulfur compounds.

Light inerts lower the molecular weight of the gas, so K-101 delivers less mass for the same vane opening. Inerts also accumulate in the HP synthesis gas space. Liquids and solvent carry-over foul and erode the impellers and the interstage coolers.

**Early symptoms on the tags.**

- FV-101.POS rises at constant FI-101, or FI-101 falls at constant FV-101.POS, without a mechanical cause.
- Downstream, the HP loop responds:
  - PIC-201.PV and PV-401.POS move as the gas load on E-202 changes;
  - reactor temperatures TI-201, TI-202 and TI-203 shift;
  - AIC-201.PV drifts from 2.95 mol/mol and AIC-201.OP moves to correct it;
  - conversion falls.
- Liquid appears in the K-101 suction knock-out or interstage drums.

**How to confirm.**

- Obtain the CO2 purity and inerts analysis from the ammonia plant or the site laboratory.
- Check the ammonia plant's CO2 removal unit for upsets.
- Check the K-101 suction and interstage drums for liquid and foam.

**Typical causes.**

- CO2 removal solvent foaming or overloading in the ammonia plant.
- Regenerator upsets.
- Changes in reforming or shift that alter the gas composition.
- Failure of the CO2 cooler or separator upstream of the header.

**Corrective action.**

- Inform the ammonia plant and request correction at source.
- Drain liquids from the K-101 drums.
- If liquid carry-over is heavy, reduce K-101 load and consider venting part of the CO2 to protect K-101. Agree this with the shift supervisor per the unit SOP.
- Follow the HP synthesis SOP for inerts in the loop.
- After the upset, check the K-101 performance trend (5.3) for lasting fouling.

### 5.5 Surge on K-101

**Mechanism.** At low flow against the delivery pressure, centrifugal stages stall and the flow reverses periodically. Surge loads the thrust bearing and seals and can damage the internals.

**Symptoms.**

- Rapid oscillation of FI-101 and of the discharge pressure.
- Noise.
- Vibration and axial position spikes on the machine panel.
- Anti-surge valves opening.
- In severe cases, a K-101 trip.

**How to confirm.** Use the anti-surge controller records and the machine panel event log.

**Typical causes.**

- Guide vanes closed too far in MAN at low CO2 supply.
- A blocked or restricted delivery to E-201.
- A sudden rise in synthesis pressure PIC-201.PV.
- Anti-surge valve or controller faults.
- Low gas molecular weight from inerts.

**Corrective action.**

- Open the recycle.
- Restore PIC-100 to AUTO.
- Check the delivery line and the synthesis pressure.
- Inspect the thrust bearing and seals if surge was repeated or severe.

### 5.6 Guide-vane actuator or control fault on K-101

**Mechanism.** Possible faults are:

- a sticking or slipping vane linkage;
- a positioner or actuator fault;
- loss of the actuator supply;
- PIC-100 left in MAN.

**Symptoms.**

- FV-101.POS does not follow PIC-100.OP.
- PIC-100.PV oscillates in a limit cycle (stick-slip) or drifts away from PIC-100.SP.
- PIC-100.MODE shows 0 (MAN).
- FI-103 rises when CO2 supply increases.

**How to confirm.**

- Compare PIC-100.OP, FV-101.POS and the local vane indicator.
- With approval, make a small step in MAN and observe the response.

**Typical causes.** Linkage wear, deposits on the vane shafts, positioner calibration drift, and air or hydraulic supply problems.

**Corrective action.**

- Repair or recalibrate the actuator.
- Free and lubricate the linkage per the vendor's instructions.
- Return PIC-100 to AUTO once FV-101.POS follows PIC-100.OP.

### 5.7 Troubleshooting table for K-101

| Symptom | Possible causes | Checks |
|---|---|---|
| FV-101.POS above 50.8 % at normal FI-101 | Capacity loss, fouling, passing recycle, seal leakage, light gas from inerts | FI-101 / FV-101.POS trend; mass balance; anti-surge valve positions; seal vents; CO2 analysis |
| PIC-100.PV above SP, FI-103 above 1.5 t/h | K-101 at capacity limit; PIC-100 in MAN; vanes stuck; CO2 supply above about 74 t/h | PIC-100.MODE; PIC-100.OP against FV-101.POS; FI-100 against capacity |
| PIC-100.PV below SP, FV-101.POS low | Reduced CO2 from the ammonia plant | FI-100; ammonia plant load |
| FI-101 well below FI-100 − FI-103 | Internal or seal leak, meter fault, stuck reading | Seal vents; local gas test; repeat values on FI-101; FIC-102 and AIC-201 response |
| FI-101 oscillating, noise | Surge; delivery restriction; PIC-201.PV rise | Anti-surge records; machine panel; synthesis pressure |
| FI-101 zero, FI-103 near FI-100 | K-101 trip | Machine panel first-out; driver; lube oil; seal gas |
| Rising vibration or bearing temperature | Bearing wear, misalignment, unbalance, oil problem | Vibration spectrum; oil analysis; oil temperature and pressure; filter |
| Rising seal primary vent flow | Seal face wear; wet or dirty seal gas; oil ingress | Seal gas filter and dew point; separation gas; vent readings |
| AIC-201.PV and reactor temperatures drifting with K-101 load steady | CO2 feed quality upset; false FI-101 | CO2 analysis from the ammonia plant; FI-101 validity; FIC-102.SP |
| All K-101 tags bad | NODE-C communication outage | Local and machine panel readings; DCS system status |
| K-101 tag flat at one value with good quality | Stuck reading | Compare with related tags (FI-100, FI-101, FV-101.POS) |

## 6. Spare parts and consumables

Hold the following critical spares for K-101, as typical for a multistage centrifugal CO2 compressor in urea service. Confirm part numbers against the vendor's recommended spare parts list.

| Item | Notes |
|---|---|
| Spare rotor (each casing), complete and balanced | Long-lead item; stored vertically or in a rotor container with periodic rotation |
| Radial journal bearings, complete sets | For each bearing position |
| Thrust bearing pads and thrust collar | Including shims for float setting |
| Dry gas seal cartridges | Complete cartridges for each shaft end; returned to the vendor for repair |
| Seal gas and separation gas filter elements | Including spare coalescers |
| Labyrinth seals and balance piston labyrinth | Each casing |
| Casing and joint gaskets, O-ring kits | For casing, nozzles and seal housings |
| Coupling spares | Disc packs or diaphragms, bolts |
| Guide-vane actuator, positioner and linkage parts | For FV-101 |
| Vibration and axial position probes, extension cables, proximitors | For the machine monitoring system |
| Bearing temperature elements | For each bearing |
| Lube oil pump spares | Mechanical seals, bearings, couplings |
| Lube oil filter elements and cooler gaskets | |
| Anti-surge valve trim and actuator spares | |
| Interstage drain trap spares and drain valve trims | Stainless steel for wet CO2 service |
| Interstage cooler tube plugs and gaskets | |
| Turbine lube and seal oil to the vendor's specification | Consumable |
| Nitrogen for purging and seal buffering | Consumable, site supply |
