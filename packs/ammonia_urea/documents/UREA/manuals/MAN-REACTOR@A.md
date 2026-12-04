# Reactor (vessel with catalyst or reaction) operation and maintenance manual, Urea plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| MAN-REACTOR | A | 2024-03-15 | Demo Fertilizers, Technical Department | OEM documentation, reviewed by Reliability Engineering |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| A | 2024-03-15 | First issue |

## 1. Scope and description

### 1.1 Scope

This manual covers the urea reactor R-201 in the HP synthesis loop of the Urea plant (plant code UREA). It describes the vessel's function, construction, instrumentation, normal operation, maintenance practice, failure modes and critical spares. Full start-up and shutdown sequences are in the unit SOPs for the HP synthesis loop. This manual gives only the points specific to R-201.

R-201 is classed as "Reactor (vessel with catalyst or reaction)" (ISO 14224 class VE). R-201 contains **no catalyst**. The urea reaction is a homogeneous liquid-phase reaction. Where this manual uses the class failure mode "catalyst deactivation", it means the equivalent for R-201: loss of conversion caused by the vessel's internals or by its operating conditions.

### 1.2 Function in the process

R-201 receives a two-phase feed from the HP carbamate condenser E-202. The liquid is mainly ammonium carbamate with free NH3 and water. The gas is the CO2 and NH3 that did not condense in E-202. Inside R-201 two reactions take place:

| Reaction | Character | Effect in R-201 |
|---|---|---|
| 2 NH3 + CO2 -> NH2COONH4 (carbamate) | Fast, complete, exothermic (117 kJ/mol) | Remaining gas condenses in the bottom stage and heats it |
| NH2COONH4 <=> CO(NH2)2 + H2O | Slow, equilibrium-limited, endothermic (15.5 kJ/mol) | Converts carbamate to urea up the reactor and cools it slightly |

Dehydration of carbamate to urea is the slow step. The reactor gives it the residence time it needs: about 25 minutes in total over three stages in series. At the design N/C (NH3/CO2) ratio of 2.95 mol/mol and an H/C (H2O/CO2) ratio of 0.45 mol/mol, about 60 % of the CO2 is converted to urea.

The reactor effluent overflows to the HP stripper E-201. In E-201, fresh CO2 and HP steam strip out the unconverted carbamate and free NH3. The stripper gas goes back to E-202 and closes the HP loop.

### 1.3 Design basis

| Quantity | Design value |
|---|---|
| Urea production | 2,200 t/d |
| Synthesis pressure | 140.0 bar (PIC-201 setpoint 139.0 barg) |
| Reactor feed NH3/CO2 | 2.95 mol/mol |
| Reactor feed H2O/CO2 | 0.45 mol/mol |
| Reactor temperature, inlet to outlet | 166.0 to 183.0 degC |
| CO2 conversion | 60 % |
| Total liquid residence time | about 25 minutes |

### 1.4 Construction typical for this service

R-201 is a tall vertical high-pressure vessel. The following construction is typical for urea reactors in CO2-stripping plants:

- **Pressure shell.** A thick-walled or multi-layer carbon steel shell carries the pressure load. Carbon steel is not resistant to carbamate solution, so it must never be wetted by process fluid.
- **Corrosion-resistant liner.** A loose or plug-welded liner in urea-grade austenitic stainless steel or a high-chromium duplex/austenitic grade protects the shell. The liner holds its corrosion resistance only while it stays passive. Passivation depends on a small, continuous amount of oxygen (passivation air) in the CO2 feed.
- **Leak detection system.** Weep holes and leak detection channels between the liner and the shell carry any process leak through the liner to a monitored point. Ammonia appearing at a leak detection point means the liner is breached.
- **Internals.** Perforated (sieve) trays divide the vessel into stages. They limit back-mixing and give the gas and liquid a more even contact along the height. In this plant the internals form three process stages:
  - **Reactor bottom stage.** The feed from E-202 enters here and the remaining CO2 condenses as carbamate. This is the hottest stage, measured by TI-201.
  - **Reactor middle stage.** Most of the dehydration takes place here, measured by TI-202.
  - **Reactor top (outlet) stage.** Dehydration approaches equilibrium. The effluent and any remaining gas leave through the outlet, measured by TI-203.
