# Standard operating procedure: LP recirculation, Urea plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| SOP-LP-RECIRCULATION | C | 2025-08-20 | Demo Fertilizers, Technical Department | Operations, approved by Production Manager |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| C | 2025-08-20 | Periodic review and update |

## 1. Purpose and scope

This procedure covers start-up, normal operation, shutdown and abnormal situations for the LP recirculation unit of the Urea plant (UREA). The unit takes the HP stripper E-201 bottoms after the let-down valve LV-301 and decomposes the remaining ammonium carbamate at about 4.0 bar. It condenses the released NH3 and CO2 with process water, collects the carbamate solution and pumps it back to the HP section. The remaining urea solution goes on to evaporation.

Equipment covered:

| Equipment | Description | Main tags |
|---|---|---|
| E-501 | LP decomposer and carbamate condenser | `FIC-502.PV`, `FIC-502.SP`, `FIC-502.OP`, `FIC-502.MODE` |
| FV-502 | Process water control valve, positioned by FIC-502 | `FIC-502.OP` |
| T-501 | Carbamate tank | `LIC-501.PV`, `LIC-501.SP`, `LIC-501.OP`, `LIC-501.MODE` |
| P-501 | Carbamate recycle pump (variable speed) | `FI-501`; speed demand from `LIC-501.OP` |

Interfaces with neighbouring units:

| Connection | Interface | Tags to watch |
|---|---|---|
| LV-301 → E-501 | Stripper bottoms from E-201, on level control LIC-301 | `FI-301`, `LIC-301.PV`, `LIC-301.OP` |
| P-501 → E-202 | Carbamate recycle through the HP scrubber to the HP carbamate condenser | `FI-501`, `PIC-201.PV` |
| E-501 → T-601 | Urea solution to the urea solution tank | `LIC-601.PV`, `FI-601` |

Control philosophy:

- FIC-502 (reverse acting) holds process water to E-501 with FV-502.
- LIC-501 (direct acting) holds the T-501 level by adjusting the P-501 speed demand. When the level rises, `LIC-501.OP` increases and P-501 pumps more.
- The recycle flow `FI-501` is not controlled directly. It follows the amount of carbamate leaving E-201 undecomposed. More carbamate leaving the stripper means a larger recycle.

This procedure does not cover the HP synthesis loop, the evaporation unit or mechanical maintenance of P-501. Those are covered by their own procedures.

## 2. Safety and prerequisites

### 2.1 Hazards specific to the LP recirculation unit

- **Ammonia.** E-501, T-501 and P-501 contain free NH3 and carbamate solution. Any leak releases toxic NH3. Treat every flange, seal and drain on the unit as a potential NH3 source.
- **High pressure on the P-501 discharge.** P-501 delivers into the HP section at synthesis pressure, about 139.0 barg on `PIC-201.PV`. The suction side and T-501 are low pressure. If P-501 stops and the discharge non-return valve fails, HP fluid can flow back into T-501 and the LP equipment. Never open a P-501 discharge drain or vent until the discharge block valve is closed and pressure is confirmed zero on the local gauge.
- **Carbamate solidification.** Concentrated carbamate solution crystallises when it cools or loses water. Lines, valves, the P-501 casing and instrument impulse lines can block. Keep tracing in service. Flush with process water before any line or pump is left stagnant.
- **Corrosion.** Carbamate solution is highly corrosive to carbon steel. Use only specified materials for replacement parts and gaskets.
- **Hot liquids and steam.** E-501 handles hot urea and carbamate solutions near their boiling point at LP decomposition pressure. Tracing and heating are steam-supplied.
- **Pressure relief into the LP section.** A failure of LV-301 wide open passes HP gas and liquid from E-201 into E-501. The LP section relies on its relief protection. Do not isolate relief devices on E-501 or T-501.

### 2.2 Permits and PPE

- Any intrusive work on E-501, T-501, P-501, FV-502 or their lines needs a permit to work with NH3 isolation, positive isolation from the HP section on the P-501 discharge, and draining and flushing to process water.
- Minimum PPE in the unit: hard hat, safety glasses, gloves, flame-retardant coveralls and a personal NH3 escape respirator.
- For sampling, draining or breaking containment, add chemical goggles and face shield, chemical-resistant gloves and apron. Wear a full-face respirator or breathing apparatus as required by the permit.
- Know the wind direction and the nearest muster point before entering the unit.

