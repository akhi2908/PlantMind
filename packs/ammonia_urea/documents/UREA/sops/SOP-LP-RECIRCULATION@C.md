# Standard operating procedure: LP recirculation, Urea plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| SOP-LP-RECIRCULATION | C | 2025-08-20 | Demo Fertilizers, Technical Department | Operations, approved by Production Manager |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| C | 2025-08-20 | Periodic review and update |

## 1. Purpose and scope

This procedure covers start-up, normal operation, shutdown and abnormal situations of the LP recirculation unit of the urea plant (plant code UREA). The unit contains:

| Equipment | Description | Control / indication |
|---|---|---|
| E-501 | LP decomposer and carbamate condenser | `FIC-502` process water |
| FV-502 | Process water control valve | Driven by `FIC-502.OP` |
| T-501 | Carbamate tank | `LIC-501` level |
| LV-501 | Carbamate recycle pump (variable speed) | Speed set by `LIC-501.OP`, flow `FI-501` |

**Function.** Stripper bottoms from E-201 HP stripper arrive through LV-301 (`LIC-301`, flow `FI-301`) and are let down to about 4 bar in E-501. At this pressure the carbamate remaining in the stripper bottoms decomposes. The released NH3 and CO2 are condensed with process water (`FIC-502`) into carbamate solution, which collects in T-501. LV-501 pumps the carbamate solution back to the HP section through the HP scrubber to E-202 HP carbamate condenser (`FI-501`). The remaining urea solution, which is urea and water, flows from E-501 to T-601 urea solution tank (`LIC-601`).

**Interfaces.**

- **Upstream.** E-201 HP stripper sets both the flow and the carbamate content of the feed. A larger share of undecomposed carbamate leaving E-201 gives a larger recycle through LV-501.
- **Downstream, HP section.** The carbamate recycle returns NH3, CO2 and water to E-202. Changes in `FI-501` therefore affect synthesis pressure `PIC-201.PV` and reactor N/C `AIC-201.PV`.
- **Downstream, evaporation.** The urea solution goes to T-601 and then to E-701.

## 2. Safety and prerequisites

### 2.1 Hazards specific to the LP recirculation unit

- **Ammonia and carbamate solution.** E-501, T-501 and the LV-501 circuit contain hot ammonium carbamate solution with dissolved NH3 and CO2. Any leak releases toxic NH3 gas and causes chemical burns. Treat every flange, drain and sample point as an NH3 source.
- **High-pressure discharge.** LV-501 discharges into the HP synthesis loop, which runs at about 139 barg (`PIC-201.PV`). The pump discharge piping is at full synthesis pressure. If the discharge non-return valve leaks or fails while LV-501 is stopped, HP liquid and gas can flow back into the pump and T-501. Never open the LV-501 discharge isolation unless the pump is running or the HP side is isolated and depressurised.
- **Carbamate crystallisation.** Concentrated carbamate solution solidifies when it cools or loses water. Solids block lines, instrument tappings, the pump suction and the pump seals. Keep process water flowing and keep tracing in service whenever carbamate is present in E-501, T-501 or the LV-501 lines.
- **Corrosion.** Carbamate is highly corrosive, particularly where it is hot and stagnant or where oxygen is absent. Report any leak, weep or unusual noise at E-501 or LV-501 immediately.
- **Hot surfaces and steam.** E-501, T-501 and the connected lines run hot. Steam tracing and jacketing are in service.

### 2.2 Permits and PPE

- Obtain a work permit for any intrusive work on E-501, T-501, LV-501 or FV-502, including draining, opening of instrument tappings and sampling outside routine sample points.
- Isolation of LV-501 from the HP section requires double block and bleed on the discharge. Verify zero pressure before breaking containment.
- Minimum PPE in the unit is hard hat, safety glasses, flame-retardant coveralls, safety footwear and a personal NH3 detector.
- For sampling, draining or line breaking, add a chemical splash suit, face shield, chemical gloves and a full-face respirator with NH3 cartridge, or breathing air as the permit specifies. A second person must stand by.

### 2.3 Protection that must be healthy before start-up

