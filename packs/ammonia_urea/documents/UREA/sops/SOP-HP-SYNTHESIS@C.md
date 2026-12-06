# Standard operating procedure: HP synthesis loop, Urea plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| SOP-HP-SYNTHESIS | C | 2025-08-20 | Demo Fertilizers, Technical Department | Operations, approved by Production Manager |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| C | 2025-08-20 | Periodic review and update |

## 1. Purpose and scope

This procedure covers start-up, normal operation, shutdown and the main abnormal situations of the HP synthesis loop of the Urea plant (UREA). The loop runs at about 140 bar. It forms ammonium carbamate, converts part of it to urea in the reactor, strips the reactor effluent with fresh CO2, and condenses the stripper gas with LP steam generation.

The procedure covers this equipment:

| Equipment | Description | Main control / indication |
|---|---|---|
| E-201 | HP stripper | `LIC-301.PV`, `FI-301` |
| FV-301 | HP steam to stripper control valve | FIC-301 |
| LV-301 | Stripper bottoms let-down valve | LIC-301 |
| E-202 | HP carbamate condenser | PIC-201, `TI-200` |
| D-401 | HP condenser LP steam drum | `PI-401`, `TI-401`, `FI-401` |
| PV-401 | Condenser steam drum export valve | PIC-201, `PV-401.POS` |
| R-201 | Urea reactor (bottom, middle and top stages) | AIC-201, `TI-201`, `TI-202`, `TI-203` |

The loop has these boundaries with other units:

- **CO2 compression:** K-101 delivers fresh CO2 (`FI-101`) to the bottom of E-201.
- **NH3 supply:** FV-102 (FIC-102) delivers fresh NH3 to E-202. AIC-201 trims its setpoint.
- **LP recirculation:** LV-301 lets the stripper bottoms down to E-501. Carbamate recycle returns through LV-501 to E-202 via the HP scrubber (`FI-501`).

Operation of K-101, T-100, E-501, T-501 and the evaporation unit is covered by their own procedures. This document refers to them only where they affect the HP synthesis loop.

## 2. Safety and prerequisites

### 2.1 Hazards specific to the HP synthesis loop

- **High pressure.** R-201, E-201, E-202 and the HP piping operate at about 139 barg (`PIC-201.PV`). A leak releases a jet of hot NH3, CO2 and carbamate solution. Never tighten flanges, open drains or vents, or disturb instruments on HP equipment while it is under pressure.
- **Ammonia.** The process fluid contains free NH3 at high pressure and temperature, and NH3 is toxic. Any process leak in the loop is also an NH3 release.
- **Hot process fluid and steam.** Reactor fluid is at about 183 to 188 degC. E-201 is heated with HP steam (FV-301). D-401 raises LP steam at about 146 degC (`TI-401`). Expect hot surfaces and steam leaks around E-201, E-202 and D-401.
- **Carbamate corrosion.** Carbamate solution is highly corrosive to steel. The HP equipment relies on a passive oxide layer, which is maintained by the passivation air carried in the fresh CO2. Do not run the loop with carbamate solution present if passivation air to the CO2 is lost. Inform the shift supervisor at once if that happens.
- **Solidification and crystallization.** Carbamate and concentrated urea solutions solidify when they cool or lose pressure. Lines that are blocked in and cold, such as instrument impulse lines, drains and the let-down line downstream of LV-301, can plug. Steam tracing must be in service.
- **HP gas breakthrough.** If E-201 loses its bottom level, HP gas can pass through LV-301 into the LP section at about 4 bar. This can overpressure E-501. Never run `LIC-301.PV` near empty.
- **Reaction heat.** Carbamate formation is strongly exothermic. A sudden feed of NH3 or CO2 into a loop that is out of balance gives fast temperature and pressure rises in R-201 and E-202.

### 2.2 Permits and PPE

