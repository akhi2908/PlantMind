# Standard operating procedure: CO2 compression, Urea plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| SOP-CO2-COMPRESSION | C | 2025-08-20 | Demo Fertilizers, Technical Department | Operations, approved by Production Manager |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| C | 2025-08-20 | Periodic review and update |

## 1. Purpose and scope

This procedure covers start-up, normal operation, shutdown and abnormal situations for the CO2 compression unit of the Urea plant (plant code UREA). The unit takes CO2 from the ammonia plant (AMM) suction header and compresses it to synthesis pressure as fresh CO2 for the HP stripper E-201.

Equipment in scope:

| Equipment | Description | Criticality |
|---|---|---|
| K-101 | CO2 compressor, including compressor bearings and compressor shaft seals | High |
| FV-101 | K-101 capacity control (inlet guide vanes), driven by PIC-100 | Part of K-101 |
| CO2 suction header | Receives CO2 from AMM, vents to atmosphere on high pressure (`FI-103`) | Part of K-101 |

Control principle: PIC-100 holds the K-101 suction pressure `PIC-100.PV` at `PIC-100.SP` by moving the guide vanes FV-101. The loop acts directly: when suction pressure rises, the vanes open. K-101 therefore takes all the CO2 that AMM sends, up to its maximum capacity of 110 % of design, which is about 74 t/h. CO2 that K-101 cannot take raises the header pressure. Above 1.8 bar a (about 0.8 barg) that CO2 vents through the header vent, measured on `FI-103`.

Fresh CO2 flow `FI-101` sets the load of the whole synthesis loop. The fresh NH3 controller FIC-102 takes its setpoint from `FI-101`, multiplied by the design NH3/CO2 ratio and the AIC-201 trim. Any change in `FI-101` therefore moves fresh NH3 to E-202 at once. Coordinate every deliberate change in this unit with the HP synthesis panel operator.

This procedure does not cover K-101 mechanical maintenance, the AMM CO2 removal section, or the HP synthesis loop. Those are covered by their own procedures.

## 2. Safety and prerequisites

### 2.1 Hazards specific to the CO2 compression unit

- **Asphyxiation.** CO2 is heavier than air and collects in pits, trenches, low points and enclosed areas around K-101 and the suction header vent. Wear a personal CO2/O2 monitor in the K-101 area. Do not enter low-lying areas or enclosures around K-101 without a gas test.
- **Header vent discharge.** When K-101 is stopped or at maximum capacity, the suction header vents CO2 (`FI-103`) at up to the full AMM CO2 flow, which is about 67 t/h at design. Keep clear of the vent outlet. Expect noise.
- **High discharge pressure.** The K-101 discharge runs at synthesis pressure, about 140 bar. Treat all discharge piping to E-201 as HP equipment. Never open discharge flanges, drains or instrument connections unless the line is isolated and depressurised under permit.
- **Backflow from the HP section.** If K-101 stops and the discharge isolation does not hold, HP process fluid from E-201 (NH3, carbamate) can flow back into the CO2 line. Carbamate can solidify in the cold line, and NH3 is toxic. Confirm the discharge non-return and isolation valves work as part of every stop.
- **Rotating machinery.** K-101 runs at high speed. Keep guards fitted. Do not approach the coupling, bearings or shaft seals while K-101 is running except for routine checks along the designated walkway.
- **Hot surfaces.** The discharge stages and piping of K-101 are hot.

### 2.2 Permits and PPE

- Work on K-101, its bearings, its shaft seals or the suction header needs a work permit and isolation certificate issued by the shift supervisor. Isolation from AMM CO2 and from the HP synthesis loop requires positive isolation.
- Minimum PPE in the K-101 area: hard hat, safety glasses, hearing protection, FR clothing, safety footwear and a personal CO2/O2 monitor.
- Entry into confined or low-lying spaces near the suction header needs a confined-space permit and a continuous gas test.

### 2.3 Interlocks and systems that must be healthy before start-up

Confirm the following are in service and healthy, with no active bypass, before you start K-101. Check them on the local panel and with the machine protection system. Any bypass needs the shift supervisor's written authorisation.

