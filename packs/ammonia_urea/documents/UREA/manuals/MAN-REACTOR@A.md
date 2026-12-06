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

This manual covers the urea reactor **R-201** in the HP synthesis loop (unit hp_synthesis) of the Urea plant. It includes the three reaction stages of R-201, the reactor temperature measurements and the reactor outlet N/C ratio control loop AIC-201. Other equipment appears only where it affects R-201:

- HP carbamate condenser E-202
- HP stripper E-201
- Synthesis pressure control PIC-201
- Fresh NH3 flow control FIC-102

Those items have their own manuals.

R-201 is classed under ISO 14224 equipment class VE, "Reactor (vessel with catalyst or reaction)". R-201 contains no catalyst. The reactions are homogeneous liquid-phase reactions, and conversion depends on residence time, temperature and feed composition.

### 1.2 Function of R-201 in the plant

R-201 receives the liquid and gas mixture leaving the HP carbamate condenser E-202. This mixture contains:

- ammonium carbamate,
- free NH3,
- water,
- the recycled carbamate,
- the CO2 that did not condense in E-202.

Two reactions take place in R-201:

| Reaction | Heat effect | Rate in R-201 |
|---|---|---|
| 2 NH3 + CO2 -> NH2COONH4 (carbamate) | Exothermic, 117 kJ/mol | Fast and complete |
| NH2COONH4 <=> CO(NH2)2 (urea) + H2O | Endothermic, 15.5 kJ/mol | Slow, equilibrium-limited |

The uncondensed CO2 condenses as carbamate in the bottom stage of R-201. Its heat of formation lifts the liquid temperature. Carbamate then dehydrates to urea as the liquid rises through the reactor. Dehydration absorbs heat, so the temperature falls from bottom to top. The reactor effluent leaves R-201 at the top and flows to the HP stripper E-201.

At design, R-201 converts about 60 % of the CO2 to urea at a reactor feed NH3/CO2 ratio of 2.95 mol/mol and an H2O/CO2 ratio of 0.45 mol/mol. Equilibrium CO2 conversion:

- rises with a higher N/C ratio,
- rises with a higher temperature,
- falls as the water content (H/C) rises.

### 1.3 Design basis relevant to R-201

| Quantity | Design value |
|---|---|
| Urea production | 2,200 t/d |
| Synthesis pressure | 140.0 bar |
| Reactor feed NH3/CO2 | 2.95 mol/mol |
| Reactor feed H2O/CO2 | 0.45 mol/mol |
| Reactor temperature, inlet to outlet | 166.0 to 183.0 degC |
| Reactor CO2 conversion | 60 % |
| Total liquid residence time | about 25 minutes |
| Fresh CO2 / fresh NH3 to the loop | 67.2 t/h / 52.0 t/h |

### 1.4 Construction typical for this service

R-201 is a vertical high-pressure vessel. In a CO2-stripping plant of this type, the construction is typically as follows:

- **Pressure-bearing shell.** The shell is carbon or low-alloy steel, either solid-wall or multilayer, designed for the synthesis pressure with margin. The shell has no resistance to carbamate solution. Wetted carbon steel corrodes very quickly.
- **Corrosion-resistant liner.** A loose or plug-welded liner of urea-grade austenitic stainless steel (316L urea grade or 25Cr-22Ni-2Mo type) covers all wetted surfaces. In some designs the liner is titanium or zirconium. The liner protects the shell. Liner integrity is the single most important condition of R-201.
- **Leak detection system.** Weep holes or a channel system between the liner and the shell are led to the outside. Any process leak through the liner appears there as NH3 or carbamate before it can damage the shell.
- **Sieve trays.** Perforated trays divide the reactor height into stages. They limit back-mixing of liquid and redistribute gas bubbles. This gives a plug-flow-like residence profile and good conversion. In this manual the trays group into three stages: bottom, middle and top (outlet).
- **Nozzles and manholes.** The feed inlet is at the bottom and the outlet at the top. Top and bottom manholes have high-pressure closures (lens-ring or similar). Thermowells serve TI-201, TI-202 and TI-203. A sample connection serves the N/C analyser AIC-201.

### 1.5 Components of R-201