- A work permit is required for any intrusive work on HP equipment. The loop must be depressurized, drained, flushed and isolated, and a positive isolation certificate must be in place.
- Minimum PPE in the HP synthesis area: hard hat, safety glasses with side shields, flame-retardant coveralls, safety shoes, gloves, and an NH3 escape respirator carried at all times.
- Additional PPE for sampling, draining or any work on process connections: chemical goggles and face shield, chemical-resistant gloves and apron. Where an NH3 release is possible, use a full-face respirator with NH3 cartridge or breathing air.
- Do not enter the HP area alone during start-up or upset conditions. Know the location of the nearest safety shower and eyewash, and the wind direction.

### 2.3 Systems that must be healthy before start-up

- The HP synthesis trip and its initiators (CO2 compressor trip, NH3 feed trip, high synthesis pressure, low stripper level) are tested and in service. No bypass may be in place without an approved override permit.
- The HP relief system on R-201, E-202 and E-201 is in service, with no isolations closed.
- D-401 is filled with boiler feedwater to normal level. Its relief valves are in service and the LP steam export header is available.
- Steam tracing is in service on carbamate and urea solution lines and on the impulse lines of `PIC-201.PV` and `LIC-301.PV`.
- All NODE-A tags read good quality. The tags of this unit are on DCS node NODE-A. Confirm that the node is healthy and that no tag is flagged bad before start-up.
- The AIC-201 analyzer is in service and its sample system is warm and flowing.

### 2.4 Conditions in neighbouring units

| Unit | Required condition |
|---|---|
| CO2 compression | K-101 ready to start or running on recycle/vent, `PIC-100.PV` steady, passivation air available |
| NH3 supply | Sufficient inventory in T-100 (`LI-100`), FIC-102 in MAN with FV-102 closed |
| LP recirculation | E-501 ready to receive at about 4 bar, process water FIC-502 available, T-501 at normal level (`LIC-501.PV` about 50 %), carbamate recycle pump LV-501 ready |
| Evaporation | T-601 has room to receive urea solution (`LIC-601.PV` not high) |
| Utilities | HP steam to FV-301 available; LP steam header able to accept the export from D-401 |

## 3. Start-up procedure

This procedure is for start-up from a loop that has been drained and depressurized, or from a cold blocked-in condition. For restart from a hot blocked-in loop, start at step 9 once the shift supervisor confirms that the loop is still hot and pressurized.

1. Confirm that all prerequisites in section 2 are met. Walk the loop with the field operator to check that drains and vents are closed and that the isolations on R-201, E-201 and E-202 are lined up for operation.
2. Set the control modes:
   - `FIC-301.MODE` = 0 (MAN), `FIC-301.OP` = 0 %.
   - `LIC-301.MODE` = 0 (MAN), `LIC-301.OP` = 0 %.
   - `PIC-201.MODE` = 0 (MAN).
   - `AIC-201.MODE` = 0 (MAN), `AIC-201.OP` = 50 %. At 50 % the ratio is the design NH3/CO2.

   Confirm on the DCS that each mode has changed and each output is held.
3. Establish the water side of D-401. Confirm that the drum level is normal. Put `PIC-201.OP` in MAN at a small opening and confirm that `PV-401.POS` follows `PIC-201.OP`.
4. Heat up the loop with steam according to the heat-up programme in the plant start-up manual. Watch `TI-200`, `TI-201`, `TI-202` and `TI-203` rise evenly.
   - **Hold point:** do not admit any NH3 or CO2 until the reactor temperatures are uniform and the shift supervisor has signed off the heat-up.
5. Confirm that LP recirculation is running. E-501 is at about 4 bar. FIC-502 is in AUTO and `FIC-502.PV` follows its setpoint. T-501 level is normal. LV-501 is ready to send carbamate recycle to E-202.
6. Start the carbamate recycle to E-202 under the LP recirculation procedure. Confirm flow on `FI-501`.
7. Admit fresh NH3 to E-202 under the NH3 supply procedure. Open FV-102 in MAN slowly. Confirm that `FIC-102.PV` rises, `PIC-201.PV` begins to rise, and `TI-200` responds.
8. Pressurize the loop. Raise `PIC-201.PV` steadily towards 139.0 barg by feeding NH3 and recycle carbamate, and close `PIC-201.OP` as needed to hold drum pressure. Watch for leaks at every flange as pressure rises. Stop and hold pressure if a leak is found.
   - **Hold point:** with `PIC-201.PV` near 139.0 barg, carry out a leak check of the whole loop before any CO2 is admitted.
