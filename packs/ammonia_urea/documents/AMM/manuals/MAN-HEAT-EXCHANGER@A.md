# Heat exchanger operation and maintenance manual, Ammonia synthesis plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| MAN-HEAT-EXCHANGER | A | 2024-03-15 | Demo Fertilizers, Technical Department | OEM documentation, reviewed by Reliability Engineering |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| A | 2024-03-15 | First issue |

## 1. Scope and description

This manual covers the four heat exchangers in the ammonia synthesis loop (plant code AMM) that take heat out of the converter effluent and cool it so the ammonia product condenses. They belong to equipment class heat_exchanger (ISO 14224 class HE).

| Item | Service | Criticality | Hot side | Cold side |
|---|---|---|---|---|
| H-502 | Feed/effluent preheater | Medium | Converter R-501 effluent | Converter feed to bed 1 |
| H-501 | Steam generator | High | Effluent from H-502 | Boiler water, raising LP steam at about 144 degC |
| E-503 | Interchanger | Medium | Effluent from H-501 | Recycle gas from K-402 (becomes converter feed) |
| H-583 | Water cooler | Medium | Effluent from E-503 | Cooling water |

The effluent passes through them in this order: R-501 → H-502 → H-501 → E-503 → H-583 → V-502. On the cold side, recycle gas from K-402 is heated in E-503. It then splits into quench gas to the three catalyst beds and main feed. The main feed is heated further in H-502 before it enters bed 1.

### 1.1 H-502 Feed/effluent preheater

H-502 heats the part of the converter feed that is not used as quench. By design that is about half of the 40,574 kmol/h converter feed, because the quench split to beds 1 to 3 is 0.230, 0.139 and 0.127. H-502 is heated by the hottest converter effluent, which leaves R-501 at about 450 degC. Both sides run at full loop pressure and contain hydrogen, nitrogen and ammonia at high temperature.

- **Construction:** H-502 is typically a high-pressure shell-and-tube exchanger with forged closures. It is built from materials selected against high-temperature hydrogen attack and nitriding.
- **Role in converter stability:** H-502 feeds reaction heat back to the converter inlet. This positive feedback lets R-501 sustain itself, so the condition of H-502 directly affects converter stability.

### 1.2 H-501 Steam generator

H-501 recovers reaction heat by raising LP steam at about 144 degC. It cools the effluent from the H-502 hot outlet down to about 300 degC.

- **Construction:** H-501 is a high-pressure exchanger. The synthesis gas is on one side at loop pressure, and boiler water and steam are on the other side at low pressure. The boiler water side is normally connected to a steam drum.
- **Leak direction:** Because the gas side is at much higher pressure, a tube or tube-sheet leak sends synthesis gas into the boiler water and steam system.
- **Criticality:** H-501 is rated high criticality. It carries the largest share of heat recovery, and its failure affects both the loop and the site steam balance.

### 1.3 E-503 Interchanger

E-503 is a gas/gas exchanger. It heats the recycle gas from K-402 to converter feed temperature, using effluent from H-501.

- **Pressure difference:** Both sides are at loop pressure. They differ only by the recycle compressor pressure rise, which is 8.7 bar by design, with the cold (recycle) side higher.
- **Leak effect:** An internal leak in E-503 therefore sends unreacted feed gas into the effluent, bypassing the converter.

### 1.4 H-583 Water cooler

H-583 cools the loop gas from the E-503 hot outlet to near cooling-water temperature. This condenses most of the ammonia upstream of the separator V-502.

- **Construction:** H-583 is a shell-and-tube exchanger with a removable **tube bundle**. Cooling water is on the tube side, which allows mechanical cleaning. High-pressure loop gas is on the shell side.
- **Design cooling water:** 700 t/h at 15.0 degC nominal supply.
- **Duty:** The H-583 duty includes the latent heat of the condensing ammonia.
- **Leak direction:** A tube leak sends gas and ammonia into the cooling-water system.

## 2. Instrumentation and protection

### 2.1 Tags on the heat exchangers

