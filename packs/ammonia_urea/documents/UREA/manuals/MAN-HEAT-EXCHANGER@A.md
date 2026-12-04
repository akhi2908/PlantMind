# Heat exchanger operation and maintenance manual, Urea plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| MAN-HEAT-EXCHANGER | A | 2024-03-15 | Demo Fertilizers, Technical Department | OEM documentation, reviewed by Reliability Engineering |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| A | 2024-03-15 | First issue |

## 1. Scope and description

### 1.1 Scope

This manual covers the heat exchangers of the Urea plant (plant code UREA), ISO 14224 equipment class HE. It describes their function, instrumentation, normal operation, maintenance practice, failure modes and spares. The unit SOPs cover the full start-up and shutdown sequences of the synthesis, recirculation and evaporation sections. The vessel and valve manuals cover the HP condenser LP steam drum D-401 and the control valves.

| Equipment | Service | Unit | Criticality |
|---|---|---|---|
| E-201 | HP stripper | HP synthesis loop | High |
| E-202 | HP carbamate condenser | HP synthesis loop | High |
| E-501 | LP decomposer and carbamate condenser | LP recirculation | Medium |
| E-701 | Vacuum evaporator | Evaporation | High |

### 1.2 E-201 HP stripper

E-201 is the HP stripper of the CO2-stripping synthesis loop, which operates at about 140 bar. Reactor effluent from R-201 enters the top of E-201 and flows down the tubes as a falling film. Fresh CO2 from K-101 (`FI-101`) enters the bottom and flows upward against the liquid. HP steam on the shell side, at 20 bar a and controlled by FIC-301 through FV-301, supplies the heat that decomposes carbamate back to NH3 and CO2. About 0.75 of the steam heat goes into carbamate decomposition. Up to 98 % of the carbamate in the feed can be decomposed.

The stripping gas (NH3, CO2 and some water vapour) leaves the top of E-201 to E-202. Urea, water and the undecomposed carbamate collect in the bottom channel. They leave on level control (LIC-301, LV-301) to E-501, and `FI-301` measures the flow. The stripper steam is a fixed flow and is not ratioed to load, so at reduced load E-201 decomposes a larger share of the carbamate.

Typical construction for this service:

- Vertical shell-and-tube heat exchanger. The process side is in the tubes; condensing steam is on the shell side.
- Tubes in a urea-grade stainless or duplex alloy, or a bimetallic or zirconium-lined design, selected for resistance to carbamate corrosion.
- Top and bottom channels with corrosion-resistant overlay or loose lining, usually with a leak-detection system behind the lining.
- A liquid distributor (one ferrule or swirl device per tube) at the top tubesheet to form an even film in every tube.
- Gas inlet distribution in the bottom channel, and a level measurement on the bottom channel for LIC-301.
- Shell-side steam inlet, condensate outlet and non-condensable vent.

### 1.3 E-202 HP carbamate condenser

E-202 receives three streams: the stripping gas from E-201, fresh NH3 through FV-102 (FIC-102), and the carbamate recycle pumped by P-501 through the HP scrubber (`FI-501`). NH3 and CO2 form carbamate in the condenser, and the reaction heat (117 kJ per mol) raises LP steam on the shell side in the drum D-401. The steam is exported through PV-401, and `FI-401` measures the export.

The condensed liquid and the CO2 that has not condensed leave E-202 to the bottom of R-201 at about 166 degC (`TI-200`). The CO2 that does not condense in E-202 condenses in the reactor bottom stage, and its heat raises the R-201 temperatures.

The condensation rate in E-202 depends on the temperature difference between the process side and the drum:

- The process-side condensing temperature is about 166 degC at 140 bar. It rises about 1 K per bar of synthesis pressure.
- The drum temperature is the saturation temperature at the drum pressure, about 146 degC at 4.5 bar a.

PIC-201 holds the synthesis pressure by moving PV-401:

- Opening PV-401 lowers the D-401 pressure and temperature. More carbamate then condenses and the synthesis pressure falls.
- A condenser with reduced heat transfer needs a colder drum to achieve the same duty.

Typical construction: a horizontal or vertical shell-and-tube condenser. The process side is in the tubes, in urea-grade stainless steel. The shell side is boiler water. HP channels are lined, with leak detection. The unit includes an inlet distributor that mixes gas and liquid, and a steam-water circulation connection to D-401.