| Component | Function | Normal temperature (baseline) |
|---|---|---|
| Reactor bottom stage | Receives the feed from E-202 and condenses the remaining CO2 as carbamate. Runs hottest. | `TI-201` 187.3 degC |
| Reactor middle stage | Main dehydration zone. Temperature falls as dehydration absorbs heat. | `TI-202` 184.5 degC |
| Reactor top (outlet) stage | Final approach to equilibrium. Outlet temperature and composition go to E-201. | `TI-203` 183.1 degC |

## 2. Instrumentation and protection

### 2.1 Tags on R-201

| Tag | Measures | Normal value (commissioning baseline) |
|---|---|---|
| `AIC-201.PV` | Reactor outlet N/C ratio (online analyser) | 2.95 mol/mol (band 2.94 to 2.96) |
| `AIC-201.SP` | Reactor outlet N/C ratio setpoint | 2.95 mol/mol |
| `AIC-201.OP` | NH3/CO2 ratio trim to `FIC-102.SP` (50 % = design ratio) | No baseline value; near 50 % at design feed |
| `AIC-201.MODE` | AIC-201 mode (0 MAN, 1 AUTO) | 1 (AUTO) in normal operation |
| `TI-201` | Reactor bottom stage temperature | 187.3 degC (band 187.1 to 187.6) |
| `TI-202` | Reactor middle stage temperature | 184.5 degC (band 184.2 to 184.7) |
| `TI-203` | Reactor top (outlet) temperature | 183.1 degC (band 182.8 to 183.3) |

### 2.2 Related tags used to judge R-201

| Tag | Measures | Normal value (commissioning baseline) |
|---|---|---|
| `TI-200` | Reactor inlet (E-202 outlet) temperature | 165.5 degC (band 165.3 to 165.8) |
| `PIC-201.PV` | Synthesis pressure | 139.0 barg (band 138.7 to 139.3) |
| `PV-401.POS` | E-202 steam drum export valve position | 50.0 % (band 49.1 to 50.9) |
| `FI-101` | Fresh CO2 to the HP stripper | 67.3 t/h (band 65.9 to 68.7) |
| `FIC-102.PV` | Fresh NH3 to the HP condenser | 52.2 t/h (band 50.9 to 53.5) |
| `FIC-102.SP` | Fresh NH3 setpoint (from FI-101 and AIC-201.OP) | 52.2 t/h (band 51.2 to 53.2) |
| `FIC-301.PV` | HP steam to the stripper | 67.2 t/h (band 66.0 to 68.4) |
| `FI-301` | Stripper bottoms to the LP section | 156.0 t/h (band 151.9 to 160.5) |
| `FI-501` | Carbamate recycle to the HP section | 36.3 t/h (band 34.6 to 38.0) |
| `FIC-502.PV` | Process water to the LP carbamate condenser | 20.6 t/h (band 20.1 to 21.1) |
| `FI-702` | Urea melt to finishing | 92.1 t/h (band 89.8 to 94.5) |

### 2.3 AIC-201 N/C control loop

The AIC-201 analyser reads the N/C ratio of the R-201 outlet.

**Analyser behaviour**
- It samples every 5 minutes and holds its value between samples.
- It carries a sample-system delay of about 300 s.
- A step in the true reactor composition therefore appears on `AIC-201.PV` 5 to 10 minutes later.

**How the loop acts**
- AIC-201 does not move a valve directly. Its output `AIC-201.OP` multiplies the design NH3/CO2 ratio.
- That ratio, applied to the measured CO2 flow `FI-101`, sets `FIC-102.SP`. FIC-102 then positions the fresh NH3 valve FV-102.
- An `AIC-201.OP` of 50 % gives the design ratio.

**Consequences for operation**
- A load change moves fresh NH3 with CO2 immediately through the ratio.
- AIC-201 only trims the ratio slowly. The tuning is reverse action, Kc 25.0 %/(mol/mol), Ti 4000 s.
- The loop is deliberately slow. Do not retune it to act faster. A faster loop would chase the analyser dead time and cycle the NH3 feed.

### 2.4 Temperature measurements TI-201, TI-202, TI-203

The three thermocouples or RTDs in R-201 sit in thermowells, one per stage. Read them as a profile, not as single values.