- **Nozzles and closures.** High-pressure nozzles serve the feed inlet, the outlet to E-201, the thermowells, the sample connection for the AIC-201 analyser and the manway. These are typically lens-ring or welded-seal closures with lined bores.

R-201 is operated adiabatically. It has no heating or cooling surfaces. Its temperature profile is set entirely by the feed condition and the reactions.

## 2. Instrumentation and protection

### 2.1 Tags on R-201

| Tag | Measures | Normal value (commissioning baseline) |
|---|---|---|
| `AIC-201.PV` | Reactor outlet N/C ratio (analyser) | 2.95 mol/mol (normal band 2.94 to 2.96) |
| `AIC-201.SP` | Reactor outlet N/C ratio setpoint | 2.95 mol/mol |
| `AIC-201.OP` | NH3/CO2 ratio trim, sets FIC-102.SP together with FI-101 (50 % = design ratio) | No baseline; expect close to 50 % at design conditions |
| `AIC-201.MODE` | AIC-201 mode (0 MAN, 1 AUTO) | 1 (AUTO) in normal operation |
| `TI-201` | Reactor bottom section temperature | 187.3 degC (normal band 187.1 to 187.6) |
| `TI-202` | Reactor middle section temperature | 184.5 degC (normal band 184.2 to 184.7) |
| `TI-203` | Reactor top (outlet) temperature | 183.1 degC (normal band 182.8 to 183.3) |

### 2.2 Related tags used to judge R-201

R-201 has no flow or pressure instruments of its own. Its condition is judged together with the following tags in the HP loop.

| Tag | Measures | Normal value (commissioning baseline) |
|---|---|---|
| `TI-200` | Reactor inlet (E-202 outlet) temperature | 165.5 degC (band 165.3 to 165.8) |
| `PIC-201.PV` | Synthesis pressure | 139.0 barg (band 138.7 to 139.3) |
| `FI-101` | Fresh CO2 to E-201 | 67.3 t/h (band 65.9 to 68.7) |
| `FIC-102.PV` | Fresh NH3 to E-202 | 52.2 t/h (band 50.9 to 53.5) |
| `FIC-102.SP` | Fresh NH3 setpoint (from ratio and AIC-201) | 52.2 t/h (band 51.2 to 53.2) |
| `FI-301` | Stripper bottoms to LP section | 156.0 t/h (band 151.9 to 160.5) |
| `FI-501` | Carbamate recycle to the HP scrubber | 36.3 t/h (band 34.6 to 38.0) |
| `FIC-502.PV` | Process water to the LP carbamate condenser | 20.6 t/h (band 20.1 to 21.1) |
| `PV-401.POS` | E-202 steam drum export valve position | 50.0 % (band 49.1 to 50.9) |

### 2.3 Measurement characteristics

- **AIC-201.PV.** This is an online analyser on the reactor outlet. It samples every 5 minutes, holds its value between samples and has a sample-system delay of about 300 s. The reading therefore steps rather than moving smoothly. It also shows conditions as they were several minutes earlier. Do not respond to a single step. Judge AIC-201 over several samples.
- **TI-201, TI-202 and TI-203.** These are thermocouples or RTDs in thermowells through the reactor wall. Each one reads the stage liquid temperature with a small lag.
- **Shared DCS node.** AIC-201, TI-201 to TI-203, TI-200 and PIC-201 are all on DCS node NODE-A. A node communication loss marks all of them bad at the same time. This is an instrument system fault, not a process event.

### 2.4 Alarms and trips typical for this service

No alarm limits are given in the plant reference. Set and maintain alarm limits from the controlled alarm list. The functions typical for a urea reactor are:

| Function | Purpose |
|---|---|
| High temperature on TI-201 | Too much uncondensed gas reaching R-201, or N/C off target. Also protects the liner, because corrosion rate rises steeply with temperature |
| Low temperature on TI-203 | Loss of reaction or loss of feed. Risk of carbamate crystallising in the outlet line |
| Deviation alarm on AIC-201 (PV minus SP) | N/C off target |
| Analyser fault or stale value on AIC-201 | Sample system blocked or analyser out of service. Place AIC-201 in MAN |
| High and low synthesis pressure on PIC-201 | Loop pressure protection |
| Ammonia at the liner leak detection points | Liner breach |
| Loss of passivation air flow in the CO2 feed | Risk of active corrosion of the liner |

