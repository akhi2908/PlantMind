# Compressor operation and maintenance manual, Ammonia synthesis plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| MAN-COMPRESSOR | B | 2025-04-10 | Demo Fertilizers, Technical Department | OEM documentation, reviewed by Reliability Engineering |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| A | 2021-09-01 | First issue |
| B | 2025-04-10 | Bearing inspection interval shortened from 32,000 to 16,000 operating hours after OEM service bulletin SB-2024-07. |

## 1. Scope and description

### 1.1 Scope

This manual covers operation and maintenance of the two compressors in the ammonia synthesis plant (AMM), ISO 14224 equipment class CO:

| Equipment | Service | Unit | Criticality |
|---|---|---|---|
| K-401 | Makeup gas compressor | Makeup gas | High |
| K-402 | Recycle compressor | Recycle compression | High |

The manual covers the compressor casing, rotor, bearings, dry gas seal and the process instrumentation listed in Section 2. Lube oil, seal gas supply, anti-surge and driver systems are described only where they affect the compressor. The vendor data books and the unit SOPs cover the full start-up and shutdown sequences.

### 1.2 K-401 Makeup gas compressor

K-401 compresses makeup gas (H2 and N2 with traces of CH4 and Ar) from the front end up to synthesis loop pressure. The makeup gas joins the loop at the product separator V-502 and goes on with the separator vapour to the suction of K-402.

- Design makeup rate: 8,219 kmol/h (71 t/h), H2/N2 = 3.00, inerts 0.63 mol%.
- Makeup flow is controlled by FIC-101 through the makeup gas flow control valve FV-101 (nominal setpoint 71.0 t/h).
- Absorbed power at the commissioning baseline is about 20 MW (`JI-101`).

K-401 sets the material input to the loop. The loop pressure settles where conversion in R-501 balances the makeup rate, so any change in K-401 delivery or in makeup gas quality shows up in loop pressure and production.

In this service K-401 is typically a multi-stage centrifugal machine in one or more barrel-type casings, with intercooling between sections and a high-speed driver. The vendor data book gives the actual configuration and the driver type.

### 1.3 K-402 Recycle compressor

K-402 circulates synthesis gas around the loop. It takes separator vapour plus makeup gas from V-502, raises the pressure enough to overcome the loop pressure drop, and sends the gas through the interchanger E-503 and the preheater H-502 to the converter R-501.

- Converter feed at design: 40,574 kmol/h at 231.7 degC; about 412 t/h at the commissioning baseline (`FI-201`).
- Design pressure rise over the separator: 8.7 bar.
- Speed is controlled by SIC-201. Baseline speed is 10,000 rpm, and the speed follows its setpoint with a rate limit.

K-402 runs at loop pressure (around 200 barg), so the whole casing works at very high suction pressure with a small pressure ratio. Typical construction is a single- or two-stage barrel-type centrifugal casing.

Converter feed flow is proportional to K-402 speed. The pressure rise varies with the square of speed and the absorbed power with the cube of speed.

### 1.4 Components

Both K-401 and K-402 have the following registered components:

| Component | Function | Typical construction in this service |
|---|---|---|
| Drive-end bearing | Supports the rotor at the coupling end | Hydrodynamic tilting-pad journal bearing. The thrust bearing is often combined at one end (see vendor drawing). |
| Non-drive-end bearing | Supports the rotor at the free end | Hydrodynamic tilting-pad journal bearing |
| Dry gas seal | Seals the shaft where it leaves the casing, against hydrogen-rich process gas | Tandem dry gas seal with filtered seal gas supply, primary and secondary vents, and separation gas (barrier) between the seal and the bearing housing |

Lube oil is supplied from the machine lube oil console. Bearing vibration and temperature probes are connected to the machine monitoring system. These are not DCS tags in this plant reference.

## 2. Instrumentation and protection

### 2.1 Process tags on K-401 and K-402