9. Start CO2 to E-201 under the CO2 compression procedure, at reduced load. Confirm that `FI-101` rises and that passivation air is in service.
   - Within one or two minutes, `TI-201` must rise above `TI-200` as carbamate forms in the bottom stage of R-201.
   - If `TI-201` does not respond, stop raising CO2 and investigate.
10. Put the fresh NH3 flow on ratio. Put FIC-102 in its cascade mode under the NH3 supply procedure. Confirm that `FIC-102.SP` tracks `FI-101` at the design ratio (`AIC-201.OP` = 50 %) and that `FIC-102.PV` follows `FIC-102.SP`.
11. Open HP steam to E-201. Raise `FIC-301.OP` slowly in MAN and confirm that `FIC-301.PV` rises. When the flow is stable, set `FIC-301.SP` equal to `FIC-301.PV`. Put `FIC-301.MODE` = 1 (AUTO) and confirm that `FIC-301.PV` follows `FIC-301.SP`.
12. Watch the bottom level of E-201. When `LIC-301.PV` rises through about 40 %, open LV-301 in MAN. Confirm flow on `FI-301` and arrival in E-501. Set `LIC-301.SP` = 50.0 %, put `LIC-301.MODE` = 1 (AUTO), and confirm that `LIC-301.PV` settles at the setpoint.
13. Put synthesis pressure in AUTO. When `PIC-201.PV` is steady near 139.0 barg, set `PIC-201.SP` = 139.0 barg and put `PIC-201.MODE` = 1 (AUTO). Confirm that `PIC-201.PV` holds at the setpoint, that `PV-401.POS` follows `PIC-201.OP` and stays within its range, and that LP steam export appears on `FI-401`.
14. Raise load. Increase CO2 feed in steps under the CO2 compression procedure, allowing the reactor to settle between steps. Fresh NH3 follows automatically through the ratio. At each step, check:
    - `PIC-201.PV` returns to its setpoint and `PV-401.POS` is not near fully open.
    - The reactor temperature profile is `TI-201` > `TI-202` > `TI-203`.
    - `LIC-301.PV` holds at 50 %.

    Raise `FIC-301.SP` towards 67.2 t/h as load approaches design.
15. Close the N/C loop.
    - **Hold point:** wait until at least two consecutive analyses of `AIC-201.PV` agree and lie near 2.95 mol/mol. The analyzer has a sample-system delay of about 5 minutes and reports every 5 minutes.

    Then set `AIC-201.SP` = 2.95 mol/mol and put `AIC-201.MODE` = 1 (AUTO). AIC-201 acts slowly. Expect corrections over tens of minutes, not seconds.
16. Confirm steady design operation against the checklist in section 4. Inform the shift supervisor that the HP synthesis loop is on line and record the time in the shift log.

## 4. Normal operations checklist

Complete once per shift. Record the value read and initial each line. Also confirm that FIC-301, LIC-301, PIC-201 and AIC-201 are in AUTO (MODE = 1) and that no NODE-A tag is flagged bad.

