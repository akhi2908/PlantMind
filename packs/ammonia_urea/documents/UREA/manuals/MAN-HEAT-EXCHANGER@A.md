# Heat exchanger operation and maintenance manual, Urea plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| MAN-HEAT-EXCHANGER | A | 2024-03-15 | Demo Fertilizers, Technical Department | OEM documentation, reviewed by Reliability Engineering |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| A | 2024-03-15 | First issue |

## 1. Scope and description

This manual covers the four heat exchangers of the Urea plant (plant code UREA) in ISO 14224 equipment class HE. It describes their operation, monitoring, maintenance and troubleshooting. For the full start-up and shutdown sequences, use the unit SOPs. For mechanical data, use the equipment data sheets and the OEM manuals.

| Item | Service | Unit | Criticality |
|---|---|---|---|
| E-201 | HP stripper | hp_synthesis | High |
| E-202 | HP carbamate condenser | hp_synthesis | High |
| E-501 | LP decomposer and carbamate condenser | lp_recirculation | Medium |
| E-701 | Vacuum evaporator | evaporation | High |

### 1.1 E-201 HP stripper

E-201 strips the urea reactor effluent from R-201 at synthesis pressure (about 140 bar).

- Fresh CO2 from K-101 enters the bottom of E-201 and rises against the liquid.
- HP steam at 20 bar a heats the process. FIC-301 sets the steam flow through FV-301, with a design rate of 67.2 t/h.
- The heat decomposes the unconverted ammonium carbamate into NH3 and CO2. About 0.75 of the steam heat goes into decomposition, and up to 98 % of the carbamate is decomposed.
- The stripped gas (NH3, CO2, water vapour and inerts) leaves the top of E-201 for E-202.
- The bottoms (urea, water and residual carbamate) leave on level control through LV-301 (LIC-301) to E-501.

E-201 is typically a vertical falling-film shell-and-tube exchanger:

- **Tube side:** process liquid flows down as a film on the tube wall, and the CO2 gas flows up through the tube core.
- **Shell side:** condensing HP steam.
- **Tube-side materials:** HP process surfaces are in corrosion-resistant grades suited to carbamate service. These are typically special austenitic-ferritic or high-chromium stainless steels, sometimes with zirconium or titanium.
- **Pressure shell:** carbon steel, protected by a loose or weld-overlaid liner, with a leak detection system behind the liner.

Main components of E-201:

- Top channel with liquid distributors (ferrules) at the inlet of each tube
- Tube bundle and tube sheets
- Shell with steam inlet and condensate outlet
- Bottom channel with CO2 inlet distributor and liquid sump
- Liner leak detection system
- Manways and channel covers with HP seal rings

### 1.2 E-202 HP carbamate condenser

E-202 condenses the stripper gas from E-201 together with two other streams:

- Fresh NH3 from FV-102 (FIC-102)
- Carbamate recycle from the carbamate recycle pump LV-501 (FI-501), which arrives through the HP scrubber

NH3 and CO2 react rapidly and exothermically to carbamate, releasing 117 kJ per mol. The heat is removed by boiling water on the cold side, which raises LP steam in the drum D-401. The steam is exported through PV-401.

- The outlet of E-202, a carbamate liquid with some uncondensed CO2, feeds R-201 at about 166 degC.
- PIC-201 holds the synthesis pressure by throttling PV-401. Opening PV-401 lowers the drum pressure and temperature, so more carbamate condenses and the synthesis pressure falls.

E-202 is typically a horizontal or vertical shell-and-tube unit:

- **Process side:** about 140 bar, with corrosion-resistant process surfaces.
- **Steam side:** boiler water, connected to D-401 by downcomers and risers.

Main components of E-202:

- Tube bundle and tube sheets
- Process inlet distributor for gas and liquid
- Process channel or shell with liner and leak detection
- Boiler water shell or channel
- Steam/water connections to D-401
- Seal rings and gaskets

### 1.3 E-501 LP decomposer and carbamate condenser

E-501 is the heat-exchange section of the LP recirculation unit.

- The stripper bottoms from LV-301 are let down to about 4 bar. In the decomposer section all remaining carbamate decomposes.
- The off-gas is condensed with process water (FIC-502 through FV-502) in the LP carbamate condenser section. The condensate drains to the carbamate tank T-501.
- The urea solution (urea and water) goes to the urea solution tank T-601.

E-501 typically consists of two sections:

- A steam-heated tubular decomposer with a separator
- A water-cooled or tempered-water-cooled shell-and-tube carbamate condenser

Main components of E-501:

- Decomposer tube bundle and separator
- Condenser tube bundle
- Process water inlet distributor
- Steam and cooling connections
- Gaskets and manways

### 1.4 E-701 Vacuum evaporator

E-701 concentrates the urea solution from T-601 (fed through LV-601, FI-601) to a melt of 99.7 wt% urea at 140 degC and about 37 mbar a.

- LP steam through TV-701 (TIC-701) heats the tubes.
- The vacuum system holds the pressure through PV-701 (PIC-701).
- The melt goes to finishing (FI-702). The design rate is 91.9 t/h with 0.8 wt% biuret.

E-701 is typically a vertical climbing- or falling-film shell-and-tube heater with a vapour/liquid separator on top.

- **Shell side:** LP steam.
- **Tube side:** urea solution and melt.
- **Separator:** contains a demister.
- **Melt outlet:** steam-traced to prevent solidification.

Main components of E-701:

- Heater tube bundle
- Separator vessel and demister
- Steam inlet and condensate outlet
- Melt outlet and traced lines
- Vapour line to the vacuum condensers

## 2. Instrumentation and protection

### 2.1 Tags on the heat exchangers and related tags

The table lists the tags assigned to these heat exchangers and the related loop tags used to monitor them. Normal values are the commissioning baseline: the median, with the 5-95 % band in brackets.

| Item | Tag | Measures | Normal value |
|---|---|---|---|
| E-201 | `LIC-301.PV` | Stripper bottom level | 50.0 % (49.6 to 50.4) |
| E-201 | `LIC-301.SP` / `LIC-301.OP` / `LIC-301.MODE` | Level setpoint, LV-301 demand, mode | 50.0 % setpoint |
| E-201 | `FI-301` | Stripper bottoms to LP section | 156.0 t/h (151.9 to 160.5) |
| E-201 | `FIC-301.PV` / `FIC-301.SP` | HP steam to the stripper | 67.2 t/h (66.0 to 68.4) |
| E-201 | `FIC-301.OP` / `FIC-301.MODE` | FV-301 demand, mode | - |
| E-201 | `FI-101` | Fresh CO2 to the HP stripper | 67.3 t/h (65.9 to 68.7) |
| E-202 | `PIC-201.PV` / `PIC-201.SP` | Synthesis pressure | 139.0 barg (138.7 to 139.3) |
| E-202 | `PIC-201.OP` / `PIC-201.MODE` | PV-401 demand, mode | - |
| E-202 | `PV-401.POS` | Steam export valve position | 50.0 % (49.1 to 50.9) |
| E-202 | `TI-200` | Condenser outlet / reactor inlet temperature | 165.5 degC (165.3 to 165.8) |
| E-202 | `PI-401` | D-401 drum pressure | 3.49 barg (3.47 to 3.51) |
| E-202 | `TI-401` | D-401 drum temperature | 146.0 degC (145.8 to 146.2) |
| E-202 | `FI-401` | LP steam export | 104.5 t/h (101.7 to 107.3) |
| E-202 | `TI-201` / `TI-202` / `TI-203` | R-201 bottom / middle / top | 187.3 / 184.5 / 183.1 degC |
| E-501 | `FIC-502.PV` / `FIC-502.SP` | Process water to LP carbamate condenser | 20.6 t/h (20.1 to 21.1) |
| E-501 | `FIC-502.OP` / `FIC-502.MODE` | FV-502 demand, mode | - |
| E-501 | `LIC-501.PV` | T-501 level | 50.0 % (49.5 to 50.5) |
| E-501 | `FI-501` | Carbamate recycle | 36.3 t/h (34.6 to 38.0) |
| E-701 | `FI-601` | Urea solution to evaporator | 140.0 t/h (136.3 to 143.5) |
| E-701 | `TIC-701.PV` / `TIC-701.SP` | Melt temperature | 140.0 degC (139.6 to 140.4) |
| E-701 | `TIC-701.OP` / `TIC-701.MODE` | TV-701 demand, mode | - |
| E-701 | `PIC-701.PV` / `PIC-701.SP` | Evaporator pressure | 36.6 mbar a (36.0 to 37.2) |
| E-701 | `PIC-701.OP` / `PIC-701.MODE` | PV-701 demand, mode | - |
| E-701 | `FI-701` | LP steam to evaporator | 49.3 t/h (48.0 to 50.8) |
| E-701 | `FI-702` | Urea melt to finishing | 92.1 t/h (89.8 to 94.5) |
| E-701 | `AI-701` | Melt concentration (analyzer) | 99.7 wt% |
| E-701 | `AI-702` | Melt biuret (laboratory) | 0.80 wt% (0.77 to 0.82) |

