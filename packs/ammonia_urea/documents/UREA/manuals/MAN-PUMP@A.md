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

This manual covers the pump equipment class (ISO 14224 class PU) in the Urea plant (UREA). The class has one item:

| Equipment | Description | Unit | Criticality |
|---|---|---|---|
| LV-501 | Carbamate recycle pump (variable speed) | LP recirculation (lp_recirculation) | High |

The item number LV-501 follows the loop numbering of the carbamate tank level controller LIC-501. LV-501 is the final control element of that loop: the controller output sets the pump speed. There is no separate level control valve.

The full start-up and shutdown sequences of the LP recirculation and HP synthesis units are in the unit SOPs. This manual covers only the pump-specific parts.

### 1.2 Function in the process

LV-501 returns the carbamate recovered in the LP section to the HP synthesis loop:

1. Stripper bottoms from the HP stripper E-201 are let down through LV-301 to the LP decomposer and carbamate condenser E-501, which runs at about 4 bar. The remaining carbamate decomposes there.
2. The released NH3 and CO2 are condensed with process water (FIC-502) and drain to the carbamate tank T-501.
3. LV-501 takes suction from T-501 and pumps the carbamate solution to the HP section, through the HP scrubber, into the HP carbamate condenser E-202 (flow FI-501).

The pump raises the solution from LP decomposition pressure to above synthesis pressure, which is about 139 barg at PIC-201. It therefore works across the full pressure difference between the LP and HP sections. The carbamate recycle carries the water and the unconverted NH3 and CO2 that the HP stripper did not recover. If LV-501 stops, that material accumulates in T-501. The HP loop also loses part of its liquid feed, and with it part of its water and N/C balance.

LV-501 is criticality high. A trip of LV-501 cannot be compensated within the LP section for long. Unless the pump is restored, an extended outage forces a load reduction or shutdown of the synthesis.

### 1.3 Design and construction typical for this service

HP carbamate recycle pumps in CO2-stripping urea plants are usually multistage centrifugal pumps of barrel (double-casing) design. Some plants use reciprocating plunger pumps instead. The description below applies to the centrifugal barrel design with a variable-speed drive. Where LV-501 differs, the OEM manual governs.

- **Casing:** forged barrel outer casing rated for the full discharge pressure, with a removable inner cartridge holding the stages. Wetted parts are made of corrosion-resistant austenitic or duplex stainless steel suitable for hot ammonium carbamate solution.
- **Rotor:** multiple impellers on a single shaft with a balance drum or balance disc to take the axial thrust. Wear rings sit at the impeller eyes and the inter-stage bushings.
- **Bearings:** hydrodynamic sleeve radial bearings and a tilting-pad thrust bearing with forced oil lubrication, or rolling-element bearings with oil-mist or ring-oil lubrication on smaller units.
- **Shaft seals:** mechanical seals at both ends, usually in a cartridge arrangement. Clean flush liquid, typically steam condensate or process condensate, is injected so that carbamate does not reach the seal faces and crystallise there. A quench on the atmospheric side keeps the seal faces free of deposits.
- **Drive:** electric motor with variable-frequency drive (VFD), or a steam turbine or hydraulic coupling. The speed is set by LIC-501.OP.
- **Auxiliaries:** suction strainer, minimum-flow recirculation line back to T-501, discharge non-return valve, steam or condensate tracing and jacketing on the suction, discharge and recirculation lines, and flushing connections on the casing.

### 1.4 Components