### 2.3 Interlocks and protections that must be healthy

Confirm the following with the panel operator before start-up. Do not start with any of them bypassed unless a bypass authorisation is in place.

- P-501 trips and protections, including the low-suction-level protection on T-501, motor and drive protections, and seal monitoring. Refer to the plant interlock list.
- P-501 discharge non-return valve tested and in service.
- Relief devices on E-501 and T-501 in service with isolation valves locked open.
- Steam tracing on carbamate lines and on the P-501 casing in service.
- DCS node NODE-B healthy. All tags of this unit are on NODE-B. During a NODE-B communication outage every tag shows bad quality, and the unit must be watched locally.

### 2.4 Conditions in neighbouring units

| Unit | Required condition before LP recirculation start-up |
|---|---|
| Process water supply | Available at FV-502, with enough capacity for 20.6 t/h and for flushing |
| HP synthesis loop | Ready to receive carbamate recycle: E-202 lined up and the HP scrubber inlet open. The synthesis pressure on `PIC-201.PV` must be known so the P-501 discharge pressure can be checked against it. |
| HP stripper E-201 | `LIC-301` in MAN with LV-301 closed until the LP section is ready to receive bottoms |
| Evaporation | T-601 able to receive urea solution, with `LIC-601.PV` low enough to accept the start-up inventory |
| Utilities | LP steam for heating and tracing, cooling water, instrument air and electrical supply to P-501 available |

## 3. Start-up procedure

The LP recirculation unit is started before the HP stripper sends bottoms through LV-301. The aim is to have process water in E-501, a working level in T-501 and P-501 circulating before carbamate arrives.

1. **Pre-start walk-down.** Walk down E-501, T-501, P-501 and FV-502.
   - Confirm all drains and vents are closed.
   - Confirm blinds are removed and relief valve isolations are locked open.
   - Confirm tracing is warm to the touch on carbamate lines and the P-501 casing.
   - Report any defect to the shift supervisor before continuing.
2. **Instrument check.** On the DCS, confirm that `FIC-502.PV`, `LIC-501.PV` and `FI-501` have good quality and plausible readings. With the tank empty or at its standing level, confirm that the local level gauge on T-501 agrees with `LIC-501.PV`.
3. **Set controllers to MAN.** Set the following:
   - `FIC-502.MODE` = 0 (MAN) with `FIC-502.OP` at 0 %.
   - `LIC-501.MODE` = 0 (MAN) with `LIC-501.OP` at 0 %.
   - Confirm FV-502 is closed locally.
4. **Line up process water.** Open the block valves around FV-502. Confirm the bypass is closed.
5. **Establish process water to E-501.** Raise `FIC-502.OP` in small steps.
   - Confirm `FIC-502.PV` rises.
   - Confirm `LIC-501.PV` starts to rise as water collects in T-501.
6. **Transfer FIC-502 to AUTO.** Set `FIC-502.SP` = 20.6 t/h and set `FIC-502.MODE` = 1 (AUTO). Confirm `FIC-502.PV` settles within 20.1 to 21.1 t/h and `FIC-502.OP` is steady, not at 0 % or 100 %.
7. **Fill T-501.** Allow `LIC-501.PV` to rise towards 50.0 %. Watch the local gauge to confirm the rise is real.
8. **HOLD POINT: P-501 line-up.** Before starting P-501, confirm:
   - The suction valve is fully open and the casing is vented and full.
   - The seal system is in service.
   - The discharge block valve is closed and the minimum flow or recirculation path, if fitted, is open.
   - The HP section is ready to receive recycle.

   Record the present `PIC-201.PV`. The panel operator and the field operator both confirm before start.
9. **Start P-501.** With `LIC-501.OP` at its minimum speed demand, start P-501 locally or from the DCS.
   - Confirm the discharge pressure on the local gauge rises above the synthesis pressure recorded in step 8.
   - Check for abnormal noise, vibration or seal leakage.
10. **Open P-501 discharge.** Slowly open the discharge block valve.
    - Confirm `FI-501` rises from zero.
    - Confirm `LIC-501.PV` stops rising or begins to fall.
    - If `FI-501` stays at zero with the valve open, stop P-501 and go to section 6.1.
11. **Transfer LIC-501 to AUTO.** When `LIC-501.PV` is close to 50.0 %, set `LIC-501.SP` = 50.0 % and `LIC-501.MODE` = 1 (AUTO). Confirm:
    - `LIC-501.PV` holds within 49.5 to 50.5 %.
    - `LIC-501.OP` responds in the right direction. P-501 speeds up when the level rises.