Normal values are the commissioning baseline: the median, with the 5 to 95 % band in brackets.

| Tag | Equipment | Measures | Normal value |
|---|---|---|---|
| `JI-101` | K-401 | Makeup gas compressor power | 19,958 kW (19,526 to 20,419) |
| `AI-101` | K-401 | Makeup gas H2/N2 ratio | 2.99 mol/mol (2.99 to 3.01) |
| `AI-102` | K-401 | Makeup gas inerts (CH4 + Ar) | 0.62 mol% (0.60 to 0.66) |
| `AI-103` | K-401 | Makeup gas oxygenates (CO + CO2) | 1.85 ppm (1.33 to 2.43) |
| `SIC-201.PV` | K-402 | Recycle compressor speed | 10,000 rpm (9,990 to 10,010) |
| `SIC-201.SP` | K-402 | Recycle compressor speed setpoint | 10,000 rpm |
| `FI-201` | K-402 | Converter feed flow | 412.0 t/h (401.6 to 421.3) |
| `PI-201` | K-402 | Converter inlet pressure (K-402 discharge side) | 207.1 barg (202.6 to 213.5) |
| `JI-201` | K-402 | Recycle compressor power | 2,718 kW (2,672 to 2,766) |

### 2.2 Associated loop tags used to judge compressor performance

| Tag | Measures | Normal value | Use for compressors |
|---|---|---|---|
| `FIC-101.PV` | Makeup gas flow | 71.0 t/h (70.0 to 72.0) | K-401 delivery |
| `FIC-101.SP` | Makeup gas flow setpoint | 71.0 t/h | K-401 demand |
| `FIC-101.OP` | FV-101 demand | Not baselined | Margin left on K-401 delivery |
| `PI-501` | Separator V-502 pressure (K-402 suction side) | 198.2 barg (193.6 to 204.6) | K-402 pressure rise; loop pressure |
| `TI-501` | Separator V-502 temperature | 40.6 degC (39.5 to 42.2) | K-402 suction temperature |
| `AI-501` | Loop gas inerts | 5.51 mol% (5.14 to 5.89) | Gas molecular weight at K-402 |
| `AIC-502.PV` | Loop gas H2/N2 ratio | 3.41 mol/mol (3.28 to 3.56) | Effect of makeup ratio error |
| `AI-301` | Converter outlet NH3 | 26.1 mol% (25.6 to 26.5) | Effect of feed quality on conversion |
| `FI-502` | Liquid ammonia product | 71.0 t/h (69.3 to 72.7) | Overall production |

### 2.3 Derived performance indicators

Trend the following calculated values. The reference values are worked out from the baseline medians.

| Indicator | Calculation | Reference value |
|---|---|---|
| K-401 specific power | `JI-101` / `FIC-101.PV` | about 281 kWh/t |
| K-402 specific power | `JI-201` / `FI-201` | about 6.6 kWh/t |
| K-402 flow per speed | `FI-201` / `SIC-201.PV` | about 0.041 t/h per rpm |
| K-402 pressure rise | `PI-201` − `PI-501` | about 8.9 bar (design 8.7 bar) |

A sustained rise in specific power, or a fall in flow per speed or in pressure rise at constant speed, is the main DCS evidence of capacity loss.

### 2.4 Instrument behaviour

- **Analyzers.** `AI-101`, `AI-102` and `AI-103` update about every 5 minutes, hold their value between samples and lag the process by several minutes because of the sample system. Do not act on a single sample. Wait for the next one and confirm the trend.
- **DCS node.** All K-401 and K-402 tags in Section 2.1 are on DCS node NODE-C. If every tag on NODE-C goes bad at the same moment, suspect a node communication outage, not a process event.
- **Stuck readings.** A value that repeats exactly while it still shows good quality is a stuck reading. Compare it with related tags (for example `FI-201` against `SIC-201.PV`) before acting.
- **Spikes.** Ignore isolated single-sample spikes that are not confirmed on related tags.