R-201 is protected against overpressure by the HP synthesis loop safety valves and by the loop trip system. The trip system typically stops the CO2 compressor K-101 and the HP feeds and blocks in the synthesis section. These trips belong to the HP loop and are described in the loop SOPs.

## 3. Normal operation

### 3.1 What to watch on R-201

Watch these points on every shift and act on trends rather than single readings:

1. **N/C ratio.** AIC-201.PV should be at its setpoint of 2.95 mol/mol, inside the 2.94 to 2.96 band, with AIC-201.MODE in AUTO. AIC-201.OP should stay near 50 %. A sustained OP well away from 50 % means the plant needs a different NH3/CO2 feed ratio than design. Find out why.
2. **Temperature profile.** Compare TI-200, TI-201, TI-202 and TI-203 with the baseline:

| Position | Tag | Baseline | Difference to baseline profile |
|---|---|---|---|
| Inlet | TI-200 | 165.5 degC | - |
| Bottom stage | TI-201 | 187.3 degC | about 21.8 K above TI-200 |
| Middle stage | TI-202 | 184.5 degC | about 2.8 K below TI-201 |
| Top (outlet) stage | TI-203 | 183.1 degC | about 4.2 K below TI-201 |

   The shape of the profile matters more than the absolute values:
   - The **rise from TI-200 to TI-201** shows how much gas condenses in the bottom stage.
   - The **fall from TI-201 to TI-203** shows how much endothermic dehydration takes place. That fall is a direct, continuous indicator of conversion.
3. **Synthesis pressure.** PIC-201.PV should be at 139.0 barg with PV-401.POS near 50 %.
4. **Recycle load.** FI-301 and FI-501 should be near baseline. Rising recycle at constant FI-101 means more unconverted carbamate is leaving R-201.
5. **Passivation air and leak detection.** Confirm on each round that passivation air is flowing to the CO2 feed and that the leak detection points are clear of ammonia.

### 3.2 Interaction with the HP synthesis loop

- **N/C control on R-201.** Fresh NH3 is ratioed to the measured CO2. FIC-102.SP equals the design NH3/CO2 ratio times FI-101, multiplied by the AIC-201.OP factor, where 50 % equals the design ratio. A load change moves the NH3 flow with the CO2 flow at once. AIC-201 then trims the ratio slowly (reverse action, Kc 25 % per mol/mol, Ti 4000 s). Because the analyser is delayed and the integral time is long, an N/C correction takes tens of minutes to settle. Do not adjust FIC-102 by hand while AIC-201 is in AUTO.
- **Effect of N/C on R-201.** Equilibrium CO2 conversion rises with the N/C ratio. A low N/C reduces conversion and raises the carbamate load on E-201 and on the LP section.
- **Effect of E-202 performance on R-201.** CO2 that does not condense in E-202 is carried into R-201 and condenses in the bottom stage. More uncondensed gas makes R-201 hotter, with TI-201 rising first. If E-202 transfers less heat, PIC-201 opens PV-401 to lower the drum pressure. With PV-401 fully open, synthesis pressure rises and more of the gas condenses in R-201. A rising TI-201 together with a high PV-401.POS points to E-202, not to R-201.
- **Effect of water on R-201.** Conversion falls as the H/C ratio rises. Water enters R-201 with the carbamate recycle from P-501 and E-501. Process water on FIC-502 above baseline, or a weak recycle condensate, therefore lowers conversion in R-201.
- **Effect of temperature and pressure on R-201.** Within the normal operating range, higher temperature favours conversion. Above it, higher temperature favours corrosion. Do not raise synthesis pressure or reactor temperature to chase conversion without process engineering approval.

### 3.3 Start-up notes specific to R-201

- Do not admit carbamate to R-201 until passivation air is established in the CO2 feed. A liner wetted by carbamate without oxygen can lose its passive layer within a short time.
- Fill and heat the HP loop according to the SOP. Avoid prolonged low-temperature operation with concentrated carbamate in R-201, because carbamate can crystallise and block the outlet and the sample line.
- Keep AIC-201 in MAN, with AIC-201.OP at 50 %, until the analyser gives valid, stable readings at normal flow. Then switch to AUTO when AIC-201.PV is close to AIC-201.SP.
- Expect the temperature profile to build from the bottom stage upwards as residence time fills. The profile is not representative until R-201 has run at stable load for at least several residence times.

