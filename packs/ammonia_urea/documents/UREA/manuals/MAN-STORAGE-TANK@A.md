# Storage tank operation and maintenance manual, Urea plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| MAN-STORAGE-TANK | A | 2024-03-15 | Demo Fertilizers, Technical Department | OEM documentation, reviewed by Reliability Engineering |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| A | 2024-03-15 | First issue |

## 1. Scope and description

### 1.1 Scope

This manual covers the storage tank class (ISO 14224 class TA) in the Urea plant (plant code UREA). The class has one item:

| Equipment | Description | Unit | Criticality |
|---|---|---|---|
| T-100 | NH3 storage | nh3_supply (NH3 storage and supply) | Medium |

It covers the duty, typical construction, instrumentation, normal operation, maintenance practice and troubleshooting for T-100. Start-up, shutdown and transfer sequences for the NH3 supply unit are in the unit SOPs. The fresh NH3 control valve FV-102 and its controller FIC-102 are covered in the control valve class manual. This manual refers to them only where they affect the T-100 inventory.

### 1.2 Function of T-100 in the plant

T-100 receives liquid NH3 product from the ammonia plant (AMM). The receipt flow is measured on `FI-104`. Surplus NH3 is exported to ships from T-100; the ship loading flow is measured on `FI-105`. The Urea plant draws its fresh NH3 from T-100 through the fresh NH3 control valve FV-102 to the HP carbamate condenser E-202. FV-102 is under ratio control by FIC-102.

T-100 decouples the two plants:

- The ammonia plant can run at its own rate. NH3 it makes beyond the Urea plant's demand accumulates in T-100.
- The Urea plant's NH3 demand follows its CO2 load, not the ammonia plant's NH3 rate. `FIC-102.SP` is set from the CO2 flow `FI-101` and the N/C trim `AIC-201.OP`.
- A short interruption of NH3 receipt does not stop the Urea plant while T-100 holds inventory.

T-100 has a design capacity of 40,000 t of NH3. The inventory is not under automatic control. `LI-100` floats with the difference between receipt (`FI-104`) and draw (the NH3 sent to the Urea plant, measured on `FIC-102.PV`, plus any other site users). The operator manages the inventory by coordinating rates with the ammonia plant and the site NH3 dispatch.

### 1.3 Typical design and construction

A 40,000 t NH3 inventory is normally held in a refrigerated, atmospheric-pressure tank at about -33 degC, the normal boiling point of NH3. Pressurised spheres are not economic at this size. Typical features of T-100 are listed below. The as-built drawings and the tank data book take precedence over this description.

| Feature | Typical construction for this service |
|---|---|
| Containment | Double-wall or full-containment tank. The inner tank holds the liquid. The outer wall (steel or pre-stressed concrete) holds vapour and contains a liquid leak. |
| Inner tank material | Fine-grain, low-temperature carbon steel with impact properties qualified for the minimum design metal temperature. Welds are post-weld treated or stress-controlled to limit stress corrosion cracking. |
| Roof | Dome roof on the outer tank. A suspended insulated deck over the inner tank. |
| Insulation | Loose-fill perlite or blanket insulation in the annular space. Load-bearing cellular glass under the inner tank floor. |
| Foundation | Raised pile cap with an air gap, or a heated slab with base heating (electric or glycol). Either keeps the subsoil from freezing and heaving. |
| Boil-off handling | Heat ingress and receipt of warmer NH3 produce vapour. A refrigeration (boil-off recovery) system compresses and condenses the vapour back to the tank, with a flare as backup. |
| Overpressure and vacuum protection | Pilot-operated pressure relief valves and vacuum relief valves on the roof. Typically a spare set allows a valve to be removed under operation. |
| Nozzles | All process connections through the roof, with no shell penetrations below liquid level on modern designs. In-tank submerged pumps or roof-mounted pump wells for withdrawal. |
| Level measurement | `LI-100` for inventory. Typically there is also an independent level device for overfill protection. |
| Leak and temperature monitoring | Temperature elements in the annulus and under the floor to detect inner tank leakage and base cooling. Gas detection around the tank. |

### 1.4 Components

The ISO 14224 subunits relevant to T-100 are:

- **Tank shell, floor and roof** (inner and outer containment).
- **Insulation system** (annulus, suspended deck, base insulation).
- **Foundation and base heating.**
- **Pressure and vacuum relief devices.**
- **Nozzles, valves and internal piping** (receipt, withdrawal, vapour return, emergency isolation).
- **Instrumentation** (level, temperature, pressure, leak detection, flow on the receipt line).
- **Ancillaries** associated with T-100 operation: boil-off recovery, withdrawal pumps and the NH3 heater on the feed to the Urea plant. These are maintained under their own equipment classes.

## 2. Instrumentation and protection

### 2.1 Tags on T-100

| Tag | Measures | Instrument range | Normal value (commissioning baseline) | DCS node |
|---|---|---|---|---|
| `FI-104` | NH3 from the ammonia plant to storage | 0.00 to 120.0 t/h | 70.8 t/h (normal band 69.1 to 72.5) | NODE-C |
| `FI-105` | NH3 export from storage to ships | 0.00 to 1000 t/h | Near the bottom of its range with no ship loading (instrument noise and offset, about 5 t/h); about 600 t/h while a ship loads | NODE-C |
| `LI-100` | NH3 storage inventory | 0.00 to 100.0 % | 38.2 % (normal band 37.6 to 38.9) | NODE-C |

### 2.2 Related tags used to judge T-100

The T-100 inventory balance and the effect of T-100 on the Urea plant are read from these tags:

| Tag | Measures | Normal value (commissioning baseline) | Use for T-100 |
|---|---|---|---|
| `FIC-102.PV` | Fresh NH3 flow to the HP condenser | 52.2 t/h (normal band 50.9 to 53.5) | Main draw from T-100 |
| `FIC-102.SP` | Fresh NH3 flow setpoint | 52.2 t/h (normal band 51.2 to 53.2) | Expected draw at the current CO2 load |
| `FV-102.POS` | NH3 valve position | 50.0 % (normal band 49.1 to 51.0) | A valve opening further for the same flow indicates falling supply pressure from storage |
| `FI-101` | Fresh CO2 to the HP stripper | 67.3 t/h (normal band 65.9 to 68.7) | Sets the NH3 demand through the ratio |
| `FI-100` | CO2 from the ammonia plant | 67.4 t/h (normal band 66.0 to 68.6) | Cross-check on ammonia plant rate against `FI-104` |

At the commissioning baseline, receipt on `FI-104` (70.8 t/h) exceeded the Urea plant draw on `FIC-102.PV` (52.2 t/h) by about 18.6 t/h. If there is no other NH3 offtake, T-100 fills at that rate. This is about 450 t per day, or a little over 1 % of the 40,000 t design capacity per day. The commissioning baseline band of `LI-100` (37.6 to 38.9 %) shows this slow rise. A slowly rising `LI-100` is therefore the normal state while the ammonia plant runs at its design ratio to the Urea plant and no ship is loading.

### 2.2a NH3 shipments

Ship loading is normal operation, not an upset. When `LI-100` reaches about 80 %, a ship loads 15,000 t at about 600 t/h on `FI-105`, which takes about 25 h. `LI-100` falls during the loading and then resumes its slow rise, so its trend over months is a sawtooth. With no ship loading, `FI-105` does not read zero: it shows instrument noise and offset near the bottom of its 0 to 1000 t/h range, typically a few t/h. Judge whether a ship is loading by `FI-105` above about 100 t/h, not by a reading above zero.

### 2.3 Alarms and trips typical for this service

No alarm or trip limits for T-100 are given in the plant reference. The settings in the site alarm database and the safety requirements specification apply. The protection functions normally provided on a refrigerated NH3 tank are:

| Function | Typical action |
|---|---|
| High level (`LI-100`) | Operator alarm. Reduce receipt or increase dispatch. |
| High-high level, independent device | Overfill protection. Closes the receipt isolation valve. The ammonia plant must then divert or reduce product. |
| Low level (`LI-100`) | Operator alarm. Inventory approaching the minimum needed to protect the withdrawal pumps. |
| Low-low level | Trips the withdrawal pumps to protect them from loss of suction. This stops NH3 to FV-102 and therefore to the Urea plant synthesis. |
| High tank pressure | Alarm, then start of additional boil-off compression, then flaring. Relief valves are the final protection. |
| Low tank pressure | Alarm, then stop of boil-off compression. Vacuum relief valves are the final protection. |
| Annulus / inner-tank floor low temperature | Indicates cold liquid outside the inner tank (inner tank leak). |
| Foundation low temperature | Indicates loss of base heating or base insulation damage. |
| NH3 gas detection around the tank | Alarm and emergency response per site procedure. |