### 2.5 Alarms and trips

This plant reference does not give alarm or trip limits. The values in force are those in the plant alarm database and the compressor trip schedule. The protections typical for this service on K-401 and K-402 are:

| Protection | Typical action | Source |
|---|---|---|
| High radial vibration, drive-end or non-drive-end bearing | Alarm, then trip | Machine monitoring system |
| High axial displacement (thrust) | Alarm, then trip | Machine monitoring system |
| High bearing metal or oil drain temperature | Alarm, then trip | Machine monitoring system |
| Low lube oil header pressure | Start standby pump, alarm, then trip | Lube oil console |
| Dry gas seal: low seal gas differential pressure or high primary vent flow | Alarm. Trip on high-high primary vent flow or loss of separation gas | Seal gas panel |
| Overspeed | Trip | Driver protection |
| Surge / low flow | Anti-surge valve opens, alarm | Anti-surge controller |
| High discharge pressure | Alarm, then trip | Process protection |
| Process deviation on Section 2.1 tags outside the baseline band | Alarm (operator attention) | DCS |

Never bypass a machine trip without an authorised override under the site override procedure.

## 3. Normal operation

### 3.1 K-401 Makeup gas compressor: what to watch

- `FIC-101.PV` should hold its setpoint (71.0 t/h), with `FIC-101.MODE` in AUTO. `FIC-101.OP` should sit steadily with margin below 100 %. An output that keeps climbing to hold the same flow means K-401 is losing delivery.
- `JI-101` should be around 19,958 kW at 71 t/h. Check specific power (Section 2.3) on every shift.
- Makeup gas quality:
  - `AI-101` should be 2.99 to 3.01.
  - `AI-102` should be 0.60 to 0.66 mol%.
  - `AI-103` should be within 1.33 to 2.43 ppm.
- Field checks on K-401 cover machine monitoring readings (vibration, bearing temperatures, axial position), lube oil pressure and temperature, seal gas differential pressure and primary vent flow, and any abnormal noise or oil leaks.

### 3.2 K-401 interaction with the loop

- **Loop pressure.** Loop pressure settles where conversion balances the makeup. If K-401 delivers more makeup, loop pressure rises until conversion catches up. If it delivers less, loop pressure and production (`FI-502`) fall.
- **H2/N2 ratio.** H2 and N2 are consumed exactly 3:1. Any small error in the makeup ratio (`AI-101`) therefore accumulates in the loop. AIC-502 corrects it slowly by trimming the front-end air. A sustained offset in `AI-101` shows up hours later as a drift in `AIC-502.PV` and in `AIC-502.OP`.
- **Inerts.** Inerts in the makeup (`AI-102`) build up in the loop gas (`AI-501`). They leave mainly dissolved in the liquid ammonia and only a little through the purge (FIC-503).
- **Oxygenates.** CO and CO2 (`AI-103`) poison the converter catalyst temporarily, and bed 1 is affected first and most. Activity falls within about an hour of exposure and recovers over several hours once the gas is clean.

### 3.3 K-402 Recycle compressor: what to watch

- `SIC-201.PV` should track `SIC-201.SP` within the baseline band (9,990 to 10,010 rpm at 10,000 rpm).
- `FI-201` should be about 412 t/h at 10,000 rpm. Flow is proportional to speed.
- Pressure rise `PI-201` − `PI-501` should be about 8.9 bar at baseline speed. It scales with the square of speed: about 7.0 bar at 9,000 rpm, for example.
- `JI-201` should be about 2,718 kW at baseline. Power scales with the cube of speed, so a 10 % speed reduction cuts power by about 27 %.
- Field checks on K-402 are the same as for K-401: machine monitoring readings, lube oil, seal gas and leaks.

### 3.4 K-402 interaction with the converter

