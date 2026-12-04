# Vessel operation and maintenance manual, Ammonia synthesis plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| MAN-VESSEL | A | 2024-03-15 | Demo Fertilizers, Technical Department | OEM documentation, reviewed by Reliability Engineering |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| A | 2024-03-15 | First issue |

## 1. Scope and description

### 1.1 Scope

This manual covers the product separator V-502 in the ammonia synthesis plant (AMM), ISO 14224 equipment class VE (vessel). It covers the pressure vessel and its internals. It also covers the measurements that report V-502 conditions and loop gas composition: separator pressure, temperature and level, loop gas analysis, and the loop H2/N2 ratio controller AIC-502.

The following items are separate equipment with their own manuals. They are referred to here only where they affect V-502:

- Product level control valve LV-501 and its controller LIC-501.
- Purge gas flow control valve FV-503 and its controller FIC-503.
- Water cooler H-583.
- Recycle compressor K-402.

### 1.2 Function of V-502 in the synthesis loop

V-502 is the point in the loop where liquid ammonia product is removed and where fresh makeup gas enters.

**Inlet.** The converter R-501 effluent is cooled in turn through H-502, H-501, the interchanger E-503 and the water cooler H-583. Most of the ammonia condenses and the two-phase stream enters V-502. Makeup gas from K-401 also joins the loop at V-502. The condensing ammonia washes trace water and oxygenates out of the makeup gas before that gas reaches the catalyst.

**Gas outlet.** V-502 separates the stream into two phases. The vapour leaves overhead to the suction of the recycle compressor K-402. It is then heated in E-503 and H-502 and returns to R-501.

**Liquid outlet.** Liquid ammonia leaves from the bottom on level control through LV-501. It carries most of the dissolved inerts (CH4 and Ar) out of the loop.

**Purge.** A small purge gas stream is taken on flow control through FV-503 to limit inert build-up.

Because V-502 sets both the loop pressure reference and the ammonia content of the recycled gas, its condition directly affects converter performance. Two relationships matter most:

- The ammonia remaining in the separator vapour rises with separator temperature (y_NH3,vapour = K · x_NH3 · Psat_NH3(T_sep) / P). A warmer V-502 recycles more ammonia to R-501, which lowers conversion and raises loop pressure.
- Loop pressure settles where conversion balances the makeup gas. Any loss of conversion therefore shows up first as a rise in `PI-501`.

### 1.3 Design basis

| Quantity | Design basis value |
|---|---|
| Separator operating pressure | 195.3 bar |
| Separator operating temperature | 40.4 degC |
| Liquid NH3 product | 4,172 kmol/h, 0.969 mol fraction NH3 |
| Makeup gas entering at V-502 | 8,219 kmol/h (71 t/h), H2/N2 = 3.00, inerts 0.63 mol% |
| Purge | 4.257 kmol/h |
| Converter pressure rise over separator | 8.7 bar (from K-402) |

### 1.4 Construction typical for this service

V-502 is a high-pressure vertical gravity separator in hydrogen, nitrogen and anhydrous ammonia service at near-ambient temperature. Typical features:

- **Shell and heads.** Thick-walled shell, either a forged ring or multilayer construction, in a carbon or low-alloy steel suitable for ammonia service and for the low temperatures reached on depressurisation (see 3.5). The vessel is post-weld heat treated to reduce susceptibility to ammonia stress corrosion cracking (SCC).
- **Inlet device.** Distributes the two-phase inlet stream and reduces its momentum so that liquid drops out without re-entrainment.
- **Mist eliminator.** A wire-mesh pad or vane pack below the vapour outlet. It removes fine ammonia droplets before the gas reaches K-402.
- **Liquid outlet.** Fitted with a vortex breaker to prevent gas entrainment into the product line at low level.
- **Instrument connections.** Level bridle or direct nozzles for the level transmitter and a local level gauge. Pressure and temperature tappings, with thermowells. A sample connection for the loop gas analysers.
- **Other nozzles.** Makeup gas inlet, purge gas offtake, relief valve connection, drain and vent connections, and a manway or inspection opening sized for internal inspection.