### 1.4 E-501 LP decomposer and carbamate condenser

E-501 receives the E-201 bottoms after they are let down through LV-301 to about 4.0 bar. All of the remaining carbamate decomposes in the decomposer section, which is heated (see the P&ID for the heating medium). The released gas is condensed in the carbamate condenser section with process water. FIC-502 controls the process water through FV-502.

The weak carbamate solution drains to T-501 (LIC-501), and P-501 returns it to the HP section. The urea solution goes to T-601.

Typical construction: a combined decomposer (tubular heater with a separator) and a shell-and-tube carbamate condenser. Cooling water or tempered water is on the cooling side. The process water absorbs the gas so that it condenses below its crystallisation point. Materials are urea-grade stainless steel.

### 1.5 E-701 Vacuum evaporator

E-701 concentrates the urea solution from T-601 (fed through LV-601 on LIC-601 control, `FI-601`) to a melt of 99.7 wt% urea at 140.0 degC and about 37 mbar a. The melt goes to finishing (`FI-702`).

- LP steam on the shell side supplies the heat. TIC-701 controls it through TV-701, and `FI-701` measures the flow.
- PIC-701 holds the evaporator pressure through PV-701 to the vacuum system.

The water left in the melt follows Raoult's law, x_water = P_evap / Psat_water(T_evap). A higher melt temperature or a deeper vacuum therefore gives a drier melt.

Biuret forms in proportion to the melt residence time in E-701 and roughly doubles for every 10 K rise in temperature.

Typical construction: a vertical falling-film or climbing-film heater with a vapour-liquid separator and an entrainment separator (demister). The heater has steam on the shell side, and the vapour outlet goes to the vacuum system. Materials are stainless steel. The melt outlet lines are steam-jacketed or traced because the melt freezes only a few degrees below operating temperature.

### 1.6 Components common to the class

| Component | E-201 | E-202 | E-501 | E-701 |
|---|---|---|---|---|
| Tube bundle and tubesheets | Yes | Yes | Yes | Yes |
| HP lined channels with leak detection | Yes | Yes | No | No |
| Liquid distributor or ferrules | Yes | Inlet distributor | Decomposer section | Yes (falling film) |
| Shell-side condensate outlet and steam trap | Yes | Boiler water to D-401 | Heating side | Yes |
| Non-condensable vent | Yes | Yes | Yes | Yes |
| Demister or separator | No | No | Separator | Yes |
| Level measurement | `LIC-301.PV` | Via D-401 | Via `LIC-501.PV` | Via `LIC-601.PV` upstream |

## 2. Instrumentation and protection

### 2.1 Tags on the heat exchangers

| Tag | Item | Measures | Normal value (commissioning baseline) |
|---|---|---|---|
| `LIC-301.PV` | E-201 | Stripper bottom level | 50.0 % (49.6 to 50.4) |
| `FI-301` | E-201 | Stripper bottoms to LP section | 156.0 t/h (151.9 to 160.5) |
| `PIC-201.PV` | E-202 | Synthesis pressure | 139.0 barg (138.7 to 139.3) |
| `PIC-201.SP` | E-202 | Synthesis pressure setpoint | 139.0 barg |
| `PIC-201.OP` | E-202 | PV-401 demand | - |
| `PIC-201.MODE` | E-202 | PIC-201 mode (0 MAN, 1 AUTO) | 1 (AUTO) |
| `TI-200` | E-202 | Condenser outlet / reactor inlet temperature | 165.5 degC (165.3 to 165.8) |
| `FIC-502.PV` | E-501 | Process water to LP carbamate condenser | 20.6 t/h (20.1 to 21.1) |
| `FIC-502.SP` | E-501 | Process water setpoint | 20.6 t/h |
| `FIC-502.OP` | E-501 | FV-502 demand | - |
| `FIC-502.MODE` | E-501 | FIC-502 mode | 1 (AUTO) |
| `TIC-701.PV` | E-701 | Evaporator melt temperature | 140.0 degC (139.6 to 140.4) |
| `PIC-701.PV` | E-701 | Evaporator pressure | 36.6 mbar a (36.0 to 37.2) |
| `FI-701` | E-701 | LP steam to evaporator | 49.3 t/h (48.0 to 50.8) |
| `FI-702` | E-701 | Urea melt to finishing | 92.1 t/h (89.8 to 94.5) |
| `AI-701` | E-701 | Urea melt concentration (analyser) | 99.7 wt% |
| `AI-702` | E-701 | Urea melt biuret (laboratory) | 0.80 wt% (0.77 to 0.82) |