- **Speed changes.** Changing K-402 speed changes the converter feed flow and the quench gas available to each bed of R-501. The bed-inlet temperature loops TIC-301, TIC-302 and TIC-303 must be in AUTO before any speed change. Change `SIC-201.SP` in small steps and let the bed temperatures settle between steps. A temperature wave takes about six minutes to cross all three beds.
- **Inverse response.** A change in bed inlet temperature first moves the outlet temperature the opposite way. Do not chase the early response with further speed changes.
- **Reduced circulation.** Lower circulation raises the per-pass conversion and the bed temperatures. Higher circulation lowers them. If circulation drops sharply, together with low inlet temperature or low pressure, the converter can oscillate or extinguish.
- **K-402 stopped while K-401 runs.** If K-402 stops or loses capacity while K-401 continues to deliver makeup, conversion falls and loop pressure rises. Cut makeup with FIC-101 at once if K-402 trips.
- **Separator temperature.** A warmer separator (`TI-501`) sends more NH3 to K-402 suction. This changes the gas density and lowers conversion.

### 3.5 Start-up and shutdown notes specific to the compressors

Follow the unit SOPs for the full sequence. The following equipment-specific points apply.

**Before start of K-401 or K-402:**
- Lube oil must be circulating at normal pressure and temperature.
- Seal gas and separation gas must be established on the dry gas seal before the casing is pressurised. Separation gas must be on before lube oil reaches the bearings.
- The casing must be purged and pressurised with process gas per the SOP.
- The anti-surge valve must be open.

**K-402 start-up:**
- K-402 is normally started first, to circulate the loop through R-501 for heat-up.
- Ramp `SIC-201.SP` within the rate limit. Pass through any critical speeds named in the vendor data book without dwelling.

**K-401 start-up:**
- Admit makeup gas only when the loop is circulating and R-501 is at reaction temperature.
- Raise `FIC-101.SP` gradually while watching `PI-501` and the bed temperatures.

**Shutdown:**
- Reduce makeup first (FIC-101), then reduce K-402 speed.
- After trip or stop, keep seal gas and separation gas on until the casing is depressurised and the rotor has stopped.
- Run lube oil for the post-run cooling period stated in the vendor manual.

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

### 4.2 Condition monitoring

Apply the following to K-401 and K-402.

- **Vibration.** Trend shaft relative vibration (overall and 1× running speed), axial position and orbit/phase at both the drive-end bearing and the non-drive-end bearing.
  - A rising 1× component suggests unbalance or misalignment.
  - Sub-synchronous components suggest bearing instability or seal rub.
  - Changes at harmonics or in the axial position suggest thrust bearing distress.
- **Bearing temperatures.** Trend pad temperatures against load and lube oil supply temperature. A slow rise at constant load is an early sign of bearing wear.
- **Lube oil analysis.** Sample from the return or reservoir. Check viscosity, water content, particle count, wear metals (babbitt elements: tin, lead, copper) and oxidation. Rising wear metals confirm bearing wear before vibration changes.
- **Dry gas seal.** Trend primary vent flow, secondary vent flow and seal gas differential pressure on each seal. A gradual rise in primary vent flow indicates seal face wear. A sudden step indicates damage.
- **Performance.** Trend the derived indicators in Section 2.3. For K-401, trend specific power (`JI-101` / `FIC-101.PV`) and `FIC-101.OP`. For K-402, trend flow per speed, pressure rise and specific power.
  - Use only periods with steady speed and steady loop composition.
  - Correct for changes in loop gas composition (`AI-501`, `AI-503`) and suction temperature (`TI-501`).
- **Thermography and leak survey.** Inspect bearing housings, couplings and casing flanges. Use portable hydrogen detection around seal vents and flanges.

Record each reading against the vendor reference values and the previous readings. The trend matters more than one absolute value.

### 4.3 Isolation and safety precautions

Both K-401 and K-402 contain hydrogen-rich gas at high pressure, up to around 200 barg. K-402 also handles gas containing ammonia.