No separately registered components are listed for V-502 in the asset register. The internals above are maintained as part of the vessel.

## 2. Instrumentation and protection

### 2.1 Tags on V-502

| Tag | Measures | Normal value (commissioning baseline) |
|---|---|---|
| `PI-501` | Separator V-502 pressure | 198.2 barg (normal band 193.6 to 204.6) |
| `TI-501` | Separator V-502 temperature | 40.6 degC (normal band 39.5 to 42.2) |
| `LIC-501.PV` | Separator V-502 level | 50.0 % (normal band 49.6 to 50.4) |
| `AI-501` | Loop gas inerts (CH4 + Ar) | 5.51 mol% (normal band 5.14 to 5.89) |
| `AI-503` | Loop gas NH3 | 13.4 mol% (normal band 13.2 to 13.8) |
| `AIC-502.PV` | Loop gas H2/N2 ratio | 3.41 mol/mol (normal band 3.28 to 3.56) |
| `AIC-502.SP` | Loop gas H2/N2 ratio setpoint | 3.40 mol/mol |
| `AIC-502.OP` | Makeup H2/N2 trim to front end | No baseline; read against its normal operating position |
| `AIC-502.MODE` | AIC-502 mode (0 MAN, 1 AUTO) | 1 (AUTO) in normal operation |

### 2.2 Related tags used to cross-check V-502

| Tag | Measures | Normal value (commissioning baseline) |
|---|---|---|
| `LIC-501.SP` | Separator V-502 level setpoint | 50.0 % |
| `LV-501.POS` | Product valve LV-501 position | 49.4 % (normal band 48.3 to 50.6) |
| `FI-502` | Liquid ammonia product flow | 71.0 t/h (normal band 69.3 to 72.7) |
| `FIC-503.PV` | Purge gas flow | 43.0 kg/h (normal band 41.4 to 44.6) |
| `FIC-101.PV` | Makeup gas flow | 71.0 t/h (normal band 70.0 to 72.0) |
| `AI-101` | Makeup gas H2/N2 ratio | 2.99 mol/mol (normal band 2.99 to 3.01) |
| `AI-102` | Makeup gas inerts | 0.62 mol% (normal band 0.60 to 0.66) |
| `AI-103` | Makeup gas oxygenates (CO + CO2) | 1.85 ppm (normal band 1.33 to 2.43) |
| `PI-201` | Converter inlet pressure | 207.1 barg (normal band 202.6 to 213.5) |
| `TI-404` | Water cooler H-583 gas outlet temperature | 27.2 degC (normal band 26.2 to 28.9) |
| `TI-405` | Cooling water supply temperature | 14.1 degC (normal band 13.1 to 15.8) |
| `AI-301` | Converter outlet NH3 | 26.1 mol% (normal band 25.6 to 26.5) |

### 2.3 Measurement characteristics

- **Analysers.** `AI-501`, `AI-503` and `AIC-502.PV` are online analysers. Each updates once per 5-minute sample cycle, holds its value between samples and carries a sample-system delay of 240 s. A composition change in V-502 therefore appears on the DCS several minutes late and as a step, not a smooth trend. Analysers drift more than any other instrument class on the loop, so they need the most frequent cross-checking (see 5.1).
- **Node grouping.** All V-502 tags, LV-501 and FV-503 sit on DCS node NODE-B. A NODE-B communication outage marks all of them bad at the same time. Treat a simultaneous loss of quality across NODE-B as a system fault, not a process event.
- **Historian artefacts.** The historian can show three kinds of artefact that are not process events:
  - Isolated single-sample spikes.
  - Stuck readings, where a tag repeats its last value with good quality.
  - Gaps during DCS outages.

  A level or pressure that is perfectly flat for a long period is suspect. Real measurements on this service always show small noise.

### 2.4 Controllers associated with V-502