| Component | Function | Main degradation |
|---|---|---|
| Barrel casing and inner cartridge | Pressure containment, stage housing | Corrosion, erosion, gasket leaks |
| Impellers and diffusers | Develop head | Erosion, corrosion, cavitation damage |
| Wear rings, inter-stage bushings | Limit internal recirculation | Clearance growth (capacity loss) |
| Balance drum/disc | Axial thrust compensation | Wear, increased leak-off |
| Radial and thrust bearings | Rotor support | Wear, oil contamination, overheating |
| Mechanical seals with flush and quench | Shaft sealing against carbamate | Face wear, crystallisation, leakage |
| Coupling | Torque transmission | Misalignment, wear of flexible elements |
| Variable-speed drive | Speed control from LIC-501.OP | Drive faults, speed hunting |
| Suction strainer | Protects pump from solids | Blockage by crystals or debris |
| Minimum-flow line | Protects pump at low throughput | Valve failure, blockage by crystallisation |

## 2. Instrumentation and protection

### 2.1 Process tags

LV-501 has one direct measurement in the DCS, the recycle flow FI-501. The carbamate tank level loop LIC-501 drives the pump speed, and its tags are the main way to see how LV-501 is performing. All tags below are on DCS node NODE-B.

| Tag | Measures | Normal value (commissioning baseline) |
|---|---|---|
| `FI-501` | Carbamate recycle flow from LV-501 to the HP scrubber | 36.3 t/h (normal band 34.6 to 38.0) |
| `LIC-501.PV` | Carbamate tank T-501 level (pump suction) | 50.0 % (normal band 49.5 to 50.5) |
| `LIC-501.SP` | Carbamate tank level setpoint | 50.0 % |
| `LIC-501.OP` | Carbamate pump LV-501 speed demand | No baseline given; trend against own history |
| `LIC-501.MODE` | LIC-501 mode (0 MAN, 1 AUTO) | 1 (AUTO) in normal operation |

Related tags used to judge the load on LV-501:

| Tag | Relevance to LV-501 | Normal value (commissioning baseline) |
|---|---|---|
| `FIC-502.PV` | Process water into E-501; adds directly to the volume LV-501 must pump | 20.6 t/h (normal band 20.1 to 21.1) |
| `FI-301` | Stripper bottoms to the LP section; sets the carbamate load arriving in T-501 | 156.0 t/h (normal band 151.9 to 160.5) |
| `FIC-301.PV` | HP steam to the HP stripper E-201; lower stripping leaves more carbamate for recycle | 67.2 t/h (normal band 66.0 to 68.4) |
| `PIC-201.PV` | Synthesis pressure; sets the discharge pressure LV-501 must overcome | 139.0 barg (normal band 138.7 to 139.3) |

### 2.2 Local and machine monitoring

The following are normally provided on a pump of this service. They do not have DCS tags in the plant reference. Read them locally, at the machine monitoring system, or with portable instruments:

- radial shaft vibration or bearing housing vibration on both bearings, and axial position of the thrust collar
- bearing metal or oil drain temperatures
- lube oil pressure, temperature and reservoir level
- suction and discharge pressure gauges
- seal flush and quench flows, and seal leakage detection on the atmospheric side
- motor current and power, VFD speed feedback, and drive fault status
- balance line pressure or leak-off flow

### 2.3 Alarms and trips typical for this service

Limits are set in the site alarm and trip schedule and the OEM documents. They are not repeated here.

| Function | Type | Purpose |
|---|---|---|
| Carbamate tank level high / low on T-501 | Alarm | Pump falling behind the LP section, or running the tank down |
| Carbamate tank level low-low | Trip of LV-501 | Prevents dry running and cavitation |
| Low recycle flow (FI-501) | Alarm, often with a delayed trip | Detects loss of delivery or a closed discharge path |
| Minimum-flow protection | Automatic opening of the recirculation | Avoids overheating at low throughput |
| High vibration / axial displacement | Alarm and trip | Bearing or rotor damage, thrust bearing failure |
| High bearing temperature | Alarm and trip | Lubrication or bearing failure |
| Low lube oil pressure | Alarm, trip, auxiliary pump start | Protects the bearings |
| Low seal flush flow / high seal leakage | Alarm | Protects the mechanical seals from carbamate crystallisation |
| Drive fault | Trip | Motor or VFD protection |
| Discharge non-return valve | Mechanical | Prevents reverse flow from the HP loop through LV-501 on a trip |