- LV-501 protective trips and alarms, as listed in the plant interlock register: low suction level, seal system, motor protection and variable speed drive faults.
- LV-501 discharge non-return valve, checked at the last maintenance.
- T-501 level alarms on `LIC-501.PV`.
- Process water low-flow alarm on `FIC-502.PV`.
- Relief devices on E-501 and T-501 in service, with isolations locked open.
- Steam tracing on carbamate lines, the LV-501 suction and the instrument tappings in service.
- DCS NODE-B healthy. All LP recirculation and evaporation tags are on NODE-B and must show good quality.

### 2.4 Conditions in neighbouring units

- **Process water supply.** Process water is available at the FV-502 inlet.
- **T-601 urea solution tank.** T-601 is able to receive urea solution, and `LIC-601.PV` is at or below its setpoint.
- **HP synthesis loop.** The HP synthesis loop is ready to receive carbamate recycle. Start-up of LV-501 into the HP section requires E-202 to be under pressure control (`PIC-201` in AUTO).
- **E-201 HP stripper.** E-201 bottoms level control `LIC-301` is operable, and LV-301 is closed until the LP section is ready.

## 3. Start-up procedure

The LP recirculation unit is lined up and filled before stripper bottoms are let down. Use the following steps in order and do not skip hold points.

### 3.1 Line-up and preparation

1. Confirm that all permits on E-501, T-501, LV-501 and FV-502 are closed and that all blinds are removed according to the blind list.
2. Walk the line-up from LV-301 through E-501 to T-501 and T-601, and from T-501 through LV-501 to the HP scrubber. Confirm that drains and vents are closed and that instrument isolations are open.
3. Confirm that steam tracing on the carbamate lines and the LV-501 suction is in service and warm to the touch along its length.
4. Confirm on the DCS that `FIC-502.PV`, `LIC-501.PV` and `FI-501` show good quality and are not frozen. Watch each for at least one minute and check that it moves with normal noise.

### 3.2 Establish process water to E-501

5. With `FIC-502.MODE` = 0 (MAN), open FV-502 slowly by raising `FIC-502.OP`. Confirm that `FIC-502.PV` rises.
6. Set `FIC-502.SP` to 20.6 t/h and put `FIC-502.MODE` = 1 (AUTO). Confirm that `FIC-502.PV` settles within 20.1 to 21.1 t/h.
7. Confirm that `LIC-501.PV` starts to rise as process water collects in T-501.

**Hold point 1.** Do not proceed until the following conditions are met:

- Process water flow is stable in AUTO.
- `LIC-501.PV` is rising steadily.
- No leaks are found on a field walk of E-501 and T-501.

### 3.3 Start LV-501 carbamate recycle pump

8. Confirm that the following HP section conditions are met:

   - The HP synthesis loop is pressurised.
   - `PIC-201.MODE` = 1 (AUTO).
   - `PIC-201.PV` is close to `PIC-201.SP` (139.0 barg).

   LV-501 must deliver above synthesis pressure.
9. When `LIC-501.PV` reaches about 40 %, start LV-501 at minimum speed with `LIC-501.MODE` = 0 (MAN) and a low `LIC-501.OP`.
10. Open the LV-501 discharge isolation only after the pump is running. Confirm that `FI-501` shows flow and that `LIC-501.PV` stops rising or begins to fall.
11. In the field, check LV-501 for seal leakage, vibration and noise, and check that the discharge non-return valve is not chattering.
12. Set `LIC-501.SP` to 50.0 % and put `LIC-501.MODE` = 1 (AUTO). Confirm that `LIC-501.OP` adjusts the pump speed and that `LIC-501.PV` settles at 50.0 % (49.5 to 50.5 %).

**Hold point 2.** Do not proceed until the following conditions are met:

- LV-501 is running in AUTO with a stable `FI-501`.
- `PIC-201.PV` shows no step disturbance from the recycle.

### 3.4 Admit stripper bottoms