- Isolate per the site permit-to-work and lockout procedure: driver lockout, suction and discharge isolation with double block and bleed, anti-surge and vent lines, and the seal gas and lube oil supplies as required by the job.
- Depressurise the casing to the flare system. Purge with nitrogen until hydrocarbon and hydrogen readings are below the site entry criteria. For K-402, also confirm that ammonia is below the exposure limit before breaking containment.
- Treat any purged casing as an asphyxiation hazard. Do not put your head or body into openings without a confined-space permit.
- Before seal or bearing work, verify zero energy on the rotor. Lock the rotor against turning: gas flowing past a partly isolated machine can windmill it.
- The dry gas seal cartridge is precision equipment. Remove and install it only with the vendor tooling, and send it to the vendor or an approved shop for repair. Do not dismantle it in the field.
- Hydrogen fires are hard to see. Use thermal imaging or a hydrogen detector before approaching a suspected leak.

### 4.4 Inspection methods and acceptance after work

**Bearings (drive-end and non-drive-end):**
- Inspect the pads for babbitt wiping, fatigue cracking, electrical pitting and scoring.
- Measure clearances with plastigauge or a lift check.
- Check the journal surfaces for scoring and measure them for ovality.
- Replace pads that are outside the vendor clearance limits or show babbitt damage.

**Dry gas seal:**
- Before removal, record vent flows and seal gas differential pressure.
- After installation, perform a static pressure test to the vendor procedure and confirm the leakage is within the vendor test certificate values.

**Rotor and coupling:**
- Check alignment by laser method, using the vendor hot/cold offsets.
- Check coupling condition and any spacer stretch.
- Check rotor runout at the probe areas.

**Internals (casing open):**
- Inspect the impellers and diffusers for fouling, erosion and cracks (dye penetrant on impellers as required).
- Check labyrinth seal clearances.
- Remove fouling, since it reduces capacity.

**Acceptance criteria before handing K-401 or K-402 back to operations:**

| Check | Criterion |
|---|---|
| Leak test | No leaks at pressure with process gas or nitrogen. Hydrogen detector survey clean. |
| Dry gas seal | Vent flows and differential pressure within vendor values and close to pre-work readings |
| Vibration and axial position | Within the vendor acceptance limits on the mechanical run test or first run, and no new sub-synchronous components |
| Bearing temperatures | Stable, and within the vendor limits at load |
| K-402 performance | `FI-201` / `SIC-201.PV` and `PI-201` − `PI-501` back at or near the baseline values in Section 2.3 |
| K-401 performance | `JI-101` / `FIC-101.PV` back at or near the baseline value, with `FIC-101.OP` margin restored |
| Protection | All trips proven by function test, and all overrides removed |

## 5. Failure modes and troubleshooting

### 5.1 Bearing wear

**Mechanism.** The babbitt lining of the tilting pads in the drive-end bearing or non-drive-end bearing on K-401 or K-402 degrades. Causes include contaminated or degraded oil, oil starvation, overload, misalignment, rubbing, electrical discharge through the bearing, or repeated slow-roll without full oil film. Thrust bearing wear shows as axial movement.

**Early symptoms.**
- On the machine monitoring system: slowly rising bearing temperature at constant load, and rising vibration (first a 1× increase, later sub-synchronous or broadband components).
- On the DCS process tags, there is little to see until wear is advanced. A small rise in `JI-101` or `JI-201` at constant throughput may reflect extra friction, but it is not a reliable early indicator.

**Confirmation.**
- Compare the trends of both bearings on the affected machine.
- Check lube oil supply pressure and temperature.
- Take an oil sample for wear metals and particle count.
- Carry out spectral and orbit analysis of the vibration.
- Check alignment history and coupling condition.

**Typical causes.**
- Oil contamination (water, particles) or oxidised oil.
- Clogged oil filters or a cooler problem.
- Misalignment after maintenance or from pipe strain.
- Unbalance from fouling or erosion.
- Surge events overloading the thrust bearing.