### 2.2 Measurement notes

**Analyzer and laboratory timing.**
- `AI-701` samples every 5 minutes and holds its value between samples. It carries a sample-system delay of about 2 minutes.
- `AI-702` is a laboratory result. It arrives every 6 hours, 1.5 hours after sampling.
- The reactor N/C analyzer `AIC-201.PV` has a delay of about 5 minutes.

Treat a single analyzer or lab change with caution. Confirm it against the continuous temperature, pressure and flow tags before acting.

**DCS nodes.**
- E-201 and E-202 instruments are on NODE-A.
- E-501 and E-701 instruments are on NODE-B.
- A node communication outage marks every tag on that node bad at the same time. It is not a process event.

**Data artifacts.** Watch for these artifacts in the historian:
- **Stuck readings:** a value repeating with good quality.
- **Isolated single-sample spikes.**

### 2.3 Alarms and trips

The alarm and trip limits are set in the plant alarm database and the safety requirement specifications. They are not repeated here. The protective functions below are typical for this service.

**E-201 HP stripper**
- **Bottom level (`LIC-301.PV`) high and low alarms.** Low level is the more serious condition. If E-201 loses its liquid seal, HP gas can break through LV-301 into the LP section (E-501), which is not rated for synthesis pressure. The low-low level normally closes the let-down path.
- **HP steam flow deviation (`FIC-301`).** On a synthesis shutdown, the HP steam to E-201 is normally cut, to avoid overheating a tube bundle that is no longer wetted.
- **Liner leak detection.** A leak alarm indicates process penetration behind the liner.

**E-202 HP carbamate condenser and D-401**
- Synthesis pressure (`PIC-201.PV`) high and low alarms, with high-high synthesis pressure part of the HP loop shutdown.
- Drum D-401 level high and low alarms, with low-low drum level protecting the E-202 tubes from dry-out.
- Reactor temperatures (`TI-201`, `TI-202`, `TI-203`) high alarms.
- Steam-side contamination alarm on blowdown conductivity or ammonia, where fitted, to indicate a process-to-steam tube leak.

**E-501 LP decomposer and carbamate condenser**
- Low process water flow (`FIC-502.PV`) alarm. Too little water lets carbamate crystallise in the condenser.
- LP section high pressure, protected by relief valves on E-501.

**E-701 Vacuum evaporator**
- Evaporator pressure (`PIC-701.PV`) high alarm.
- Melt temperature (`TIC-701.PV`) high and low alarms. Low melt temperature risks solidification, because urea melts at about 133 degC. High melt temperature drives biuret.
- Melt concentration (`AI-701`) low alarm.

## 3. Normal operation

### 3.1 E-201 HP stripper

**What to watch on E-201**

| Tag | Normal value | Note |
|---|---|---|
| `FIC-301.PV` | 67.2 t/h | At setpoint |
| `LIC-301.PV` | 50.0 % | Steady |
| `FI-301` | about 156 t/h | Follows load |
| `FI-101` | about 67.3 t/h | Fresh CO2 |

**How E-201 interacts with the loop**
- **Steam is a fixed flow, not ratioed to load.** At reduced load, E-201 decomposes a larger share of the carbamate. At higher load, a smaller share is decomposed and more carbamate goes to E-501 and returns as recycle (`FI-501`).
- **Gas to E-202.** The stripped gas carries the NH3 and CO2 that E-202 condenses. A drop in stripping efficiency therefore reduces the LP steam raised in D-401 (`FI-401`).
- **Indicator of stripper performance.** Track the ratio of `FI-501` to `FI-101` against the commissioning value. It rises when E-201 decomposes less of the carbamate.

**Start-up notes for E-201**
1. Establish the reactor effluent flow and the CO2 flow before HP steam.
2. Admit steam to FV-301 gradually with FIC-301 in MAN.
3. Do not heat E-201 tubes that are not wetted. Dry, hot tubes in carbamate service are prone to corrosion.
4. Put LIC-301 in AUTO only once a stable bottom level is established.
5. The CO2 normally contains passivation air. Do not start E-201 on CO2 that has not been passivated, unless the unit SOP allows it.

**Shutdown notes for E-201**
1. Cut HP steam first.
2. Hold the level in E-201 until the loop is blocked in. This prevents gas breakthrough to E-501.
3. On a longer stop, drain and flush E-201 with steam condensate per the SOP. This prevents carbamate crystallising in the tubes and distributors.

### 3.2 E-202 HP carbamate condenser

**What to watch on E-202 and D-401**