| Tag | Item | Measures | Normal value (commissioning baseline) |
|---|---|---|---|
| `TI-301` | H-502 | Cold outlet temperature (bed 1 feed before quench) | 355.7 degC (334.8 to 383.7) |
| `TI-401` | H-502 | Hot outlet temperature | 398.4 degC (392.7 to 406.1) |
| `TI-402` | H-501 | Gas outlet temperature | 299.1 degC (296.0 to 303.8) |
| `FI-401` | H-501 | LP steam generated | 61.9 t/h (60.9 to 62.9) |
| `TI-403` | E-503 | Hot outlet temperature | 114.4 degC (112.9 to 116.5) |
| `TI-404` | H-583 | Gas outlet temperature | 27.2 degC (26.2 to 28.9) |
| `TI-405` | H-583 | Cooling water supply temperature | 14.1 degC (13.1 to 15.8) |
| `TI-406` | H-583 | Cooling water return temperature | 81.4 degC (80.1 to 82.8) |

The wide normal band on `TI-301` is expected. Its value moves with the position of the bed 1 quench valve TV-301, because TV-301 sets how much gas passes through H-502.

### 2.2 Related tags used to assess the heat exchangers

| Tag | Use for heat exchanger monitoring | Normal value |
|---|---|---|
| `TI-332` | Converter outlet = H-502 hot inlet | 451.6 degC (448.7 to 454.8) |
| `TI-300` | Converter feed (quench gas) = E-503 cold outlet, H-502 cold inlet | 234.1 degC (232.1 to 237.3) |
| `TV-301.POS` | Bed 1 quench valve position; shows the H-502 preheat margin | 62.7 % (42.7 to 78.7) |
| `TI-501` | Separator V-502 temperature; shows the H-583 cooling result | 40.6 degC (39.5 to 42.2) |
| `AI-503` | Loop gas NH3 | 13.4 mol% (13.2 to 13.8) |
| `PI-501` | Separator V-502 pressure | 198.2 barg (193.6 to 204.6) |
| `FI-201` | Converter feed flow (load reference) | 412.0 t/h (401.6 to 421.3) |

### 2.3 Reference temperature differences

The differences below are worked out from the baseline medians. Trend them, not the single temperatures. They are references for condition monitoring and are not control setpoints.

| Item | Difference | Reference value |
|---|---|---|
| H-502 | Hot-end difference `TI-332` − `TI-301` | 95.9 K |
| H-502 | Cold-end difference `TI-401` − `TI-300` | 164.3 K |
| H-501 | Gas cooling `TI-401` − `TI-402` | 99.3 K |
| E-503 | Hot-end difference `TI-402` − `TI-300` | 65.0 K |
| E-503 | Gas cooling `TI-402` − `TI-403` | 184.7 K |
| H-583 | Approach `TI-404` − `TI-405` | 13.1 K |
| H-583 | Cooling-water range `TI-406` − `TI-405` | 67.3 K |

### 2.4 Alarms and trips

The reference does not give any alarm or trip limits for these tags. Set them from the plant alarm database. The alarms typical for this service are:

- **H-502:** high and low alarm on `TI-301`, and a high alarm on `TI-401`. A falling `TI-301` while `TV-301.POS` is near closed means R-501 is losing its preheat margin.
- **H-501:** low alarm on `FI-401` and high alarm on `TI-402`. The steam drum on the water side normally has low and low-low level protection, high-pressure relief and a boiler-water quality monitor. These are part of the LP steam system, not of the loop DCS tags listed here.
- **E-503:** high alarm on `TI-403`.
- **H-583:** high alarms on `TI-404`, `TI-405` and `TI-406`. A deviation alarm on the approach `TI-404` − `TI-405` is good practice.
- **Loop protection:** the loop high-pressure protection works through `PI-501`/`PI-201` and the loop relief system. The heat exchangers are protected as part of the loop and have no individual trips.

### 2.5 Instrument data quality

Before acting on a reading, check that the tag is healthy:

- **DCS node outage:** `TI-301` is on DCS node NODE-A, and `TI-401` to `TI-406` and `FI-401` are on NODE-B. During a node outage all tags on that node show bad quality.
- **Stuck reading:** a stuck reading repeats its last value with good quality. Compare it against neighbouring tags. A real heat exchanger change moves temperatures upstream and downstream together.
- **Single-sample spike:** a spike on one tag that returns at the next sample is not a process event.

## 3. Normal operation