### 2.2 Associated tags used to judge exchanger performance

| Tag | Relevance | Normal value |
|---|---|---|
| `FIC-301.PV` | E-201 heating steam flow | 67.2 t/h (66.0 to 68.4) |
| `FIC-301.OP` | E-201 steam valve FV-301 demand | - |
| `FI-101` | E-201 stripping CO2 | 67.3 t/h (65.9 to 68.7) |
| `PI-401` | E-202 drum pressure | 3.49 barg (3.47 to 3.51) |
| `TI-401` | E-202 drum temperature | 146.0 degC (145.8 to 146.2) |
| `FI-401` | E-202 steam export (duty) | 104.5 t/h (101.7 to 107.3) |
| `PV-401.POS` | E-202 export valve position | 50.0 % (49.1 to 50.9) |
| `TI-201` / `TI-202` / `TI-203` | R-201 bottom / middle / top | 187.3 / 184.5 / 183.1 degC |
| `FI-501` | Carbamate recycle from E-501 / T-501 | 36.3 t/h (34.6 to 38.0) |
| `LIC-501.PV` | T-501 level | 50.0 % (49.5 to 50.5) |
| `FI-601` | E-701 feed | 140.0 t/h (136.3 to 143.5) |
| `TIC-701.OP` | TV-701 demand | - |
| `PIC-701.OP` | PV-701 demand | - |

### 2.3 Derived performance indicators

The following indicators are calculated from the baseline values. Trend them rather than single readings.

| Indicator | Item | Baseline value | Meaning |
|---|---|---|---|
| `TI-200` minus `TI-401` | E-202 | about 19.5 K | Condenser approach. It rises as the condenser fouls. |
| `PV-401.POS` at normal `PIC-201.PV` | E-202 | about 50 % | Steam-export valve margin. It rises with condenser fouling. |
| `FIC-301.PV` / `FI-101` | E-201 | about 1.0 t/t | Stripping steam per tonne of CO2. |
| `FIC-301.OP` at normal `FIC-301.PV` | E-201 | stable | It rises when steam-side resistance increases. |
| `FI-301`, `FI-501` at normal load | E-201 | 156.0 t/h, 36.3 t/h | Higher values mean more undecomposed carbamate leaving E-201. |
| `FI-701` / `FI-702` | E-701 | about 0.54 t/t | Specific steam consumption. |
| `TIC-701.OP` at normal `TIC-701.PV` | E-701 | stable | It rises with heater fouling or condensate logging. |

### 2.4 Alarms and trips typical for this service

The approved alarm and trip schedule gives the limits. None are stated here.

- **E-201**
  - High and low alarms on `LIC-301.PV`. A low level risks HP gas blowing through LV-301 into the LP section, so a low-low level normally closes LV-301.
  - Deviation alarm on `FIC-301.PV`.
  - Leak-detection alarm on the lined channels.
- **E-202**
  - High and low alarms on `PIC-201.PV`. HP pressure protection by relief devices on the synthesis loop.
  - High alarm on `TI-200`.
  - High and low alarms on `PI-401`.
  - Low-level protection on D-401 (vessel manual).
  - Leak-detection alarm on the lined channels.
- **E-501**
  - Low-flow alarm on `FIC-502.PV`. Low water causes carbamate crystallisation in the condenser.
  - High and low alarms on `LIC-501.PV`.
- **E-701**
  - High and low alarms on `TIC-701.PV`.
  - High alarm on `PIC-701.PV` (loss of vacuum).
  - Low alarm on `AI-701`.
  - Laboratory limit on `AI-702`.
- **Deviation alarms.** Configure them on `PIC-201.OP`, `FIC-301.OP` and `TIC-701.OP` so that a controller output approaching its end of range is flagged before control is lost.

`AI-701` is an analyser with about 120 s sample-system delay. It holds its value between samples. `AI-702` is a laboratory result that arrives about 1.5 hours after sampling. Do not use either one as a fast protective signal.