| Loop | Measured | Final element | Action | Kc | Ti (s) | Nominal SP |
|---|---|---|---|---|---|---|
| LIC-501 | `LIC-501.PV` | LV-501 product valve | direct | 2.0 | 900 | 50.0 % |
| AIC-502 | `AIC-502.PV` | H2/N2 trim to front end (`AIC-502.OP`) | reverse | 15.0 | 3600 | 3.4 mol/mol |
| FIC-503 | `FIC-503.PV` | FV-503 purge valve | reverse | 0.5 | 20 | 43.0 kg/h |

LIC-501 is deliberately tuned slow (Ti 900 s) so that it averages out level disturbances and does not upset the product let-down. AIC-502 is slower still (Ti 3600 s) because of the analyser sample interval and delay.

### 2.5 Alarms and trips typical for this service

The alarm and trip setpoints are held in the plant alarm and trip schedule and are not repeated here. The functions typical for a synthesis loop separator are:

- **High level and high-high level on V-502.** Liquid carry-over damages the recycle compressor K-402, so high-high level normally acts on the K-402 protection.
- **Low level and low-low level on V-502.** Loss of liquid seal lets high-pressure loop gas blow through LV-501 into the downstream let-down system, which is rated for a much lower pressure. Low-low level normally closes the product line on an independent shut-off and is a safety-critical function.
- **High pressure on V-502.** `PI-501` rising indicates loss of conversion or excess makeup. Overpressure protection is provided by the relief valve(s) on the loop.
- **High separator temperature on `TI-501`.** Indicates loss of cooling at H-583 and rising ammonia recycle.
- **High loop inerts on `AI-501`.** Prompts a review of the purge rate.
- **Deviation alarm on AIC-502.** Raised when `AIC-502.PV` departs from `AIC-502.SP`.
- **Bad-quality and analyser-fault alarms** on the analyser and transmitter tags.

Level protection must use a measurement independent of `LIC-501.PV`, so that a single transmitter fault cannot both cause and hide a low or high level.

## 3. Normal operation

### 3.1 What to watch

Check the following once per shift, and after any change in rate, cooling water or makeup gas:

| Check | Normal condition |
|---|---|
| `PI-501` | Within its normal band. The trend is more important than the absolute value: a steady upward drift at constant `FIC-101.PV` means conversion is falling. |
| `TI-501` | Within its normal band and following `TI-404` |
| `LIC-501.PV` | Steady at `LIC-501.SP`, with LIC-501 in AUTO |
| `LV-501.POS` | Close to its normal band |
| `FI-502` | Close to `FIC-101.PV` (both about 71 t/h at baseline) |
| `AIC-502.PV` | Close to `AIC-502.SP`, with AIC-502 in AUTO and `AIC-502.OP` not saturated |
| `AI-501` | Within its normal band, with FIC-503 in AUTO at its normal setpoint |
| `AI-503` | Within its normal band and consistent with `TI-501` |
| `PI-201` minus `PI-501` | About 8.9 bar at baseline (design 8.7 bar). This is the pressure rise developed by K-402. |

### 3.2 Pressure and the loop material balance

V-502 does not control its own pressure. Loop pressure is set by the balance between makeup gas entering at V-502 and gas consumed by reaction in R-501, with small losses to the purge and to gas dissolved in the product.

Anything that reduces conversion raises `PI-501` at constant makeup rate. Examples:

- Lower catalyst activity.
- A loop H2/N2 ratio away from its setpoint.
- Higher inerts.
- A warmer separator.

Anything that improves conversion lowers it. Before acting on a pressure change, identify which of these has moved.

### 3.3 Separator temperature and ammonia recycle

`TI-501` is governed by the water cooler H-583 outlet temperature (`TI-404`) and the cooling water supply temperature (`TI-405`). At baseline `TI-501` reads about 13 K above `TI-404`, because the makeup gas also enters V-502.

A rise in `TI-501` increases the NH3 vapour pressure in V-502. Two effects follow:

- `AI-503` rises, so more ammonia returns to the converter, `AI-301` gains less across R-501, and `PI-501` rises.
- Less ammonia condenses, so `FI-502` falls temporarily until the loop settles.

For a warm separator, first check cooling water supply temperature and flow at H-583 before looking at V-502 itself.