The high-high level function must use a level device independent of `LI-100`. A bias on `LI-100` must not defeat the overfill protection.

## 3. Normal operation

### 3.1 What to watch

| Item | Normal condition | Comment |
|---|---|---|
| `LI-100` | 38.2 % at commissioning baseline. Trend consistent with the receipt/draw balance. | A step change with steady flows is a measurement problem, not a process event. |
| `FI-104` | 70.8 t/h (69.1 to 72.5) | Follows the ammonia plant production rate. |
| `FIC-102.PV` | 52.2 t/h (50.9 to 53.5) | Follows `FI-101` through the ratio. |
| Tank pressure | Within its normal operating band, steady | Rises with warm receipt, high ambient temperature or reduced boil-off recovery. |
| Boil-off recovery | Running steadily | Increased load indicates more heat ingress or warmer receipt. |
| Annulus and base temperatures | Stable | A drift towards colder readings needs investigation (section 5). |
| Gas detection | No alarms | Any reading near the tank roof valves or pump wells needs a field check. |

### 3.2 Inventory balance

Check the T-100 inventory once per shift with a simple balance:

- Net filling rate (t/h) = `FI-104` − `FIC-102.PV` − other NH3 dispatch.
- Expected change in `LI-100` (%/h) = net filling rate ÷ capacity per % from the tank calibration (strapping) table.

If 100 % on `LI-100` corresponds to the 40,000 t design inventory, 1 % equals about 400 t. Confirm the scaling against the tank calibration table before using it. The table accounts for the dead stock below the lowest withdrawal point and the actual span of the level instrument.

Over a shift, the observed `LI-100` change should agree with the balance within the combined uncertainty of the flowmeters and the level gauge. A persistent mismatch in one direction points to transmitter bias (section 5.1) or an unmetered flow (section 5.6).

From the net rate and the high-level alarm setting, estimate the time remaining before high level. Inform the ammonia plant and the site NH3 dispatch well before the alarm, so that receipt can be reduced or export started without the overfill protection acting.

### 3.3 Interaction with the rest of the plant

- **Urea plant feed.** The Urea plant takes NH3 from T-100, not directly from the ammonia plant. Changes in `FI-104` do not disturb the HP synthesis loop. A failure of the NH3 supply from T-100 does: loss of withdrawal pumps or low supply pressure. FIC-102 then cannot hold `FIC-102.SP`, `FV-102.POS` opens towards fully open, the reactor outlet N/C on `AIC-201.PV` falls, and the HP synthesis loop moves off its operating point.
- **Common source.** Both CO2 (`FI-100`) and NH3 (`FI-104`) come from the ammonia plant. A reduction in ammonia plant rate lowers both. Because the Urea plant load follows CO2, both receipt and draw fall. The T-100 filling rate changes less than either flow.
- **Ammonia plant upsets.** If the ammonia plant stops, `FI-104` falls to zero and CO2 to K-101 stops with it. T-100 then holds the NH3 for the Urea plant restart and for other site users.
- **Receipt temperature.** NH3 received warmer than the tank contents flashes in the tank and loads the boil-off recovery system. Large warm receipts raise tank pressure.

### 3.4 Start-up and shutdown notes specific to T-100

The unit SOPs and the tank commissioning procedure give the full sequence. Points specific to T-100:

- **Oxygen exclusion.** Before first fill or refill after opening, purge T-100 with nitrogen to the oxygen limit in the procedure. Oxygen in liquid NH3 promotes stress corrosion cracking of carbon steel. Air ingress during operation must also be avoided, for example through vacuum relief or poorly purged connections.
- **Water content.** Ammonia-grade product normally contains a small water content, which inhibits stress corrosion cracking. Do not dry the stored NH3 below the minimum water content specified for the tank.
- **Cooldown.** Cool T-100 down slowly by spraying liquid NH3 through the cooldown connection. Follow the maximum cooldown rate and the maximum temperature difference across the shell and floor in the tank procedure. Do not begin bulk filling until the inner tank is cold throughout.
- **Base heating.** Base heating must be in service and proven before the tank is cooled. It must stay in service for as long as the tank is cold.
- **Minimum inventory.** Keep `LI-100` above the minimum needed for pump submergence and for the inner tank to stay cold. A tank allowed to run dry warms up. It must then be cooled down again under the cooldown procedure before refilling.
- **Decommissioning.** Empty T-100 to the lowest possible level and evaporate the residual liquid under controlled warm-up. Purge with nitrogen until NH3-free, then with air before entry. Follow the warm-up rate limits in the tank procedure.