| # | Item | Tag | Normal value (range) | Action if outside |
|---|---|---|---|---|
| 1 | Synthesis pressure | `PIC-201.PV` | 139.0 barg (138.7 to 139.3) | Check `PV-401.POS` and the feed flows. See 6.1. |
| 2 | Steam export valve position | `PV-401.POS` | 50.0 % (49.1 to 50.9) | A valve trending towards fully open means condenser capacity is running out. Inform the supervisor. See 6.1. |
| 3 | Reactor inlet (condenser outlet) temperature | `TI-200` | 165.5 degC (165.3 to 165.8) | Compare with `PIC-201.PV`. Condenser outlet temperature rises about 1 K per bar of synthesis pressure. |
| 4 | Steam drum pressure (D-401) | `PI-401` | 3.49 barg (3.47 to 3.51) | Check `PV-401.POS` and the LP steam header. A low drum pressure with high synthesis pressure points to condenser fouling. |
| 5 | Steam drum temperature (D-401) | `TI-401` | 146.0 degC (145.8 to 146.2) | Must match saturation at `PI-401`. If not, suspect the instrument. Raise a maintenance request. |
| 6 | LP steam export (D-401) | `FI-401` | 104.5 t/h (101.7 to 107.3) | A fall at constant load means less condenser duty. Check feeds and `PIC-201.PV`. |
| 7 | Reactor outlet N/C ratio | `AIC-201.PV` | 2.95 mol/mol (2.94 to 2.96) | Check `AIC-201.OP` and `FIC-102.PV` against `FIC-102.SP`. Check for a frozen analyzer value. See 6.2. |
| 8 | Reactor bottom temperature (R-201) | `TI-201` | 187.3 degC (187.1 to 187.6) | High: more uncondensed gas is reaching R-201 (see 6.1). Low: check N/C and feeds. |
| 9 | Reactor middle temperature (R-201) | `TI-202` | 184.5 degC (184.2 to 184.7) | Confirm the profile `TI-201` > `TI-202` > `TI-203`. |
| 10 | Reactor outlet temperature (R-201) | `TI-203` | 183.1 degC (182.8 to 183.3) | A low outlet temperature at normal N/C may mean low conversion. Inform the supervisor. |
| 11 | HP steam to stripper (FV-301) | `FIC-301.PV` | 67.2 t/h (66.0 to 68.4) | Confirm `FIC-301.PV` follows `FIC-301.SP` and that `FIC-301.OP` is not saturated. See 6.3. |
| 12 | Stripper bottom level (E-201) | `LIC-301.PV` | 50.0 % (49.6 to 50.4) | Check `LIC-301.OP` and `FI-301`. See 6.4. |
| 13 | Stripper bottoms to LP section (E-201) | `FI-301` | 156.0 t/h (151.9 to 160.5) | Compare with load (`FI-101`). A high flow at the same load means more undecomposed carbamate. Check `FIC-301.PV` and `FI-501`. |

Also check at each round:

- **Fresh CO2:** `FI-101` about 67.3 t/h (65.9 to 68.7).
- **Fresh NH3:** `FIC-102.PV` about 52.2 t/h (50.9 to 53.5), tracking `FIC-102.SP`.
- **Carbamate recycle:** `FI-501` about 36.3 t/h (34.6 to 38.0).
- **Leaks:** walk the HP area for leaks, steam tracing faults and abnormal noise.

A reading that does not change at all over the shift while related tags move is a stuck instrument, not a steady process. Report it.

## 5. Shutdown procedure

### 5.1 Normal shutdown

Normal shutdown takes the HP synthesis loop to a blocked-in, pressurized and hot condition. If the outage is long, the loop is then drained and flushed under the plant shutdown manual.

1. Agree the shutdown with the shift supervisor and with the CO2 compression, NH3 supply, LP recirculation and evaporation operators.
2. Put `AIC-201.MODE` = 0 (MAN) and hold `AIC-201.OP` at its current value, so the NH3/CO2 ratio stays fixed during the load reduction.
3. Reduce load in steps by reducing CO2 under the CO2 compression procedure. Confirm that `FIC-102.PV` follows `FI-101` down on ratio. At each step, confirm that `PIC-201.PV` holds at 139.0 barg with PIC-201 in AUTO and that `LIC-301.PV` holds at 50 %.
4. Reduce `FIC-301.SP` with load. Do not hold full steam at low load: at low load the stripper decomposes a larger share of the carbamate, and full steam overheats E-201 for no gain.
5. At minimum load, stop the CO2 to E-201 under the CO2 compression procedure. Immediately put FIC-102 in MAN and close FV-102. Confirm that `FIC-102.PV` falls to zero.
6. Put `FIC-301.MODE` = 0 (MAN), set `FIC-301.OP` = 0 % and confirm that `FIC-301.PV` falls to zero.
7. Put `LIC-301.MODE` = 0 (MAN) and close LV-301 (`LIC-301.OP` = 0 %) while E-201 still holds a liquid level. Confirm that `FI-301` falls to zero. This keeps a liquid seal between the HP and LP sections.
8. Stop the carbamate recycle under the LP recirculation procedure. Confirm that `FI-501` falls to zero.
9. Put `PIC-201.MODE` = 0 (MAN). Reduce `PIC-201.OP` to keep D-401 pressure (`PI-401`) near normal, so the loop stays hot.
10. The loop is now blocked in. Record `PIC-201.PV`, `TI-201`, `TI-202` and `TI-203` every hour.
    - **Hold point:** if the shutdown will last longer than the hot blocked-in time allowed in the plant shutdown manual, or if the reactor temperatures fall towards the crystallization limit given there, drain and flush the loop under that manual.

