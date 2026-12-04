# Reactor (vessel with catalyst or reaction) operation and maintenance manual, Ammonia synthesis plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| MAN-REACTOR | A | 2024-03-15 | Demo Fertilizers, Technical Department | OEM documentation, reviewed by Reliability Engineering |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| A | 2024-03-15 | First issue |

## 1. Scope and description

### 1.1 Scope

This manual covers the operation, maintenance and troubleshooting of the synthesis converter **R-501** in the ammonia synthesis plant (AMM). R-501 is the only reactor in the synthesis loop and has high criticality. If R-501 is lost, ammonia production stops, and an uncontrolled excursion in R-501 can damage the catalyst, the internals and the pressure shell.

The quench valves TV-301, TV-302 and TV-303 and the heat recovery train (H-502, H-501, E-503, H-583) have their own manuals. They appear here only where they affect R-501.

### 1.2 Function in the synthesis loop

R-501 converts hydrogen and nitrogen to ammonia over an iron-based catalyst:

    N2 + 3 H2  <=>  2 NH3      exothermic, about 54 kJ per mol NH3 at 450 degC

The recycle compressor K-402 delivers converter feed to R-501 at about 412 t/h. The design converter feed is 40,574 kmol/h at 231.7 degC. The converter outlet contains about 26 mol% NH3.

The effluent from R-501 passes through:

1. the feed/effluent preheater H-502;
2. the steam generator H-501;
3. the interchanger E-503;
4. the water cooler H-583.

It then reaches the product separator V-502, where the ammonia condenses.

### 1.3 Design and construction

R-501 is a three-bed adiabatic quench converter.

**Feed arrangement**

The converter feed splits into two parts:

- **Quench gas.** Cold gas at about 234 degC, measured by `TI-300`, is injected ahead of each bed. The design quench split is 0.230 of the feed to bed 1, 0.139 to bed 2 and 0.127 to bed 3.
- **Main feed.** The remaining gas is preheated in H-502 against the converter effluent before it enters bed 1.

H-502 returns heat from the effluent to the converter inlet. This makes R-501 autothermal in normal operation. It also creates positive feedback, which can make the converter oscillate or extinguish if bed-inlet temperature control is lost (see 5.5).

**Pressure shell and internals**

Converters in this service are typically built as follows:

- **Pressure shell.** A thick-walled low-alloy steel shell designed for loop pressure, about 207 barg at the inlet. The material is selected against high-temperature hydrogen attack and nitriding.
- **Cartridge (basket).** An internal cartridge holds the catalyst beds. Cool incoming gas flows through the annulus between the cartridge and the shell, so the shell runs well below bed temperature.
- **Bed supports.** Each bed rests on a support grid with wire mesh or profile-wire screens and a layer of inert support balls.
- **Quench distributors.** A distributor ring or mixing chamber ahead of each bed mixes the quench gas with the hot gas from the bed above.
- **Temperature measurement.** Thermowells or multipoint thermocouple assemblies measure the inlet, middle and outlet temperature of each bed.

### 1.4 Components

| Component | Catalyst volume | Catalyst mass (bulk density 2200 kg/m3) | Function |
|---|---|---|---|
| Catalyst bed 1 | 6.69 m3 | about 14.7 t | Receives preheated feed plus quench 1. Has the largest temperature rise. Sees feed contaminants first. |
| Catalyst bed 2 | 9.63 m3 | about 21.2 t | Receives bed 1 effluent cooled by quench 2. |
| Catalyst bed 3 | 15.2 m3 | about 33.4 t | Receives bed 2 effluent cooled by quench 3. Gives final approach to equilibrium. |

The total charge is about 31.5 m3, or about 69 t of catalyst.

Each bed runs adiabatically. The gas heats up as it reacts, at about 1.6 K for every 0.1 % of the feed moles converted to NH3. Heating continues until the gas approaches equilibrium. The bed outlet temperature therefore marks where the bed's adiabatic line meets the equilibrium curve.

## 2. Instrumentation and protection

### 2.1 Tags on R-501

All R-501 temperature tags and `AI-301` are on DCS node NODE-A.