| Tag | Normal value |
|---|---|
| `PIC-201.PV` | 139.0 barg |
| `PV-401.POS` | about 50 % |
| `PI-401` | 3.49 barg |
| `TI-401` | 146.0 degC |
| `FI-401` | about 104.5 t/h |
| `TI-200` | 165.5 degC |
| `TI-201` / `TI-202` / `TI-203` | 187.3 / 184.5 / 183.1 degC |

**How E-202 interacts with the loop**
- **Process-side temperature.** The condensing temperature on the process side rises about 1 K per bar of synthesis pressure.
- **Duty and drum temperature.** The duty is set by the temperature difference between the process side and the drum. A colder drum gives more condensation.
- **Pressure balance.** Synthesis pressure settles where condensation in E-202, plus the gas carried with the liquid into R-201, equals the gas arriving.
- **PIC-201 margin.** PIC-201 keeps that balance with PV-401. A PV-401 position persistently far from its normal mid-range means E-202 is operating away from its design duty. If PV-401 reaches full open, PIC-201 has no margin left.
- **Effect on R-201.** Uncondensed CO2 that reaches R-201 condenses in its bottom stage. A hotter `TI-201` relative to `TI-200` therefore indicates more gas passing E-202.

**Start-up notes for E-202**
1. Establish the D-401 level and boiler water circulation before process feed.
2. Warm E-202 and D-401 with steam.
3. Raise drum pressure with PIC-201 in MAN.
4. Change to AUTO once synthesis pressure is near setpoint and PV-401 is within its working range.

**Shutdown notes for E-202**
1. Keep D-401 level throughout the shutdown.
2. Do not let E-202 cool with carbamate inside. Flush the process side per the SOP before it falls below the carbamate crystallisation temperature.

### 3.3 E-501 LP decomposer and carbamate condenser

**What to watch on E-501**

| Tag | Normal value |
|---|---|
| `FIC-502.PV` | 20.6 t/h, at setpoint |
| `LIC-501.PV` | 50.0 % |
| `FI-501` | about 36.3 t/h |
| `FI-301` | about 156 t/h (feed to E-501) |

**How E-501 interacts with the loop**
- **Load on E-501.** The load on E-501 follows the carbamate left in the E-201 bottoms.
- **Process water.** Process water dilutes the carbamate so that it stays liquid. Too little water causes crystallisation. Too much water returns extra water to the synthesis and lowers reactor conversion.

**Start-up and shutdown notes for E-501**
- Establish process water flow (FIC-502 in AUTO) before stripper bottoms are let down.
- On shutdown, flush E-501 with water or condensate before it cools.

### 3.4 E-701 Vacuum evaporator

**What to watch on E-701**

| Tag | Normal value |
|---|---|
| `TIC-701.PV` | 140.0 degC |
| `PIC-701.PV` | 36.6 mbar a |
| `AI-701` | 99.7 wt% |
| `AI-702` | about 0.80 wt% |
| `FI-701` | about 49.3 t/h |
| `FI-601` | about 140.0 t/h |
| `FI-702` | about 92.1 t/h |

**How E-701 interacts with the loop**
- **Melt water content.** The water left in the melt follows the ratio of evaporator pressure to the water vapour pressure at melt temperature. A higher melt temperature or a deeper vacuum gives a drier melt.
- **Biuret formation.** Biuret grows with residence time in E-701 and roughly doubles for every 10 K of extra melt temperature. Do not use temperature to correct melt concentration without checking biuret.
- **Fouling indicator.** Track the steam per tonne of melt, `FI-701` / `FI-702`. A rising value at the same melt temperature and pressure indicates E-701 fouling.

**Start-up notes for E-701**
1. Pull vacuum first.
2. Admit feed, then steam with TIC-701 in MAN.
3. Make sure the melt lines and tracing are hot before melt is produced.

**Shutdown notes for E-701**
1. Cut steam.
2. Flush E-701 with condensate while it is still hot.
3. Break vacuum slowly to protect the demister.

Never let melt stand in a cold E-701 or in cold lines.

## 4. Maintenance

### 4.1 Preventive maintenance intervals

| Task | Interval |
|---|---|
| Duty and approach temperature trend review | Weekly |
| Passivation air flow and steam condensate conductivity check | Daily |
| Tube inspection (eddy current, ferrite, wall thickness) | 4 years, at turnaround |
| Shell-side cleaning (steam or cooling side) | 4 years or when duty falls below 85 % of design |

### 4.2 Inspection methods