**Normal profile**
- `TI-201` (bottom) is the highest reading.
- `TI-202` and `TI-203` fall progressively.
- At baseline the bottom-to-top drop is about 4.2 K (187.3 to 183.1 degC).

**Feed temperature**
- The reactor feed arrives at about 166 degC (`TI-200` 165.5 degC).
- The rise from `TI-200` to `TI-201`, about 22 K at baseline, measures how much CO2 is still condensing in the bottom stage of R-201.

### 2.5 Alarms and protection typical for R-201

No alarm or trip limits are set in this manual. The values are in the plant alarm database and the safety instrumented system documentation. The following functions are typical for a urea reactor in this service:

| Function | Purpose | Typical basis |
|---|---|---|
| High and low N/C deviation on `AIC-201.PV` | Low N/C increases liner corrosion and lowers conversion. High N/C wastes NH3 and raises loop pressure. | Deviation from `AIC-201.SP`, set close around the normal band |
| AIC-201 analyser fault or stale value | Detects a failed sample system or a value that has not updated across several sample cycles | Analyser diagnostic and no-change timer |
| High temperature on `TI-201`, `TI-202`, `TI-203` | Protects the liner against accelerated corrosion. Indicates excess uncondensed gas reaching R-201. | Above the normal profile |
| Low temperature on `TI-203` | Indicates loss of reaction, low load or approach to carbamate crystallisation during upsets and shutdown | Below the normal profile |
| Temperature deviation between stages | Detects a failed element or a disturbed profile | Difference between adjacent TIs |
| High synthesis pressure (`PIC-201.PV`) alarm and trip | Protects the whole HP loop including R-201 | Pre-alarm, then HP loop trip that stops the CO2 and NH3 feeds |
| Pressure relief | Protects R-201 against overpressure | Relief devices on the HP loop to code |
| Liner leak detection | Detects NH3 or carbamate in the leak-detection channels of R-201 | Local or remote detection on the weep-hole system |

A confirmed liner leak alarm on R-201 requires a planned shutdown of the HP loop. Do not continue to operate on a confirmed leak. Section 5.4 gives the actions.

### 2.6 DCS and data quality notes

All R-201 tags sit on DCS node NODE-A together with the rest of the HP loop.

- **Node communication outage.** Every NODE-A tag is marked bad at the same time. Treat simultaneous bad quality on `TI-201`, `TI-202`, `TI-203` and `AIC-201.PV` as a DCS fault, not a process event. During such an outage, AIC-201 cannot act on fresh measurements. Watch `FIC-102.PV` and `FI-101` on their own node.
- **Stuck readings.** A reading can repeat its last value with good quality. A temperature that does not move while the neighbouring stages move is suspect. A flat `AIC-201.PV` is normal between analyser samples. A flat `AIC-201.PV` lasting longer than several sample cycles is not normal.
- **Single-sample spikes.** Isolated spikes on one tag that the other tags do not follow are measurement artefacts. Do not act on them.

## 3. Normal operation

### 3.1 What to watch on R-201

Check the following on each round and at shift handover:

1. **N/C ratio.** `AIC-201.PV` within 2.94 to 2.96 mol/mol and on `AIC-201.SP` (2.95). `AIC-201.MODE` in AUTO. `AIC-201.OP` steady and near the middle of its range.
2. **Temperature profile.** `TI-201` > `TI-202` > `TI-203`, each within its normal band. The bottom-to-top drop should stay near 4 K.
3. **Inlet temperature and pressure.** `TI-200` about 165.5 degC and `PIC-201.PV` about 139.0 barg. The E-202 outlet temperature rises about 1 K per bar of synthesis pressure, so a pressure change shifts the whole R-201 profile.
4. **Fresh feed ratio.** The ratio `FIC-102.PV` / `FI-101` is about 0.78 t/t at baseline (52.2 t/h NH3 to 67.3 t/h CO2). `FIC-102.PV` should follow `FIC-102.SP`.
5. **Conversion indicators downstream.** Watch `FI-301`, `FI-501` and `FI-702`. Lower conversion in R-201 sends more carbamate to E-201. The stripper steam `FIC-301.PV` is a fixed flow, so more carbamate then leaves with the stripper bottoms and raises the carbamate recycle `FI-501`.
6. **Leak detection.** Check the R-201 leak-detection points for any smell of NH3 or any deposit, as required by the inspection round.