| Tag | Measures | Normal value (commissioning baseline) |
|---|---|---|
| `TI-300` | Converter feed (quench gas) temperature | 234.1 degC (232.1 to 237.3) |
| `TIC-301.PV` | Bed 1 inlet temperature | 305.9 degC (305.1 to 306.6) |
| `TI-311` | Bed 1 middle temperature | 457.3 degC (454.8 to 460.4) |
| `TI-312` | Bed 1 outlet temperature | 457.0 degC (453.8 to 460.3) |
| `TIC-302.PV` | Bed 2 inlet temperature | 419.6 degC (414.0 to 420.0) |
| `TI-321` | Bed 2 middle temperature | 453.7 degC (450.5 to 457.1) |
| `TI-322` | Bed 2 outlet temperature | 453.7 degC (451.1 to 456.9) |
| `TIC-303.PV` | Bed 3 inlet temperature | 423.9 degC (419.1 to 424.5) |
| `TI-331` | Bed 3 middle temperature | 451.7 degC (448.8 to 454.5) |
| `TI-332` | Converter outlet temperature | 451.6 degC (448.7 to 454.8) |
| `AI-301` | Converter outlet NH3 | 26.1 mol% (25.6 to 26.5) |

`AI-301` is a sampling analyser. It updates every 5 minutes, holds its value between samples, and lags the process by about 4 minutes of sample-system delay. Do not use `AI-301` alone to judge fast changes. Read it together with the bed temperatures.

### 2.2 Associated control loops and tags

The three bed-inlet temperature loops are PI controllers with direct action: a rising temperature opens the quench valve.

| Loop | Setpoint | Final element | Valve position (baseline) |
|---|---|---|---|
| TIC-301 | `TIC-301.SP` 306.0 degC | TV-301, `TIC-301.OP` | `TV-301.POS` 62.7 % (42.7 to 78.7) |
| TIC-302 | `TIC-302.SP` 420.0 degC | TV-302, `TIC-302.OP` | `TV-302.POS` 53.2 % (50.3 to 56.7) |
| TIC-303 | `TIC-303.SP` 424.0 degC | TV-303, `TIC-303.OP` | `TV-303.POS` 53.2 % (48.8 to 59.5) |

Other tags used to judge the state of R-501:

| Tag | Normal value | Use for R-501 |
|---|---|---|
| `TI-301` | 355.7 degC (334.8 to 383.7) | H-502 cold outlet: the main feed temperature to bed 1 before quench mixing |
| `TI-401` | 398.4 degC | H-502 hot outlet: confirms effluent heat recovery |
| `FI-201` | 412.0 t/h | Converter feed flow |
| `PI-201` | 207.1 barg | Converter inlet pressure |
| `PI-501` | 198.2 barg | Loop (separator) pressure: an indicator of overall conversion |
| `AI-103` | 1.85 ppm (1.33 to 2.43) | Makeup gas oxygenates: catalyst poison |
| `AI-101` | 2.99 mol/mol | Makeup gas H2/N2 ratio |
| `AIC-502.PV` | 3.41 mol/mol | Loop gas H2/N2 ratio |
| `AI-501` | 5.51 mol% | Loop gas inerts |
| `AI-503` | 13.4 mol% | Loop gas NH3, which is the NH3 entering R-501 |
| `TI-501` | 40.6 degC | Separator temperature. Affects the NH3 recycled to R-501. |

### 2.3 Alarms

The configured limits are held in the DCS alarm database. The alarms typical for this service are listed below.

- **High bed temperature.** Applies to `TI-311`, `TI-312`, `TI-321`, `TI-322`, `TI-331` and `TI-332`. Protects the catalyst against sintering and the internals against overtemperature.
- **Low bed 1 outlet temperature or low bed 1 temperature rise.** Warns that bed 1 is losing activity or approaching extinction.
- **Deviation alarms on TIC-301, TIC-302 and TIC-303.** Raised when PV minus SP exceeds the allowed band.
- **Controller mode-change alarms.** Raised on change of `TIC-301.MODE`, `TIC-302.MODE` or `TIC-303.MODE`.
- **Quench valve saturation.** Raised when a TIC output is at or near 0 % or 100 %. A saturated valve means the loop has lost control authority.
- **High makeup oxygenates on `AI-103`.** This is the earliest warning of catalyst poisoning.
- **Low converter outlet NH3 on `AI-301`.**
- **High loop pressure on `PI-501` and `PI-201`.**
- **Bad-quality or frozen-value alarms on the converter temperatures.** A NODE-A communication failure makes all R-501 temperatures bad at the same time.