A spare pump is often installed for this service, with auto-start on a trip of the running pump. Where a spare is installed, its standby condition is part of the protection. Keep it warmed and flushed, keep its lines traced, and keep it ready to start.

## 3. Normal operation

### 3.1 What to watch

Check these each shift on the DCS:

- **`FI-501`** within 34.6 to 38.0 t/h at design load. The flow follows the LP section load. It is not a controlled value.
- **`LIC-501.PV`** close to `LIC-501.SP` (50.0 %), with `LIC-501.MODE` in AUTO.
- **`LIC-501.OP`** steady, and well away from both ends of its range. A slow upward creep in `LIC-501.OP` without a matching rise in `FI-501` is the earliest sign of capacity loss on LV-501.
- **Ratio of `FI-501` to `LIC-501.OP`**: trend it daily. At a given synthesis pressure it should be stable. A falling ratio means more speed is needed for the same flow.

Check these on each field round:

- vibration, bearing temperatures and lube oil conditions against the machine monitoring limits
- seal flush and quench flows established, no visible leakage or crystal build-up at the seal glands
- tracing and jacketing hot on suction, discharge and minimum-flow lines
- suction strainer differential pressure, where fitted
- standby pump warm, flushed and lined up

### 3.2 Interaction with the loop

LIC-501 is direct-acting: a rising level in T-501 raises `LIC-501.OP` and hence the speed of LV-501. It is tuned slow (Kc 2.0 %/%, Ti 900 s). T-501 is therefore used as a surge volume, and the recycle flow changes gradually rather than following every disturbance from E-501.

The flow LV-501 must deliver is set upstream:

- **Stripper performance.** The HP steam to E-201 (FIC-301) is a fixed flow, not ratioed to load. If stripping efficiency falls (less steam, fouled tubes, higher load), more carbamate leaves in the stripper bottoms (`FI-301`), more is recovered in E-501, and LV-501 must pump a larger recycle. Expect `FI-501` to rise with load and to fall at reduced load.
- **Process water.** All the water added at `FIC-502.PV` leaves through LV-501. Raising `FIC-502.SP` raises `FI-501`.
- **Synthesis pressure.** LV-501 discharges against the HP loop. A higher `PIC-201.PV` raises the head required. On a centrifugal pump this lowers the flow at a given speed, and LIC-501 compensates with a higher `LIC-501.OP`.

The recycle in turn affects the synthesis. It returns water, NH3 and CO2 to E-202. A sudden change in `FI-501` alters the reactor feed H/C and N/C ratios and the condenser duty. It shows a few minutes later in `AIC-201.PV`, `PIC-201.PV` and the reactor temperatures `TI-201` to `TI-203`. Avoid step changes to `LIC-501.OP` in MAN. Move the speed in small steps and watch the synthesis respond.

### 3.3 Operation in MAN

Put LIC-501 in MAN only for pump changeover, tests or instrument faults. In MAN, the level in T-501 is no longer held. Watch `LIC-501.PV` continuously and return to AUTO as soon as the level is steady near the setpoint.

### 3.4 Start-up notes specific to LV-501

1. Confirm the tracing and jacketing on the pump casing, the suction and discharge lines and the minimum-flow line are in service and hot. Cold carbamate crystallises and can seize the rotor or block the lines.
2. Establish lube oil circulation, and confirm oil pressure and temperature are within OEM limits.
3. Establish seal flush and quench flows before any carbamate is admitted to the casing.
4. Flush the pump casing with condensate. Then fill it from T-501 and vent it fully.
5. Confirm the discharge non-return valve and block valve are lined up. Open the minimum-flow recirculation.
6. Start the drive at minimum speed in MAN. Confirm the direction of rotation after maintenance on the motor or drive.
7. Raise the speed until the discharge pressure exceeds synthesis pressure and `FI-501` shows forward flow.
8. When `LIC-501.PV` is steady near `LIC-501.SP`, switch LIC-501 to AUTO.
9. Watch vibration, bearing temperatures and seal leakage closely during the first hours of running.