13. Inform the HP synthesis operator that the LP section is ready. LV-301 is opened from `LIC-301` as the HP stripper comes on line.
14. Confirm that `FI-301` shows flow into E-501. As carbamate decomposes and condenses, `LIC-501.PV` rises, `LIC-501.OP` increases and `FI-501` increases.
15. Confirm that urea solution reaches T-601 and that `LIC-601.PV` rises or is held by `LIC-601`.
16. As feed increases, monitor `FI-501`. It should approach 36.3 t/h (34.6 to 38.0 t/h) when `FI-301` is near 156.0 t/h.
17. Monitor `PIC-201.PV` and `AIC-201.PV` while the recycle rises. Ask the HP operator to confirm that both remain within their normal bands. The recycle carries NH3, CO2 and water into E-202.

**Hold point 3.** The unit is considered on line when the following conditions have held for 30 minutes:

- `FIC-502.PV`, `LIC-501.PV` and `FI-501` are all within their normal bands.
- All three loops are in AUTO.

Record the time on the shift log.

## 4. Normal operations checklist

Complete the following table once per shift and record values in the shift log. Check DCS values for good quality and normal movement. A value that has not changed at all over several hours may be a stuck reading.

| Item | Tag | Normal value or range | Action if outside |
|---|---|---|---|
| Process water to E-501 | `FIC-502.PV` | 20.6 t/h (20.1 to 21.1) | Check `FIC-502.MODE`, `FIC-502.SP` and `FIC-502.OP`. If `FIC-502.OP` is high and flow is low, check the process water supply and FV-502 in the field. See 6.3. |
| Process water setpoint | `FIC-502.SP` | 20.6 t/h | Confirm any change with the shift supervisor. |
| Process water loop mode | `FIC-502.MODE` | 1 (AUTO) | Find the reason for MAN, then return the loop to AUTO. |
| Carbamate tank level | `LIC-501.PV` | 50.0 % (49.5 to 50.5) | Check `LIC-501.MODE` and LV-501 speed. If the level is high, check `FI-501` and stripper performance (`FIC-301.PV`). See 6.1 and 6.2. |
| Carbamate tank level setpoint | `LIC-501.SP` | 50.0 % | Confirm any change with the shift supervisor. |
| Carbamate level loop mode | `LIC-501.MODE` | 1 (AUTO) | Find the reason for MAN, then return the loop to AUTO. |
| LV-501 speed demand | `LIC-501.OP` | Steady, with margin to 100 % | If it is close to 100 %, LV-501 is at maximum speed. Inform the shift supervisor. See 6.2. |
| Carbamate recycle flow | `FI-501` | 36.3 t/h (34.6 to 38.0) | If it is low with the level rising, suspect LV-501 or a blockage. See 6.1 and 6.4. If it is high with the level stable, check stripper performance. See 6.2. |
| Stripper bottoms to E-501 (upstream) | `FI-301` | 156.0 t/h (151.9 to 160.5) | Inform the HP synthesis operator. Expect `FI-501` and `LIC-501.PV` to follow. |
| Urea solution tank (downstream) | `LIC-601.PV` | 50.0 % (49.6 to 50.4) | Inform the evaporation operator. |
| LV-501 field check | — | No seal leak, normal noise and vibration, tracing warm | Raise a maintenance notification. If a seal leak releases NH3, see 6.1. |
| E-501 and T-501 field check | — | No leaks, tracing in service, no NH3 smell | Report leaks immediately and evacuate the area if NH3 is detected. |

## 5. Shutdown procedure

### 5.1 Normal shutdown

A normal shutdown of the LP recirculation unit follows the shutdown of the HP synthesis loop. The aim is to recover carbamate to the HP section or to T-501 while flow continues, and then flush with process water so that no concentrated carbamate is left to crystallise.