**E-201 HP stripper**
- **Tube wall thickness and corrosion.** Inspect with eddy current or internal rotary ultrasonic testing (IRIS). Pay particular attention to the top tube ends, where the film starts.
- **Liquid distributors (ferrules).** Inspect visually for fouling, blockage, erosion and loose fit. Check the distributor holes for size against the OEM drawing.
- **CO2 inlet distributor.** Inspect for blockage.
- **Liner and leak detection.** Check liner welds by dye penetrant. Test the leak detection system for flow-through.

**E-202 HP carbamate condenser**
- **Process-side tubes.** Inspect by eddy current testing.
- **Boiler-water side.** Inspect visually or with a borescope for scale and deposits.
- **Liner and leak detection.** Test the liner and leak detection system as for E-201.
- **Seal ring faces.** Inspect the seal ring faces on the channel covers.

**E-501 LP decomposer and carbamate condenser**
- Inspect the tube bundles for carbamate and scale deposits.
- Inspect the process water distributor.
- Check corrosion at the condenser inlet, where gas and water meet.

**E-701 Vacuum evaporator**
- Inspect the tube bore for deposits. Check the demister for plugging or damage.
- Inspect the separator for corrosion.
- Check flange and manway joints for vacuum tightness.

**Record keeping.** Record all findings against the tube map so that trends can be followed from one shutdown to the next.

### 4.3 Condition monitoring from process data

Use the process tags as condition indicators. Compare each indicator with its commissioning value at a similar load (`FI-101` for the synthesis, `FI-601` for evaporation).

| Item | Indicator | Rising/falling trend means |
|---|---|---|
| E-201 | `FI-501` / `FI-101`, with `FIC-301.PV` at setpoint | Rising: loss of stripping efficiency |
| E-201 | `FI-301` at constant `FI-101` | Rising: more carbamate in the bottoms |
| E-202 | `PV-401.POS` at constant load | Rising: loss of condenser heat transfer |
| E-202 | `TI-401` and `PI-401` | Falling at constant load: condenser needs a colder drum |
| E-202 | `TI-201` minus `TI-200` | Rising: more gas passing E-202 into R-201 |
| E-501 | `LIC-501.OP` at constant `FI-501` | Rising: more recycle demand from upstream |
| E-701 | `FI-701` / `FI-702` and `TIC-701.OP` | Rising at same melt temperature: tube fouling |
| E-701 | `PIC-701.OP` at constant `PIC-701.PV` | Rising: air in-leakage or vacuum system weakening |

**Applying the indicators**
- Trend hourly averages and filter out bad-quality periods and single-sample spikes.
- Before attributing a drift to E-201, E-202, E-501 or E-701, confirm that the tag is not stuck. A stuck tag shows no noise at all.

### 4.4 Isolation and safety precautions

**Hazards**
- **Ammonia.** Toxic.
- **Carbamate solution.** Corrosive. It solidifies on cooling and can block vents and drains, trapping pressure.
- **HP sections.** E-201 and E-202 operate at about 140 bar.
- **Steam sides.** E-201 operates at 20 bar a and D-401 at about 4.5 bar a.
- **E-701.** Holds hot melt and runs under vacuum.

**Isolation before opening**
1. Do not rely on control valves (FV-301, PV-401, LV-301, FV-502, TV-701, PV-701) for isolation. Apply positive isolation (spades or double block and bleed) on every process, steam, condensate and utility connection, including the CO2 and NH3 feeds and the D-401 connections for E-202.
2. Depressurise to atmospheric.
3. Drain and flush the process side with steam condensate while it is still warm. This keeps carbamate and urea in solution.
4. Confirm that the drains run clear and that no pressure is trapped behind solid deposits.
5. Before vessel entry, ventilate and gas-test for NH3 and oxygen.
6. Apply confined-space entry rules, and use a heat-stress assessment for hot bundles.
7. Keep the liner leak detection system open to atmosphere during work, so that trapped fluid can escape.
8. Before breaking vacuum on E-701, isolate the vacuum system. Admit air slowly.

**Chemical cleaning**
- Follow the cleaning contractor's procedure.
- Neutralise and test the effluent before disposal.

### 4.5 Acceptance criteria after work

**Tubes and pressure boundary**
- Plugged tubes stay within the OEM limit, and the tube map is updated.
- Plugs are in matching material and are seal-welded where specified.
- Each repaired pressure boundary passes the pressure test required by the design code. On E-201 and E-202 this includes leak testing of the liner through the leak detection system.
- No leakage at seal rings, gaskets or manways at operating pressure, checked during start-up.

**Distributors (E-201)**
- Distributors are clean, correctly sized and correctly seated.

**Vacuum tightness (E-701)**
- E-701 holds vacuum in a vacuum-hold test with steam and feed isolated.