### 3.2 Normal operating values for R-201

| Parameter | Tag | Normal value |
|---|---|---|
| Reactor feed temperature | `TI-200` | 165.5 degC |
| Bottom stage temperature | `TI-201` | 187.3 degC |
| Middle stage temperature | `TI-202` | 184.5 degC |
| Top (outlet) temperature | `TI-203` | 183.1 degC |
| Outlet N/C ratio | `AIC-201.PV` | 2.95 mol/mol |
| Synthesis pressure | `PIC-201.PV` | 139.0 barg |
| CO2 conversion | (design) | about 60 % |

### 3.3 Interaction of R-201 with the HP loop

**E-202 and synthesis pressure**
- E-202 condenses most of the CO2 and raises LP steam in D-401. The CO2 that does not condense in E-202 is carried to R-201 and condenses in the bottom stage.
- PIC-201 holds synthesis pressure by opening or closing PV-401.
  - Opening PV-401 lowers the D-401 pressure and temperature, so more carbamate condenses in E-202 and synthesis pressure falls.
  - Closing PV-401 sends more uncondensed gas to R-201.
- More gas reaching R-201 makes `TI-201` hotter.
- If E-202 transfers less heat (for example from fouling), PIC-201 opens PV-401 further. Once `PV-401.POS` reaches fully open, synthesis pressure rises and more of the gas condenses in R-201, raising `TI-201`.

**N/C ratio**
- The N/C ratio in R-201 depends on the fresh NH3/CO2 ratio and on the NH3 and CO2 content of the carbamate recycle `FI-501`.
- A change in recycle composition or flow therefore moves `AIC-201.PV` even with a constant fresh feed ratio. AIC-201 corrects this slowly.

**Water**
- Water enters R-201 with the carbamate recycle. The recycle carries the process water added through FIC-502.
- A higher water load raises H/C and lowers conversion in R-201.

**E-201**
- R-201 effluent goes to E-201. A drop in R-201 conversion raises the carbamate load on E-201.
- The stripper steam does not follow load, so stripper efficiency falls. The extra carbamate appears in the LP section and in the recycle.

### 3.4 Load changes

- When the CO2 flow `FI-101` changes, fresh NH3 follows at once through the FIC-102 ratio. `AIC-201.OP` should stay near its previous value.
- Residence time in R-201 is inversely proportional to throughput. At higher load, conversion falls slightly and `TI-203` moves closer to `TI-202`. At lower load, conversion rises.
- Make load changes in steps that let the AIC-201 analyser confirm the N/C ratio before the next step. One step should cover several analyser sample cycles.

### 3.5 Start-up notes specific to R-201

The HP synthesis SOP covers the full sequence. For R-201:

- Before introducing feed, confirm that the R-201 leak-detection system is in service and clear.
- Establish NH3 in the loop before CO2 so that R-201 never runs at low N/C. Low-N/C carbamate solution at reaction temperature attacks the stainless-steel liner.
- Confirm that liner passivation is in place before CO2 enters R-201. In this process type, passivation comes from the oxygen supplied with the CO2 feed. Follow the SOP for the passivation-air requirement.
- Keep `AIC-201.MODE` in MAN with `AIC-201.OP` at 50 % (design ratio) until R-201 temperatures have established a normal profile and the analyser gives consistent readings across several sample cycles. Then switch AIC-201 to AUTO bumplessly.
- Watch `TI-201` rise as carbamate forms. Watch `TI-202` and `TI-203` follow as dehydration starts. A profile that stays flat or inverted means reaction has not established. Check the feed ratio and E-202 operation before increasing load.

### 3.6 Shutdown notes specific to R-201

- On a short stop, R-201 is normally blocked in under pressure and kept full, so that the contents stay in solution. Monitor `TI-201`, `TI-202` and `TI-203` during the block-in. The temperatures fall slowly as heat is lost.
- Do not let R-201 contents cool towards the carbamate crystallisation range while full. If the stop will exceed the allowable block-in time in the SOP, drain R-201 to the LP section and flush it as the SOP requires.
- Switch AIC-201 to MAN when feeds stop. The analyser reads stagnant liquid and its output must not move `FIC-102.SP` on restart.
- Before any entry or opening of R-201, drain, flush and decontaminate the vessel. Section 4.4 covers this.