### 3.5 Shutdown notes specific to LV-501

1. Reduce the speed of LV-501 gradually in MAN, coordinated with the LP section shutdown in the unit SOP.
2. Stop the drive. Confirm the discharge non-return valve holds and that `FI-501` falls to zero without reverse flow.
3. Close the discharge and suction block valves.
4. Immediately flush the pump casing, suction and discharge lines with condensate to displace the carbamate. Do not leave carbamate standing in a stopped pump.
5. Keep the seal flush and tracing in service until the pump is fully flushed. If the pump is to stay on standby, keep it warm.

## 4. Maintenance

### 4.1 Preventive maintenance intervals

| Task | Interval |
|---|---|
| Vibration and bearing temperature route | Monthly |
| Mechanical seal and flush plan check | Daily round |
| Lube oil change | 4,000 operating hours |
| Performance check against the pump curve (flow, head, power) | 6 months |
| Overhaul (impeller, wear rings, bearings, seal) | 24,000 operating hours or by condition |

### 4.2 Condition monitoring of LV-501

Run condition monitoring on LV-501 in parallel with the preventive programme. Compare every result with its own trend from commissioning, not only with absolute limits.

| Method | What it detects on LV-501 | Notes |
|---|---|---|
| Vibration (overall and spectrum) | Bearing wear, unbalance, misalignment, cavitation, rotor rub | Record at fixed speed; spectral analysis separates running-speed, vane-pass and bearing frequencies |
| Bearing temperature trend | Bearing wear, lubrication failure | Compare against oil inlet temperature |
| Lube oil analysis | Wear metals, water and process ingress, oxidation | Process ingress in oil indicates a seal or cooler problem |
| Performance check | Capacity loss, internal wear | `FI-501` against `LIC-501.OP` and discharge pressure; compare with the OEM curve |
| Motor power per unit flow | Internal recirculation, wear ring wear | Rising power at the same `FI-501` and discharge pressure |
| Balance line leak-off | Balance drum wear | Rising leak-off reduces net delivery |
| Seal leakage and flush flow | Seal wear, crystallisation | Visual and flow observation each round |
| Thermography | Tracing failures, hot bearings, motor and VFD faults | Cold spots on traced lines point to crystallisation risk |

The DCS performance indicator for LV-501 is the flow per unit speed demand, `FI-501` divided by `LIC-501.OP`. Evaluate it at steady load and at a similar `PIC-201.PV`. A sustained decline is the trigger for a detailed performance check.

### 4.3 Isolation and safety precautions

The carbamate solution handled by LV-501 is hot, corrosive and contains dissolved ammonia. The discharge side is connected to the HP synthesis loop at about 139 barg. Before any work on LV-501:

- Isolate the suction and discharge with double block and bleed. On the discharge, never rely on the non-return valve alone. Isolate the minimum-flow, balance and seal flush lines as well.
- Electrically isolate and lock out the drive, and the auxiliary lube oil pump where the work requires it. For a VFD, follow the drive manufacturer's discharge time before work on the electrics.
- Depressurise to a closed drain. Flush with condensate until the drain is free of carbamate, then drain.
- Confirm by gas test at the work location that NH3 is absent. Wear the respiratory and chemical protection required by the site permit when breaking containment. Residual ammonia can be released from crystals inside the casing as it is warmed.
- Allow the casing to cool to a safe handling temperature.
- Treat any solid deposit found in the casing, seals or strainer as carbamate. It releases NH3 and CO2 on heating or contact with water.

### 4.4 Inspection during overhaul

When LV-501 is opened:

- Inspect impellers, diffusers and casing for erosion, corrosion and cavitation pitting. Pay particular attention to the first-stage impeller eye.
- Measure wear ring, inter-stage bushing and balance drum clearances. Compare with OEM new clearances and replacement limits.
- Check shaft runout and bearing journal condition. Inspect radial and thrust bearing pads for wiping, scoring and fatigue.
- Inspect the mechanical seal faces, secondary seals and springs. Look for crystal deposits on the atmospheric side and in the flush ports.
- Inspect the suction strainer. Clear the minimum-flow and balance lines of deposits.
- Check the coupling and the alignment to the drive.
- Renew all gaskets and seals on reassembly.

### 4.5 Acceptance criteria after work on LV-501

Before returning LV-501 to normal duty, confirm:

1. Alignment readings are within OEM tolerance. Record them as hot alignment where the OEM requires it.
2. No leakage at seals, casing joints or flanges after pressurising to operating pressure.
3. Vibration and bearing temperatures are steady and within OEM limits after reaching operating temperature.
4. With LIC-501 in AUTO at normal load, `LIC-501.PV` holds near `LIC-501.SP` (normal band 49.5 to 50.5 %).
5. `FI-501` is within 34.6 to 38.0 t/h at design load.
6. The ratio of `FI-501` to `LIC-501.OP` is at or better than its pre-overhaul value. After an internal overhaul, the ratio should be close to the commissioning value.
7. Seal flush and quench flows are established, and tracing on all lines is in service.
8. The standby pump changeover has been tested, where a spare is installed.

## 5. Failure modes and troubleshooting

### 5.1 Bearing wear

**Mechanism.** The radial and thrust bearings of LV-501 degrade through fatigue, abrasion from contaminated oil, loss of lubrication, or overload. Overload comes from misalignment, unbalance or excess axial thrust when the balance drum is worn. Process liquid entering the oil through a failed seal accelerates the wear.

**Early symptoms.**
- Rising overall vibration on the affected bearing, with bearing defect frequencies in the spectrum.
- Rising bearing metal or oil drain temperature at constant oil inlet temperature.
- Axial position drift if the thrust bearing is affected.
- No early change on `FI-501` or `LIC-501.OP`. Bearing wear does not show in the process tags until it causes a trip.

**Confirmation.** Take a vibration spectrum and compare it with the baseline. Sample the lube oil for wear metals and water. Check oil pressure, temperature and level. Check alignment if the vibration is at running-speed multiples.

**Typical causes.** Degraded or contaminated oil, cooler failure, low oil pressure, misalignment after maintenance, unbalance from impeller erosion or deposits, worn balance drum.

**Corrective action.** Change or purify the oil and correct the lubrication fault. If vibration or temperature keeps rising, change over to the standby pump. Then take LV-501 out of service and replace the bearings. Correct the root cause: realign, balance the rotor, or restore the balance drum clearance. Do not run LV-501 into a bearing trip. The sudden loss of recycle upsets the synthesis.

### 5.2 Seal leakage

**Mechanism.** The mechanical seals of LV-501 leak when the faces are worn, scored or cracked, or when the secondary seals harden. The most common cause in carbamate service is crystallisation. If the flush flow is lost or cold, carbamate reaches the seal chamber, crystallises between the faces and on the springs, and opens the faces.

**Early symptoms.**
- A change in seal flush or quench flow. Rising flush consumption at the same supply pressure indicates an inner seal opening up.
- Visible leakage, vapour or white crystal deposits at the seal gland. The area smells of ammonia.
- Seal leakage alarm from the seal drain.
- Loss of capacity only with a large leak. A small fall in `FI-501` relative to `LIC-501.OP` is possible.

**Confirmation.** Inspect the gland and seal drain. Measure flush and quench flows and supply pressure. Gas-test for NH3 near the seal. Check that the flush liquid is clean and the tracing near the seal is hot.

**Typical causes.** Loss or contamination of the seal flush, failed tracing, dry running, running at very low flow, excessive vibration, start-up without flush established, wear at end of life.