## 4. Maintenance

### 4.1 Preventive maintenance intervals

| Task | Interval |
|---|---|
| Level transmitter cross-check against independent high-level switch | Monthly |
| Relief valve and vent system inspection | 12 months |
| External thickness survey and insulation inspection | 2 years |
| Internal inspection | 10 years or per inspection plan |

### 4.2 Inspection methods for T-100

Inspection of T-100 is risk-based and follows the site tank inspection programme and the applicable code for refrigerated NH3 storage. Most of T-100 can be inspected only from outside while it is in service. Internal inspection requires full decommissioning, so external and on-stream methods carry most of the monitoring load.

| Area of T-100 | In-service methods | Out-of-service methods |
|---|---|---|
| Outer wall and roof | Visual inspection for coating damage, corrosion, ice or frost spots. Infrared thermography of the outer wall and roof to find insulation voids or settlement of annular perlite. | Ultrasonic thickness of roof plates and nozzles. |
| Inner tank shell and floor | Annulus and base temperature trends | Wet fluorescent magnetic particle testing of inner tank welds and heat-affected zones for stress corrosion cracking. Ultrasonic thickness. Vacuum box test of floor welds. |
| Foundation | Settlement survey of the tank rim and pile cap. Base heating performance. | Inspection of base insulation and heating elements where accessible. |
| Roof nozzles and piping | Visual inspection, leak search with portable NH3 detector, inspection for corrosion under insulation at damaged cladding | Thickness and weld inspection |
| Relief and vacuum valves | Visual inspection, check of pilot sensing lines, inspection for ice and blockage at outlets | Removal and bench test, using the spare position where provided. |
| Level and temperature instruments | Comparison of independent devices | Calibration and functional test. |

Record findings on the T-100 inspection drawings, so that crack indications, thickness readings and settlement data can be trended across inspections.

### 4.3 Condition monitoring of T-100

Use these process indicators as condition monitoring between inspections:

- **Boil-off rate.** At steady receipt temperature and ambient conditions, the boil-off recovery load reflects heat ingress through the insulation. A sustained rise without a change in receipt or weather indicates insulation degradation, such as settled perlite or a damaged suspended deck.
- **Inventory reconciliation.** The shift balance in section 3.2 trends the agreement between `FI-104`, `FIC-102.PV` and `LI-100`. A growing gap is an early sign of transmitter drift or an unmetered flow.
- **Level device comparison.** Compare `LI-100` with the independent level device and with manual gauging when available. Record the difference and trend it.
- **Annulus and base temperatures.** A slow cooling trend in one area indicates local insulation loss or inner tank seepage. A uniform cooling of the base indicates a loss of base heating.
- **Gas detection and field rounds.** Record any NH3 detector readings, ice patches, frost on the outer wall and noise from relief valves.

### 4.4 Isolation and safety precautions

NH3 is toxic and corrosive to eyes, skin and lungs. It is flammable in a narrow range in air. Refrigerated liquid NH3 causes cold burns and flashes to a dense, cold vapour cloud when released. Before any work on T-100 or its connections:

- Obtain a work permit with an NH3-specific risk assessment. Work on the roof, relief valves or pump wells is often done with the tank in service, so keep the roof access and escape routes clear.
- Wear the PPE required for NH3 work: chemical goggles or full-face protection, NH3-resistant gloves, and escape respirator as a minimum. Use breathing apparatus and a chemical suit where the procedure requires them. Keep a portable NH3 detector at the work point.
- Isolate in-service connections with double block and bleed where installed. Drain and depressurise the isolated section to the flare or vapour recovery system, never to atmosphere. Verify zero energy and NH3-free conditions before breaking any joint.
- Allow for trapped liquid NH3 between closed valves. It expands and generates high pressure as it warms. Do not leave liquid-full blocked-in sections without thermal relief.
- Remove one relief valve only where the remaining relief capacity meets the required relief load. Use the spare position or changeover valve, and confirm the interlock or car-seal status before and after the work.
- For internal entry, T-100 must be emptied, warmed, purged with nitrogen and then with air. It must be tested NH3-free and oxygen-normal throughout, under the confined space procedure. Isolate all nozzles with spades or blinds, not valves.
- Inform the ammonia plant and the Urea plant control room before any work that may affect receipt, withdrawal or the protection functions. Bypassing any alarm or trip requires the site override procedure.