## 3. Normal operation

### 3.1 E-201 HP stripper

Watch the following:

- `LIC-301.PV` steady at 50.0 % with LIC-301 in AUTO.
- `FIC-301.PV` at 67.2 t/h with FIC-301 in AUTO.
- `FI-101` at about 67.3 t/h.
- `FI-301` about 156.0 t/h.

E-201 performance shows up downstream. Stripping efficiency is good when `FI-301`, `FI-501` and `LIC-501.OP` are steady at their usual load values.

The steam flow is fixed. A load reduction therefore increases the fraction of carbamate stripped. The reverse is also true: at higher load, more carbamate passes to E-501 and the recycle through P-501 increases.

Interactions:

- Less decomposition in E-201 sends less gas to E-202 and more carbamate to the LP section. The recycle `FI-501` then rises and returns more water to the synthesis loop, which reduces R-201 conversion.
- Stripping CO2 comes straight from K-101, so suction pressure control on PIC-100 changes the gas load through E-201.

Start-up notes:

- Establish liquid flow over the distributor before admitting steam through FV-301. Do not heat dry tubes.
- Admit steam gradually to warm the shell and tubesheets evenly.
- Put LIC-301 in AUTO only once a stable level is visible.

Shutdown notes:

- Isolate steam before the liquid feed stops.
- When the loop is blocked in, keep the bottom level within range so that gas does not pass to E-501.
- When the loop is drained, flush with steam condensate so that carbamate and urea do not crystallise in the tubes, distributor and bottom channel.

### 3.2 E-202 HP carbamate condenser

Watch the following:

- `PIC-201.PV` at 139.0 barg with PIC-201 in AUTO.
- `PV-401.POS` near 50 %.
- `PI-401` at 3.49 barg and `TI-401` at 146.0 degC.
- `FI-401` at about 104.5 t/h.
- `TI-200` at 165.5 degC.

Watch the reactor profile at the same time. `TI-201` should be the highest of the three reactor temperatures at about 187 degC, falling to `TI-203` at about 183 degC.

`PV-401.POS` is the main health indicator for E-202:

- A slow rise in valve position over weeks, at constant load and synthesis pressure, means the condenser needs a colder drum to hold the same duty. That is the signature of reduced heat transfer.
- When PV-401 reaches fully open, PIC-201 can no longer hold pressure. `PIC-201.PV` then rises and more CO2 condenses in R-201, so `TI-201` rises.

Interactions:

- Fresh NH3 under ratio control (FIC-102 with the AIC-201 trim) and the carbamate recycle both enter E-202. A wrong N/C ratio changes the condensing behaviour.
- The LP steam export from D-401 goes to the site LP steam network. Disturbances in header pressure appear as changes in `PI-401` and in `PIC-201.OP`.

Start-up notes:

- Establish D-401 water level and circulation before process gas enters E-202.
- Bring the drum pressure up with PV-401 under manual control. Put PIC-201 in AUTO once synthesis pressure approaches its setpoint and the loop is stable.

Shutdown notes:

- Keep boiler water circulation while the process side is hot.
- If the synthesis loop is blocked in, monitor `PIC-201.PV` and `TI-200` as the loop cools.

### 3.3 E-501 LP decomposer and carbamate condenser

Watch the following:

- `FIC-502.PV` at 20.6 t/h in AUTO.
- `LIC-501.PV` at 50.0 % and `FI-501` at about 36.3 t/h.

Process water must keep the condensed carbamate below its crystallisation concentration. Do not reduce FIC-502 below the normal value without process engineering approval. Too much water is also undesirable, because it is recycled to the HP loop and reduces R-201 conversion.

Start-up notes:

- Establish process water flow and condenser cooling before stripper bottoms are let down through LV-301.

Shutdown notes:

- Keep process water running until the condenser is free of carbamate.
- Flush the condenser and the lines to T-501.

### 3.4 E-701 Vacuum evaporator

Watch the following:

- `TIC-701.PV` at 140.0 degC and `PIC-701.PV` at 36.6 mbar a, both in AUTO.
- `AI-701` at 99.7 wt%.
- `FI-701` at about 49.3 t/h and `FI-702` at about 92.1 t/h.
- `AI-702` at about 0.80 wt% when each laboratory result arrives.