1. Agree the sequence with the HP synthesis and evaporation operators and the shift supervisor.
2. As the HP synthesis load is reduced, confirm that `FI-301` falls and that `FI-501` falls with it under `LIC-501` in AUTO.
3. Keep `FIC-502` in AUTO at 20.6 t/h throughout. Process water dilutes the carbamate and keeps it in solution.
4. When stripper bottoms flow stops (`FI-301` at zero and LV-301 closed by the HP operator), continue to run LV-501 to the HP section while synthesis pressure is still maintained.
5. Put `LIC-501.MODE` = 0 (MAN) and reduce `LIC-501.SP` to lower T-501 level progressively. Do not run LV-501 below the minimum suction level. Stop LV-501 before the low-level trip.
6. Stop LV-501. Close the discharge isolation immediately. Confirm that `FI-501` reads zero and that there is no reverse flow. If `LIC-501.PV` rises after the pump has stopped, this indicates back-flow from the HP side.
7. Flush E-501, T-501 and the LV-501 suction and discharge lines with process water to displace carbamate solution. Route the flush according to the line-up for the shutdown type.
8. Put `FIC-502.MODE` = 0 (MAN) and close FV-502 by setting `FIC-502.OP` to 0 %. Confirm that `FIC-502.PV` falls to zero.
9. Keep steam tracing in service until the lines are confirmed flushed and drained.
10. For maintenance, isolate LV-501 with double block and bleed on suction and discharge, depressurise and drain to the closed system, and hand over under permit.

### 5.2 Emergency shutdown

Carry out an emergency shutdown of the LP recirculation unit in any of the following cases:

- A major leak or NH3 release in the unit
- A fire
- A trip of the HP synthesis loop
- Loss of LV-501 with no possibility of restart

**Immediate actions:**

1. If a release occurs, raise the alarm, evacuate non-essential personnel upwind, and make the following actions from the control room where possible.
2. If LV-501 has not tripped, stop it. Close the LV-501 discharge isolation to protect the LP side from back-flow from the synthesis loop.
3. Confirm that LV-301 is closed (`FI-301` at zero) so that no further stripper bottoms enter E-501.
4. Keep process water flowing through FV-502 if it is safe to do so, unless the leak is downstream of FV-502 and the water feeds it. Dilution prevents crystallisation in E-501 and T-501.
5. Monitor `LIC-501.PV`. If it rises with LV-501 stopped and feed isolated, suspect back-flow from the HP section and isolate manually.
6. Inform the shift supervisor and the HP synthesis and evaporation operators.

**After the unit is safe:**

7. Keep steam tracing on.
8. Flush the carbamate lines with process water before they cool. If carbamate has been left stagnant, confirm with the shift supervisor that the LV-501 lines are free before any restart.
9. Do not restart LV-501 against the HP section until the cause is identified and the shift supervisor authorises the restart.

## 6. Abnormal situations

### 6.1 LV-501 carbamate recycle pump trip or loss of flow

**What the operator sees:**

- `FI-501` falls to zero or near zero.
- `LIC-501.PV` rises steadily, and `LIC-501.OP` winds up towards 100 %.
- The HP section loses its recycle. `PIC-201.PV` and `AIC-201.PV` may move as the feed to E-202 changes.

**Immediate actions:**

1. Check the LV-501 trip status and drive fault indication on the DCS.
2. Close the LV-501 discharge isolation if back-flow is suspected.
3. Inform the HP synthesis operator so that synthesis load can be reduced. With no recycle, T-501 fills at about the normal recycle rate, roughly 36 t/h.
4. Keep `FIC-502` in AUTO.
5. If the cause is clear and the pump is healthy, restart LV-501 at minimum speed in MAN. Open the discharge, confirm `FI-501`, and return `LIC-501` to AUTO.

**When to escalate:**

- Call the shift supervisor at once if LV-501 cannot be restarted within a few minutes, or if `LIC-501.PV` approaches the high alarm. A plant load reduction or HP shutdown is then required.
- Call maintenance for any seal, vibration or drive fault. Do not restart LV-501 with a seal leak.

### 6.2 High carbamate load: T-501 level and recycle rising

**What the operator sees:**

- `FI-501` rises above 38.0 t/h.
- `LIC-501.OP` climbs.
- `LIC-501.PV` may rise if LV-501 approaches maximum speed.
- `FI-301` may be normal or high.

**Likely causes:**

- Reduced decomposition in E-201 HP stripper, for example `FIC-301.PV` below 67.2 t/h or stripper steam lost.
- Increased plant load.