**Performance after return to stable operation**
Compare the indicators in 4.3 with the commissioning values:

| Item | Acceptance check |
|---|---|
| E-201 | `FI-501` / `FI-101` back near the commissioning value |
| E-202 | `PV-401.POS` around 50 %, `TI-401` about 146.0 degC |
| E-701 | `AI-701` at 99.7 wt% with `TIC-701.PV` at 140.0 degC and `PIC-701.PV` near 36.6 mbar a |

## 5. Failure modes and troubleshooting

### 5.1 Fouling (all heat exchangers in this class)

**Mechanism.** Deposits on a heat-transfer surface add resistance and reduce duty.
- **Process side:** salts, corrosion products, carbamate.
- **Steam or water side:** scale.

**Early symptoms on the tags.**
- The outlet temperature drifts away from design, or the controlling valve opens further for the same duty.
- On E-701: `TIC-701.OP` and `FI-701` rise at the same `FI-601`, `TIC-701.PV` and `PIC-701.PV`.
- On E-201 and E-202: see 5.2 and 5.3.

**How to confirm.**
1. Compare the indicators in 4.3 at matched load over several days.
2. Exclude a load change, a steam supply problem and instrument faults.
3. Check water-side chemistry records.

**Typical causes.**
- Poor boiler or cooling water treatment
- Carbamate crystallisation after a trip without flushing
- Corrosion products

**Corrective action.**
- Reduce load to keep the controller within range.
- Plan cleaning at the next opportunity: hydrojetting on the process side, chemical cleaning on the water or steam side.
- Review water treatment.

### 5.2 HP stripper efficiency loss (E-201)

**Mechanism.** E-201 decomposes less carbamate at the same steam flow. The usual reasons are:
- Some tubes receive too much liquid, too little liquid, or none.
- Scale reduces heat transfer.
- CO2 is poorly distributed across the tubes.

More undecomposed carbamate leaves in the E-201 bottoms. As a result:
- The load on E-501 and the carbamate recycle both grow.
- Less NH3 and CO2 reach E-202 with the stripper gas, so D-401 raises less LP steam.

**Early symptoms on the tags.**
- `FI-501` rises.
- `FI-301` rises.
- `LIC-501.OP` rises.
- `FI-401` falls.

All four move while `FI-101` and `FIC-301.PV` are unchanged.

**How to confirm.**
1. Check that `FIC-301.PV` is at setpoint and that `FIC-301.OP` is normal, which rules out a steam shortfall.
2. Check that `FI-101` has not risen, which rules out a load change.
3. Compare the `FI-501` / `FI-101` ratio with its commissioning value.
4. If available, confirm with laboratory analysis of the carbamate content in the E-201 bottoms.

**Typical causes.**
- Liquid distributor (ferrule) fouling or blockage
- Tube-side scaling
- Uneven CO2 distribution
- Damaged or dislodged ferrules

**Corrective action.**
1. Verify the steam supply pressure and the condensate drainage from the E-201 shell. A flooded shell has the same effect as fouling.
2. Hold load steady, and keep LIC-501 and FIC-502 in AUTO so that E-501 can absorb the larger recycle.
3. Increase `FIC-301.SP` only within the operating envelope approved by process engineering.
4. If the efficiency does not recover, plan a shutdown to inspect and clean the E-201 distributors and tubes (see 4.2).

### 5.3 HP carbamate condenser fouling (E-202)

**Mechanism.** Fouling lowers the heat transfer in E-202.
1. To condense the same gas, PIC-201 opens PV-401. This lowers D-401 pressure and temperature and restores the temperature difference.
2. When PV-401 runs out of range, synthesis pressure rises.
3. More gas then passes to R-201 and condenses in the bottom stage, which runs hotter.

**Early symptoms on the tags.**
- `PV-401.POS` rises steadily above its normal value of about 50 %.
- `PI-401` falls below 3.49 barg.
- `TI-401` falls below 146.0 degC.
- Later stage: `PIC-201.PV` rises above setpoint and `TI-201` rises.

**How to confirm.**
1. Check that the load (`FI-101`, `FIC-102.PV`, `FI-501`) is unchanged.
2. Check that `PIC-201.MODE` is AUTO.
3. Rule out a D-401 level or circulation problem.
4. Rule out inerts accumulation. Check that the HP inert vent is open and flowing.
5. A slow drift over weeks indicates fouling. A fast change indicates inerts, a valve fault or a load change.

**Typical causes.**
- Shell-side scaling from boiler water quality
- Tube-side deposits
- Inerts blanketing the condensing surface