### 5.2 Emergency shutdown

Trip the HP synthesis loop immediately in any of these cases:

- A major leak or NH3 release in the HP area.
- `PIC-201.PV` rising out of control with PV-401 fully open.
- Loss of `LIC-301.PV`, with risk of gas breakthrough to E-501.
- Loss of passivation air.
- Fire.

1. Activate the HP synthesis trip from the DCS or the field push button. This stops CO2 from K-101 and NH3 through FV-102.
2. Confirm on the DCS:
   - `FI-101` and `FIC-102.PV` fall to zero.
   - `FIC-301.PV` falls to zero (FV-301 closed).
   - `FI-301` falls to zero (LV-301 closed).
   - `FI-501` falls to zero.

   If any of these does not happen within a minute, close the valve manually in MAN, or have the field operator close the hand isolation if it is safe to reach.
3. Put PIC-201, LIC-301, FIC-301 and AIC-201 in MAN (MODE = 0) to stop the controllers driving against the trip.
4. For an NH3 release: sound the alarm, evacuate the area upwind, and keep everyone out of the HP area without breathing air. Do not attempt to isolate a leak on live HP equipment.
5. Watch `PIC-201.PV`. If pressure keeps rising after the feeds stop, open PV-401 through `PIC-201.OP` in MAN to condense more gas. If pressure still rises, inform the shift supervisor and follow the plant depressurization instruction.
6. Inform the shift supervisor, the CO2 compression, NH3 supply and LP recirculation operators, and the site emergency team where required. Record the trip time and cause in the shift log.
7. Do not restart until the cause is found and the shift supervisor has authorized restart. For a restart from the hot blocked-in loop, follow section 3 from step 9.

## 6. Abnormal situations

### 6.1 High synthesis pressure, PV-401 running out of range

**What the operator sees**

- `PIC-201.PV` above 139.3 barg and rising.
- `PIC-201.OP` and `PV-401.POS` trending towards fully open.
- `PI-401` and `TI-401` falling below their normal values as the drum is opened up.
- `TI-200` rises with pressure, about 1 K per bar.
- `TI-201` rises above 187.6 degC as more uncondensed CO2 reaches the bottom stage of R-201.

**Likely causes:** fouling of E-202 (lower heat transfer, so the condenser needs a colder drum for the same duty); a rise in feed load (`FI-101`); a high or unbalanced carbamate recycle (`FI-501`); or an LP steam header that cannot accept the export from D-401.

**Immediate actions**

1. Confirm that PIC-201 is in AUTO and that `PV-401.POS` follows `PIC-201.OP`.
2. Check `FI-101`, `FIC-102.PV` and `FI-501` for a recent increase.
3. If `PV-401.POS` reaches fully open and `PIC-201.PV` still rises, reduce plant load through the CO2 compression unit until pressure returns towards 139.0 barg.
4. Check the LP steam header pressure with the utilities operator.

**Escalation:** call the shift supervisor when `PV-401.POS` stays near fully open. If pressure approaches the trip setting, trip the loop under 5.2. Call maintenance if `TI-401` does not match the saturation temperature at `PI-401`, or if PV-401 does not follow its demand.

### 6.2 N/C ratio off target

**What the operator sees**

- `AIC-201.PV` outside 2.94 to 2.96 mol/mol, with `AIC-201.OP` moving away from about 50 %.
- `FIC-102.PV` not matching `FIC-102.SP`.
- The reactor temperatures move. Low N/C lowers conversion and `TI-203` falls.