### 2.4 Trips and protective functions

The converter is protected by the loop safety instrumented functions, which typically include:

- **High converter temperature.** Voted bed thermocouples isolate makeup gas and shut down the loop.
- **High loop pressure.** Trips the makeup gas supply and opens the loop to vent or flare.
- **Recycle compressor K-402 trip.** Stops flow through R-501. The makeup supply is isolated so that hot catalyst is not exposed to stagnant reacting gas.
- **Pressure relief.** Relief valves on the loop protect the R-501 shell.

The cause-and-effect diagram and the SIS documentation are the controlling references. Do not bypass converter trips without an approved override permit.

## 3. Normal operation

### 3.1 What to watch

**The temperature profile**

Check the full profile at the start of each shift and after any change in load or feed. The normal profile is shown below.

| Bed | Inlet | Middle | Outlet | Temperature rise |
|---|---|---|---|---|
| Bed 1 | `TIC-301.PV` 305.9 degC | `TI-311` 457.3 degC | `TI-312` 457.0 degC | about 151 K |
| Bed 2 | `TIC-302.PV` 419.6 degC | `TI-321` 453.7 degC | `TI-322` 453.7 degC | about 34 K |
| Bed 3 | `TIC-303.PV` 423.9 degC | `TI-331` 451.7 degC | `TI-332` 451.6 degC | about 28 K |

In a healthy bed, the middle temperature is within a few degrees of the outlet temperature. This shows that the reaction approaches equilibrium within the first half of the bed.

The following are early signs of activity loss, poisoning or maldistribution:

- the middle temperature falls clearly below the outlet temperature;
- the temperature rise in a bed falls;
- the hottest point moves down the bed.

**Bed 1**

Bed 1 does most of the conversion and is the bed to watch first.

**Conversion**

`AI-301` should be at about 26.1 mol%. The rise over the inlet NH3 (`AI-503`, about 13.4 mol%) is the conversion per pass.

**Control**

All three TICs should be in AUTO, close to setpoint, with their valves in the normal position band (section 2.2).

- If a quench valve drifts towards fully closed, that bed inlet has too little heat. This is the direction of activity loss.
- If a quench valve drifts towards fully open, that bed inlet has too much heat.

### 3.2 Interaction with the loop

**Loop pressure**

Every mole of NH3 formed removes one mole of gas. The loop pressure therefore settles where conversion in R-501 balances the makeup gas.

- At a constant makeup rate (`FIC-101.PV` about 71 t/h), anything that reduces conversion in R-501 raises `PI-501` and `PI-201`. This includes low activity, poisoning, an H2/N2 ratio away from about 3, high inerts, or a warm separator.
- A rising loop pressure with falling bed temperature rises is a conversion problem, not a pressure-control problem.

**Quench action**

Opening a quench valve lowers that bed's inlet temperature. It also sends less gas through H-502, which reduces the preheat to bed 1. Moves on one TIC therefore disturb the others. Make setpoint changes in small steps, one loop at a time, and let the profile settle between steps.

**Slow, inverse response**

The catalyst stores much more heat than the gas. Temperature changes travel through R-501 as a slow wave, taking about six minutes to cross all three beds.

When a bed inlet temperature is raised, the outlet temperature first falls and only later rises. Do not react to the first movement of an outlet temperature after an inlet change. Wait for the wave to pass.

**Recycle rate**

Converter feed flow `FI-201` is proportional to recycle compressor speed `SIC-201.PV`.

- More flow lowers the residence time and spreads the temperature rise.
- Less flow concentrates heat in the beds and raises the outlet temperatures.

Change speed gradually and watch the bed outlet temperatures.

**Separator temperature**

A warmer V-502 (`TI-501`) recycles more NH3 to R-501. This raises the inlet NH3, lowers conversion and raises loop pressure.

### 3.3 Optimising bed inlet temperatures

Each bed inlet setpoint balances two effects:

- reaction rate, which needs a high enough inlet temperature;
- equilibrium, which needs a low enough outlet temperature.

Keep the setpoints at the values in section 2.2 unless the process engineer issues new ones. As the catalyst ages, bed inlet setpoints are usually raised in small steps to keep the reaction ignited. Record every setpoint change in the shift log together with the resulting `AI-301` and `PI-501`.