**Corrective action.**
1. Correct the inerts venting.
2. Increase D-401 blowdown and correct the boiler water treatment.
3. If PV-401 approaches full open, reduce plant load so that PIC-201 regains control margin.
4. Watch `TI-201` and keep it within its alarm limits.
5. Plan cleaning: chemical cleaning on the steam side, hydrojetting on the process side.

### 5.4 High biuret in urea melt (E-701)

**Mechanism.** Urea forms biuret in hot melt. The amount grows with the residence time in E-701 and roughly doubles for every 10 K. A hotter evaporator or a longer holdup pushes biuret above specification.

**Early symptoms on the tags.**
- `TIC-701.PV` above 140.0 degC, or a `TIC-701.SP` raised above it.
- `AI-701` above its normal value of 99.7 wt%, meaning the melt is drier than usual.
- Later: `AI-702` rises above about 0.80 wt%.

The lab result lags the process by at least 1.5 hours.

**How to confirm.**
1. Compare `TIC-701.PV` with `TIC-701.SP`.
2. If `FI-701` remains significant while `TIC-701.OP` is low or the loop is in MAN at a low output, suspect a passing TV-701.
3. Check `FI-702` and `FI-601`. Low throughput means a longer residence time.
4. Request a confirmation sample.

**Typical causes.**
- Melt temperature setpoint too high
- Low throughput
- TV-701 passing

**Corrective action.**
1. Return `TIC-701.SP` towards 140.0 degC.
2. Restore throughput, or minimise holdup in E-701 at low load.
3. Repair a passing TV-701.
4. Do not lower the melt temperature to near the urea melting point. Watch `AI-701` while lowering temperature.

### 5.5 Evaporator vacuum loss (E-701)

**Mechanism.** Air leakage or a vacuum system problem raises the E-701 pressure.
1. PV-701 opens to hold the pressure.
2. Once PV-701 cannot hold it, the pressure rises.
3. The melt then retains more water and its concentration falls.

**Early symptoms on the tags.**
- `PIC-701.OP` trends upward.
- Then `PIC-701.PV` rises above 36.6 mbar a.
- Then `AI-701` falls below 99.7 wt%.

**How to confirm.**
1. Check the vacuum system: ejector motive steam pressure and vacuum condenser cooling water flow and temperature.
2. Do a leak search on E-701 flanges, manways and instrument connections, using an ultrasonic detector or a vacuum-hold test at shutdown.

**Typical causes.**
- Air in-leakage
- Ejector steam problem (low pressure, worn nozzle)
- Vacuum condenser cooling water shortfall

**Corrective action.**
1. Restore the ejector steam or the cooling water.
2. Seal any leaks found.
3. If the melt concentration falls, reduce the evaporator load. Raise `TIC-701.SP` only with process engineering approval, because the higher temperature increases biuret (see 5.4).

### 5.6 Tube leak (E-201, E-202, E-701)

**Mechanism.** Corrosion, erosion or fatigue perforates a tube or a tube-to-tubesheet joint.

**Symptoms by item.**
- **E-202:** process leaks into the boiler water. Look for ammonia or conductivity in the D-401 blowdown and for unusual LP steam quality.
- **E-201:** HP process leaks into the shell side and contaminates the HP steam condensate. Look for ammonia in the steam condensate.
- **E-701:** solution or melt in the steam condensate. With vacuum on the tube side, a leak can also draw steam into E-701.

**How to confirm.**
- Use laboratory analysis of condensate or blowdown.
- At shutdown, pressure-test the shell side and identify the leaking tubes.

**Corrective action.**
- Assess whether the leak rate allows continued operation.
- Plug the leaking tubes at shutdown.
- Investigate the root cause with eddy current testing of the neighbouring tubes.

### 5.7 Liner leak and HP corrosion (E-201, E-202)

**Mechanism.** Carbamate corrosion of the HP surfaces is accelerated by too little passivation oxygen or by operating out of design. It can penetrate the liner, exposing the carbon-steel pressure shell to carbamate.

**Symptoms.**
- The liner leak detection alarm, or ammonia detected at a leak detection point.

**Corrective action.**
- Treat the leak as urgent and follow the leak detection response procedure.
- Repair at shutdown.
- Review passivation and operating history.

### 5.8 Carbamate crystallisation in E-501

**Mechanism.** Too little process water, or too low a condenser temperature, lets carbamate crystallise. This blocks the tubes and reduces the flow to T-501.

**Symptoms.**
- `FIC-502.PV` below setpoint, or `FIC-502.OP` saturated.
- `LIC-501.PV` falling.
- LP section pressure rising.