## 4. Maintenance

### 4.1 Preventive maintenance intervals

| Task | Interval |
|---|---|
| Leak detection system check (weep holes, NH3 detection on liner) | Daily round |
| Temperature profile review (bottom, middle, top) | Daily |
| Liner corrosion monitoring (corrosion coupons and passivation air check) | Monthly |
| Internal inspection of liner and trays | 4 years, at turnaround |

### 4.2 Inspection methods for R-201

R-201 is inspected internally during planned HP loop shutdowns. The inspection focuses on liner integrity and on the condition of the sieve trays.

| Area of R-201 | Method | What to look for |
|---|---|---|
| Liner plates and welds | Close visual inspection, dye penetrant testing of welds and heat-affected zones | Pitting, selective weld attack, cracking, condensation corrosion in vapour zones near the top |
| Liner thickness | Ultrasonic thickness measurement on a fixed grid, compared with previous results | General thinning, local loss near the inlet and the bottom stage where CO2 condenses |
| Weld metallurgy | Ferrite measurement on liner welds | Ferrite content outside the specification for urea-grade welds |
| Leak-detection system | Pressure or tracer test of each channel, check that weep holes are clear | Blocked channels, leaks between liner and shell |
| Sieve trays | Visual inspection, check of fixings and perforations | Loose or missing tray segments, corroded perforations, bent trays, deposits |
| Thermowells for `TI-201`, `TI-202`, `TI-203` | Visual inspection, check of the tip and the weld | Erosion, corrosion, cracking at the attachment |
| Nozzles, manholes, closures | Visual inspection, dye penetrant testing of sealing faces | Scored sealing faces, crevice corrosion |
| Shell (external) | Visual inspection, inspection under any insulation damage | Carbamate deposits at weep holes, staining, external corrosion |

Record all R-201 findings against a fixed reference grid so that results can be compared between inspections.

### 4.3 Condition monitoring of R-201 in operation

Between inspections, the condition of R-201 is judged from process data and the leak-detection system:

- **Leak detection.** Check every channel of the R-201 leak-detection system on the routine round. Any positive indication of NH3 is a reportable finding (see Section 5.4).
- **Temperature profile.** Trend `TI-201`, `TI-202`, `TI-203` and `TI-200` together.
  - A gradual decrease of the bottom-to-top drop at constant load and N/C points to loss of reaction staging, for example tray damage.
  - A shift of one element away from its neighbours alone points to the instrument.
- **Conversion trend.** Track the urea produced per tonne of CO2 using the ratio of `FI-702` to `FI-101`. Also track the carbamate recycle `FI-501` at comparable load. A rising recycle at constant load and constant stripper steam indicates lower conversion in R-201.
- **Analyser validation.** Compare `AIC-201.PV` with laboratory samples of the R-201 outlet. Also compare `AIC-201.OP` with its long-term value. An output that drifts steadily while `FI-101` and `FIC-102.PV` stay constant indicates a changing analyser or a changing recycle composition.
- **Corrosion monitoring.** Where corrosion coupons or nickel and chromium analysis of the urea product are used, trend them. A rise points to increased liner corrosion somewhere in the HP loop, including R-201.

### 4.4 Isolation and safety precautions for R-201

- **Hazards.** R-201 contains NH3, CO2, ammonium carbamate and urea at about 140 bar and up to about 187 degC. NH3 is toxic. Carbamate solution causes burns. Carbamate releases NH3 and CO2 when it decomposes, and it crystallises in lines when it cools.
- **Depressurising and draining.** Depressurise R-201 through the HP loop system according to the SOP. Drain it completely to the LP section. Flush with steam condensate or process water as specified until the drained water is free of NH3.
- **Positive isolation.** Isolate every R-201 connection with spades or blinds at the vessel nozzles. Closed valves alone are not sufficient. This includes the feed from E-202, the outlet to E-201, the AIC-201 sample line, drains, vents and the leak-detection connections.
- **Gas testing.** Ventilate R-201. Test for NH3, oxygen and flammable gas before and during entry. Inert gas may be present from flushing or the CO2 feed lines.
- **Confined space entry.** Entry into R-201 needs a confined space permit, a standby attendant and a rescue plan. Tray manways restrict access and rescue between stages. The rescue plan must account for this.
- **Instruments.** Before any work on the AIC-201 sample system or the thermowells of `TI-201`, `TI-202` or `TI-203` with R-201 in service:
  - Put AIC-201 in MAN.
  - Inform the panel that the temperature readings will be unavailable.
  - Hold any high-temperature trips that use these elements under the bypass procedure.