### 3.1 H-502 Feed/effluent preheater

**What to watch:** `TI-301` (355.7 degC baseline), `TI-401` (398.4 degC), the hot-end difference against `TI-332`, and `TV-301.POS`.

**How H-502 interacts with the loop:**

- **Bed 1 inlet control:** TIC-301 holds the bed 1 inlet at 306.0 degC by mixing quench gas through TV-301 with the hot gas from H-502.
- **Quench and preheat coupling:** opening TV-301 lowers the bed inlet temperature and also sends less gas through H-502. The quench valve position therefore reflects the preheat available.
- **Reading TV-301 position:** a TV-301 position that trends towards closed over time, at constant load and inlet conditions, means H-502 is delivering less heat.
- **Stability risk:** the H-502 loop is positive feedback. If bed inlet temperatures are not under control, a fall in inlet temperature, pressure or catalyst activity can drive R-501 into oscillation or extinction. Keep TIC-301, TIC-302 and TIC-303 in AUTO whenever H-502 is hot.
- **Inverse response:** a rise in bed inlet temperature first lowers the converter outlet temperature, then raises it. Temperature waves cross all three beds in about six minutes. Do not chase `TI-301` or `TI-401` with manual quench moves faster than this.

**Start-up and shutdown:**

- Heat and cool H-502 at the rates allowed by the OEM for the high-pressure closures and tube sheet.
- Avoid step changes in the bypass and quench split while H-502 is hot.
- After a trip, the hot side of H-502 cools more slowly than the converter feed side. Watch for large differences across the tube sheet during restart.

### 3.2 H-501 Steam generator

**What to watch:** `FI-401` (61.9 t/h), `TI-402` (299.1 degC) and the gas cooling across H-501 (`TI-401` − `TI-402`).

**How H-501 interacts with the loop:**

- `FI-401` moves with converter duty. A rise usually means more conversion or a hotter `TI-401`. A fall at constant `TI-401` points to H-501 fouling or a steam-side problem.
- A hotter `TI-402` passes heat on to E-503 and raises the load on H-583.

**Start-up:**

- Establish boiler feed water and the normal drum level before hot gas reaches H-501.
- Vent the steam side.
- Never let hot gas flow through H-501 with the water side drained or at low level. Dry-out and the following re-flooding can crack tubes and tube-to-tubesheet joints.

**Shutdown:**

- Keep boiler water level until the gas side has cooled.
- Keep boiler water chemistry under control during lay-up.

### 3.3 E-503 Interchanger

**What to watch:** `TI-403` (114.4 degC), `TI-300` (234.1 degC) and the hot-end difference `TI-402` − `TI-300`.

**How E-503 interacts with the loop:**

- E-503 sets the converter feed (quench gas) temperature.
- A colder `TI-300` makes each quench more effective. TIC-301, TIC-302 and TIC-303 respond by closing TV-301, TV-302 and TV-303, which sends more gas through H-502.
- A warmer `TI-403` adds load to H-583.

**Start-up and shutdown:** E-503 has no utility side. During start-up and shutdown it follows the loop heating and cooling rates in the unit SOP.

### 3.4 H-583 Water cooler

**What to watch:** `TI-404` (27.2 degC), `TI-405` (14.1 degC), `TI-406` (81.4 degC), the approach of about 13 K and the cooling-water range of about 67 K. Watch `TI-501`, `AI-503` and `PI-501` as the downstream result.

**How H-583 interacts with the loop:**

- The NH3 left in the separator vapour rises with separator temperature.
- A warmer H-583 outlet therefore recycles more NH3 to R-501, which lowers conversion. At a given makeup rate the loop pressure then rises.
- Each degree on `TI-404` shows up on `TI-501`, `AI-503` and `PI-501`.

**Seasonal effects:** a seasonal rise in `TI-405` raises `TI-404` with an unchanged approach. This is not a heat exchanger fault.

**Start-up:**

- Establish cooling-water flow through H-583 and vent the tube side before hot gas enters.

**Shutdown:**

- Keep cooling water flowing until the gas side has cooled.
- After that, either keep a circulation through H-583 or drain and lay it up as specified in the cooling-water treatment programme.
- Stagnant cooling water at elevated temperature promotes scaling, deposition and biological growth.