**Corrective action.**
- Correct the oil supply problem, and change filters or oil if analysis shows it is needed.
- If vibration or temperature keeps trending up, plan a controlled shutdown before the trip limit is reached. On K-402, coordinate the shutdown with the converter.
- Replace the pads and inspect the journals.
- Check and correct the alignment.
- Find and remove the root cause before restart.

### 5.2 Seal leakage

**Mechanism.** The dry gas seal faces on K-401 or K-402 wear or are damaged, and process gas leaks past the primary seal to the vent.
- Liquids, particles or oil reaching the faces (including loss of separation gas) cause rapid damage.
- Reverse pressurisation and slow-roll without seal gas cause rapid damage.
- Wear of the faces or degradation of the secondary seal elastomers increases leakage gradually.

**Early symptoms.**
- On the seal gas panel: a change in primary vent flow (usually a rise) and a change in seal gas differential pressure.
- On the process tags, leakage only shows when it is large. On K-401, `FIC-101.OP` rises to hold the makeup flow and specific power rises. On K-402, flow per speed and pressure rise fall slightly.
- Hydrogen detection near the seal vents or the bearing housings may alarm.

**Confirmation.**
- Compare primary and secondary vent flows with the seal on the other end of the same machine and with earlier readings.
- Check the seal gas filter differential pressure and the seal gas supply temperature. Seal gas must be dry and above its dew point.
- Check that separation gas is present.
- Inspect the bearing housing oil for process gas or ammonia odour (K-402).

**Typical causes.**
- Wet or dirty seal gas, or a blocked or bypassed seal gas filter.
- Loss of separation gas, which lets oil migrate onto the faces.
- Reverse rotation or pressure reversal during shutdown.
- End of seal life.

**Corrective action.**
- Restore clean, dry seal gas and separation gas.
- If primary vent flow approaches the trip value or keeps rising, plan a shutdown and replace the cartridge with a spare.
- Send the removed seal for vendor repair and failure analysis.

### 5.3 Capacity loss

**Mechanism.** K-401 or K-402 delivers less flow or head than expected at the same speed and conditions.

**Early symptoms on K-401.**
- `FIC-101.OP` rises over days or weeks to hold the same `FIC-101.PV`.
- Specific power (`JI-101` / `FIC-101.PV`) rises.
- When FV-101 reaches full opening, `FIC-101.PV` falls below `FIC-101.SP`. Loop pressure (`PI-501`) and product flow (`FI-502`) then fall.

**Early symptoms on K-402.**
- `FI-201` is lower at the same `SIC-201.PV`.
- Pressure rise `PI-201` − `PI-501` is lower at the same speed.
- `JI-201` / `FI-201` is higher.
- Converter bed temperatures shift as circulation falls, and quench valve positions (`TV-301.POS`, `TV-302.POS`, `TV-303.POS`) move away from their baseline ranges.

**Confirmation.**
1. Rule out instrument faults: check for a stuck reading, transmitter drift and a NODE-C outage.
2. Rule out process causes that change gas density or resistance. For K-402 these are a change in loop composition (`AI-501`, `AI-503`), a warmer separator (`TI-501`), and fouling or pressure drop in E-503, H-502 or R-501.
3. Rule out the anti-surge valve passing or partly open, which recirculates flow internally.
4. Carry out a performance test at steady conditions and compare it with the vendor performance curve.

**Typical causes.**
- Fouling of impellers or diffusers.
- Increased labyrinth clearances after a rub.
- An anti-surge or recycle valve passing.
- Seal leakage (see 5.2).
- On K-401: intercooler fouling (higher suction temperature to later sections).
- On K-402: driver or speed control limitation.

**Corrective action.**
- Close or repair a passing anti-surge valve.
- Correct the process causes.
- For confirmed internal degradation, plan the casing inspection and overhaul.
- In the meantime, hold the loop within its limits. On K-401 this means accepting a lower makeup rate. On K-402 it may mean raising speed within the vendor limits, which raises power with the cube of speed.