### 3.4 Start-up notes specific to R-501

The unit start-up procedure covers the full sequence.

**Fresh catalyst**

Fresh or oxidic catalyst must be reduced under a controlled procedure before production. Reduction releases water, and water is a temporary catalyst poison. Follow the catalyst supplier's reduction programme for heating rate, maximum water content in the effluent and maximum bed temperatures.

Pre-reduced catalyst still needs controlled reactivation.

**Heating up**

Heat R-501 at the rate allowed for the shell and internals, using the start-up heater where fitted. Circulate with K-402 at reduced makeup.

**Introducing reaction**

1. Introduce makeup gas only after the bed 1 inlet temperature is above the ignition temperature advised by the catalyst supplier.
2. Keep TIC-301 in MAN with TV-301 mostly closed until bed 1 shows a clear temperature rise.
3. Transfer the TICs to AUTO in order, bed 1 first, once the profile is stable.

**Checks before load increase**

Before increasing load, confirm the following:

- `AI-103` is at its normal level;
- `AI-101` is close to 3.0;
- `AIC-502.PV` is near setpoint.

### 3.5 Shutdown notes specific to R-501

**Planned shutdown**

1. Reduce makeup gas before reducing recycle.
2. Keep circulation through R-501 while the beds cool. Do not stop K-402 with makeup gas still flowing.

**After a trip**

After a trip with hot catalyst:

- keep R-501 under pressure, blocked in;
- monitor the bed temperatures for any rise;
- restart circulation before restoring makeup.

**Protecting the catalyst**

Reduced catalyst is pyrophoric. Never admit air or water to R-501.

**Depressurising**

Depressurise at the controlled rate set for the shell, which allows hydrogen to diffuse out of the shell wall. Hold under nitrogen if R-501 is to stay closed. Passivate the catalyst or keep it under inert gas before it is unloaded.

## 4. Maintenance

### 4.1 Preventive maintenance intervals

| Task | Interval |
|---|---|
| Bed temperature profile review against design | Daily |
| Thermocouple cross-check and replacement of failed elements | 12 months |
| Catalyst activity assessment (approach to equilibrium per bed) | 3 months |
| Pressure shell external inspection | 4 years, at turnaround |
| Catalyst replacement | 10 to 15 years, by activity trend |

### 4.2 Inspection methods

**Pressure shell and nozzles (R-501)**

- Inspect the shell internally and externally by visual examination and ultrasonic thickness measurement.
- Examine welds, nozzle welds and the closure region by wet fluorescent magnetic particle testing and by ultrasonic or TOFD testing.
- Assess the shell for:
  - high-temperature hydrogen attack, using advanced ultrasonic techniques on hot zones and welds;
  - nitriding of exposed internal surfaces;
  - temper embrittlement of the low-alloy shell.
- Record the minimum pressurisation temperature that applies at start-up.

**Main closure and bolting (R-501)**

- Inspect the sealing faces, the ring joint or lens seat, and the closure studs.
- Replace gaskets at every opening.
- Tension the closure studs with calibrated hydraulic tensioners to the vendor's procedure.

**Internals (R-501)**

When the cartridge is accessible, inspect the following:

- the basket for distortion or cracking;
- bed support grids and screens for tears, plugging or catalyst loss;
- quench distributors for blockage, erosion or detached parts;
- annulus gaps for bypass paths;
- thermowell integrity.

Record the catalyst level in each bed. Settling or loss shows up as a lower bed surface.

**Catalyst (R-501 beds 1 to 3)**

During a catalyst change, take samples from the top, middle and bottom of each bed. Send them for:

- surface area and activity testing;
- poison analysis, for sulphur, chlorine and oxygen compounds.

Bed 1 top samples show feed poisoning first.

**Temperature instruments (R-501)**

Check each bed thermocouple for:

- loop continuity and insulation resistance;
- correct reading against a calibrated source at the input card.

Check multipoint assemblies for broken elements.

### 4.3 Condition monitoring

Trend the following for R-501 and review them with the process engineer at a regular interval.