## 4. Maintenance

### 4.1 Preventive maintenance intervals

| Task | Interval |
|---|---|
| Duty and approach temperature trend review | Weekly |
| Cooling water quality and treatment check | Weekly |
| Tube bundle cleaning (water side) | 2 years or when duty falls below 85 % of design |
| Eddy-current tube inspection | 4 years, at turnaround |

### 4.2 Isolation and safety precautions

These precautions apply to work on H-502, H-501, E-503 and H-583.

**Hazards:**

- **Process side:** the process side contains hydrogen at about 200 bar and ammonia, which is flammable and toxic.
- **Hot metal:** metal temperatures in H-502 reach about 450 degC.
- **Pyrophoric dust:** reduced catalyst fines carried from R-501 into H-502 and H-501 can be pyrophoric. Keep opened equipment under nitrogen, or wet the fines, until they are passivated or removed.

**Process-side isolation:**

1. Depressurise the loop section per the unit SOP.
2. Purge with nitrogen until the gas tests confirm the absence of hydrogen and ammonia.
3. Apply positive isolation with blinds or spades. Valve isolation alone is not enough on high-pressure hydrogen service.
4. Gas-test again before breaking any joint and during the work.

**Utility-side isolation:**

- **H-501 steam side:** isolate and depressurise the steam and boiler water side, then drain it.
- **H-583 cooling-water side:** isolate the cooling-water side and drain it, then vent it to atmosphere. Treat cooling-water deposits and drained water as potentially biologically contaminated. Use respiratory protection when hydro-jetting.

**Leaks during shutdown:**

- When the loop is depressurised, the pressure difference across a leaking H-501 or H-583 tube reverses. Water can then enter the loop side.
- Before re-pressurising, drain and dry the gas side of any exchanger suspected of a tube leak.
- Water and oxygenates poison the R-501 catalyst, with bed 1 affected most.

**Hot bolting and bolt load:**

- Tighten high-pressure closures only to the OEM procedure, with controlled bolt tensioning.

### 4.3 Inspection methods

| Item | Method | What it finds |
|---|---|---|
| H-502, H-501 (hot section) | Advanced ultrasonic testing (e.g. phased array, TOFD) of shell, nozzles and tube sheet welds; metallography/replicas; hardness | High-temperature hydrogen attack, nitriding, creep, weld cracking |
| H-502, H-501 | Tube-side eddy current or IRIS, tube-to-tubesheet joint visual and dye penetrant | Wall loss, cracking, joint leaks |
| H-501 water side | Visual and borescope, deposit sampling and analysis | Scale, under-deposit corrosion, dry-out damage |
| E-503 | Tube testing as for H-502, gas-side visual | Internal leaks, deposits of catalyst dust |
| H-583 tube bundle | Visual of tube ends and channel, eddy current of tubes, deposit weighing and analysis | Scaling, biofouling, pitting, MIC, erosion at tube inlets |
| H-583 | Inspection of channel coating and sacrificial anodes where fitted | Coating breakdown, anode consumption |
| All | Leak test of the high-pressure side (hydrostatic or gas test with tracer, per the OEM) | Through-wall and joint leaks |

Record deposit thickness and composition on H-583 each time it is opened. The composition (carbonate scale, silica, iron oxide, biological slime) decides the chemical treatment and the cleaning method.

### 4.4 Condition monitoring in operation

**H-502:** trend the hot-end difference `TI-332` − `TI-301` and the position of `TV-301.POS` at comparable load (`FI-201`).

**H-501:**
- Trend `FI-401` against `TI-401` − `TI-402`.
- Monitor boiler water and steam for ammonia, conductivity and dissolved gas. A rise in ammonia in the H-501 blowdown is the earliest sign of a tube leak.

**E-503:** trend `TI-402` − `TI-300` and `TI-403`.

**H-583:**
- Trend the approach `TI-404` − `TI-405` and the range `TI-406` − `TI-405` daily.
- Sample the cooling-water return for ammonia to detect tube leaks.
- Check the cooling-water treatment records for scaling index, biocide dosing and microbiological counts.

**General:**
- Compare trends only at similar load. Use `FI-201` and the makeup flow `FIC-101.PV` as the load reference.
- Allow for the slow wave through R-501. Use hourly averages, not single readings.