Do not compensate for a wet melt by raising `TIC-701.SP` without checking the vacuum first. Biuret roughly doubles for every 10 K rise in melt temperature. Restoring the vacuum improves melt dryness with no biuret penalty.

Biuret also rises with residence time. Avoid holding melt hot in E-701 at low throughput.

Start-up notes:

- Establish vacuum on PIC-701 before admitting steam through TV-701.
- Start feed from T-601 through LV-601 before the heater surface becomes hot. Do not heat an empty, dry heater.

Shutdown notes:

- Stop the feed, then cut the steam.
- Displace the melt with water or steam condensate before the heater cools. Urea that freezes in the tubes and outlet lines is difficult to remove.
- Break the vacuum only after the steam is isolated.

## 4. Maintenance

### 4.1 Preventive maintenance intervals

| Task | Interval |
|---|---|
| Duty and approach temperature trend review | Weekly |
| Passivation air flow and steam condensate conductivity check | Daily |
| Tube inspection (eddy current, ferrite, wall thickness) | 4 years, at turnaround |
| Shell-side cleaning (steam or cooling side) | 4 years or when duty falls below 85 % of design |

### 4.2 Inspection methods

**E-201 and E-202 (HP exchangers)**
- **Internal visual inspection** of the channels, tubesheets and lining welds. Look for selective corrosion, pitting, and cracking at tube-to-tubesheet welds.
- **Lining and leak detection.** Check the leak-detection system for liquid or ammonia smell at each weep hole. A positive result means the lining has been breached and must be investigated before restart.
- **Tube testing.**
  - Eddy-current testing of a representative sample of tubes, with full coverage where wall loss is found. Measure the wall thickness of tubes in the high-corrosion zone (top of E-201).
  - Hydrostatic or helium leak testing of the tube-to-tubesheet joints.
- **E-201 distributor.** Remove and inspect the ferrules or distributor devices. Check for erosion, blockage, wrong seating and missing parts. Uneven film flow causes local dry-out and corrosion.
- **E-202 shell side.** Inspect the boiler-water side for scale and deposits at the D-401 inspection. Check the boiler water quality records.

**E-501**
- Inspect the decomposer tubes and separator for carbamate and urea deposits and for corrosion.
- Inspect the condenser tubes on the cooling side for scale and on the process side for crystallised carbamate.

**E-701**
- Inspect the heater tubes for urea or biuret scale.
- Check the distributor (falling-film type) and the demister for fouling or damage.
- Check the shell side for corrosion at the steam inlet and for condensate drainage.
- Check the vacuum-side flanges and nozzles for leakage paths.

### 4.3 Condition monitoring

Trend the derived indicators in section 2.3 at constant load. Compare them with the commissioning baseline and with the previous run.

| Item | Indicator | Trend that calls for action |
|---|---|---|
| E-201 | `FIC-301.OP` at 67.2 t/h; `FI-301` and `FI-501` at normal load | Steady rise |
| E-202 | `PV-401.POS` at 139.0 barg; `TI-200` minus `TI-401` | Rising position; rising approach |
| E-501 | `FI-501` and `LIC-501.OP` at normal load; `FIC-502.PV` | Unexplained changes |
| E-701 | `TIC-701.OP` and `FI-701` / `FI-702` at 140.0 degC; `PIC-701.OP` at 36.6 mbar a | Rising values; PV-701 opening further to hold vacuum |
| HP exchangers | Leak-detection system | Any positive indication |
| All | Steam trap and condensate system | Visible drainage problems |

Before you trust a trend, check the data quality:

- A reading that stays exactly constant while related tags move is a stuck reading.
- A single isolated spike is not a process event.
- Bad-quality data during a DCS node communication outage must be excluded.
- If several tags on the same node are bad at the same time, suspect the node, not the exchanger.

### 4.4 Isolation and safety precautions

- **Hazards**
  - The synthesis loop contains ammonia, CO2 and ammonium carbamate at about 140 bar and up to about 187 degC. Ammonia is toxic.
  - Carbamate solution is highly corrosive to non-urea-grade materials.
  - Urea melt causes severe burns.
  - The shell sides contain HP steam (E-201) and LP steam (E-202 drum, E-701).