| Parameter | How to derive | What it shows |
|---|---|---|
| Bed 1 temperature rise | `TI-312` minus `TIC-301.PV` (baseline about 151 K) | Activity and poisoning of bed 1 |
| Bed 2 and bed 3 temperature rises | `TI-322` minus `TIC-302.PV`; `TI-332` minus `TIC-303.PV` | Duty shifting down the converter as bed 1 ages |
| Middle-to-outlet difference | `TI-311` versus `TI-312`, `TI-321` versus `TI-322`, `TI-331` versus `TI-332` | Approach to equilibrium within each bed. A widening gap means lower activity. |
| Conversion | `AI-301` minus `AI-503` | Overall performance |
| Loop pressure at fixed makeup | `PI-501` against `FIC-101.PV` | Overall conversion. A rising pressure at constant makeup means falling conversion. |
| Quench valve positions | `TV-301.POS`, `TV-302.POS`, `TV-303.POS` | Valves trending closed show heat deficit and declining activity |
| Converter pressure drop | `PI-201` minus `PI-501` (about 8.9 bar at baseline, includes the loop exchangers) | A gradual rise at constant `FI-201` can mean catalyst fines, screen plugging or exchanger fouling |
| Thermocouple consistency | Agreement of middle and outlet temperatures and of heat-balance estimates | Early detection of drifting sensors |

Normalise trends to the same feed flow, H2/N2 ratio and inerts level before concluding that the catalyst is ageing. Gradual, permanent decline is ageing. A step loss followed by recovery over several hours is temporary poisoning.

### 4.4 Isolation and safety precautions

**Positive isolation**

R-501 contains hydrogen, nitrogen and ammonia at about 200 barg. Before opening R-501:

- isolate it positively with spades or blinds at all process connections;
- do not rely on valves alone.

**Depressurising and purging**

Depressurise at the controlled rate. Purge with nitrogen until the hydrogen and ammonia contents are below the limits in the site gas-free procedure.

**Pyrophoric catalyst**

Reduced iron catalyst heats up rapidly and can ignite in air.

- Keep R-501 under nitrogen until the catalyst is either passivated by the supplier's controlled oxidation procedure or unloaded under inert gas.
- Monitor the bed temperatures during passivation and stop the air addition if the temperature limits are exceeded.

**Confined space entry under nitrogen**

Entry into an inerted converter is a high-risk confined space entry. It requires:

- supplied breathing air with an escape set;
- continuous oxygen monitoring;
- a trained standby and rescue team;
- a specific entry permit.

Nitrogen atmospheres give no warning.

**Catalyst dust**

Wear respiratory protection for catalyst handling. Collect spent catalyst in sealed, inert-blanketed containers.

**Ammonia**

Residual ammonia may be released from the catalyst and from deposits. Use gas detection and wear PPE.

**Lifting**

The cartridge removal and catalyst bins require a lift plan.

### 4.5 Acceptance criteria after work

**Before return to service**

R-501 is accepted for return to service when all of the following are complete:

1. Closure joints are made up to procedure and leak-tested at the specified test pressure and medium, with no detectable leaks.
2. All bed thermocouples pass loop checks and read consistently with each other at ambient or under nitrogen circulation.
3. The catalyst loading record confirms the specified volume per bed: 6.69, 9.63 and 15.2 m3, with level surfaces and screens installed.
4. Inerting is confirmed and the oxygen content is below the start-up limit.
5. Catalyst reduction or reactivation, where required, is complete to the supplier's end criteria.

**After return to production**

The following confirm acceptance once R-501 is back in production:

- The bed temperature profile returns to within the baseline bands in section 3.1.
- `AI-301` is in its normal band of 25.6 to 26.5 mol%, adjusted for the new catalyst state.
- `PI-501` is consistent with the makeup rate.
- The quench valves are inside their normal position bands with all TICs in AUTO.

## 5. Failure modes and troubleshooting

### 5.1 Catalyst deactivation (ageing or temporary loss of activity)

**Mechanism**

R-501 catalyst loses activity in two ways:

- **Permanent loss.** Thermal sintering, accelerated by high bed temperatures, and accumulated permanent poisons such as sulphur and chlorine.
- **Temporary loss.** Oxygen compounds and water (see 5.4).

As activity falls, each bed needs more temperature or more catalyst volume to approach equilibrium.

**Early symptoms on the tags**