- K-101 lube oil system: oil level, oil pump running, oil pressure and oil temperature normal.
- K-101 shaft seal system in service, with seal gas and seal leakage normal.
- K-101 bearing temperature and vibration protection healthy.
- K-101 anti-surge protection healthy.
- K-101 discharge non-return valve and discharge isolation free to operate.
- Suction header high-pressure vent free to operate. `FI-103` reading with good quality.
- PIC-100 and FV-101 stroke-tested: `FV-101.POS` follows `PIC-100.OP` over its full range.
- `FI-100`, `FI-101`, `FI-103` and `PIC-100.PV` showing good quality on NODE-C.

### 2.4 Conditions in neighbouring units

| Unit | Required condition |
|---|---|
| AMM (ammonia plant) | CO2 available at the suction header. `FI-100` steady. The AMM panel is informed of the K-101 start or stop. |
| HP synthesis (E-201, E-202, R-201) | HP synthesis operator ready to receive CO2. Stripper steam FIC-301 and stripper level LIC-301 ready per the HP synthesis SOP. FIC-102 in cascade so that fresh NH3 follows `FI-101`. |
| NH3 supply (T-100) | NH3 inventory `LI-100` sufficient for the planned run. FV-102 available. |
| LP recirculation | Ready to receive stripper bottoms from LV-301 per its SOP. |

## 3. Start-up procedure

Before K-101 starts, all CO2 from AMM vents through the suction header vent. Expect `FI-103` to be close to `FI-100` and `PIC-100.PV` to be at the vent pressure, about 0.8 barg.

1. Confirm all items in Sections 2.3 and 2.4 are complete. Record the checks in the shift log.
2. Confirm CO2 is arriving from AMM. `FI-100` should be steady. `FI-103` should be about equal to `FI-100`, and `PIC-100.PV` should be at the vent pressure (about 0.8 barg).
3. Put PIC-100 in MAN (`PIC-100.MODE` = 0). Set `PIC-100.OP` to minimum. Confirm `FV-101.POS` follows to minimum.
4. Confirm the K-101 discharge isolation to E-201 is closed, with the compressor running on recycle per the machine start-up sequence.
5. Start the K-101 auxiliaries: lube oil and seal system. Confirm oil pressure, oil temperature and seal system values are normal on the local panel.
6. Start K-101 per the machine start sequence and bring it to running speed. Confirm bearing temperatures and vibration are stable and within the protection limits.

   **HOLD POINT 1:** K-101 running steadily on recycle, with no mechanical alarms. Inform the shift supervisor and the HP synthesis operator.

7. On instruction from the HP synthesis operator, open the K-101 discharge to E-201. Confirm the non-return valve opens, and that `FI-101` starts to read flow.
8. Raise `PIC-100.OP` in small steps. After each step, confirm:
   - `FV-101.POS` follows `PIC-100.OP`.
   - `FI-101` rises.
   - `FI-103` falls by about the same amount.
   - `PIC-100.PV` starts to fall from the vent pressure.
   - Fresh NH3 `FIC-102.PV` follows `FI-101` through the ratio. Check this with the HP synthesis operator.

   Wait for the HP synthesis operator to confirm that synthesis pressure `PIC-201.PV` and the reactor temperatures are under control before the next step.

9. Continue until `PIC-100.PV` has fallen below the vent pressure and `FI-103` is close to zero.
10. Set `PIC-100.SP` to 0.49 barg. Put PIC-100 in AUTO (`PIC-100.MODE` = 1). Confirm `PIC-100.PV` settles at `PIC-100.SP` within the band 0.48 to 0.49 barg without sustained oscillation.

    **HOLD POINT 2:** Confirm the CO2 balance: `FI-101` + `FI-103` ≈ `FI-100`. A mismatch of more than about 2 t/h points to an instrument fault or a leak. Investigate before you continue.

11. Confirm steady operation against the baseline. At design CO2 supply, expect:
    - `FV-101.POS` about 50 % (49.7 to 50.8 %)
    - `FI-101` about 67.3 t/h (65.9 to 68.7 t/h)
    - `FI-103` 0.00 to 1.50 t/h