### 3.4 Shutdown notes specific to R-201

- For short stops the HP loop is usually blocked in with R-201 full and under pressure. Keep the block-in time within the limit in the SOP. Without fresh CO2 there is no fresh oxygen, so the liner gradually loses passivation.
- For longer stops, drain R-201 to the LP section and flush it with condensate as the SOP requires. Do not leave carbamate solution standing in R-201 without passivation.
- Put AIC-201 in MAN at shutdown. The analyser then holds a stale value and would otherwise wind the ratio trim.
- Keep R-201 and its outlet line warm enough to prevent crystallisation until they are drained.

## 4. Maintenance

### 4.1 Preventive maintenance intervals

| Task | Interval |
|---|---|
| Leak detection system check (weep holes, NH3 detection on liner) | Daily round |
| Temperature profile review (bottom, middle, top) | Daily |
| Liner corrosion monitoring (corrosion coupons and passivation air check) | Monthly |
| Internal inspection of liner and trays | 4 years, at turnaround |

### 4.2 Inspection methods for R-201

Internal inspection of R-201 is done during a planned turnaround after draining, flushing, positive isolation and gas-freeing (see 4.4). Typical methods:

| Item | Method | What to look for |
|---|---|---|
| Liner, all stages | Close visual inspection, dye penetrant on welds, ferrite measurement on weld deposits | Pitting, general corrosion (dull or etched surface), selective attack of welds and heat-affected zones, cracking, bulging |
| Liner thickness | Ultrasonic thickness readings at fixed, recorded grid points in each stage and at the bottom and top heads | Corrosion rate against previous readings and against the minimum liner thickness on the vessel data sheet |
| Liner integrity | Leak test of the liner via the leak detection system (gas or helium test as specified by the vessel supplier) | Through-wall defects |
| Sieve trays and supports | Visual inspection, check of fixings, hole condition and tray level | Missing or loose segments, corroded or enlarged holes, damaged supports, fouling |
| Thermowells for TI-201, TI-202, TI-203 | Visual inspection and thickness check | Erosion, corrosion, bending |
| Nozzles, sample nozzle for AIC-201 | Visual inspection, dye penetrant on nozzle liner welds | Crevice corrosion, blockage |
| Pressure shell (where accessible) | External inspection, NDT per the statutory pressure vessel scheme | Carbon steel corrosion at weep holes, signs of past leaks |
| Manway and nozzle closures | Inspection of sealing faces and bolting | Scoring, corrosion, bolt elongation |

Record every finding against the stage (bottom, middle, top) and the grid position so that corrosion rates can be trended from one inspection to the next.

### 4.3 Condition monitoring of R-201 in service

- **Leak detection.** Check every leak detection point for ammonia on the routine round. A positive result is a liner breach. Report it immediately and follow the HP loop SOP for liner leaks.
- **Temperature profile trending.** Trend the differences TI-201 minus TI-200 and TI-201 minus TI-203 at stable load. Compare them with the baseline differences of 21.8 K and 4.2 K. A slow, permanent narrowing of TI-201 minus TI-203 at the same N/C, H/C and load points to a loss of conversion. Possible causes are tray damage, bypassing or reduced effective volume (see 5.1).
- **Temperature transmitter cross-checks.** At stable operation the three reactor temperatures move together. Compare each one with its neighbours and with the baseline. A single tag moving alone indicates an instrument problem.
- **Analyser validation.** Compare AIC-201.PV with laboratory analyses of the reactor outlet according to the analyser maintenance plan. Record the difference. A growing difference is drift.
- **Corrosion indicators.** Where the plant samples effluent for corrosion products (for example nickel or chromium in the process stream), trend the results. A rising trend shows loss of passivation.
- **Passivation air.** Confirm the passivation air flow to the CO2 feed on every shift.

### 4.4 Isolation and safety precautions for R-201