- **Positive isolation**
  - Depressurise and drain the process side.
  - Flush with steam condensate until it is free of NH3.
  - Isolate every process connection with blinds or spades before opening.
  - Isolate the steam and condensate sides separately and depressurise them.
  - Check for trapped pressure behind crystallised plugs. Do not assume a line is empty because a drain is dry.
- **E-701.** Break the vacuum with nitrogen or air only after the steam is isolated. Confirm that the vessel is at atmospheric pressure before opening.
- **Personal protection and access**
  - Gas testing for NH3 before and during entry.
  - Respiratory protection available.
  - Chemical-resistant PPE for opening carbamate equipment.
  - Confined-space entry permit for channel entry.
- **Materials control**
  - Use only materials and welding consumables of the qualified urea grade.
  - Keep carbon steel tools and grinding dust out of the stainless and lined equipment.
  - Clean and passivate the surfaces before closure, as specified by the materials engineer.

### 4.5 Acceptance criteria after work

- Pressure test (hydrostatic or pneumatic as specified) of each side at the specified test pressure, with no leakage. Helium or ammonia leak test of the tube-to-tubesheet joints where tubes have been plugged or re-welded.
- Leak-detection system clear after the pressure test.
- E-201: distributor parts installed in every tube and their seating checked.
- No foreign material in the channels. Gaskets and bolting of the correct grade, tightened to the specified torque sequence.
- After restart and stable operation at normal load, the indicators should be back near baseline:
  - E-202: `PV-401.POS` near 50 % at `PIC-201.PV` 139.0 barg, and `TI-200` near 165.5 degC.
  - E-201: `FI-301` near 156.0 t/h at `FIC-301.PV` 67.2 t/h.
  - E-701: `TIC-701.PV` 140.0 degC with `FI-701` near 49.3 t/h, `AI-701` 99.7 wt%, and `AI-702` near 0.80 wt% at the first laboratory result.

## 5. Failure modes and troubleshooting

### 5.1 Fouling

**Mechanism.** Deposits on a heat-transfer surface add thermal resistance and reduce the duty available at a given temperature difference. In this plant the main deposits are:

- **E-202 and D-401 shell side:** boiler water scale.
- **E-701 tubes:** urea and biuret scale, plus deposits from impurities in the feed.
- **E-501:** carbamate crystals on the process side and cooling-water scale.
- **E-201:** deposits that block the ferrules or tube inlets.

**Early symptoms on the tags.** The deposits build slowly, so the first signs are trends, not alarms:

- **E-202**
  - `PIC-201.OP` and `PV-401.POS` creep upward at constant load while `PIC-201.PV` stays at 139.0 barg.
  - `PI-401` and `TI-401` fall below 3.49 barg and 146.0 degC.
  - The approach `TI-200` minus `TI-401` rises above about 19.5 K.
  - Once PV-401 is fully open, `PIC-201.PV` rises above its setpoint and `TI-201` rises as more CO2 condenses in R-201.
- **E-201**
  - `FIC-301.OP` rises to hold 67.2 t/h.
  - `FI-301` and `FI-501` rise at constant `FI-101`, because less carbamate is decomposed.
  - `LIC-501.OP` rises.
- **E-701**
  - `TIC-701.OP` rises at constant `FI-601`.
  - If TV-701 reaches fully open, `TIC-701.PV` falls below 140.0 degC and `AI-701` falls below 99.7 wt%.
- **E-501.** `FI-501` and `LIC-501.PV` become unsteady and condensation deteriorates. Uncondensed gas raises the LP pressure.

**Confirmation.**
1. Compare the indicators at the same load against the baseline.
2. Rule out the alternatives:
   - Steam supply pressure: check the header.
   - Wrong valve readback: compare `PV-401.POS` with `PIC-201.OP`.
   - Condensate logging (5.3).
   - Load change: check `FI-101`, `FI-601` and `FI-702`.
   - Instrument fault: stuck or bad-quality tags.
3. Confirm by inspection at the next shutdown.

**Typical causes.**
- Poor boiler water quality in D-401.
- Contaminants in the urea solution.
- Prolonged operation of E-701 at high temperature or low flow.
- Insufficient process water to E-501.
- Debris in the E-201 feed.