12. **HOLD POINT: accept stripper bottoms.** Inform the HP synthesis operator that the LP section is ready. Confirm that T-601 can receive solution by checking `LIC-601.PV`. LIC-301 is then placed in service by the HP synthesis operator, opening LV-301.
13. **Follow the arrival of stripper bottoms.** As `FI-301` increases, expect the following:
    - The carbamate load to E-501 rises.
    - `LIC-501.OP` increases and `FI-501` rises.
    - Urea solution starts to flow to T-601, and `LIC-601.PV` rises.
14. **Check E-501 conditions locally.** Confirm the LP decomposition pressure on the local gauge settles at about 4.0 bar. Confirm E-501 heating is stable and there is no hammering or vibration.
15. **Final check at design load.** When the HP section is at design load (`FI-301` about 156.0 t/h), confirm:
    - `FI-501` within 34.6 to 38.0 t/h.
    - `FIC-502.PV` within 20.1 to 21.1 t/h.
    - `LIC-501.PV` within 49.5 to 50.5 %.
    - Both controllers in AUTO, with outputs not at a limit.

    Record the values in the shift log. Start-up is complete.

## 4. Normal operations checklist

Complete once per shift and sign in the shift log. Compare the DCS reading with local indication where a local gauge exists.

| No. | Item | Tag | Normal value or range | Action if outside |
|---|---|---|---|---|
| 1 | Process water to E-501 | `FIC-502.PV` | 20.6 t/h (20.1 to 21.1) | Check that `FIC-502.PV` follows `FIC-502.SP`. If `FIC-502.OP` is at a limit, check process water supply and FV-502 locally. See 6.3. |
| 2 | Process water setpoint | `FIC-502.SP` | 20.6 t/h | Return to 20.6 t/h unless a change is authorised by the shift supervisor. |
| 3 | FIC-502 mode | `FIC-502.MODE` | 1 (AUTO) | Find out why it is in MAN and return to AUTO when the cause is cleared. |
| 4 | FV-502 demand | `FIC-502.OP` | Steady, not at 0 % or 100 % | A drift of the output at constant flow indicates valve or supply problems. Inform maintenance. |
| 5 | Carbamate tank level | `LIC-501.PV` | 50.0 % (49.5 to 50.5) | Compare with the local gauge. Check P-501 and `FI-501`. See 6.1 and 6.2. |
| 6 | Carbamate tank level setpoint | `LIC-501.SP` | 50.0 % | Return to 50.0 % unless an authorised change is in place. |
| 7 | LIC-501 mode | `LIC-501.MODE` | 1 (AUTO) | Find out why it is in MAN and return to AUTO when the cause is cleared. |
| 8 | P-501 speed demand | `LIC-501.OP` | Steady, not at 0 % or 100 % | A rising trend at steady recycle indicates P-501 wear or a restriction. See 6.1. |
| 9 | Carbamate recycle | `FI-501` | 36.3 t/h (34.6 to 38.0) | If high, check HP stripper steam and stripping (see 6.2). If low or zero, see 6.1. |
| 10 | Stripper bottoms to E-501 (consistency check) | `FI-301` | 156.0 t/h (151.9 to 160.5) | Inform the HP synthesis operator. `FI-501` and `LIC-601.PV` will follow changes in `FI-301`. |
| 11 | P-501 local condition | Local | No leaks, normal noise and vibration, seal system normal, discharge pressure above `PIC-201.PV` | Report to maintenance. If there is NH3 leakage at the seal, see 6.4. |
| 12 | E-501 local condition | Local | LP decomposition pressure about 4.0 bar on the local gauge, no leaks, heating stable | Inform the shift supervisor if pressure is clearly off. |
| 13 | Tracing on carbamate lines and P-501 | Local | All tracing in service and warm | Restore tracing at once. Cold sections risk carbamate crystallisation. |
| 14 | Data quality | All unit tags | Good quality, values changing normally | A tag frozen at one value with good quality is a stuck reading. Compare with local indication and raise an instrument job. |

## 5. Shutdown procedure

### 5.1 Normal shutdown

A normal shutdown of the LP recirculation unit follows the shutdown of the HP synthesis loop. The LP unit keeps running until carbamate has been worked out and the lines are flushed.