### 4.5 Acceptance criteria after work on T-100

| Work | Acceptance before return to service |
|---|---|
| Repairs to inner tank welds or plates | Repairs carried out to the approved procedure and qualified repair welding procedure. NDT of all repairs clear of indications. Pressure or leak test as required by the code and the repair plan. |
| Nozzle and flange work | Gasket and bolting to specification for low-temperature NH3 service. Bolts tightened to the specified torque. Leak test with nitrogen, then a check for NH3 leaks with a detector after reintroduction. |
| Relief and vacuum valves | Set pressure and seat tightness confirmed on the bench to the specification sheet. Test certificate filed. Valve reinstated with isolation valves locked open. |
| `LI-100` and level devices | Calibration checked against the tank calibration table. `LI-100` and the independent level device agree within the specified tolerance. High-high trip proof-tested. |
| `FI-104` | Zero and span checked. The flow agrees with the ammonia plant product measurement within tolerance. |
| Insulation repairs | Outer wall free of cold spots on thermography once the tank is back at operating temperature. Boil-off returns to its normal level. |
| Return after decommissioning | Purge and oxygen limits met. Cooldown completed within the rate limits. Base heating proven. All protection functions tested. |

## 5. Failure modes and troubleshooting

### 5.1 Transmitter bias or drift on `LI-100` or `FI-104`

**Mechanism.** A measurement on T-100 reads consistently high or low.

- On `LI-100`, causes include:
  - incorrect density or temperature compensation (NH3 density changes noticeably with temperature);
  - a fouled or mis-set radar or servo gauge;
  - movement of the gauge reference point with tank settlement;
  - drift of the transmitter electronics.
- On `FI-104`, causes include:
  - a drifting differential pressure or meter transmitter;
  - a change in fluid temperature without compensation;
  - flashing in the meter if the line pressure is too low;
  - fouling of the primary element.

**Early symptoms on the tags.**

- The shift inventory balance (section 3.2) disagrees with the observed `LI-100` change, and the error is consistently in one direction. Example: `LI-100` rising more slowly than `FI-104` − `FIC-102.PV` predicts, with no known other offtake.
- `LI-100` differs from the independent level device by a growing amount.
- `FI-104` moves away from its normal band (69.1 to 72.5 t/h) while the ammonia plant rate and `FI-100` are unchanged.
- A bias on `LI-100` brings a high or low level alarm earlier or later than the planned inventory schedule suggests.

**How to confirm.**

1. Compare `LI-100` with the independent level device and, where possible, with a manual gauge reading converted with the tank calibration table.
2. Calculate the inventory balance over a longer period (a full day or more) using `FI-104`, `FIC-102.PV` and the dispatch records. Long periods reduce the effect of noise and show a persistent bias clearly.
3. Compare `FI-104` with the ammonia plant's own product flow measurement and with its production rate implied by `FI-100`.
4. Check the compensation inputs (temperature, density) and the configuration of the gauge.
5. Check the trend quality. A reading that is perfectly flat with good quality is a stuck value (section 5.2), not a bias.

**Typical causes.** Calibration drift, incorrect compensation constants, settlement of the tank or gauge mounting, deposits on the gauge or flow element, damaged impulse lines.

**Corrective action.**

- Raise a work order for calibration of the affected transmitter.
- Until it is corrected, run the inventory on the device that agrees with the balance and with manual gauging. Record the offset in the shift log.
- Do not adjust alarm settings to compensate for a bias.
- If `LI-100` is suspect near high level, rely on the independent overfill protection. Reduce receipt by agreement with the ammonia plant rather than continuing to fill on a doubtful reading.

### 5.2 Stuck reading or bad quality on T-100 tags

**Mechanism.** A tag repeats its last value with good quality (a stuck transmitter, frozen gauge mechanism or communication fault). Alternatively, all tags on DCS node NODE-C go bad during a node communication outage. `FI-104` and `LI-100` share NODE-C with the CO2 compression and NH3 supply tags.

**Early symptoms on the tags.**