- **Hazards.** R-201 contains ammonia, CO2, carbamate and urea solution at about 140 bar and up to about 187 degC. Ammonia is toxic and the solution causes severe burns. Carbamate solidifies on cooling and can block lines and hold trapped pressure behind plugs.
- **Depressurising and draining.** Depressurise and drain R-201 through the routes defined in the SOP. Flush it with condensate until the drained water is free of ammonia and carbamate. Treat any blocked drain or vent as possibly pressurised. Clear it only under a specific work method.
- **Positive isolation.** Before opening R-201, install spades or blinds at every process connection: feed from E-202, outlet to E-201, sample line to AIC-201 and the leak detection connections. Closed valves alone are not an isolation for HP synthesis equipment.
- **Instruments.** Before removing thermowell instruments or analyser sample components, put AIC-201 in MAN. Inform the control room that TI-201, TI-202 and TI-203 will be out of service.
- **Confined space entry.** Ventilate R-201 and test the atmosphere for oxygen, ammonia and flammables before entry and continuously during entry. Follow the site confined space permit. R-201 is tall, so plan rescue from each tray level.
- **Liner protection.** Do not grind, use carbon steel tools or allow carbon steel contamination on the liner. Use only stainless steel brushes and clean tools. Iron contamination initiates corrosion.

### 4.5 Acceptance criteria after work on R-201

- All liner repairs are welded with qualified procedures and approved urea-grade filler. Weld repairs pass dye penetrant testing and ferrite checks within the limits of the liner material specification.
- The liner leak test via the leak detection system shows no leaks.
- Liner thickness at all grid points is above the minimum on the vessel data sheet.
- Sieve trays and fixings are complete, level and secure. No tools or debris remain in R-201, confirmed by a signed close-out inspection.
- Closures are made up with new gaskets or seal rings and bolting is tightened to the specified procedure. The HP loop passes its pressure and leak test as the SOP requires.
- TI-201, TI-202 and TI-203 are loop-checked. The AIC-201 analyser is calibrated and its sample system is proven clear.
- After restart at stable load, the temperature profile and AIC-201.PV return to the baseline bands in 3.1, with AIC-201.OP near 50 %.

## 5. Failure modes and troubleshooting

### 5.1 Loss of conversion (catalyst deactivation equivalent)

- **Mechanism.** R-201 has no catalyst to deactivate. The equivalent failure is a loss of conversion of carbamate to urea while feed conditions stay normal. It is caused by a loss of effective residence time or of stage separation:
  - damaged, loose or missing sieve trays, which allow back-mixing and gas bypassing;
  - liquid short-circuiting to the outlet;
  - a reduced liquid holdup.

  A loss of conversion that recovers by itself is usually an operating condition, such as a low N/C, high water or low temperature. A permanent loss at normal conditions is usually mechanical.
- **Early symptoms on the tags:**
  - The difference TI-201 minus TI-203 narrows below the baseline 4.2 K, because less dehydration heat is absorbed. TI-202 may sit closer to TI-201 or to TI-203 than normal.
  - At constant FI-101, FI-301 and FI-501 rise, because more unconverted carbamate leaves R-201.
  - Less urea solution reaches evaporation, so FI-601 and FI-702 fall at the same CO2 feed.
  - AIC-201.PV may stay on target, because the N/C ratio itself is not changed by the internals.
- **How to confirm:**
  1. Confirm AIC-201.PV is correct (see 5.2).
  2. Confirm the N/C and H/C ratios and the reactor inlet condition (TI-200, PIC-201.PV) are normal.
  3. Analyse a reactor outlet sample in the laboratory and calculate CO2 conversion. Compare it with the design 60 %.
  4. If conversion is low at normal N/C, H/C, temperature and pressure, and the loss persists, suspect the internals. Confirm by internal inspection at the next opportunity.
- **Typical causes.** Tray corrosion or mechanical damage; loose tray fixings after maintenance; fouling of tray holes; operation far below design load with poor gas distribution.
- **Corrective action.** While running, keep N/C at setpoint and keep water to the minimum the process allows (check FIC-502). Do not compensate with higher temperature without process engineering approval. Repair or replace trays at the next shutdown and record the findings.

### 5.2 Transmitter bias or drift