**Corrective action.**
- In operation:
  - Restore boiler water treatment.
  - Keep `FIC-502.PV` at its normal value.
  - For E-701, check the vacuum first and do not raise `TIC-701.SP` to compensate.
  - For E-202, if PV-401 is close to fully open, reduce plant load to keep `PIC-201.PV` controlled.
- At shutdown:
  - E-701 and E-501 process sides: hot-water or condensate washing removes urea and carbamate deposits.
  - Steam and boiler-water sides: chemical cleaning to a qualified procedure.
  - E-201: clean or replace the blocked ferrules.

### 5.2 Tube or lining leak (corrosion)

**Mechanism.** Carbamate solution corrodes stainless steel at a high rate once its passive layer is lost. The main causes are:

- Too little oxygen for passivation.
- Local dry-out from uneven film distribution in E-201.
- Stagnant zones.
- Excess temperature.

The result is tube wall thinning, tube-to-tubesheet weld leaks, or a breached lining.

**Symptoms.**
- **Tube leak in E-202.** Process fluid leaks into the boiler water: the D-401 water chemistry changes (ammonia and pH rise) and `PI-401` behaves erratically. A large leak raises the drum pressure.
- **Tube leak in E-201.** Steam enters the process, or process fluid enters the condensate, depending on which side is at higher pressure. The steam condensate is contaminated and `FIC-301.OP` changes for the same flow.
- **Lining breach.** The leak-detection system gives a positive indication.
- **E-701.** The condensate is contaminated with urea.

**Confirmation.** Analyse the boiler water or condensate for ammonia and urea, then inspect and leak test at shutdown.

**Corrective action.**
- A positive leak-detection indication on an HP exchanger requires an engineering assessment and normally a shutdown.
- Plug leaking tubes with plugs of the qualified material. Record their positions.
- Repair the lining by qualified procedure.
- Review the passivation and the distributor condition.

### 5.3 Steam-side condensate logging or non-condensables

**Mechanism.** Condensate can back up in the shell because of a failed steam trap or restricted drainage. Non-condensable gases can also collect on the shell side. Either one covers part of the tube surface and the duty falls.

**Symptoms.**
- **E-201.** `FIC-301.OP` rises sharply to hold the flow. In severe cases `FIC-301.PV` cannot reach its setpoint.
- **E-701.** `TIC-701.OP` and `FI-701` behave as in 5.1, but the change is faster and may be intermittent.

**Confirmation.**
- Check the steam trap and condensate pot level.
- Check that the shell vents are open.
- If the duty recovers quickly after venting or draining, logging or non-condensables were the cause, not fouling.

**Corrective action.** Repair the trap or the drainage, vent the non-condensables, and check the drainage design if the problem recurs.

### 5.4 Liquid maldistribution in E-201

**Mechanism.** Blocked, displaced or eroded ferrules starve some tubes of liquid while others flood. The starved tubes run dry and corrode. The flooded tubes strip poorly.

**Symptoms.**
- At normal `FIC-301.PV`, `FI-301` and `FI-501` are higher than baseline, because stripping efficiency is lower.
- The `LIC-301.PV` level may become less steady.

**Confirmation.** The decomposition shortfall cannot be explained by fouling or steam-side problems. Confirm by inspecting the distributor.

**Corrective action.** Clean or replace the ferrules, check the tubesheet levelness, and inspect the tubes beneath the defective ferrules.

### 5.5 Loss of vacuum in E-701

**Mechanism.** Air leaks into flanges or seals, or the vacuum system loses capacity. The evaporator pressure then rises, and by Raoult's law the melt retains more water.

**Symptoms.**
- `PIC-701.PV` rises above 36.6 mbar a.
- `PIC-701.OP` drives PV-701 toward fully open.
- `AI-701` falls below 99.7 wt% at normal `TIC-701.PV`.

**Confirmation.**
- Leak test the vacuum envelope.
- Check the vacuum system performance with E-701 isolated.

**Corrective action.**
- Repair the leaks and restore the vacuum system.
- Reduce the feed if the melt quality cannot be held.
- Do not compensate by raising the temperature above the setpoint, because of the biuret penalty.

### 5.6 Carbamate crystallisation in E-501

**Mechanism.** Without enough process water, the condensed carbamate exceeds its solubility and crystallises. The crystals block the tubes and outlet lines.