### 3.4 H2/N2 ratio and inerts

**H2/N2 ratio.** Hydrogen and nitrogen are consumed at exactly 3:1, so a small error in the makeup ratio (`AI-101`) accumulates in the loop gas. AIC-502 holds the loop ratio at about 3.4 by trimming the front-end air through `AIC-502.OP`. Keep AIC-502 in AUTO. In MAN, the loop ratio wanders over hours and conversion falls.

**Inerts.** CH4 and Ar enter with the makeup gas (`AI-102`). Most leave dissolved in the liquid ammonia through LV-501 and only a small part leaves through the purge. Do not expect a large change in purge rate to change `AI-501` quickly. The inventory responds over hours.

### 3.5 Start-up and shutdown notes specific to V-502

The unit SOPs give the full sequence. Points specific to V-502:

1. **Level before AUTO.** Do not put LIC-501 in AUTO with V-502 empty. Allow liquid to accumulate with LV-501 closed until `LIC-501.PV` reaches its setpoint and the independent level measurement agrees. Then transfer LIC-501 to AUTO bumplessly.
2. **Low-level protection.** Never bypass the low-low level protection to drain V-502 into the let-down system while the loop is pressurised. Gas blow-by into the low-pressure system is the main hazard of this vessel.
3. **Analyser confirmation.** On start-up, `AI-503` and `AIC-502.PV` take at least one sample cycle plus the sample delay to show valid values. Do not put AIC-502 in AUTO until the analyser has returned stable, plausible readings.
4. **Pressurisation and depressurisation.** Follow the rate limits in the unit SOP for this thick-walled vessel.
5. **Autorefrigeration.** Depressurising V-502 while it contains liquid ammonia chills the vessel as the ammonia flashes, towards the atmospheric boiling point of ammonia. Do not repressurise a cold V-502 until the shell temperature is above its minimum design metal temperature.
6. **Draining for shutdown.** Drain the liquid ammonia to the designated system before depressurising below the pressure at which autorefrigeration would take the shell below its minimum design metal temperature.
7. **Before opening.** Before V-502 is opened, the ammonia must be fully removed by draining, depressurising and purging with nitrogen (see 4.4).

## 4. Maintenance

### 4.1 Preventive maintenance intervals

| Task | Interval |
|---|---|
| Level instrument cross-check (gauge glass against transmitter) | Weekly |
| Demister differential pressure review | Monthly |
| Internal visual inspection | 4 years, at turnaround |

### 4.2 Inspection methods for V-502

V-502 is inspected under the plant pressure equipment inspection scheme. The main damage mechanisms for this service are:

- **Ammonia stress corrosion cracking (SCC).** Anhydrous ammonia with trace oxygen and low water content can crack carbon steel, mainly at welds and heat-affected zones with high residual or hardness levels. Air ingress during shutdowns raises the risk.
- **Fatigue at nozzles and supports.** Caused by pressure cycling during start-ups, shutdowns and trips.
- **Mechanical damage to internals.** The mist eliminator pad can be displaced or torn by liquid slugs or rapid depressurisation. The inlet device and vortex breaker can be eroded or loosened.
- **Deposits.** Ammonium carbamate or carbonate can form where oxygenates in the makeup gas meet ammonia, in nozzles, instrument connections and on the mist eliminator.

Typical inspection methods for V-502:

| Area | Method |
|---|---|
| Internal welds and heat-affected zones (shell, heads, nozzles) | Wet fluorescent magnetic particle testing (WFMT) after cleaning to bare metal |
| Shell, from outside (for indications and wall thickness) | Ultrasonic testing (UT, including phased array or TOFD where specified) |
| Nozzle reinforcement and support attachments | Visual inspection and surface crack detection |
| Mist eliminator, inlet device, vortex breaker | Visual inspection for displacement, damage, fouling and fastener integrity |
| Level bridle and instrument nozzles | Inspection for deposits and blockage |
| Flange faces and ring joint grooves | Inspection for damage before reassembly |

Any crack indication in V-502 is referred to the inspection engineer for assessment before the vessel returns to service.