- **Liner repairs.** Weld liner repairs only with qualified procedures and urea-grade consumables matched to the liner material. Keep the area free of chlorides.

### 4.5 Acceptance criteria after work on R-201

R-201 may be returned to service when:

- All liner repairs have been completed and dye penetrant tested without relevant indications. Ferrite content of repair welds is within specification.
- Each leak-detection channel has passed its test and is open to its detection point.
- Trays are complete, fixed and level, with no loose parts left in the vessel. Record a final internal inspection before closing.
- Manhole and nozzle closures have been made up with new gaskets and torqued to the specified values.
- The pressure test or leak test required by the inspection authority has been passed.
- `TI-201`, `TI-202` and `TI-203` have been loop-checked. After restart they read a consistent profile with `TI-201` > `TI-202` > `TI-203`.
- The AIC-201 analyser has been calibrated, the sample system is leak-tight, and `AIC-201.PV` agrees with a laboratory sample of the R-201 outlet. Only then switch AIC-201 to AUTO.
- After restart and stabilisation at design load, the R-201 temperatures and N/C ratio are back within the baseline bands in Section 3.2.

## 5. Failure modes and troubleshooting

### 5.1 Loss of reaction performance in R-201 ("catalyst deactivation")

**Mechanism.** R-201 has no catalyst, so this failure mode applies in its equivalent form: a loss of conversion with no change in the feed. Typical causes:

- Damaged or dislodged sieve trays. Liquid back-mixes and gas channels through the stages, so the effective residence in R-201 falls.
- Reduced liquid holdup from internal damage.
- Operation away from the conditions that drive dehydration: low temperature, low N/C or high water.

**Early symptoms on the tags.**
- The R-201 temperature profile flattens. The drop from `TI-201` to `TI-203` becomes smaller than the baseline of about 4.2 K, because less endothermic dehydration takes place in the upper stages.
- The carbamate recycle `FI-501` rises at constant load and constant `FIC-301.PV`.
- The ratio `FI-702` / `FI-101` falls.
- `AIC-201.PV` may stay on setpoint, because AIC-201 holds it there.

**How to confirm.**
1. Check that `AIC-201.PV` is valid against a laboratory sample.
2. Check that the feed and water load are normal (see Section 5.3).
3. Check that `PIC-201.PV` and `TI-200` are normal.
4. Determine conversion by laboratory analysis of the R-201 outlet.

If all inputs are normal and conversion and the temperature drop have both fallen over time, suspect the R-201 internals.

**Typical causes.** Tray fixings corroded or loosened, tray damage from pressure surges during trips or depressurising, deposits on trays.

**Corrective action.**
- Optimise operation within the SOP limits. Keep N/C on setpoint, keep the water load (FIC-502) at its normal value and keep the synthesis pressure at setpoint.
- Do not compensate by raising the R-201 temperature above the normal profile. Higher temperature accelerates liner corrosion.
- Plan an internal inspection of the R-201 trays at the next shutdown.

### 5.2 Transmitter bias or drift on R-201 measurements

**Mechanism.** A measurement reads consistently high or low. On R-201 this affects:

- **AIC-201 analyser.** Possible causes are calibration drift, a fouled or partly blocked sample line, or a sample that flashes or crystallises before analysis.
- **TI-201, TI-202 or TI-203.** Possible causes are a failing element, a poor thermowell contact or a wiring fault.

A biased AIC-201 is the more serious case. The controller drives the true N/C ratio off target while `AIC-201.PV` shows setpoint.

**Early symptoms on the tags.**