- The bed 1 middle temperature `TI-311` falls below the outlet temperature `TI-312`. The reaction front is moving down the bed.
- The bed 1 temperature rise falls, and bed 2 and bed 3 take a larger share of the rise.
- `TV-301.POS` trends towards closed as TIC-301 holds the inlet temperature. The same applies to TV-302 and TV-303 later.
- `AI-301` falls slowly.
- `PI-501` rises at constant makeup flow.

**How to confirm**

1. Compare the trends over weeks to months at normalised conditions.
2. Exclude a feed upset by checking `AI-101`, `AI-102`, `AI-103`, `AIC-502.PV` and `AI-501`.
3. Exclude instrument drift (see 5.2).

A slow, monotonic decline that does not recover when the feed is clean indicates ageing.

**Typical causes**

- Normal ageing.
- Overtemperature excursions.
- Repeated poisoning events.
- Poor reduction at start-up.

**Corrective action**

- Raise the bed inlet setpoints in small steps as instructed by the process engineer, keeping the outlet temperatures below the high alarm limits.
- Hold the H2/N2 ratio and inerts at target to get the most from the remaining activity.
- Plan a catalyst replacement when conversion or loop pressure limits plant throughput.

### 5.2 Transmitter bias or drift on converter temperatures

**Mechanism**

A thermocouple or its signal chain reads consistently high or low. Causes include:

- drift of the element;
- a damaged or contaminated thermowell;
- a junction or compensation fault;
- an input card error.

A biased controller PV is the most dangerous case.

- If `TIC-301.PV` reads low, TIC-301 closes TV-301 and the real bed 1 inlet runs hot. Bed 1 then runs hotter than intended, conversion is lost to equilibrium, and the catalyst is exposed to sintering.
- If `TIC-301.PV` reads high, bed 1 runs cold, which risks extinction.

**Early symptoms on the tags**

- The controller holds the PV at setpoint, but the quench valve position moves outside its normal band without a process reason.
- One reading disagrees with its neighbours. In a healthy bed, the middle and outlet readings are close: `TI-311` and `TI-312`, `TI-321` and `TI-322`, `TI-331` and `TI-332`.
- `AI-301` and `PI-501` change in a direction that does not match the temperatures shown.
- A reading that stops moving while its neighbours vary is a frozen signal.

**How to confirm**

1. **Heat-balance check on the bed inlet.** The bed 1 inlet temperature must lie between `TI-300` and `TI-301`, according to the quench fraction set by `TV-301.POS`.
2. **Mixing check on beds 2 and 3.** The bed 2 inlet must be below `TI-312` and above `TI-300`, and similarly for bed 3.
3. **Field check.** Compare with a redundant element in the same thermowell or multipoint assembly, where fitted. Inject a calibrated signal at the input card.
4. **Wiring check.** Check compensation cable and connections.

**Typical causes**

- Thermocouple ageing at high temperature.
- Thermowell damage.
- Moisture in junction boxes.
- Card faults.
- Wrong range or configuration after maintenance.

**Corrective action**

1. If a controller PV is suspected, put the TIC in MAN at the current output.
2. Control on a validated alternative indication, such as the bed temperature rise and outlet temperatures, under the process engineer's instruction.
3. Repair or replace the element.
4. Return the TIC to AUTO only after the PV is proven against the heat balance.
5. Raise a work order and record the size of the bias.

### 5.3 Feed quality upset

**Mechanism**

The makeup gas or the recycled loop gas is off specification. Possible deviations are:

- an H2/N2 ratio away from about 3;
- high inerts (CH4 and Ar);
- high NH3 in the recycle gas;
- poisons in the makeup gas.

Each of these lowers the equilibrium and the reaction rate in R-501.

Hydrogen and nitrogen are consumed at exactly 3:1, so a small error in the makeup ratio accumulates in the loop gas over hours.

**Early symptoms on the tags**

| Tag | Change |
|---|---|
| `AI-101` | Moves from 2.99 mol/mol |
| `AI-102` | Rises above 0.66 mol% |
| `AIC-502.PV` | Moves from 3.40 mol/mol, or `AIC-502.OP` saturates |
| `AI-501` | Rises above its normal band |
| `AI-503` | Rises when `TI-501` is warm |

These are followed by falling bed temperature rises, falling `AI-301` and rising `PI-501`.

**How to confirm**