### 4.3 Condition monitoring of V-502 from process data

V-502 has no dedicated condition monitoring instruments, so its condition is judged from process data. Review these trends routinely:

- **Mist eliminator.** Watch for signs of liquid carry-over to K-402: unexplained changes in K-402 behaviour, or `AI-503` higher than `TI-501` would explain. A damaged or fouled mist eliminator cannot be confirmed from the DCS. Record the suspicion for the next internal inspection.
- **Level instrument health.** Compare `LIC-501.PV` with the local gauge and the independent level measurement once per shift. Check that `LIC-501.PV` shows its normal small noise. A flat, noise-free trace indicates a stuck reading.
- **Level control.** Compare `LV-501.POS` with `LIC-501.OP` and `FI-502` with `FIC-101.PV`. Sustained movement of `LV-501.POS` away from its normal band at constant rate indicates a change in product valve condition or a level measurement problem.
- **Analysers.** Track the routine validation results for `AI-501`, `AI-503` and `AIC-502.PV`. A steady offset growing between validations is drift (see 5.1).
- **Flange and seal integrity.** Use local ammonia detection and field rounds. Small leaks at flanges and instrument connections on V-502 are detected by smell and fixed gas detectors.

### 4.4 Isolation and safety precautions for work on V-502

V-502 contains anhydrous ammonia and hydrogen at about 200 barg. Before any work that breaks containment, carry out the following steps under permit and the site isolation standard:

1. Shut down the synthesis loop according to the unit SOP and drain the liquid ammonia from V-502 to the designated system. Observe the autorefrigeration precautions in 3.5.
2. Depressurise V-502 to flare or the designated vent system at the rate set in the SOP.
3. Isolate V-502 with positive isolation (spades or blinds) on every process connection:
   - Inlet from H-583.
   - Makeup gas inlet.
   - Vapour outlet to K-402.
   - Product line to LV-501.
   - Purge line to FV-503.
   - Analyser sample connections.
   - Relief connections, where the relief system design allows.
4. Purge with nitrogen until ammonia and hydrogen are below the limits in the gas-free standard. Then air-purge before entry.
5. Treat V-502 as a confined space for entry. Carry out continuous gas testing for ammonia, hydrogen and oxygen, and use the respiratory protection and rescue arrangements required by the confined space permit.
6. Treat residual ammonia in dead legs, the level bridle and instrument lines as live until proven clear.
7. For instrument work only (transmitter or analyser sample line), isolate and depressurise the instrument connection with double block and bleed. Vent it to a safe location. When isolating a level transmitter, place LIC-501 in MAN first.
8. When `AIC-502.PV` is taken out of service, place AIC-502 in MAN first and hold `AIC-502.OP`. Inform the front-end operator.

### 4.5 Acceptance criteria after work on V-502

**After internal work.** V-502 is returned to service only when all of the following are met:

- All inspection findings are closed out or formally accepted by the inspection engineer.
- Internals are reinstated and secured, and the mist eliminator is correctly seated with no gaps at the vessel wall.
- All spades and blinds are removed against the isolation register.
- Joints are made up with new gaskets and controlled bolt tensioning to the specified values.

**After any work.**

- A leak test at the pressure required by the inspection scheme is passed, followed by a nitrogen and ammonia leak check on all disturbed joints during pressurisation.
- Instruments disturbed during the work are calibrated or validated:
  - `PI-501` agrees with `PI-201` less the normal compressor rise.
  - `TI-501` follows `TI-404` with the normal difference.
  - `LIC-501.PV` agrees with the local gauge and the independent level measurement.
  - Analysers pass validation with certified calibration gas.
- After restart, LIC-501, AIC-502 and FIC-503 hold their setpoints in AUTO. `PI-501`, `TI-501`, `AI-501` and `AI-503` return to their normal bands once the loop is at normal rate.

## 5. Failure modes and troubleshooting

### 5.1 Transmitter bias or drift on V-502 measurements