| Drifting measurement | What the tags show |
|---|---|
| `AIC-201.PV` | `AIC-201.OP` moves steadily away from its long-term value, and `FIC-102.SP` moves away from about 0.78 times `FI-101`. Meanwhile CO2 load, recycle flow and water load are unchanged. |
| `AIC-201.PV` reading low | AIC-201 adds NH3. The true N/C rises, `PIC-201.PV` tends to rise, and the R-201 temperatures shift. |
| `AIC-201.PV` reading high | AIC-201 removes NH3. The true N/C falls, which increases liner corrosion and lowers conversion. |
| One of `TI-201`, `TI-202`, `TI-203` | One element moves alone while the other two and `TI-200` stay constant. Or the profile order breaks (for example `TI-203` above `TI-202`) without any process change. |
| A stuck element | The value repeats exactly while the neighbouring stages show normal small movement. |

**How to confirm.**
- **AIC-201:** take a laboratory sample of the R-201 outlet and compare it with `AIC-201.PV` at the matching time, allowing for the 300 s sample delay. Check the analyser diagnostics, the sample flow and the sample line heating.
- **Temperatures:** compare the suspect element with the stage profile and with `TI-200` and `PIC-201.PV`. Check it with a calibrated reference at the transmitter or by inserting a reference element where the thermowell allows.

**Typical causes.** Analyser calibration drift, sample line blockage by crystallised carbamate, loss of sample line tracing, thermocouple degradation at temperature, moisture in junction boxes.

**Corrective action.**
- For a suspect `AIC-201.PV`:
  1. Put AIC-201 in MAN.
  2. Hold `AIC-201.OP` at the last value that gave a laboratory-confirmed N/C on target.
  3. Run on the fresh feed ratio while the analyser is repaired and recalibrated.
  4. Return AIC-201 to AUTO only after the analyser agrees with a laboratory sample.
- For a suspect temperature element: inform the panel, bypass any protective function that uses it under the bypass procedure, and replace or repair the element.

### 5.3 Feed quality upset to R-201

**Mechanism.** The feed to R-201 arrives off specification. Typical cases:

- **Inerts in the CO2.** Elevated H2, N2 or CH4 in the CO2 from the ammonia plant collect in the HP gas space. They reduce the partial pressure of NH3 and CO2 and therefore condensation in E-202 and R-201.
- **Water.** Excess water enters with the carbamate recycle (high FIC-502 or a wet recycle) or with the feeds. H/C rises above design and conversion falls.
- **Off-ratio feed.** The fresh NH3 or CO2 supply varies faster than AIC-201 can correct, for example from a disturbed CO2 header (`FI-100`, `PIC-100.PV`) or an NH3 supply problem.
- **Contaminants.** Oil or chlorides in the NH3 or CO2 increase corrosion risk to the R-201 liner.
- **Low passivation oxygen in the CO2.** The liner may lose its passive layer and corrode.

**Early symptoms on the tags.**
- **Inerts:** `PIC-201.PV` rises and PIC-201 opens `PV-401.POS` further. `TI-201` rises as more uncondensed gas reaches R-201, conversion falls and venting from the HP loop increases.
- **Water:** the R-201 temperature drop falls, `FI-501` rises, `FIC-502.PV` is high, and the evaporator load (`FI-601`, `FI-701`) rises.
- **Off-ratio feed:** `AIC-201.PV` deviates from setpoint for longer than normal, `AIC-201.OP` swings, and `FI-101` or `FIC-102.PV` fluctuates.

**How to confirm.**
- Ask the ammonia plant for the CO2 quality, and take a laboratory analysis of the CO2 if needed.
- Check `FIC-502.PV` against its setpoint.
- Check the stability of `FI-100`, `FI-101`, `FI-103` and `PIC-100.PV`.
- Analyse the R-201 outlet and the carbamate recycle in the laboratory.

**Corrective action.**
- Return the water load to normal.
- Ask the ammonia plant to restore CO2 quality.
- Reduce load if synthesis pressure approaches its alarm.
- Confirm that passivation oxygen is within the SOP requirement.
- If contamination with chlorides is suspected, inform the inspection department so that the R-201 liner can be assessed.

### 5.4 Liner corrosion or liner leak in R-201

**Mechanism.** The stainless-steel liner of R-201 corrodes faster than normal. Contributing factors:

- low N/C,
- high temperature,
- loss of passivation oxygen,
- chlorides,
- weld defects.