- `LI-100` shows no movement at all while the balance predicts a change.
- `FI-104` shows no noise at all.
- In a node outage, simultaneous bad quality on `FI-104`, `LI-100`, `FIC-102.PV`, `FI-100`, `FI-101` and `PIC-100.PV`.

**How to confirm.** Look at the raw trend at full resolution: a real level always shows small changes. Check the field gauge. Check the system diagnostics for NODE-C.

**Corrective action.**

- Have the instrument or DCS technician restore the measurement.
- During a NODE-C outage, the operator has no remote view of T-100 inventory or of the NH3 and CO2 feeds. Station a field operator at the tank gauge. Keep the Urea plant at steady load until the node is restored.
- Treat isolated single-sample spikes on these tags as measurement artifacts. Do not act on them unless the field confirms them.

### 5.3 Stress corrosion cracking of the inner tank

**Mechanism.** Carbon steel in liquid NH3 can crack under tensile stress when oxygen is present and the water content is low. High-strength steels, hard weld zones and areas of high residual stress are most susceptible.

**Early symptoms.** Usually none on the process tags until a crack leaks. A leak shows as cooling of annulus or floor temperature elements, increased boil-off, or NH3 detected in the annulus.

**How to confirm.** Internal inspection with wet fluorescent magnetic particle testing of welds during a planned out-of-service inspection.

**Typical causes.** Air ingress during commissioning or through vacuum relief, insufficient nitrogen purging before fill, stored NH3 drier than the specified minimum water content, residual welding stresses.

**Corrective action.**

- Control oxygen and water content in operation.
- Repair crack indications by grinding and, where needed, qualified weld repair with NDT.
- Report all findings to the inspection engineer for a fitness-for-service assessment.

### 5.4 Insulation degradation and high boil-off

**Mechanism.** Several faults increase heat ingress into T-100: perlite in the annulus compacts and leaves voids near the top, the suspended deck insulation is damaged, or moisture enters the insulation.

**Early symptoms.**

- Gradual rise in boil-off recovery load at constant receipt temperature and weather.
- Cold spots or frost on the outer wall or roof.
- Higher tank pressure during warm weather.

**How to confirm.** Infrared survey of the outer wall and roof. Boil-off trend compared with ambient temperature. Inspection of roof penetrations and cladding.

**Corrective action.**

- Top up annular perlite through the roof fill nozzles per the tank procedure.
- Repair cladding and vapour barriers.
- Plan internal deck repairs for the next decommissioning.
- Keep boil-off recovery capacity in service so that the tank does not relieve to the flare.

### 5.5 Loss of base heating or foundation frost heave

**Mechanism.** If base heating fails, the cold from the tank penetrates the soil under the slab. Ice lenses form and lift the foundation unevenly. This stresses the inner tank floor and shell.

**Early symptoms.**

- Foundation temperature elements cooling.
- Base heating fault alarms.
- Rim settlement survey showing uneven movement.

**How to confirm.** Base heating supply and element continuity checks. Trends of foundation temperatures. Repeat settlement survey.

**Corrective action.**

- Restore base heating at once. Use redundant elements or circuits where provided.
- Report any measured foundation movement to the civil and inspection engineers for assessment before continuing normal operation.

### 5.6 Leakage or unmetered flows

**Mechanism.** Liquid or vapour leaves T-100 without passing through `FI-104` or FV-102. Possible paths:

- a leak at a roof flange, pump well or relief valve seat;
- a passing valve to another user or to the flare;
- inner tank leakage into the annulus.

**Early symptoms.**

- The inventory balance shows an apparent loss that grows with time.
- NH3 gas detection near the roof.
- Ice on piping or relief valve outlets.
- Annulus temperatures dropping.

**How to confirm.**

- Field leak survey with portable NH3 detector.
- Check closed valves for passing, by temperature on the downstream pipe and by listening.
- Review flare and dispatch records.

**Corrective action.**

- Isolate and repair the leak under the precautions in section 4.4.
- Treat any inner tank leak as a major event and follow the emergency procedure.
- Re-establish the inventory balance after repair to confirm the loss has stopped.

### 5.7 Relief or vacuum valve malfunction

**Mechanism.** A pilot-operated relief valve lifts early, fails to reseat, or fails to open. Causes include a blocked or iced pilot sensing line, seat damage, or dirt. A stuck vacuum valve can let air into T-100, which raises the stress corrosion risk in section 5.3.