**Mechanism.** A measurement on V-502 reads consistently high or low. Causes include calibration drift in the transmitter, a partly blocked or liquid-filled impulse line, a fouled thermowell, or, for the analysers, a degraded sample system or a calibration gas fault. The analysers (`AI-501`, `AI-503`, `AIC-502.PV`) drift fastest. Pressure, temperature and level transmitters drift slowly, but an impulse line problem can cause a sudden offset.

**Why it matters.** A biased measurement in a control loop makes the controller drive the process off target while the DCS shows the setpoint being held:

- A bias on `AIC-502.PV` moves the true loop H2/N2 ratio away from 3.4. Conversion falls and `PI-501` rises, with AIC-502 showing no deviation.
- A bias on `LIC-501.PV` moves the true level in V-502. A low-reading level transmitter is the more dangerous case: the true level runs high towards carry-over into K-402.
- A high-reading transmitter lets the true level fall towards gas blow-by.

**Early symptoms on the tags.**
- `AIC-502.OP` trends steadily to a new position, or towards a limit, while `AIC-502.PV` stays at setpoint and `AI-101` is unchanged.
- `PI-501` rises slowly and `AI-301` falls with no change in makeup gas, catalyst temperatures or `TI-501`.
- `LV-501.POS` and `FI-502` move away from their normal relationship with `FIC-101.PV` while `LIC-501.PV` stays at setpoint.
- `AI-503` does not follow `TI-501`. A warmer separator should raise loop NH3.
- `PI-501` and `PI-201` diverge from the normal difference of about 8.9 bar at constant K-402 speed (`SIC-201.PV`).

**How to confirm.**
1. Compare the suspect tag against independent measurements using the cross-checks in the table in 5.7.
2. For analysers, run a validation with certified calibration gas and take a grab sample for laboratory analysis.
3. For level, compare against the local gauge and the independent level measurement. Check the impulse lines and bridle for blockage or deposits.
4. For pressure and temperature, compare with a calibrated test instrument at the transmitter.

**Typical causes.**
- Analyser calibration drift.
- A wet or blocked sample line.
- Sample conditioning filter fouling.
- Carbamate deposits in level or pressure tappings.
- Damaged transmitter electronics.
- Loss of seal fluid in a remote-seal level transmitter.

**Corrective action.**
1. Place the affected controller in MAN and hold its output at the last good value. For AIC-502, hold `AIC-502.OP`. For LIC-501, control level on the local gauge or independent measurement with operator attendance.
2. Recalibrate or repair the instrument under the isolation precautions in 4.4.
3. Return the controller to AUTO only after the measurement passes validation.
4. Record the offset found. Repeated drift on the same instrument justifies a sample-system or transmitter review.

### 5.2 Feed quality upset (makeup gas entering V-502)

**Mechanism.** Makeup gas from K-401 enters the loop at V-502 off specification. The effect depends on the contaminant:

- **H2/N2 ratio off 3.0 (`AI-101`).** The error accumulates in the loop, because H2 and N2 are consumed at exactly 3:1. AIC-502 must correct it.
- **High inerts (`AI-102`).** CH4 and Ar build up in the loop and lower the equilibrium conversion.
- **Oxygenates (`AI-103`).** CO and CO2 react partly with ammonia in V-502 to form carbamate. The remainder reaches R-501 and temporarily poisons the catalyst, mainly bed 1. Activity falls within about an hour of exposure and recovers over several hours once the gas is clean.

**Early symptoms on the tags.**
- **Ratio upset.** `AI-101` moves off 3.00. `AIC-502.PV` follows after the analyser delay and `AIC-502.OP` moves to correct it.
- **Inerts upset.** `AI-102` rises above its normal band. `AI-501` rises slowly over hours and `PI-501` creeps up.
- **Oxygenate upset.** `AI-103` rises. The bed 1 temperature profile then changes: `TI-311` and `TI-312` fall as activity drops. `AI-301` falls and `PI-501` rises at constant makeup.
- **All upsets.** The downstream conversion change appears in `AI-301` and in `FI-502` relative to `FIC-101.PV`.