More undecomposed carbamate in the stripper bottoms means more gas to condense in E-501 and a larger recycle.

**Immediate actions:**

1. Check `FIC-301.PV` against `FIC-301.SP` and `FI-301` against its baseline. Inform the HP synthesis operator.
2. Confirm that `FIC-502.PV` is in its normal band. Do not raise process water to reduce level, because extra water is sent to the synthesis and lowers reactor conversion.
3. Watch `LIC-501.OP` margin. If LV-501 is close to maximum speed and the level keeps rising, the plant load must be reduced.

**When to escalate:** Call the shift supervisor if `FI-501` stays above its band for more than one shift check, or if `LIC-501.OP` stays near 100 %.

### 6.3 Loss or low flow of process water to E-501

**What the operator sees:**

- `FIC-502.PV` is below 20.1 t/h while `FIC-502.OP` rises towards 100 %. Alternatively, `FIC-502.PV` falls to zero.
- After some time, `LIC-501.PV` drifts down because less liquid collects in T-501, and `FI-501` falls.

**Risk:** Without enough water the carbamate solution becomes concentrated. This raises the risk of crystallisation in E-501, T-501 and the LV-501 suction, and leaves NH3 and CO2 uncondensed in E-501.

**Immediate actions:**

1. Check `FIC-502.MODE` and `FIC-502.SP`.
2. In the field, check the FV-502 position against `FIC-502.OP`. Check the process water supply pressure and any strainer.
3. If FV-502 has failed, the field operator may throttle the FV-502 bypass under the shift supervisor's instruction to restore flow near 20.6 t/h, while `FIC-502.PV` is watched.
4. Inform the HP synthesis operator. Recycle composition will change.

**When to escalate:**

- Call the shift supervisor if process water cannot be restored promptly. Load reduction is required to protect E-501 and LV-501 from crystallisation.
- Call maintenance for an FV-502 or supply fault.

### 6.4 Carbamate crystallisation or line blockage

**What the operator sees:**

- `FI-501` falls while `LIC-501.OP` rises, and LV-501 runs at high speed for little flow.
- `LIC-501.PV` rises.
- `LIC-501.PV` or `FI-501` may become erratic or flat if an instrument tapping is blocked.
- In the field, a section of cold tracing, cold piping or LV-501 seal distress may be found.

**Immediate actions:**

1. Check the steam tracing on the LV-501 suction and discharge, the T-501 outlet and the instrument tappings. Restore any failed tracing.
2. Confirm that process water is at its normal flow (see 6.3).
3. Reduce LV-501 speed if the pump is running against a restriction, to protect the seals.

**When to escalate:** Call the shift supervisor and maintenance. Clearing a carbamate blockage by flushing with process water or steam, or by opening a line, requires a permit and full chemical PPE. Plant load reduction is likely.

### 6.5 Instrument or DCS faults on NODE-B

**What the operator sees:**

- **Node outage.** All LP recirculation and evaporation tags show bad quality at the same time. This includes `FIC-502.PV`, `LIC-501.PV`, `FI-501` and `LIC-601.PV`.
- **Stuck reading.** A single tag shows a value that does not change at all while related tags move. For example, `LIC-501.PV` stays flat while `FI-501` and `FI-301` change.
- **Spike.** A single isolated value is far outside the band and returns immediately.

**Immediate actions:**

1. Do not change setpoints or modes in response to a bad-quality value, a frozen value or a single spike.
2. Cross-check against related tags. `FI-301` should be followed by `FI-501`, and `LIC-501.OP` should be consistent with `FI-501`. Send a field operator to check local indication on T-501 and LV-501.
3. For a NODE-B outage, the field operator stays at T-501 and LV-501 until the DCS is restored and confirms that the level is stable.
4. If a stuck transmitter is controlling a loop, put the loop in MAN at its current output. Hold the process steady on field readings.

**When to escalate:**

- Call the shift supervisor and the instrument technician for any NODE-B outage.
- Call them for any stuck or erratic transmitter on `LIC-501.PV`, `FIC-502.PV` or `FI-501`.