**Corrective action.** Restore the flush and quench at once. If the leak persists or increases, change over to the standby pump and replace the seal cartridge. Treat any NH3 release under the site gas release procedure. After replacement, find and correct the cause of the flush failure.

### 5.3 Capacity loss

**Mechanism.** LV-501 delivers less flow at a given speed and discharge pressure. Possible reasons:
- internal recirculation through worn wear rings, bushings or balance drum
- impeller erosion or corrosion
- partial blockage of the suction strainer or impeller passages by crystals or debris
- cavitation at low suction head
- recirculation back to T-501 through a passing minimum-flow valve

**Early symptoms.**
- `LIC-501.OP` creeps upward over days or weeks at steady load, while `FI-501` stays the same. The ratio of `FI-501` to `LIC-501.OP` falls.
- Motor power rises for the same `FI-501`: higher power per unit flow.
- At an advanced stage, `LIC-501.OP` reaches its upper limit. `LIC-501.PV` then rises above `LIC-501.SP` and keeps rising, and `FI-501` falls below 34.6 t/h at design load.

**Confirmation.**
1. Rule out a change in demand. Check that `FI-301`, `FIC-502.PV` and `FIC-301.PV` are within their normal bands and `PIC-201.PV` has not risen. A higher carbamate load or synthesis pressure raises `LIC-501.OP` without any pump fault.
2. Rule out an instrument fault on `FI-501` (see 5.6).
3. Read suction and discharge pressure and speed locally, and plot the operating point on the OEM curve.
4. Check the strainer differential pressure, the minimum-flow valve and the balance leak-off.

**Typical causes.** Wear of internal clearances, erosion, crystallised deposits, passing recirculation valve, low tank level giving cavitation.

**Corrective action.** Clean the strainer and clear deposits by flushing with hot condensate. Repair a passing recirculation valve. If internal wear is confirmed, plan an overhaul on the standby pump. Restore clearances to OEM new values. Until then, keep enough margin on `LIC-501.OP` to absorb load changes. If needed, limit plant load or `FIC-502.SP` within the unit SOP.

### 5.4 Crystallisation and blockage

**Mechanism.** Ammonium carbamate solution crystallises when it cools or when its concentration rises. In LV-501 this happens most often in stagnant or untraced sections: the standby pump, the minimum-flow line, instrument connections, seal chambers, and the casing after a stop without flushing.

**Early symptoms.** A rotor that is hard to turn or will not start. High starting current or drive trips. Erratic or zero `FI-501` after a start. Seal leakage soon after start-up. Cold spots on traced lines.

**Confirmation.** Check the tracing temperature by thermography or touch. Try to turn the rotor by hand after isolation. Check flow through the minimum-flow and flush lines.

**Typical causes.** Tracing or jacket failure, pump left full of carbamate after a stop, cold condensate used for flushing, standby pump not kept warm.

**Corrective action.** Restore the tracing. Warm the casing slowly and flush with hot condensate until the rotor turns freely and the drains run clear. Never force the rotor. Never start LV-501 against a crystallised casing.

### 5.5 Cavitation

**Mechanism.** If the suction head at LV-501 falls below what the pump requires, vapour forms at the first-stage impeller eye. It erodes the impeller and causes noise, vibration and loss of delivery. In carbamate service, dissolved NH3 and CO2 lower the margin further, because they flash readily when the liquid is warmed or depressurised.

**Early symptoms.** Crackling noise, broadband vibration, fluctuating `FI-501` and discharge pressure, often with `LIC-501.PV` well below `LIC-501.SP`.

**Confirmation.** Check `LIC-501.PV`, the strainer differential pressure and the suction pressure. Check whether the E-501 outlet is running hotter than normal, for example from too little process water (`FIC-502.PV` low).

**Corrective action.** Restore the tank level and the suction conditions, and clean the strainer. Do not run LV-501 at low level in MAN. Inspect the first-stage impeller at the next opportunity.

### 5.6 Instrument and control faults affecting LV-501

These faults look like pump faults but are not:

- **Stuck `FI-501` reading.** The value repeats with good quality while `LIC-501.OP` and `LIC-501.PV` move. Cross-check with the motor power and the local discharge pressure.
- **Single-sample spikes on `FI-501`.** Ignore these if the level and speed demand do not respond.
- **NODE-B communication outage.** Every LP recirculation and evaporation tag is marked bad at once. Hold the current speed of LV-501 and run the pump on local indications until the node is restored. Do not trip LV-501 on bad quality alone.
- **VFD not following demand.** The speed feedback differs from `LIC-501.OP`. Check the drive.

### 5.7 Troubleshooting table

| Symptom | Possible causes | Checks |
|---|---|---|
| `LIC-501.OP` rising, `FI-501` unchanged, steady load | Internal wear, strainer blockage, passing minimum-flow valve, higher synthesis pressure | `PIC-201.PV`; local suction/discharge pressure on OEM curve; strainer ΔP; recirculation valve; power per unit flow |
| `LIC-501.PV` rising with `LIC-501.OP` at upper limit | Capacity loss, drive speed limit, higher LP load | `FI-301`, `FIC-301.PV`, `FIC-502.PV` against baseline; VFD speed feedback; pump curve |
| `FI-501` higher than normal, LV-501 healthy | More carbamate from the HP stripper, more process water | `FIC-301.PV`, `FI-301`, `FIC-502.PV`; HP stripper performance |
| `FI-501` fluctuating, noise | Cavitation, low tank level, gas in suction | `LIC-501.PV`, suction pressure, strainer ΔP, E-501 conditions |
| Rising vibration, rising bearing temperature | Bearing wear, misalignment, unbalance, oil problem | Vibration spectrum, oil analysis, oil pressure/temperature, alignment |
| Axial position drift | Thrust bearing wear, balance drum wear | Axial probe trend, balance leak-off |
| Seal leakage, ammonia odour, crystals at gland | Loss of flush, crystallisation, seal wear | Flush and quench flows, tracing, seal drain |
| Pump will not start or trips on start | Crystallised casing, drive fault, interlock active | Rotor free to turn, tracing, drive status, level permissive |
| `FI-501` flat with good quality | Stuck transmitter | Compare with `LIC-501.OP`, motor power, local pressure |
| All NODE-B tags bad | DCS node outage | Local indications; hold the speed of LV-501 |
| Reactor temperatures and `AIC-201.PV` disturbed after a pump event | Sudden change in carbamate recycle | `FI-501` trend; restore steady recycle in small steps |

## 6. Spare parts and consumables

Typical critical spares for LV-501 and the pump class:

| Item | Comment |
|---|---|
| Complete inner cartridge (rotor and stages) | Allows a fast exchange of internals for a barrel pump; strongly recommended for a high-criticality, single-service pump |
| Mechanical seal cartridges (both ends) | Including faces, secondary seals and springs |
| Radial and thrust bearings | Bearing pads, shells, or rolling-element bearings to OEM design |
| Wear rings, inter-stage bushings, balance drum and sleeve | Matched sets to restore design clearances |
| Impellers | At least the first-stage impeller, which sees the most cavitation and erosion |
| Shaft sleeves and seal sleeves | |
| Casing and cartridge gaskets, O-rings | Complete set per overhaul; materials suitable for carbamate service |
| Coupling flexible elements or complete coupling | |
| Suction strainer element | |
| Discharge non-return valve internals | Disc, seat and springs |
| Minimum-flow valve trim | |
| Lube oil filter elements, auxiliary oil pump spares | |
| VFD spare modules (power and control cards) | As recommended by the drive manufacturer |
| Vibration and temperature probes, proximitor | For the machine monitoring system |

Consumables:

- turbine-grade lube oil to the OEM specification
- clean condensate supply for seal flush, quench and casing flushing
- tracing steam trap spares and insulation repair material for traced lines
- gasket and seal kits, fastener sets for the barrel cover