1. **Agree the plan.** Agree the shutdown sequence with the shift supervisor and the HP synthesis operator. The LP recirculation unit stays in service while LV-301 still passes stripper bottoms.
2. **Follow the load reduction.** As the HP section reduces load, `FI-301` and `FI-501` fall. Leave `LIC-501` and `FIC-502` in AUTO. Confirm `LIC-501.PV` holds near 50.0 % and `LIC-501.OP` falls.
3. **Confirm LV-301 is closed.** When the HP synthesis operator reports LV-301 closed and `FI-301` at zero, confirm that the flow of urea solution to T-601 stops.
4. **Dilute the inventory.** Keep `FIC-502` in AUTO at 20.6 t/h so that process water dilutes and displaces the carbamate solution in E-501 and T-501.
5. **Flush the P-501 discharge.** Keep P-501 running on `LIC-501` until the recycle to the HP section is diluted process water. Do not stop P-501 while concentrated carbamate is in the discharge line.
6. **HOLD POINT: stop P-501.** Agree with the HP synthesis operator that recycle can stop. Then:
   - Set `LIC-501.MODE` = 0 (MAN).
   - Reduce `LIC-501.OP` to minimum.
   - Close the P-501 discharge block valve.
   - Stop P-501.
   - Confirm `FI-501` falls to zero.
   - Confirm the discharge pressure on the local gauge does not rise. A rising discharge pressure after closing the block valve means the non-return valve or the block valve is passing.
7. **Stop process water.** Set `FIC-502.MODE` = 0 (MAN), reduce `FIC-502.OP` to 0 % and close the FV-502 block valves. Confirm `FIC-502.PV` reads zero.
8. **Decide on tracing.** If the unit stays shut down for maintenance, drain and flush T-501 and P-501 to process water under permit, then isolate the tracing. Otherwise keep tracing in service.
9. **Record.** Record the final `LIC-501.PV` and the valve positions in the shift log.

### 5.2 Emergency shutdown

Use this section on a trip of the HP synthesis loop, a major NH3 leak in the LP recirculation unit, a fire or loss of power.

1. **Major NH3 leak or fire in the unit.** Raise the alarm and evacuate upwind. Stop P-501 from the DCS or the remote stop. Close the P-501 discharge block valve when it is safe to approach. Do not try to isolate a large leak without breathing apparatus and the emergency team.
2. **HP synthesis trip.** LV-301 closes and stripper bottoms stop. Then:
   - Keep `FIC-502` in AUTO so that carbamate in E-501 and T-501 stays dissolved.
   - Watch `LIC-501.PV`. If P-501 continues to pump against a blocked-in HP section, `FI-501` falls while discharge pressure rises. Stop P-501 and close the discharge block valve.
   - Confirm the discharge non-return valve holds. The local discharge pressure must not rise after stopping, and `LIC-501.PV` must not rise without process water inflow.
3. **Loss of power to P-501.** Confirm the following:
   - `FI-501` is zero.
   - The discharge block valve is closed, to back up the non-return valve against HP backflow.
   - `FIC-502.OP` is reduced so T-501 does not overfill. Watch `LIC-501.PV`.

   Inform the HP synthesis operator that carbamate recycle has stopped. This changes the HP loop balance and synthesis pressure.
4. **LV-301 failed open (HP gas breaking through to E-501).** The signs are a sudden rise in LP pressure on the local gauge, unstable `LIC-501.PV` and a rise in `FI-301`. Ask the HP synthesis operator to close LV-301 and its block valve. Do not approach E-501 relief device discharge points.
5. **After any emergency stop.** Keep tracing in service. Before restarting, flush P-501 and the discharge line with process water and confirm free rotation. Inform the shift supervisor and record the event in the shift log.

## 6. Abnormal situations

### 6.1 P-501 trip or loss of carbamate recycle

**What the operator sees:**
- `FI-501` drops sharply or reads zero.
- `LIC-501.PV` rises above 50.5 % and keeps rising.
- `LIC-501.OP` moves to its upper limit.
- In the HP section, the loss of recycle water and carbamate upsets the HP carbamate condenser E-202. Expect changes in `PIC-201.PV` and in the reactor temperatures.