### 4.5 Acceptance criteria after work

1. **Leak test:** the high-pressure side passes the leak test to the OEM procedure with no pressure decay and no tracer detected.
2. **Tube plugging:** tube plugs are recorded per exchanger. The cumulative plugged fraction stays within the OEM limit for each of H-502, H-501, E-503 and H-583.
3. **H-583 cleaning:** after cleaning, the H-583 tube bundle shows bare metal or the specified coating, with no residual deposit in the tubes.
4. **H-583 on return to service:** at baseline load and with `TI-405` near its baseline, `TI-404` returns to its normal band (26.2 to 28.9 degC). The approach returns to about 13 K, and `TI-406` returns to its normal band (80.1 to 82.8 degC).
5. **H-501 on return to service:** `FI-401` returns to its normal band (60.9 to 62.9 t/h) at baseline load. `TI-402` is within 296.0 to 303.8 degC. Boiler water ammonia shows no rising trend.
6. **H-502 and E-503 on return to service:** `TI-301`, `TI-401`, `TI-403` and `TI-300` return to their normal bands. `TV-301.POS` returns within 42.7 to 78.7 % with TIC-301 in AUTO.
7. **Instruments:** temperature elements removed during the work are refitted with the correct thermowell insertion and checked against a neighbouring tag.

## 5. Failure modes and troubleshooting

### 5.1 Fouling (generic)

**Mechanism:** deposits on a heat-transfer surface add thermal resistance and reduce the duty of H-502, H-501, E-503 or H-583. The synthesis gas side is normally clean. Gas-side deposits are mainly catalyst dust and iron oxide carried from R-501, which collect in H-502 and H-501. Water-side deposits in H-501 come from poor boiler water treatment. Water-side deposits in H-583 come from scaling and biological growth.

**Early symptoms by item:**

| Item fouled | Tag signature |
|---|---|
| H-502 | `TI-301` down, `TI-401` up, hot-end difference up; TIC-301 closes TV-301 so `TV-301.POS` trends towards closed; `FI-401` may rise as more heat reaches H-501 |
| H-501 | `FI-401` down at constant `TI-401`, `TI-402` up; then `TI-403` up and `TI-406` up as heat moves downstream |
| E-503 | `TI-300` down, `TI-403` up; quench valve positions `TV-301.POS`, `TV-302.POS`, `TV-303.POS` trend lower; `TI-406` up |
| H-583 | See 5.2 |

**How to confirm fouling:**
1. Confirm that the temperature differences in section 2.3 have moved together over days to weeks, at comparable load.
2. Fouling develops slowly. A step change points to an instrument fault, a bypass or a leak.
3. Rule out a sensor fault by checking the neighbouring temperatures.

**Typical causes:**
- Catalyst fines after a catalyst change or a pressure upset.
- Poor boiler water treatment in H-501.
- Cooling-water problems in H-583 (see 5.2).

**Corrective action:**
- **H-502 losing preheat:** if `TV-301.POS` approaches closed, R-501 has lost its preheat control margin. Inform the shift supervisor and process engineer. Plan cleaning at the next shutdown.
- **H-501 water-side fouling:** correct the boiler water chemistry and increase blowdown within the steam system procedure. Plan chemical cleaning.
- **Gas-side deposits:** remove gas-side deposits mechanically during a shutdown, with the precautions for pyrophoric dust in 4.2.

### 5.2 Water cooler fouling (H-583)

**Mechanism:** deposits build up on the cooling-water side of the H-583 tube bundle and reduce its duty. Gas reaches V-502 warmer and less ammonia condenses. More NH3 is recycled to R-501, conversion falls and loop pressure rises at a given makeup rate.

**Early symptoms (tag signature):**

| Tag | Direction | Normal value |
|---|---|---|
| `TI-404` | Up | 27.2 degC |
| `TI-501` | Up | 40.6 degC |
| `AI-503` | Up | 13.4 mol% |
| `PI-501` | Up | 198.2 barg |
| `TI-406` | Down | 81.4 degC |
| `TI-405` | Unchanged | 14.1 degC |

The key feature is `TI-406` falling while `TI-404` rises. The cooling water picks up less heat because the surface is fouled.