- **Mechanism.** A reactor temperature transmitter or the AIC-201 analyser reads consistently high or low. Common causes are thermowell fouling or sensor degradation, and for the analyser, calibration drift or a partly blocked sample system. An AIC-201 bias is the more serious case, because AIC-201 drives the fresh NH3 feed. If AIC-201.PV reads high, AIC-201 reduces the NH3/CO2 ratio. The real N/C then falls below 2.95 and conversion drops, while the DCS shows N/C on target.
- **Early symptoms on the tags:**
  - *Temperature:* one of TI-201, TI-202 or TI-203 moves away from its baseline while the other two and TI-200 do not. The profile takes an impossible shape, for example TI-203 above TI-201 at normal load.
  - *Analyser:* AIC-201.OP drifts steadily away from 50 % at constant load and feed quality, so FIC-102.SP divided by FI-101 drifts from the design ratio. Meanwhile AIC-201.PV stays on setpoint. The TI-201 to TI-203 profile and the recycle load FI-501 change as if N/C had changed.
  - *Stuck reading:* the value repeats exactly over a period with good quality, while its neighbours move with normal noise.
- **How to confirm:**
  - Compare the suspect temperature with its neighbours over a load change. All three normally respond in the same direction. Check the transmitter with a calibrator at the next opportunity.
  - Take a laboratory sample of the reactor outlet and compare its N/C with AIC-201.PV at the matching time, allowing for the analyser delay. Check the analyser with a reference sample and inspect the sample line for blockage or crystallisation.
- **Typical causes.** Analyser calibration drift, sample line partly blocked by carbamate, sample conditioning fault; thermocouple ageing, loose connection, thermowell fouling.
- **Corrective action.**
  - For AIC-201, put AIC-201 in MAN with AIC-201.OP at a value that gives the design ratio. Use 50 % unless laboratory results support a different value. Recalibrate or repair the analyser, then return AIC-201 to AUTO when PV agrees with the laboratory.
  - For a temperature transmitter, mark the tag suspect, use the neighbouring tags for judgement and recalibrate or replace the sensor.

### 5.3 Feed quality upset

- **Mechanism.** Off-specification feed changes the reactor feed composition.
  - **Water.** Excess water raises the H/C ratio above 0.45 and lowers equilibrium conversion. It comes from the carbamate recycle (high process water on FIC-502, poor LP decomposition) or from water in the NH3.
  - **Inerts or H2 in the CO2.** These come from the ammonia plant front end. They dilute the gas, raise synthesis pressure and reduce the effective reactant concentration.
  - **Passivation air.** A loss of passivation air in the CO2 does not change conversion. It does affect the R-201 liner (see 5.4).
- **Early symptoms on the tags:**
  - TI-201 to TI-203 narrows and FI-501 rises at normal N/C.
  - If water is the cause, FIC-502.PV is above its 20.6 t/h baseline or the recycle is more dilute.
  - If inerts are the cause, PIC-201.PV rises or PV-401.POS moves to hold it, and FI-100 or the CO2 compressor K-101 suction (PIC-100.PV) behaves unusually.
  - AIC-201.OP may move as the controller compensates.
- **How to confirm.** Obtain the CO2 and NH3 feed analyses from the laboratory or from the ammonia plant. Check process water and recycle composition. Calculate the H/C ratio of the reactor feed from laboratory data.
- **Typical causes.** Upsets in the ammonia plant front end; excess process water to the LP condenser E-501; poor stripping or decomposition upstream; contaminated NH3 in T-100.
- **Corrective action.** Restore feed quality at its source. Reduce process water on FIC-502 to the minimum the LP section allows. Keep AIC-201 in AUTO unless the analyser is in doubt. Inform the ammonia plant of CO2 quality problems.

### 5.4 Liner corrosion and liner leak

- **Mechanism.** The stainless liner is corroded by carbamate solution when its passive layer breaks down. Causes are lack of oxygen, excessive temperature or contamination. Corrosion is fastest in the hot bottom stage and at welds. If the liner is breached, carbamate reaches the carbon steel shell, which it corrodes rapidly.
- **Early symptoms.** Ammonia at a leak detection point. A rising corrosion-product content in process samples. No reliable signal on the R-201 tags; temperatures and N/C are not affected by a liner leak.
- **How to confirm.** Leak detection test at the affected point; internal inspection.
- **Typical causes.** Loss of passivation air; prolonged block-in without oxygen; operation above design temperature; iron contamination during maintenance; weld defects.
- **Corrective action.** Treat a confirmed liner leak as urgent. Follow the HP loop SOP, which normally requires a planned shutdown and repair. Restore passivation air immediately if it was lost.