12. Hand over to the HP synthesis operator for AIC-201 to be put in AUTO per the HP synthesis SOP.
13. Record the start time, values and any deviations in the shift log.

## 4. Normal operations checklist

Complete once per shift. Read the DCS values with good quality. Do a field round of K-101.

| Item | Tag | Normal value or range | Action if outside |
|---|---|---|---|
| CO2 from AMM | `FI-100` | 67.4 t/h (66.0 to 68.6) | Ask the AMM panel whether the CO2 rate has changed. Inform the HP synthesis operator that load will follow. See 6.1 and 6.2. |
| K-101 suction pressure | `PIC-100.PV` | 0.49 barg (0.48 to 0.49) | Check that PIC-100 is in AUTO and `FV-101.POS` is not at a limit. See 6.2 and 6.5. |
| PIC-100 setpoint | `PIC-100.SP` | 0.49 barg | Restore to 0.49 barg unless the shift supervisor has instructed otherwise. Log the reason. |
| PIC-100 mode | `PIC-100.MODE` | 1 (AUTO) | Find out why it is in MAN. Return to AUTO when the conditions of step 10 in Section 3 are met. |
| K-101 guide vanes | `FV-101.POS` | 50.2 % (49.7 to 50.8) | Compare with `PIC-100.OP`. Near 100 %, see 6.2. If it does not follow `PIC-100.OP`, see 6.5. |
| Fresh CO2 to E-201 | `FI-101` | 67.3 t/h (65.9 to 68.7) | Check the balance against `FI-100` and `FI-103`. Check that the reading changes (not stuck). See 6.4. |
| CO2 vented | `FI-103` | 0.40 t/h (0.00 to 1.50) | If above 1.50 t/h, check `FV-101.POS` and `PIC-100.PV`. See 6.2. Report the vent loss to the shift supervisor. |
| CO2 balance | `FI-100`, `FI-101`, `FI-103` | `FI-101` + `FI-103` ≈ `FI-100`, within about 2 t/h | Suspect a flow meter fault or a leak. See 6.4. Raise an instrument work request. |
| K-101 bearings (local) | none | Temperatures and vibration steady and normal for the machine. No unusual noise. | Inform the shift supervisor. Call maintenance if rising. See 6.3. |
| K-101 shaft seals (local) | none | Seal system values normal. No audible leak. Personal monitor reading clear. | Inform the shift supervisor. Call maintenance. Restrict access if CO2 is detected. |
| K-101 lube oil (local) | none | Oil level, pressure and temperature normal. Filter differential normal. | Top up or switch filter per the machine manual. Call maintenance. |

## 5. Shutdown procedure

### 5.1 Normal shutdown

A normal stop of K-101 removes the fresh CO2 feed from the synthesis loop. Agree the timing with the shift supervisor, the HP synthesis operator and the AMM panel first. The HP synthesis loop is brought down by its own SOP in step with the steps below.

1. Inform AMM that CO2 will be vented at the suction header during the stop.
2. Confirm with the HP synthesis operator that AIC-201 is in MAN for the load reduction. This stops the analyser trim from chasing the transient.
3. Put PIC-100 in MAN (`PIC-100.MODE` = 0).
4. Reduce `PIC-100.OP` in small steps. After each step, confirm:
   - `FV-101.POS` follows `PIC-100.OP`.
   - `FI-101` falls.
   - `PIC-100.PV` rises towards the vent pressure.
   - Fresh NH3 `FIC-102.PV` follows `FI-101` down.

   Wait for the HP synthesis operator to confirm that synthesis pressure `PIC-201.PV` and the reactor temperatures have settled before the next step.