**Possible causes**

- FV-102 not responding, or NH3 supply problems in T-100.
- A drift in `FI-101`, which sets the NH3 flow through the ratio.
- A stuck analyzer: `AIC-201.PV` holds exactly the same value with good quality while the reactor temperatures and feed flows change.

**Immediate actions**

1. Check that `FIC-102.PV` follows `FIC-102.SP` and that FV-102 position follows `FIC-102.OP`.
2. If the analyzer value is suspect, put `AIC-201.MODE` = 0 (MAN) and set `AIC-201.OP` = 50 % (design ratio). Hold it there and run on ratio control only.
3. Do not make large manual changes to `AIC-201.OP`. The analysis responds only after about 5 to 10 minutes and the reactor takes about 25 minutes to settle.

**Escalation:** call the shift supervisor if `AIC-201.PV` is outside the normal band for more than one hour. Call instrument maintenance if the analyzer is stuck or the sample system has failed, and request a manual laboratory sample of the reactor outlet.

### 6.3 Loss or reduction of HP steam to E-201

**What the operator sees**

- `FIC-301.PV` below 66.0 t/h with `FIC-301.OP` high or fully open.
- Less carbamate is decomposed in E-201, so `FI-301` rises at constant load.
- After some minutes, the LP section shows higher carbamate recycle (`FI-501` above 38.0 t/h) and a rising `LIC-501.PV`.
- Less stripper gas reaches E-202, so `FI-401` falls.

**Immediate actions**

1. Check the HP steam supply pressure with the utilities operator.
2. Confirm that FV-301 position follows `FIC-301.OP`. Have the field operator check the valve.
3. If the steam supply cannot be restored, reduce plant load through the CO2 compression unit to match the steam available. This keeps the LP section and carbamate recycle within their capacity.

**Escalation:** call the shift supervisor at once. Call maintenance if FV-301 does not respond to demand. If HP steam is lost completely, shut down the loop under 5.1. Do not keep feeding CO2 and NH3 to an unheated stripper.

### 6.4 Stripper bottom level upset (E-201)

**What the operator sees**

- `LIC-301.PV` outside 49.6 to 50.4 % and not returning.
- On a low level, `LIC-301.OP` closes but the level still falls. Risk: HP gas breakthrough through LV-301 to E-501, with a rising pressure in E-501 and an erratic `FI-301`.
- On a high level, `LIC-301.OP` opens fully and the level still rises. Risk: liquid carried up into the stripper gas to E-202.

**Immediate actions**

1. Confirm that LIC-301 is in AUTO and that LV-301 follows `LIC-301.OP`. If LV-301 is stuck or the transmitter is suspect, put `LIC-301.MODE` = 0 (MAN) and control the level by hand, using `FI-301` as a guide.
2. On a falling level that LV-301 cannot stop, close LV-301 in MAN.
3. On a rising level, check for plugging or crystallization in the let-down line. Have the field operator check the steam tracing.

**Escalation:** if `LIC-301.PV` cannot be kept above the low trip level, trip the loop under 5.2. Call the shift supervisor for any manual level control lasting more than a few minutes. Call instrument maintenance for a suspect transmitter or valve.

### 6.5 Loss of CO2 feed (K-101 trip or CO2 supply failure)

**What the operator sees**

- `FI-101` falls quickly.
- `FIC-102.SP` follows `FI-101` down through the ratio, and `FIC-102.PV` should follow.
- `PIC-201.PV` falls, PIC-201 closes PV-401, and `PI-401`, `TI-401` and `FI-401` change accordingly.
- `TI-201` falls as less carbamate forms in R-201.

**Immediate actions**

1. Confirm that the HP synthesis trip has acted on a K-101 trip. If it has not, trip the loop manually under 5.2.
2. Confirm that NH3 has stopped: `FIC-102.PV` at zero. Never let NH3 run on into the loop without CO2.
3. Block in the loop as in 5.1, steps 6 to 9, to keep it hot and pressurized.

**Escalation:** inform the shift supervisor and the CO2 compression operator at once. Restart only when K-101 is available and the cause is cleared, following section 3 from step 9.