### 5.4 Feed quality upset (makeup gas to K-401)

**Mechanism.** Off-specification makeup gas from the front end is compressed by K-401 and carried into the loop. K-401 itself is not damaged, but the loop is upset.

**Early symptoms by analyzer:**

| Analyzer | Change | Effect on the loop |
|---|---|---|
| `AI-103` | Rises above its normal band (1.85 ppm baseline) | Within about an hour, bed 1 activity falls. Bed 1 middle and outlet temperatures (`TI-311`, `TI-312`) drop and `AI-301` falls. `PI-501` and `PI-201` rise. TIC-301 moves TV-301 to hold the bed 1 inlet temperature. |
| `AI-101` | Leaves 2.99 to 3.01 | `AIC-502.PV` drifts over hours and `AIC-502.OP` moves to correct it. Conversion and production fall if the loop ratio moves away from the optimum. |
| `AI-102` | Rises above its normal band | `AI-501` rises slowly, conversion falls and loop pressure rises. |

**Confirmation.**
- Confirm the analyzer reading over at least two consecutive updates.
- Check the analyzer validation and calibration status.
- Check with the front-end operator for upsets in the methanator, CO2 removal or the secondary reformer air ratio.
- Look for the matching downstream response on the converter and loop tags.

**Typical causes.**
- CO2 removal or methanator upset (oxygenates).
- Air-to-reformer imbalance (H2/N2 ratio).
- Reforming conditions (methane slip, inerts).

**Corrective action.**
- Have the front end correct the source.
- For high oxygenates, reduce `FIC-101.SP` to limit the poison load if the front end cannot correct quickly. Protect the converter by keeping TIC-301 to TIC-303 in AUTO and watching for a falling bed 1 temperature. Activity recovers over several hours once the gas is clean.
- For an H2/N2 ratio error, leave AIC-502 in AUTO. It is deliberately slow, so do not over-correct manually.
- For high inerts, raise the purge (`FIC-503.SP`) per the unit SOP.

### 5.5 Surge and anti-surge malfunction

**Mechanism.** If flow through K-401 or K-402 falls below the surge limit at the operating head, the flow reverses periodically. This overloads the thrust bearing and the dry gas seal and can damage the internals.

**Symptoms.**
- Rapid cyclic oscillation in power (`JI-101` or `JI-201`), flow (`FIC-101.PV` or `FI-201`) and discharge pressure (`PI-201`).
- Noise and axial vibration at the machine.
- The anti-surge valve opens.

**Typical causes.**
- Rapid speed reduction on K-402.
- A sudden makeup cut on K-401 with a slow anti-surge response.
- Blocked discharge.
- An anti-surge controller or valve fault.

**Corrective action.**
- Confirm the anti-surge valve is in AUTO and responding. Open it manually if the controller has failed.
- Reduce the head or increase the flow.
- After a surge event, check axial position, thrust bearing temperatures and seal vent flows before continuing normal operation.

### 5.6 Speed control deviation (K-402)

**Mechanism.** The K-402 driver or speed governor cannot hold its setpoint.

**Symptoms.**
- `SIC-201.PV` departs from `SIC-201.SP` outside 9,990 to 10,010 rpm at baseline, or hunts around it.
- `FI-201` and `PI-201` follow the speed.
- The converter bed temperatures swing.

**Typical causes.**
- Driver supply problems.
- A governor or actuator fault.
- A speed pickup fault, which shows as a stuck or noisy `SIC-201.PV` while `FI-201` stays steady.

**Corrective action.**
- Compare `SIC-201.PV` with `FI-201` and `JI-201` to separate an instrument fault from a real speed change.
- Hold the setpoint constant.
- Stabilise the converter with the quench loops.
- Have instrument or driver specialists check the governor.