5. When `PIC-100.PV` reaches the vent pressure (about 0.8 barg), confirm the header vent opens and `FI-103` rises as `FI-101` falls.
6. With `FV-101.POS` at minimum and the HP synthesis operator ready, close the K-101 discharge isolation to E-201. Confirm `FI-101` reads zero and `FIC-102.PV` falls to zero.
7. Stop K-101 per the machine stop sequence. Keep lube oil and seal systems running for the run-down and cool-down period required by the machine manual.
8. Confirm the discharge non-return valve and discharge isolation are holding, with no backflow from E-201. Check that the K-101 discharge pressure does not rise after the stop.
9. Confirm that all AMM CO2 now vents: `FI-103` ≈ `FI-100`.
10. If maintenance is planned, isolate and depressurise K-101 under permit. Hand over to the shift supervisor.
11. Record the stop time and final values in the shift log.

### 5.2 Emergency shutdown

Trip K-101 at once in any of these cases:

- Fire or major CO2 or process release at K-101.
- Severe vibration or a rapid rise in bearing temperature.
- Loss of lube oil.
- Shaft seal failure.
- Backflow from the HP section.
- An instruction from the shift supervisor.

1. Trip K-101 from the DCS or the local emergency stop.
2. Confirm K-101 runs down. Confirm `FI-101` falls to zero.
3. Confirm the discharge non-return valve has closed. Close the K-101 discharge isolation to E-201 as soon as it is safe.
4. Confirm the suction header vents: `PIC-100.PV` rises to about 0.8 barg and `FI-103` rises to about `FI-100`.
5. Inform the HP synthesis operator at once. Confirm that `FIC-102.PV` has followed `FI-101` to zero, so that fresh NH3 to E-202 has stopped. If it has not, the HP synthesis operator closes FV-102 in MAN.
6. Inform AMM and the shift supervisor.
7. Put PIC-100 in MAN with `PIC-100.OP` at minimum, ready for restart.
8. Keep lube oil and seal systems running if they are available and if doing so is safe.
9. Clear personnel from low-lying areas near K-101 and the vent. Gas-test before re-entry.
10. Do not restart K-101 until the cause has been found and the shift supervisor has authorised the restart. Restart per Section 3.

## 6. Abnormal situations

### 6.1 Reduced or lost CO2 supply from AMM

**What you see:**
- `FI-100` falls.
- PIC-100 holds `PIC-100.PV` by closing the guide vanes, so `FV-101.POS` falls below about 50 %.
- `FI-101` falls with `FI-100`. `FI-103` stays near zero.
- Fresh NH3 `FIC-102.PV` falls in ratio, so synthesis load drops.
- Stripper steam FIC-301 is a fixed flow, so E-201 decomposes a larger share of the carbamate at the lower load.

**Immediate actions:**
- Confirm with the AMM panel the cause and the expected duration.
- Inform the HP synthesis operator that load is falling.
- Leave PIC-100 in AUTO while `FV-101.POS` is above its minimum.
- If `FV-101.POS` reaches minimum and `PIC-100.PV` keeps falling, K-101 is at its turndown limit. Hold the vanes and watch the anti-surge protection.

**Call:**
- Call the shift supervisor if `FI-100` falls by more than about 10 % of design, or if the HP synthesis operator asks for a load or stop decision.
- If CO2 supply is lost completely, stop K-101 per 5.1.

### 6.2 CO2 surplus: K-101 at maximum capacity and header venting

**What you see:**
- `FI-100` rises above design.
- `FV-101.POS` drives towards 100 %.
- `FI-101` levels off at the K-101 maximum, about 74 t/h.
- `PIC-100.PV` rises above `PIC-100.SP`.
- Once the header reaches about 0.8 barg (1.8 bar a), `FI-103` rises.
- In the HP section, fresh NH3 rises with `FI-101`, and the synthesis loop runs above design load.

**Immediate actions:**
- Confirm `FV-101.POS` at or near 100 % and the CO2 balance (`FI-101` + `FI-103` ≈ `FI-100`).
- Ask AMM to reduce the CO2 rate, or accept venting for a short time.
- Inform the HP synthesis operator so they can watch synthesis pressure `PIC-201.PV` and the condenser drum at the higher load.
- Do not raise `PIC-100.SP` to cut venting unless the shift supervisor instructs you to.