**Corrective action.**
1. Restore the process water.
2. Increase the cold-side temperature where possible.
3. Flush with hot condensate.

### 5.9 Instrument and data faults

Some apparent equipment problems are instrument or data faults:
- **Stuck readings:** a tag shows an unchanging value with good quality.
- **Node outages:** all NODE-A or all NODE-B tags go bad together.
- **Spikes:** single-sample spikes.

Before acting on an apparent fault in E-201, E-202, E-501 or E-701, cross-check related tags. For example, check `TI-401` against `PI-401`, and `AI-701` against `TIC-701.PV` and `PIC-701.PV`. Have suspect transmitters checked by instrument maintenance.

### 5.10 Troubleshooting table

| Symptom | Possible causes | Checks |
|---|---|---|
| `FI-501` and `FI-301` up, `FI-401` down, same `FI-101` | E-201 efficiency loss: distributor fouling, scaling, CO2 maldistribution | `FIC-301.PV` at setpoint, steam supply, shell condensate drainage, `FI-501` / `FI-101` trend |
| `FI-501` up together with `FI-101` up | Load increase (normal) | `FI-101`, `FIC-102.PV` |
| `FIC-301.PV` below setpoint, `FIC-301.OP` high | HP steam supply low, FV-301 fault | Steam header pressure, valve stroke |
| `PV-401.POS` rising, `PI-401` and `TI-401` falling | E-202 fouling, inerts, drum circulation | Inert vent, load, D-401 level, boiler water chemistry |
| `PIC-201.PV` above setpoint, `TI-201` rising | PV-401 at limit (E-202 fouling), PIC-201 in MAN | `PV-401.POS`, `PIC-201.MODE`, `PIC-201.OP` |
| Ammonia in D-401 blowdown | E-202 tube leak | Lab analysis, LP steam quality |
| Liner leak detection alarm | Liner penetration on E-201 or E-202 | Leak detection point analysis |
| `LIC-301.PV` low or unstable | LV-301 fault, level transmitter fault | `LIC-301.OP` vs `FI-301`, transmitter check |
| `FIC-502.PV` low, LP pressure rising | Process water supply, FV-502 fault, E-501 crystallisation | `FIC-502.OP`, water supply, flush |
| `AI-702` high, `TIC-701.PV` high, `AI-701` high | Melt temperature setpoint high, low throughput, TV-701 passing | `TIC-701.SP`, `FI-702`, `FI-701` vs `TIC-701.OP` |
| `PIC-701.PV` up, `PIC-701.OP` up, `AI-701` down | Air in-leakage, ejector steam, cooling water | Ejector steam pressure, cooling water, leak search |
| `FI-701` / `FI-702` rising, `TIC-701.OP` high | E-701 fouling | Melt temperature and pressure at design, load matched |
| Flat-line value with good quality | Stuck transmitter or analyzer | Compare with related tags, field check |
| All tags on one node bad at the same time | DCS node communication outage | System diagnostics, not a process event |

## 6. Spare parts and consumables

Hold the following critical spares for the heat exchangers in this class. Material grades and dimensions must match the equipment data sheets and the OEM spare parts lists.

**Tube bundle spares (E-201, E-202, E-501, E-701)**
- Tube plugs in matching material, with the tools and welding consumables for seal-welding on E-201 and E-202.

**E-201 distributor spares**
- Liquid distributors (ferrules) and their gaskets.
- Spare CO2 distributor parts.

**Seals and gaskets**
- HP channel cover seal rings and bolting for E-201 and E-202.
- Manway and nozzle gaskets for E-501 and E-701.

**Liner and leak detection (E-201, E-202)**
- Leak detection system spares: connection fittings and test equipment.
- Liner repair welding consumables qualified for the liner material.

**E-701 spares**
- Demister pad, or demister segments.
- Vacuum-rated gaskets and sealing compounds.

**Instrument spares**
- Spare level transmitter internals for LIC-301 (E-201).
- Pressure transmitter for PIC-201 (E-202).
- Temperature elements and thermowells for TI-200 and TI-201 to TI-203 (E-202 outlet and R-201).
- Temperature element for TIC-701 (E-701).
- Sample-system spares for the AI-701 analyzer (E-701).

**Steam and condensate side**
- Steam trap internals and drain valve trims for the E-201, E-501 and E-701 shell sides.

**Consumables**
- Chemical cleaning agents for the steam and water sides.
- Neutralising chemicals.
- Eddy current testing probes sized for each bundle.
- Dye penetrant kits.
- Portable ammonia gas detection equipment for maintenance work.