**How to confirm.**
- Confirm that the makeup gas analyser change is real by checking `AI-101`, `AI-102` and `AI-103` against a laboratory grab sample and against the front-end operator's data.
- Confirm the loop response with `AIC-502.PV`, `AI-501`, `AI-301` and `PI-501`.
- A feed upset shows on the makeup analysers first. An instrument fault on V-502 does not.

**Typical causes.** Front-end upsets, including:
- Air/feed ratio disturbances.
- Methanator or CO2 removal problems (oxygenates, CH4).
- Rate changes in the front end that are not matched in the loop.

**Corrective action.**
1. Inform the front-end operator and have the source corrected.
2. Keep AIC-502 in AUTO for ratio upsets unless `AIC-502.OP` saturates. In that case the front end must correct the ratio directly.
3. For inerts, review the `FIC-503.SP` purge rate with the shift engineer. Inerts leave mainly with the product, so the response is slow.
4. For oxygenates, follow the converter operating procedure. If the source cannot be removed quickly, reducing makeup rate is the usual response.
5. Watch `PI-501` against the high-pressure alarm.
6. Expect catalyst activity to recover over several hours after the gas is clean.
7. After a significant oxygenate excursion, check V-502 instrument tappings and the level bridle for carbamate deposits at the next opportunity.

### 5.3 Level measurement failure on V-502 (stuck or failed level reading)

**Mechanism.** `LIC-501.PV` stops representing the true level. Causes are a stuck transmitter, a blocked tapping, loss of remote-seal fill fluid, or a reading frozen by the DCS while still showing good quality. LIC-501 then holds LV-501 at a position unrelated to the true level.

**Early symptoms.**
- `LIC-501.PV` is flat with no noise.
- `LIC-501.OP` and `LV-501.POS` stop moving or drift steadily.
- `FI-502` departs from `FIC-101.PV`.
- The local gauge or independent level measurement disagrees with `LIC-501.PV`.

**Confirm and act.**
1. Compare with the local gauge and the independent level measurement.
2. Put LIC-501 in MAN and control level manually with continuous attendance.
3. Repair the transmitter under 4.4.
4. Treat this failure as urgent: it defeats normal level control on a vessel whose high and low level both have serious consequences.

### 5.4 Loss of cooling and high separator temperature

**Mechanism.** Reduced cooling at H-583 raises the inlet temperature to V-502. Causes include high cooling water supply temperature, low cooling water flow, or fouling of the H-583 tube bundle. More ammonia stays in the vapour and is recycled.

**Symptoms.**
- `TI-404` and `TI-501` rise together.
- `AI-503` rises after the analyser delay.
- `PI-501` rises.
- `FI-502` falls temporarily.
- `TI-405` high indicates a supply-temperature cause.

**Confirm and act.** If `TI-404` is normal but `TI-501` is high, suspect the `TI-501` measurement (5.1). Otherwise restore cooling according to the H-583 manual. Reduce rate if `PI-501` approaches the high-pressure alarm.

### 5.5 Mist eliminator damage or fouling, and liquid carry-over

**Mechanism.** A displaced, torn or fouled mist eliminator, or a level running high, allows liquid ammonia to carry over to K-402.

**Symptoms.**
- `AI-503` is higher than `TI-501` would explain.
- K-402 behaviour changes (see the K-402 manual).
- `FI-502` is low relative to `FIC-101.PV` with no change in temperature or level.

**Confirm and act.** Carry-over usually cannot be confirmed from DCS data alone. Verify the level first (5.3). If the level is correct and the symptoms persist, plan an internal inspection (4.2).

### 5.6 External leak from V-502 flanges or instrument connections

**Mechanism.** Gasket relaxation, bolt load loss or connection damage on the high-pressure joints causes a leak of ammonia and hydrogen.

**Symptoms.**
- Fixed ammonia detector alarms or ammonia smell on rounds.
- A large leak shows as a `PI-501` drop or an unexplained loss of material balance.

**Act.** Follow the site gas release response. Do not attempt hot bolting on V-502 joints unless an engineered procedure has been approved.

### 5.7 Troubleshooting table