### 5.7 Troubleshooting table

| Symptom | Possible causes | Checks |
|---|---|---|
| Rising bearing temperature or vibration on K-401 or K-402 | Bearing wear, oil problem, misalignment, unbalance from fouling | Lube oil pressure and temperature, oil analysis, vibration spectrum, alignment history |
| Primary seal vent flow rising | Seal face wear or damage, wet or dirty seal gas | Seal gas filter differential pressure, seal gas dew point, separation gas present, compare drive-end and non-drive-end seals |
| `FIC-101.OP` rising at constant `FIC-101.PV` | K-401 capacity loss, seal leakage, FV-101 fault | Specific power `JI-101` / `FIC-101.PV`, anti-surge valve position, seal vent flows |
| `FI-201` low at the same `SIC-201.PV` | K-402 capacity loss, anti-surge valve passing, flow transmitter fault | `PI-201` − `PI-501`, `JI-201` / `FI-201`, transmitter check, loop composition |
| `PI-501` and `PI-201` rising at constant makeup | Lower conversion: oxygenates, ratio error, inerts, warm separator | `AI-103`, `AI-101`, `AI-501`, `TI-501`, `AI-301`, bed temperatures |
| `AI-103` above its normal band | Front-end methanator or CO2 removal upset, analyzer fault | Confirm on the next sample, analyzer validation, contact the front end, watch `TI-311` and `TI-312` |
| `AIC-502.PV` drifting, `AIC-502.OP` moving steadily | Makeup ratio error (`AI-101`) | `AI-101` trend, front-end air ratio |
| Cyclic oscillation in `JI-201`, `FI-201` and `PI-201` | Surge, speed control hunting | Anti-surge valve response, `SIC-201.PV` against `SIC-201.SP` |
| All K-401 and K-402 tags bad at once | NODE-C communication outage | DCS diagnostics. Use field indications until restored. |
| Tag flat at one value with good quality | Stuck reading | Compare with related tags, check the transmitter |

## 6. Spare parts and consumables

The typical critical spares for K-401 and K-402 are listed below. Confirm part numbers and interchangeability between the two machines against the vendor spare parts lists.

| Item | Applies to | Remarks |
|---|---|---|
| Complete spare rotor (balanced) | K-401, K-402 | Long-lead item. Store vertically or on rotating supports per the vendor. |
| Journal bearing pad sets, drive-end and non-drive-end | K-401, K-402 | Complete sets with retaining parts |
| Thrust bearing pad sets | K-401, K-402 | Active and inactive sides |
| Dry gas seal cartridges | K-401, K-402 | One set per machine. Rotate spares through vendor refurbishment. |
| Seal gas filter elements | K-401, K-402 | Duplex filter elements |
| Separation gas (barrier) seal parts | K-401, K-402 | Carbon rings or labyrinths per design |
| Labyrinth seals (interstage, balance piston) | K-401, K-402 | For overhauls |
| Coupling spacer, flexible elements and fasteners | K-401, K-402 | Match to the balanced coupling assembly |
| O-rings and gasket kits for casing, seal housing and bearing housing | K-401, K-402 | Hydrogen-compatible elastomers. Ammonia-compatible elastomers for K-402. |
| Vibration and axial position probes, extension cables and proximitors | K-401, K-402 | Same system type as installed |
| Bearing temperature elements | K-401, K-402 | Embedded type per bearing design |
| Lube oil filter elements and lube oil to vendor specification | K-401, K-402 | Keep a full console fill in stock. |
| Anti-surge valve trim and actuator spares | K-401, K-402 | Packing, seats, positioner |
| Analyzer spares and calibration gases for `AI-101`, `AI-102`, `AI-103` | K-401 | Sample filters, calibration gas cylinders |
| Speed pickups and governor spares for SIC-201 | K-402 | Pickups, actuator spares |
| FV-101 trim and positioner spares | K-401 makeup service | Packing, seat, positioner |