**How to confirm H-583 fouling:**
1. Check `TI-405`. If the cooling-water supply is steady, the approach `TI-404` − `TI-405` should rise and the range `TI-406` − `TI-405` should fall.
2. Check `TI-403`. It should be steady, which rules out extra load from upstream.
3. Check the cooling-water flow to H-583 locally. Use the local or header flow indication, or the differential pressure across the H-583 tube side where fitted. A rising differential pressure supports fouling. A low flow with low differential pressure points to a supply problem.
4. Review the cooling-water treatment records for scaling tendency, biocide dosing and microbiological counts.

**Typical causes:**
- Cooling-water scaling, worse at high return temperature.
- Biological growth.
- Low cooling-water velocity, for example from throttled valves, blocked strainers or partially blocked tubes.

**Corrective action:**
1. **Correct the cooling water in service:** restore the full cooling-water flow. Clean the strainers. Correct the treatment by shock biocide dosing and dispersant or antiscalant dosing, as agreed with the water treatment specialist.
2. **Watch the loop pressure:** watch `PI-501` and `PI-201` against their alarm limits. If loop pressure approaches the limit, reduce makeup gas through `FIC-101.SP` by agreement with the shift supervisor, following the unit SOP.
3. **Clean H-583 at shutdown:** isolate H-583 (4.2). Hydro-jet the tubes, then chemically clean them if hard scale remains. Use inhibited acid for carbonate scale, then neutralise and passivate.
4. **Inspect the bundle:** inspect the H-583 tube bundle for pitting and microbiologically influenced corrosion (MIC).
5. **Confirm the result:** confirm the acceptance criteria in 4.5.

### 5.3 Tube or tube-sheet leak

**Mechanism:** tubes or tube-to-tubesheet joints fail through corrosion, cracking (thermal fatigue, stress corrosion), erosion or vibration. The flow through the leak goes from the higher-pressure side to the lower-pressure side.

| Item | Leak direction | Symptoms |
|---|---|---|
| H-501 | Synthesis gas into boiler water/steam | Ammonia and dissolved gas in boiler water and blowdown, high steam-side conductivity, possible `FI-401` disturbance |
| H-583 | Loop gas and ammonia into cooling water | Ammonia in cooling-water return, gas at cooling-water high-point vents, cooling-water pH change, unexplained loss of loop inventory (more makeup needed to hold `PI-501`) |
| E-503 | Recycle gas into effluent (bypasses R-501) | Lower effluent NH3 downstream, `TI-403` down; `FI-502` down at the same `AI-301`, loop pressure up |
| H-502 | Cold feed into hot effluent (bypasses bed 1) | `TI-401` down, `TI-301` erratic; loss of preheat margin as in 5.1 |

**How to confirm:**
- **H-501 and H-583:** take laboratory samples of the utility side for ammonia.
- **E-503 and H-502:** a heat and mass balance around R-501 that does not close (outlet NH3 against product rate) points to an internal leak. Confirm with a shutdown leak test.

**Corrective action:**
- **H-583:** a small leak may be held under watch with cooling-water monitoring if the safety and environmental assessment allows.
- **H-501:** a steam-side ammonia rise needs a planned shutdown and repair.
- **Repair:** plug the tubes to the OEM procedure. Use welded plugs on high-pressure joints where specified.
- **Before restart:** dry the gas side before the loop restarts (see 4.2).

### 5.4 Hydrogen attack and nitriding (H-502, H-501)

**Mechanism:** at the temperatures and hydrogen partial pressures in H-502 and the H-501 inlet, hydrogen can attack steel that is not resistant to it. Ammonia also forms a hard, brittle nitrided layer that can crack. The damage gives no warning on the process tags.

**How to confirm:** use the inspection methods in 4.3 (advanced ultrasonic testing, metallography, hardness).

**Typical causes:**
- Operating above the design temperature.
- A material mix-up.
- Thermal cycling.

**Corrective action:**
- Keep H-502 within its design temperature by holding the bed temperatures in their normal bands (`TI-332` 448.7 to 454.8 degC).
- Assess any defect found under the plant fitness-for-service procedure before the next run.

### 5.5 Steam-side problems on H-501