**Call:**
- Report sustained `FI-103` above 1.50 t/h to the shift supervisor, because it is a product and environmental loss.
- If `FI-103` is high while `FV-101.POS` is well below 100 %, the vent or the controller is at fault. See 6.5.

### 6.3 K-101 trip or mechanical problem (bearings, shaft seals)

**What you see:**
- **Trip:** `FI-101` falls to zero within seconds, `PIC-100.PV` rises to the vent pressure, and `FI-103` rises to about `FI-100`. `FV-101.POS` may stay at its last position with no flow.
- **Developing problem before a trip:** rising bearing temperature or vibration, falling oil pressure, or rising seal leakage on the local panel. CO2 may show on personal monitors near the shaft seals.

**Immediate actions:**
- On a trip, carry out 5.2 steps 2 to 9. The most important actions are:
  - Confirm the discharge non-return and isolation hold.
  - Confirm fresh NH3 to E-202 has stopped (`FIC-102.PV` at zero).
- On a developing problem, inform the shift supervisor. If it is safe to do so, reduce the load with PIC-100 in MAN in agreement with the HP synthesis operator. Trip K-101 if values approach the protection limits.
- For seal leakage, restrict access to the K-101 area. Gas-test low points.

**Call:**
- Call the shift supervisor at once on any trip.
- Call maintenance (rotating equipment) for any bearing, vibration, lube oil or shaft seal problem.
- Do not restart K-101 without the shift supervisor's authorisation.

### 6.4 Faulty CO2 flow measurement (`FI-101`, `FI-100`, `FI-103`)

`FI-101` is critical: FIC-102 calculates the fresh NH3 setpoint from it. A wrong `FI-101` reading sends a wrong NH3 flow to E-202, and the reactor N/C ratio moves away from 2.95.

**What you see:**
- The CO2 balance `FI-101` + `FI-103` ≈ `FI-100` no longer closes.
- `FI-101` repeats the same value with good quality while `FV-101.POS` and `FI-100` move (stuck reading).
- An isolated single-sample spike in `FI-101`, with a matching step in `FIC-102.SP`.
- In the HP section, `AIC-201.PV` drifts away from 2.95 mol/mol after the analyser delay.
- During a NODE-C communication outage, all tags in this unit go bad quality together. The outage also affects FIC-102.

**Immediate actions:**
- Compare `FI-101` with `FI-100`, `FI-103` and `FV-101.POS`. Find the instrument that does not agree.
- If `FI-101` is suspect, ask the HP synthesis operator to put FIC-102 in MAN at its current output and to watch `AIC-201.PV`.
- Do not adjust K-101 load while the reading is suspect.
- A single spike that clears on the next sample needs no action beyond a log entry.
- During a NODE-C outage, hold all loads steady. Use local indications and field checks of K-101 until the node recovers. Then confirm all tags show good quality and plausible values before returning loops to AUTO.

**Call:**
- Call the shift supervisor and instrument maintenance if a flow meter is stuck or drifting, or if a NODE-C outage lasts more than a few minutes.

### 6.5 PIC-100 oscillation or guide-vane FV-101 fault

**What you see:**
- `PIC-100.PV` cycles around `PIC-100.SP` outside the band 0.48 to 0.49 barg. `FV-101.POS` and `FI-101` cycle with it.
- Or `FV-101.POS` does not follow `PIC-100.OP` (sticking or lag).
- Cycling in `FI-101` passes straight to fresh NH3 `FIC-102.PV` and upsets synthesis pressure `PIC-201.PV`.

**Immediate actions:**
- Compare `FV-101.POS` with `PIC-100.OP`. If the vanes are sticking, put PIC-100 in MAN and set `PIC-100.OP` to hold `PIC-100.PV` steady.
- Accept a small vent flow on `FI-103` rather than a cycling CO2 feed.
- Confirm `PIC-100.SP` is 0.49 barg and has not been changed.
- Inform the HP synthesis operator.

**Call:**
- Call the shift supervisor if the oscillation continues in MAN, or if the vanes do not respond.
- Call instrument maintenance for the FV-101 actuator or positioner.
- Do not change the PIC-100 tuning without the control engineer.