**Early symptoms.**

- Tank pressure not recovering after relief.
- Audible flow at the valve.
- Ice formation on the valve outlet.
- Boil-off recovery running harder than usual without a heat-load reason.

**How to confirm.** Field inspection. Check tank pressure against the valve set pressure. Inspect the pilot sensing line.

**Corrective action.**

- Change over to the spare valve, keeping the required relief capacity in service.
- Remove the faulty valve for overhaul and bench test.
- After any vacuum valve lift, check for air ingress in the tank vapour space.

### 5.8 Troubleshooting table

| Symptom | Possible causes | Checks |
|---|---|---|
| `LI-100` change disagrees with `FI-104` − `FIC-102.PV` − dispatch | Bias on `LI-100`, `FI-104` or `FIC-102.PV`; unmetered flow | Compare with independent level device and manual gauge; compare `FI-104` with ammonia plant product measurement; leak and passing-valve survey |
| `LI-100` perfectly flat with good quality | Stuck transmitter or gauge | Full-resolution trend; field gauge; instrument diagnostics |
| `FI-104`, `LI-100` and other NODE-C tags bad at once | DCS node NODE-C communication outage | System diagnostics; field operator at tank gauge |
| `LI-100` rising faster than planned towards high level | Ammonia plant above Urea plant demand; Urea plant at reduced load; export stopped | `FI-104` vs `FIC-102.PV`; `FI-101` load; dispatch schedule; agree receipt reduction with ammonia plant |
| `LI-100` falling with ammonia plant running | Reduced or stopped receipt; high dispatch; leak | `FI-104` trend; receipt valve position; dispatch records; leak survey |
| `FV-102.POS` opening wider at constant `FIC-102.PV` | Falling NH3 supply pressure from T-100 pumps; low level at pump suction; heater or line restriction | Withdrawal pump status; `LI-100` vs low level setting; field pressure on the supply line |
| `FIC-102.PV` below `FIC-102.SP` with `FV-102.POS` near fully open | Loss of NH3 supply from T-100 | Withdrawal pump trip; low-low level; isolation valve status |
| Tank pressure high, boil-off recovery at maximum | Warm receipt; high ambient; insulation degradation; boil-off compressor fault | Receipt temperature; thermography; boil-off equipment status |
| Cold spots or frost on outer wall | Insulation voids; damaged deck; annulus leak | Infrared survey; annulus temperatures; NH3 detection in annulus |
| Foundation temperatures falling | Base heating failure | Heating supply and element checks; settlement survey |
| NH3 smell or detector alarm at tank roof | Flange or nozzle leak; relief valve passing | Portable detector survey; relief valve outlet; flange inspection |

## 6. Spare parts and consumables

The parts below are typically held as critical or insurance spares for a refrigerated NH3 storage tank such as T-100. Stock levels are set by the site maintenance strategy and are not given here.

| Item | Purpose |
|---|---|
| Level transmitter or radar/servo gauge head, matching `LI-100` | Restore inventory measurement without decommissioning T-100 |
| Independent level device spare (sensor or electronics) | Restore overfill protection |
| Flow transmitter for `FI-104`, and primary element spare parts | Restore receipt measurement |
| Pilot-operated pressure relief valve (complete) and pilot spare kit | Changeover and overhaul |
| Vacuum relief valve (complete) and seat and pallet kit | Changeover and overhaul |
| Tank pressure transmitters and temperature elements (annulus, floor, foundation) | Restore protection and monitoring |
| Base heating elements, controllers or circuit components | Prevent foundation frost heave |
| Gaskets for low-temperature NH3 service, in all roof nozzle sizes and ratings | Nozzle and flange repairs |
| Stud bolts and nuts in low-temperature material | Nozzle and flange repairs |
| Actuator and solenoid spare kits for receipt and withdrawal emergency isolation valves | Restore emergency isolation |
| Mechanical seals and bearings for withdrawal pumps (pump class spares) | Restore NH3 supply to FV-102 |
| Perlite or annular insulation material, cladding and vapour barrier sealant | Insulation repairs |
| Portable NH3 detectors and calibration gas | Leak surveys and work permits |
| PPE consumables for NH3 work (filter cartridges, gloves, goggles) | Safe access to T-100 |
| Nitrogen supply hoses and fittings for purging | Isolation and decommissioning |