**Mechanism:** a low drum level, poor circulation or poor water chemistry causes local dry-out. Scale then forms and the tubes overheat. Thermal shock on re-flooding cracks the tubes.

**Symptoms:** `FI-401` falls, `TI-402` rises and the boiler water analysis is off specification.

**Corrective action:**
- Restore the drum level and water chemistry per the steam system procedure.
- If dry-out is suspected, inspect H-501 for overheating and cracking before long-term operation.

### 5.6 Instrument faults on heat exchanger tags

**Mechanism:** the temperature elements on H-502, H-501, E-503 and H-583 can fail in several ways:
- Thermocouple or RTD failure.
- A damaged thermowell.
- Slow calibration drift.
- A reading stuck at its last value with good quality.
- Loss of all tags on a DCS node.

**Symptoms:** one tag moves without matching movement in the related tags. For example, `TI-404` rises but `TI-501`, `AI-503` and `PI-501` stay steady.

**Corrective action:**
- Check the tag against its neighbours and a local indication.
- Have instrument maintenance check the loop.
- Do not change the process to correct an unconfirmed single-tag deviation.

### 5.7 Troubleshooting table

| Symptom | Possible causes | Checks |
|---|---|---|
| `TI-404` up, `TI-406` down, `TI-405` steady | H-583 cooling-water fouling (5.2) | Approach and range trends, H-583 tube-side differential pressure, cooling-water treatment records |
| `TI-404` up, `TI-405` up, approach steady | Warm cooling-water supply | Cooling tower performance, ambient conditions; not an H-583 fault |
| `TI-404` up, `TI-406` up, `TI-405` steady | Low cooling-water flow to H-583, or higher inlet load from E-503 | Local cooling-water flow and strainers; `TI-403` trend |
| `TI-403` up, `TI-300` down | E-503 fouling | `TI-402` − `TI-300` trend, quench valve positions |
| `TI-402` up, `FI-401` down | H-501 fouling (gas or water side), steam-side problem | Boiler water chemistry, drum level, `TI-401` − `TI-402` trend |
| `TI-301` down, `TV-301.POS` trending closed | H-502 fouling or internal leak | `TI-332` − `TI-301` trend, R-501 balance, load via `FI-201` |
| Ammonia in boiler water or blowdown | H-501 tube or tube-sheet leak | Laboratory samples, steam conductivity |
| Ammonia in cooling-water return, gas at cooling-water vents | H-583 tube leak | Cooling-water sampling, vent checks, loop inventory trend |
| `PI-501` up with `TI-501` and `AI-503` up | H-583 fouling, warm cooling water, low cooling-water flow | `TI-404`, `TI-405`, `TI-406` pattern as above |
| `PI-501` up with `TI-404` steady | Not a heat exchanger cause: catalyst activity, H2/N2 ratio, inerts | `AI-301`, `AIC-502.PV`, `AI-501`, `AI-103` |
| One temperature moves, related tags steady | Instrument fault, stuck reading, DCS node outage | Tag quality, neighbouring tags, local indication |

## 6. Spare parts and consumables

| Item | Typical critical spares and consumables |
|---|---|
| H-502, H-501, E-503 | High-pressure closure gaskets and seal rings to OEM specification; closure studs and nuts; tube plugs (welded type for high-pressure tube sheets); thermocouple elements and spare thermowell assemblies for `TI-301`, `TI-401`, `TI-402`, `TI-403` |
| H-501 steam side | Manway and handhole gaskets; drum level gauge glasses and seals; safety valve spares; blowdown valve trim; boiler water treatment chemicals |
| H-583 | Spare tube bundle (long-lead item); channel and shell gaskets; tube plugs; sacrificial anodes and channel coating material where fitted; RTD or thermocouple elements for `TI-404`, `TI-405`, `TI-406` |
| Cooling water (H-583) | Biocide, dispersant and antiscalant; inhibited acid and neutraliser for chemical cleaning; strainer elements |
| General | Nitrogen for purging and blanketing; leak-test tracer gas; bolt tensioning equipment and calibrated torque tools; blinds and spades rated for loop pressure |

Hold the spare tube bundle for H-583 and the high-pressure closure gaskets and bolting for H-502, H-501 and E-503 as insurance spares. Their lead times are long compared with a planned shutdown.
