## Reason for request

Condition monitoring opened a case at 06:50 for suspected high biuret in the urea melt from E-701, confidence 0.56. Alarm at 06:50: "Abnormal readings on Vacuum evaporator: AI-702". The lab biuret result `AI-702` is trending up at about +0.0627 per day and is already at its action limit of 1.11, so there is essentially no time left before it goes out of spec.

Biuret builds up in hot melt and with longer holdup. It roughly doubles for every 10 K. The case also flags melt temperature running high (`TIC-701.PV`) and melt drier than usual (`AI-701`). We need to find out whether the evaporator is running too hot or holding melt too long.

## Scope of work

1. Walk down E-701 and TV-701 and check the steam valve's actual stroke against `TIC-701.OP` demand and the `FI-701` LP steam flow.
2. Check the `TIC-701.PV` temperature element and transmitter. Verify against a local reading for a calibration or drift error that could be driving excess steam.
3. Check PV-701 and the vacuum system. Compare `PIC-701.PV` against `PIC-701.SP` and look for leaks or a sticking valve.
4. Inspect the E-701 melt outlet and separator for anything that could increase holdup: fouling, deposits or a restricted outlet. Compare `FI-702` against `FI-601`.
5. Verify the `AI-701` concentration analyser against a lab sample.
6. Report findings to the shift supervisor before any adjustment.

## Safety and isolation

Work under permit. Any intrusive work on TV-701, PV-701 or instruments needs isolation agreed with the panel operator and shift supervisor. Hot urea melt and LP steam are present, so wear full PPE for hot surfaces. Vacuum equipment must be equalised before opening.

## Notes for the technician

The evaporator is live. Do not change setpoints yourself; coordinate with the panel operator. Record all as-found readings.