A through-liner defect lets carbamate solution reach the carbon-steel shell. The shell then corrodes rapidly.

**Early symptoms.** Positive NH3 indication at an R-201 leak-detection point. Rising nickel and chromium in the product, where measured. Process tags usually show nothing until the damage is advanced.

**How to confirm.** Confirm the leak-detection indication by sampling the affected channel. Identify the channel and the liner area it serves.

**Corrective action.**
- Report the finding immediately.
- Do not block in or plug a leak-detection channel.
- Plan a controlled shutdown of the HP loop as required by the plant procedure.
- Inspect and repair the R-201 liner as described in Sections 4.2 to 4.5.

### 5.5 Abnormal temperature profile from E-202 performance

**Mechanism.** If E-202 condenses less carbamate, more CO2 reaches R-201 and condenses in the bottom stage. The R-201 bottom then runs hotter. Possible causes are fouling, low drum level or a PV-401 limit.

**Symptoms.** `TI-201` and `TI-200` rise. `PIC-201.PV` rises. `PV-401.POS` is high or at fully open. `PI-401` and `TI-401` are lower than the baseline (3.49 barg and 146.0 degC) while PIC-201 tries to lower the drum pressure.

**Corrective action.** Restore E-202 and D-401 operation according to their manual. Reduce load if `TI-201` or `PIC-201.PV` approach their alarms.

### 5.6 Troubleshooting table for R-201

| Symptom | Possible causes | Checks |
|---|---|---|
| R-201 bottom-to-top temperature drop smaller than about 4 K, recycle `FI-501` rising | Tray damage or bypassing, high water load, low N/C | `FIC-502.PV`, laboratory N/C and conversion, trend of temperature drop and `FI-702` / `FI-101` |
| `TI-201` high, `PIC-201.PV` high | E-202 condensing less, inerts in the CO2, PV-401 at its limit | `PV-401.POS`, `PI-401`, `TI-401`, CO2 quality |
| `AIC-201.OP` drifting with steady load | AIC-201 analyser drift, change in recycle composition | Laboratory N/C sample, analyser diagnostics, `FI-501` |
| `AIC-201.PV` flat for several sample cycles | Analyser fault, blocked sample line, stuck value | Analyser status, sample flow, sample line tracing |
| One TI moves alone or profile order breaks | Element failure, wiring fault, stuck reading | Compare with the other two TIs and `TI-200`, calibrated reference check |
| All R-201 tags bad at once | NODE-A communication outage | DCS diagnostics, other NODE-A tags; run on fresh feed ratio |
| `AIC-201.PV` deviation that lasts | Feed ratio disturbance, CO2 header upset, FIC-102 not following setpoint | `FI-100`, `PIC-100.PV`, `FI-101`, `FIC-102.PV` vs `FIC-102.SP`, `FV-102.POS` |
| Low `TI-203`, conversion low at start-up | Reaction not established, low temperature, wrong N/C | `TI-200`, `PIC-201.PV`, feed ratio, AIC-201 mode |
| NH3 at R-201 leak-detection point | Liner defect | Sample channel, report, plan shutdown |
| Rising nickel or chromium in product | Liner corrosion in the HP loop | Passivation oxygen, N/C history, temperature history |

## 6. Spare parts and consumables

Keep the following typical critical spares for R-201 and its instruments:

**Pressure-boundary and closure parts**
- Manhole and nozzle gaskets for the high-pressure closures (lens rings or equivalent) of R-201
- Studs and nuts for the main closures, of the specified material and grade

**Internals and liner**
- Sieve tray segments, tray clamps, bolts and fixings in the urea-grade material of the R-201 internals
- Liner repair plates and urea-grade welding consumables matched to the liner material, with certificates
- Leak-detection system fittings, valves and test connections

**Instruments**
- Temperature elements for `TI-201`, `TI-202` and `TI-203`, with transmitters and spare thermowells of the specified material
- AIC-201 analyser spares: sample system valves, filters, heated sample line parts, wetted analyser parts and calibration standards
- Pressure test equipment and fittings for the leak-detection test

**Consumables**
- Dye penetrant test materials and ferrite measurement calibration standards
- Chloride-free cleaning agents and marking materials for use on the R-201 liner