- Check the analyser trends against each other.
- Confirm analyser validity, including calibration status and sample system condition.
- Check AIC-502 mode and output, the purge FIC-503 and the separator temperature `TI-501`.

**Typical causes**

- Front-end air ratio upset.
- AIC-502 in MAN or saturated.
- Reduced purge.
- High CH4 slip from the front end.
- Cooling water problems raising `TI-501`.

**Corrective action**

1. Restore the H2/N2 ratio through AIC-502 with the front end.
2. Restore purge flow.
3. Correct the separator cooling.
4. If loop pressure approaches its alarm, reduce makeup gas in coordination with the front end.
5. Keep the bed inlet temperatures under control throughout.

### 5.4 Converter catalyst poisoning by oxygenates (R-501)

**Mechanism**

CO, CO2 and water in the makeup gas adsorb on the iron catalyst and block active sites. The poisoning:

- reduces activity within about an hour of exposure;
- is reversible, with activity recovering over several hours once the gas is clean.

Bed 1 sees the poisons first and is affected most. Its temperature rise falls, less NH3 forms, and the loop pressure rises at constant makeup.

**Early symptoms on the tags, in order of appearance**

| Order | Tag | Change |
|---|---|---|
| 1 | `AI-103` | Rises above its normal band of 1.33 to 2.43 ppm |
| 2 | `TI-311`, then `TI-312` | Falls. The bed 1 temperature rise falls. |
| 3 | `TV-301.POS` | Moves towards closed as TIC-301 holds the inlet temperature |
| 4 | `AI-301` | Falls below 25.6 mol% |
| 5 | `PI-501` and `PI-201` | Rise at constant `FIC-101.PV` |
| 6 | Beds 2 and 3 | Take a larger share of the rise, until they are also affected |

**How to confirm**

- `AI-103` rises first, and the bed 1 temperatures fall afterwards. This order distinguishes poisoning from instrument drift and from ageing.
- Check that `AI-103` is valid: confirm the sample flow and calibration, and that the value is not a single-sample spike or a frozen reading.
- Ask the front end to check methanator outlet analysis and CO2 removal performance.

**Typical causes**

- Front-end methanator upset, such as low methanator inlet temperature or deactivated methanation catalyst.
- CO2 removal carry-over or breakthrough.
- Water carry-over from makeup gas cooling.

**Corrective action**

1. Inform the front end immediately and remove the source.
2. If `AI-103` remains high, reduce the makeup gas flow through `FIC-101.SP` in coordination with the front end. This limits both poison exposure and the loop pressure rise.
3. Keep TIC-301 in AUTO, but watch that TV-301 does not saturate closed. If bed 1 continues to cool, raise `TIC-301.SP` in small steps as instructed by the process engineer, to keep bed 1 ignited.
4. Watch `PI-501` against its alarm limit. Increase the purge only on process engineer instruction.
5. After `AI-103` returns to normal, expect recovery over several hours. Restore the makeup rate gradually while watching the bed profile.
6. Record the size and duration of each event. Repeated events contribute to permanent deactivation.

### 5.5 Converter oscillation or extinction (R-501)

**Mechanism**

The feed/effluent preheat in H-502 gives positive thermal feedback. If the inlet temperature, the pressure or the catalyst activity falls too far while the bed inlet temperatures are not under control, R-501 can:

- enter a limit cycle of growing temperature swings; or
- extinguish, with the reaction dying out bed by bed.

**Early symptoms on the tags**

- Slow oscillation of `TIC-301.PV`, `TI-312`, `TI-301` and `TI-401` with a period of several minutes.
- A quench valve at 0 % or a TIC in MAN.
- A falling bed 1 temperature rise.
- `AI-301` falling steeply.
- Loop pressure rising.

**Corrective action**

1. Put the TICs in AUTO, or close the quench valves in MAN, to restore inlet heat.
2. Reduce makeup gas to limit the pressure rise.
3. Do not overcorrect. The inverse response makes outlet temperatures fall at first after an inlet increase.
4. If the reaction is extinguished, follow the restart section of the unit SOP.

### 5.6 Catalyst bed maldistribution or increased pressure drop (R-501)

**Mechanism**

Flow is spread unevenly through a catalyst bed. Causes include:

- catalyst settling, attrition or fines;
- screen damage or plugging;
- a blocked quench distributor;
- internal bypass at a damaged seal.