| Symptom | Possible causes | Checks |
|---|---|---|
| `PI-501` rising at constant `FIC-101.PV` | Loss of conversion; warm separator; high inerts; loop H2/N2 off target; `PI-501` bias | `AI-301`, `TI-501`, `AI-501`, `AIC-502.PV` vs `AIC-502.SP`, `AI-103`; compare `PI-501` with `PI-201` |
| `PI-501` and `PI-201` difference outside about 8.9 bar | Transmitter bias on either tag; change in K-402 speed | `SIC-201.PV`; test-gauge check of both transmitters |
| `TI-501` high | H-583 cooling loss; high `TI-405`; `TI-501` bias | `TI-404`, `TI-405`, `TI-406`, `AI-503` |
| `AI-503` high | Warm separator; analyser drift; carry-over | `TI-501`, analyser validation, grab sample |
| `AIC-502.OP` drifting or saturated with PV at SP | `AIC-502.PV` drift; persistent makeup ratio error | `AI-101`, analyser validation, grab sample, `AI-301` trend |
| `AIC-502.PV` deviating from `AIC-502.SP` | Makeup ratio upset; AIC-502 in MAN; trim at limit | `AI-101`, `AIC-502.MODE`, `AIC-502.OP` |
| `AI-501` high | Makeup inerts high; purge reduced; analyser drift | `AI-102`, `FIC-503.PV` vs `FIC-503.SP`, `FIC-503.MODE`, analyser validation |
| `LIC-501.PV` flat, noise-free | Stuck reading; blocked tapping; transmitter failure | Local gauge, independent level, `LV-501.POS`, `FI-502` vs `FIC-101.PV` |
| `LV-501.POS` outside normal band at constant rate | Level measurement bias; LV-501 problem; product rate change | Local gauge, `FI-502`, `LIC-501.OP` vs `LV-501.POS` |
| `FI-502` low relative to `FIC-101.PV` | Inventory building (pressure rising); warm separator; carry-over; level bias | `PI-501`, `TI-501`, `AI-503`, level cross-check |
| All V-502 tags bad together | NODE-B communication outage | DCS system status; field readings on local gauges |
| Single-sample spike on one tag | Measurement artefact | Neighbouring samples and related tags; no action if isolated |
| `AI-103` high, `TI-311` and `TI-312` falling | Oxygenate feed upset poisoning bed 1 | Front-end status, `AI-301`, `PI-501` |

## 6. Spare parts and consumables

Typical critical spares for V-502 and its instrumentation:

**Pressure boundary**
- Ring-type joint or other high-pressure gaskets for every V-502 process nozzle, manway and instrument flange, in the specified material.
- Replacement stud bolts and nuts for the main nozzles and manway, to the vessel material specification.
- Relief valve spares (soft goods, trim set) or a complete spare relief valve, as defined in the relief valve register.

**Internals**
- Mist eliminator pad or vane pack, with its support grid fasteners and hold-down clamps.
- Fasteners and clips for the inlet device and vortex breaker.

**Level instrumentation**
- Complete spare level transmitter of the installed type, pre-configured for V-502 service.
- Remote-seal assemblies and fill fluid, where fitted.
- Local level gauge spares (glass or magnetic gauge parts, gaskets, isolation valve packing).
- Impulse line fittings and double block and bleed manifold spares.

**Pressure and temperature instrumentation**
- Spare pressure transmitter for `PI-501` duty.
- Spare temperature element for `TI-501` duty. Thermowells are replaced only as an engineered item.

**Analysers (`AI-501`, `AI-503`, `AIC-502.PV`)**
- Certified calibration and validation gases for H2, N2, CH4, Ar and NH3.
- Sample conditioning filters, membranes and pressure regulators.
- Sample line heat-tracing components and solenoid valves.
- Detector or column spares as recommended by the analyser vendor.

**Consumables**
- Nitrogen for purging and leak testing.
- Leak detection fluid suitable for ammonia service.
- Magnetic particle inspection materials and couplant for inspection.
- Thread lubricant approved for the bolting material.