**Immediate actions:**
1. Confirm locally whether P-501 is running. If it has tripped, close the discharge block valve to protect against HP backflow.
2. Inform the HP synthesis operator at once.
3. Reduce `FIC-502.SP` only as far as needed to slow the level rise in T-501. Do not stop process water completely, because carbamate must stay in solution.
4. If P-501 can be restarted, follow start-up steps 8 to 11.
5. If P-501 is running but `FI-501` is low at a high `LIC-501.OP`, suspect a suction blockage from crystallised carbamate, a closed valve or pump wear. Check tracing, the suction strainer differential and the local discharge pressure.

**Call the shift supervisor** if P-501 cannot be restarted within a few minutes or if `LIC-501.PV` approaches the top of its range. The HP section load may have to be reduced. **Call maintenance** for any P-501 trip that is not explained, or for vibration, seal leakage or loss of performance.

### 6.2 High carbamate load from the HP stripper

**What the operator sees:**
- `FI-501` above 38.0 t/h with `FI-301` close to normal.
- `LIC-501.OP` higher than usual at a steady level.
- If the load increases further, `LIC-501.PV` creeps up even with `LIC-501.OP` high.

**Likely causes:** Less carbamate is being decomposed in E-201. Typical reasons are low HP steam to the stripper (`FIC-301.PV` below 67.2 t/h) or a load increase in the HP section.

**Immediate actions:**
1. Check `FIC-301.PV` against `FIC-301.SP` and inform the HP synthesis operator.
2. Confirm `FIC-502.PV` is on setpoint, so there is enough water to condense the extra carbamate in E-501.
3. Check the LP decomposition pressure on the local gauge. Rising pressure means E-501 is not condensing all the gas.

**Call the shift supervisor** if `LIC-501.OP` reaches its upper limit or if the LP pressure keeps rising. A larger recycle also adds water to the HP loop, which lowers reactor conversion.

### 6.3 Loss of process water or FIC-502 malfunction

**What the operator sees:**
- `FIC-502.PV` falls below `FIC-502.SP` while `FIC-502.OP` rises to its upper limit. This points to a supply problem, or FV-502 stuck closed.
- Or `FIC-502.PV` rises above setpoint with `FIC-502.OP` at a low limit, which points to FV-502 stuck open.
- With low water: LP pressure on the local gauge rises, the carbamate solution becomes more concentrated, and `LIC-501.PV` may fall.

**Immediate actions:**
1. Check FV-502 locally: actual position, air supply and stem movement. Check the process water supply.
2. If FV-502 is stuck, put `FIC-502.MODE` = 0 (MAN). Control the process water flow on the bypass valve to hold about 20.6 t/h as read on `FIC-502.PV`.
3. If process water is lost completely, inform the HP synthesis operator and the shift supervisor at once. Without water the carbamate solution can crystallise in E-501, T-501 and P-501, and the HP section load must be reduced.

**Call maintenance** for FV-502 faults. **Call the shift supervisor** if process water cannot be restored to about 20.6 t/h.

### 6.4 NH3 leak at P-501 seal or on carbamate lines

**What the operator sees:** NH3 odour, a visible white vapour cloud or crystal deposits at a flange or at the P-501 seal, and gas detector alarm if fitted. DCS readings may be normal.

**Immediate actions:**
1. Withdraw upwind. Raise the alarm according to the site emergency plan.
2. For a small seal leak, inform the shift supervisor and arrange a planned changeover or shutdown of P-501 following 5.1.
3. For a large leak, follow 5.2 step 1.

**Call the shift supervisor** for any NH3 leak. **Call maintenance** for seal or flange repair, which needs a permit and positive isolation.

### 6.5 Instrument problems: stuck reading, spike or NODE-B outage

**What the operator sees:**
- **Stuck reading:** one tag, for example `LIC-501.PV`, repeats the same value with good quality while related tags change.
- **Spike:** a single-sample spike that returns at once to normal.
- **NODE-B outage:** all tags of this unit go to bad quality together. The outage also affects `LIC-601` and the evaporation unit.

**Immediate actions:**
1. For a stuck `LIC-501.PV`, put `LIC-501.MODE` = 0 (MAN). Hold `LIC-501.OP` and control the level against the local gauge until the transmitter is repaired.
2. Do not act on isolated spikes. Confirm on the trend that the next values are normal.
3. During a NODE-B outage, send a field operator to watch the T-501 local gauge, the P-501 discharge pressure and E-501. Agree any manual action with the shift supervisor by radio.

**Call instrument maintenance** for stuck or drifting readings. **Call the shift supervisor and the DCS engineer** at once for a NODE-B outage.