**Symptoms.**
- `FIC-502.PV` is low or unstable.
- `LIC-501.PV` falls while `FI-301` stays normal.
- The LP pressure rises because gas is not being condensed.

**Confirmation.** Check FV-502 and the water supply. Check the line temperatures.

**Corrective action.**
- Restore the process water.
- Dissolve the deposits with hot water or steam condensate.
- Keep the condenser temperature above crystallisation as specified in the unit SOP.

### 5.7 Troubleshooting table

| Symptom | Possible causes | Checks |
|---|---|---|
| `PV-401.POS` rising at constant `PIC-201.PV` and load | E-202 fouling (5.1); D-401 pressure measurement fault | `TI-200` minus `TI-401` trend; `PI-401` against `TI-401` saturation; boiler water quality |
| `PIC-201.PV` above setpoint with `PIC-201.OP` at maximum | E-202 duty limit; high load; N/C deviation | `FI-101`, `AIC-201.PV`, `TI-201`; reduce load |
| `TI-201` rising, `TI-200` normal | More uncondensed CO2 reaching R-201 because of reduced E-202 condensation | `PV-401.POS`, `PIC-201.PV`, approach trend |
| `FI-301` and `FI-501` higher than normal at constant `FI-101` | E-201 fouling, maldistribution, steam logging | `FIC-301.PV` and `FIC-301.OP`; steam traps; distributor at shutdown |
| `FIC-301.OP` rising sharply | Condensate logging; steam header pressure low; FV-301 fault | Trap and drainage; header pressure; valve stroke |
| `LIC-301.PV` low or unsteady | LV-301 problem; liquid feed upset; level transmitter fault | `LIC-301.OP` against `FI-301`; transmitter check |
| `FIC-502.PV` low; `LIC-501.PV` falling | FV-502 fault; water supply; E-501 crystallisation | `FIC-502.OP`; supply pressure; line temperatures |
| `AI-701` below 99.7 wt% with `TIC-701.PV` normal | Loss of vacuum (5.5); analyser fault | `PIC-701.PV` and `PIC-701.OP`; analyser validation |
| `TIC-701.PV` below setpoint with `TIC-701.OP` high | E-701 fouling; condensate logging; low steam pressure | `FI-701` / `FI-702`; traps; header |
| `AI-702` above 0.80 wt% | Melt temperature high; long residence at low throughput | `TIC-701.SP`, `TIC-701.PV`, `FI-702` |
| Contaminated condensate or boiler water | Tube leak (5.2) | Chemical analysis; leak-detection system |
| Leak-detection indication on E-201 or E-202 | Lining breach | Engineering assessment; plan shutdown |
| Flat or erratic single tag | Stuck reading, spike, DCS node outage | Tag quality; related tags; other tags on the same node |

## 6. Spare parts and consumables

| Part | Applies to | Notes |
|---|---|---|
| Tube plugs, qualified urea-grade material | E-201, E-202, E-501, E-701 | Matched to tube material and dimension; with plugging procedure |
| Liquid distributor ferrules or swirl devices | E-201 | Full set plus a margin for replacement of damaged units |
| Channel cover gaskets and HP seal rings | E-201, E-202 | Correct grade for urea service; not reusable |
| Channel cover studs and nuts | E-201, E-202 | Certified material; one set |
| Flange gaskets for nozzles | All | Including vacuum-service gaskets for E-701 |
| Lining repair consumables and welding consumables | E-201, E-202 | Qualified urea-grade filler, held under materials control |
| Leak-detection system parts (fittings, tubing) | E-201, E-202 | |
| Demister pad | E-701 | Matching material and design |
| Steam traps and trap internals | E-201, E-701, E-501 heating side | |
| Shell-side vent and drain valves | All | |
| Thermowells and temperature elements | E-202 (`TI-200`), E-701 (`TIC-701.PV`) | Correct material and insertion length |
| Level transmitter spares | E-201 (`LIC-301.PV`) | |
| Chemical cleaning agents and boiler water treatment chemicals | E-202 / D-401, E-701, E-501 | As specified by the cleaning procedure |
| Passivation chemicals or agents | HP exchangers | As specified by the materials engineer |
| Eddy-current probes (by contractor) | All | Size matched to tube inside diameter |