### 5.5 Excess uncondensed gas to R-201 (bottom stage overheating)

- **Mechanism.** If E-202 condenses less, more CO2 and NH3 gas reaches R-201 and condenses in the bottom stage, heating it. The cause lies outside R-201 (E-202 fouling, drum pressure limit), but R-201 carries the consequence: a hotter bottom stage and a higher liner corrosion rate.
- **Early symptoms.** TI-201 rises and the difference TI-201 minus TI-200 widens. PV-401.POS opens towards 100 %. PIC-201.PV rises once PV-401 is fully open. FI-401 changes against baseline.
- **How to confirm.** Check E-202 duty and drum conditions on PI-401, TI-401 and FI-401.
- **Corrective action.** Restore E-202 performance. Reduce load if TI-201 approaches its high alarm.

### 5.6 Blocked outlet or sample line (crystallisation)

- **Mechanism.** Carbamate or urea crystallises in cold spots, typically the sample line to AIC-201 or the outlet line during low-temperature operation.
- **Early symptoms.** AIC-201.PV freezes or becomes erratic. A blocked outlet upsets level and flow at E-201 (LIC-301, FI-301).
- **Corrective action.** Check tracing and insulation. Clear the blockage by a controlled method under permit, and treat it as possibly pressurised.

### 5.7 Troubleshooting table

| Symptom | Possible causes | Checks |
|---|---|---|
| TI-201 minus TI-203 smaller than the baseline 4.2 K, FI-501 rising | Low N/C, high water, internals damaged, feed inerts | AIC-201 against laboratory; FIC-502.PV; feed analyses; persistent at normal conditions suggests trays |
| TI-201 high, TI-201 minus TI-200 wider than baseline | Excess uncondensed gas from E-202, N/C off target | PV-401.POS, PIC-201.PV, PI-401, TI-401, FI-401; AIC-201.PV |
| AIC-201.OP drifting from 50 % at constant load | Analyser drift, real change in feed or recycle composition | Laboratory N/C of reactor outlet; FIC-102.SP divided by FI-101; feed analyses |
| AIC-201.PV constant over many sample cycles | Analyser fault, blocked sample line, stuck value | Analyser status; sample line tracing; put AIC-201 in MAN |
| One reactor temperature out of line with the others | Transmitter bias, failed sensor, stuck reading | Compare with neighbours over a load change; calibrate |
| All R-201 tags bad at once | NODE-A communication loss | DCS system status; use field instruments and local readings |
| PIC-201.PV rising with PV-401 near fully open | E-202 duty limited, inerts in CO2 | E-202 drum conditions; CO2 analysis |
| Ammonia at a leak detection point | Liner breach | Confirm by test; follow the liner leak SOP |
| FI-601 and FI-702 low at normal FI-101 | Low conversion in R-201 | As for the first row; laboratory conversion |

## 6. Spare parts and consumables

The following spares are typical for a urea reactor in this service. Hold stock according to the site's critical spares policy.

| Item | Notes |
|---|---|
| Sieve tray segments, complete with clamps, bolts and nuts | Urea-grade stainless steel matching the installed trays |
| Tray support repair parts | Matching material |
| Liner repair plates and welding consumables | Approved urea-grade base material and filler for the installed liner grade |
| Manway and nozzle seal rings, lens rings and gaskets | One complete set for each HP closure that is opened at turnaround |
| Manway and nozzle stud bolts and nuts | Matching specification and certificates |
| Thermowells and temperature sensor assemblies for TI-201, TI-202, TI-203 | Thermowells in liner-compatible material |
| AIC-201 analyser spares | Sample conditioning parts, sample valves, filters, calibration standards |
| Sample line tracing and insulation repair materials | For the AIC-201 sample line and outlet tracing |
| Leak detection system parts | Fittings, test connections and indicator parts for the weep holes |
| Safety valve spares for the HP synthesis loop | Per the loop safety valve schedule |
| Passivation chemicals and pickling/cleaning agents | For liner cleaning and repassivation after repair, per supplier instructions |
| Stainless steel hand tools and brushes | Dedicated to liner work, to avoid iron contamination |