**Symptoms**

- A rising `PI-201` minus `PI-501` difference at constant `FI-201`.
- Poor agreement between temperatures in the same bed.
- A bed inlet that does not respond normally to quench valve movement.
- Conversion below expectation even though the temperatures appear normal.

**Confirmation and action**

1. Trend the pressure difference against flow.
2. Exclude fouling of E-503, H-502, H-501 and H-583.
3. Inspect the R-501 internals at the next shutdown.
4. Plan catalyst screening or replacement and repair of the internals.

### 5.7 Troubleshooting table

| Symptom | Possible causes | Checks |
|---|---|---|
| `TI-312` and bed 1 temperature rise falling; `AI-301` down; `PI-501` up | Oxygenate poisoning; ageing; feed ratio upset | `AI-103` first; `AI-101`, `AIC-502.PV`, `AI-501`; long-term trend of the bed 1 temperature rise |
| `AI-103` above its normal band | Methanator upset; CO2 removal carry-over; analyser fault | Front-end analyses; sample system; rule out a single-sample spike |
| Quench valve trending closed at constant SP | Activity loss in that bed; low preheat; PV reading high | Bed temperature rise; `TI-301`; heat-balance check of the PV |
| Quench valve trending open at constant SP | PV reading low; high preheat; high activity after a catalyst change | Heat-balance check; `TI-301`, `TI-401`; middle and outlet agreement |
| `TI-311` well below `TI-312` | Reaction front moving down bed 1; thermocouple fault | Bed 1 temperature rise trend; `AI-103`; element check |
| One temperature disagrees with its neighbours or stays flat | Drifting or failed thermocouple; frozen signal | Compare with neighbours and redundant elements; loop check |
| All R-501 temperatures bad at the same time | NODE-A communication failure | DCS diagnostics. Hold the TICs in their current state and use field indication. |
| Slow cycling of bed 1 inlet and outlet temperatures | TIC in MAN or a saturated quench valve; low inlet temperature; low activity | TIC modes and outputs; `TV-301.POS`; `AI-103` |
| All bed temperatures falling; `AI-301` collapsing | Extinction | `TIC-301.PV`, `TI-301`, `PI-201`; follow 5.5 |
| `AI-301` low; temperatures normal | Analyser fault; high `AI-503` (warm separator) | `AI-503`, `TI-501`; analyser validation |
| `PI-201` minus `PI-501` rising at constant `FI-201` | Catalyst fines; screen plugging; exchanger fouling | Pressure-drop trend; exchanger approach temperatures |
| Bed outlet temperatures above normal band | Low recycle flow; high inlet setpoints; PV reading low | `FI-201`, `SIC-201.PV`; TIC setpoints; heat-balance check |

## 6. Spare parts and consumables

The following spares for R-501 are typically classed as critical because of long lead times or because the converter cannot run without them.

| Item | Notes |
|---|---|
| Replacement catalyst charge | Full charge for beds 1 to 3, about 31.5 m3, oxidic or pre-reduced as specified. Can be held by agreement with the supplier. Store dry and sealed. |
| Bed 1 top-up catalyst | For topping up bed 1 if it settles or if its top layer is replaced after poisoning |
| Inert support balls and hold-down media | Sizes as on the loading diagram |
| Bed support screens and wire mesh | Profile-wire or mesh panels and fixings for each bed |
| Main closure gaskets | Ring-type or lens gaskets for the main closure and the high-pressure nozzles. Single use. |
| Closure studs and nuts | Full set for the main closure. Material certificates must be traceable. |
| Thermocouple elements and multipoint assemblies | For each bed's inlet, middle and outlet points, with compensation cable and terminal heads |
| Thermowell gaskets and glands | For thermocouple replacement without opening the main closure, where the design allows |
| Quench distributor parts | Nozzles, ring sections and fixings as specified by the internals vendor |
| Internal seals and annulus gaskets | For cartridge-to-shell seals |
| Nitrogen | For purging, inerting and catalyst protection. Supply must be secured for shutdown and catalyst handling. |
| Passivation and handling consumables | Sealed inert-blanketed bins, dust filters, breathing-air equipment for inert entry |
| Analyser consumables | Calibration gases and sample-system spares for `AI-301` and `AI-103` |
