# Onboarding draft for UREA: review

Validator: passed after 1 attempt(s); cost $0.41.

## Check these first

| Item | Proposal | Confidence | Reason |
| --- | --- | --- | --- |
| equipment E-501 | Add one item E-501 'LP decomposer / LP carbamate condenser' (heat_exchanger) in lp_recirculation, fed by LV-301 and FV-502, discharging to T-501 and T-601. | 0.40 | Invented id. The seed notes show an unnumbered 'LP decomposer / condenser' (4 bar) and the document describes LP decomposition and condensation with process water. It may be two items (decomposer plus an LP carbamate condenser, possibly E-502 given FIC-502); the number and split need the P&ID. |
| equipment FV-101 | Kept as control_valve per the seed; PIC-100 SP/OP/MODE and FV-101.POS assigned to FV-101. Alternative: model it as the inlet guide vanes, a component of K-101 (e.g. K-101/igv), and move those tags to K-101. | 0.50 | The seed calls FV-101 a control valve, but the tag descriptions and the Feeds section say PIC-100 sets compressor capacity through guide vanes. That makes it a capacity controller driving a machine. |
| tags FI-100, FI-103 | Both assigned to K-101: CO2 arriving at the suction header and CO2 vented from it. | 0.50 | The CO2 suction header and its vent are not registered as equipment. The seed's nearest-equipment guesses (T-100 and FV-101) are clearly wrong. |
| equipment HP scrubber | Not registered. The carbamate recycle feed is drawn as LV-501 -> E-202. | 0.50 | The document and FI-501 mention an HP scrubber on the recycle path, but no seed row, number or measurement supports adding it. |
| components K-101/bearings, K-101/seals | Generic maintainable parts added to the CO2 compressor. | 0.50 | No source details the machine or its driver; these are typical parts only. A driver (turbine or motor) is not registered because no source mentions it. |
| tag PIC-201.PV | Synthesis pressure assigned to E-202 (condenser HP gas space). | 0.55 | The measurement point is not stated. The document ties synthesis pressure to the condenser gas space, but it is often measured at the reactor top (R-201). The seed's nearest-equipment guess was PV-401. |
| equipment LV-501 | Kept as control_valve per the seed. Confirm whether LIC-501 throttles a valve on the carbamate pump discharge or drives a variable-speed carbamate pump. If it drives the pump, add the pump (e.g. P-501, high criticality) and move the LIC-501 SP/OP/MODE tags to it. | 0.60 | LIC-501.OP is described as 'Carbamate pump LV-501 demand', and the document says the carbamate is pumped back. No pump number appears in any source, so none was invented. |
| tags AIC-201.SP/OP/MODE | Assigned to FV-102, the final control element of the cascade (AIC-201 output, together with FI-101, sets FIC-102.SP). | 0.60 | Ownership guess. AIC-201 has no valve of its own. The reviewer may prefer R-201, where the ratio is measured. |
| tag FI-501 | Carbamate recycle assigned to T-501, the vessel it leaves. | 0.60 | The seed guessed T-601. If a carbamate pump is added, FI-501 should move to the pump. |
| tag FI-701 | LP steam to the evaporator assigned to E-701, whose heating-steam throughput it measures. | 0.60 | The flow could also be attributed to TV-701, the steam valve it passes through. |
| tag TI-200 | Reactor inlet (condenser outlet) temperature assigned to R-201. | 0.70 | It could equally belong to E-202, as the condenser outlet. The seed guessed PV-401. |
| equipment classes E-201, E-701, T-501, T-601 | E-201 and E-701 classed as heat_exchanger; T-501 and T-601 classed as storage_tank. | 0.70 | The stripper could be classed as a column, the evaporator as a vessel, and the process buffer tanks as vessels; the classes follow the E/T prefixes. |
| seed tag position guesses | Overrode the seed's nearest-equipment guesses: TI-201 to R-201/bottom (seed E-701), LI-100 to T-100 (seed FV-102), FI-401 to D-401 (seed PV-401), FI-101 to K-101 (seed E-201), AI-701/AI-702/FI-702 to E-701 (seed TV-701). | 0.85 | The seed marks these guesses as unreliable. The tag descriptions and the document clearly identify the measured equipment. |
| equipment D-401 | Named 'HP condenser LP steam drum' (vessel, medium criticality). | 0.85 | The seed label is only 'D-401'. The name is inferred from the 401 tag numbering and the document's description of the condenser steam drum. |

## Tag assignments

| Tag | Owner | Confidence | Sources |
| --- | --- | --- | --- |
| FI-103 | K-101 | 0.50 | tags:FI-103; doc:PROCESS_DESCRIPTION.md#Feeds |
| PIC-201.PV | E-202 | 0.55 | tags:PIC-201.PV; doc:PROCESS_DESCRIPTION.md#HP synthesis loop (about 140 bar) |
| AIC-201.MODE | FV-102 | 0.60 | tags:AIC-201.OP; doc:PROCESS_DESCRIPTION.md#Control loops |
| AIC-201.OP | FV-102 | 0.60 | tags:AIC-201.OP; doc:PROCESS_DESCRIPTION.md#Control loops |
| AIC-201.SP | FV-102 | 0.60 | tags:AIC-201.OP; doc:PROCESS_DESCRIPTION.md#Control loops |
| FI-100 | K-101 | 0.60 | tags:FI-100; doc:PROCESS_DESCRIPTION.md#Feeds |
| FI-501 | T-501 | 0.60 | tags:FI-501; doc:PROCESS_DESCRIPTION.md#LP recirculation |
| FI-701 | E-701 | 0.60 | tags:FI-701; doc:PROCESS_DESCRIPTION.md#Evaporation |
| PIC-100.MODE | FV-101 | 0.65 | tags:PIC-100.OP; seed:FV-101 |
| PIC-100.OP | FV-101 | 0.65 | tags:PIC-100.OP; seed:FV-101 |
| PIC-100.SP | FV-101 | 0.65 | tags:PIC-100.OP; seed:FV-101 |
| FV-101.POS | FV-101 | 0.70 | tags:FV-101.POS; seed:FV-101 |
| TI-200 | R-201 | 0.70 | tags:TI-200; doc:PROCESS_DESCRIPTION.md#HP synthesis loop (about 140 bar) |
| FI-104 | T-100 | 0.75 | tags:FI-104; doc:PROCESS_DESCRIPTION.md#Feeds |
| LIC-501.MODE | LV-501 | 0.75 | tags:LIC-501.OP; seed:LV-501 |
| LIC-501.OP | LV-501 | 0.75 | tags:LIC-501.OP; seed:LV-501 |
| LIC-501.SP | LV-501 | 0.75 | tags:LIC-501.OP; seed:LV-501 |
| AI-702 | E-701 | 0.80 | tags:AI-702; doc:PROCESS_DESCRIPTION.md#Evaporation |
| FI-101 | K-101 | 0.80 | tags:FI-101; doc:PROCESS_DESCRIPTION.md#HP synthesis loop (about 140 bar) |
| FI-301 | E-201 | 0.80 | tags:FI-301; doc:PROCESS_DESCRIPTION.md#LP recirculation |
| FI-401 | D-401 | 0.80 | tags:FI-401; doc:PROCESS_DESCRIPTION.md#HP synthesis loop (about 140 bar) |
| FI-601 | T-601 | 0.80 | tags:FI-601; seed:FI-601 |
| AI-701 | E-701 | 0.85 | tags:AI-701; doc:PROCESS_DESCRIPTION.md#Evaporation |
| AIC-201.PV | R-201 | 0.85 | tags:AIC-201.PV; doc:PROCESS_DESCRIPTION.md#HP synthesis loop (about 140 bar) |
| FI-702 | E-701 | 0.85 | tags:FI-702; doc:PROCESS_DESCRIPTION.md#Evaporation |
| PIC-100.PV | K-101 | 0.85 | tags:PIC-100.PV; seed:PIC-100.PV |
| FIC-102.MODE | FV-102 | 0.90 | tags:FIC-102.OP; seed:FV-102 |
| FIC-102.PV | FV-102 | 0.90 | tags:FIC-102.OP; seed:FV-102 |
| FIC-102.SP | FV-102 | 0.90 | tags:FIC-102.OP; seed:FV-102 |
| FIC-301.MODE | FV-301 | 0.90 | tags:FIC-301.OP; seed:FV-301 |
| FIC-301.PV | FV-301 | 0.90 | tags:FIC-301.OP; seed:FV-301 |
| FIC-301.SP | FV-301 | 0.90 | tags:FIC-301.OP; seed:FV-301 |
| FIC-502.MODE | FV-502 | 0.90 | tags:FIC-502.OP; seed:FV-502 |
| FIC-502.PV | FV-502 | 0.90 | tags:FIC-502.OP; seed:FV-502 |
| FIC-502.SP | FV-502 | 0.90 | tags:FIC-502.OP; seed:FV-502 |
| LI-100 | T-100 | 0.90 | tags:LI-100; doc:PROCESS_DESCRIPTION.md#Feeds |
| LIC-301.MODE | LV-301 | 0.90 | tags:LIC-301.OP; seed:LV-301 |
| LIC-301.PV | E-201 | 0.90 | tags:LIC-301.PV; doc:PROCESS_DESCRIPTION.md#HP synthesis loop (about 140 bar) |
| LIC-301.SP | LV-301 | 0.90 | tags:LIC-301.OP; seed:LV-301 |
| LIC-501.PV | T-501 | 0.90 | tags:LIC-501.PV; doc:PROCESS_DESCRIPTION.md#LP recirculation |
| LIC-601.MODE | LV-601 | 0.90 | tags:LIC-601.OP; seed:LV-601 |
| LIC-601.PV | T-601 | 0.90 | tags:LIC-601.PV; doc:PROCESS_DESCRIPTION.md#LP recirculation |
| LIC-601.SP | LV-601 | 0.90 | tags:LIC-601.OP; seed:LV-601 |
| PI-401 | D-401 | 0.90 | tags:PI-401; seed:PI-401 |
| PIC-201.MODE | PV-401 | 0.90 | tags:PIC-201.OP; seed:PV-401 |
| PIC-201.SP | PV-401 | 0.90 | tags:PIC-201.OP; seed:PV-401 |
| PIC-701.MODE | PV-701 | 0.90 | tags:PIC-701.OP; seed:PV-701 |
| PIC-701.PV | E-701 | 0.90 | tags:PIC-701.PV; doc:PROCESS_DESCRIPTION.md#Evaporation |
| PIC-701.SP | PV-701 | 0.90 | tags:PIC-701.OP; seed:PV-701 |
| TI-201 | R-201/bottom | 0.90 | tags:TI-201; doc:PROCESS_DESCRIPTION.md#HP synthesis loop (about 140 bar) |
| TI-202 | R-201/middle | 0.90 | tags:TI-202; seed:TI-202 |
| TI-203 | R-201/top | 0.90 | tags:TI-203; seed:TI-203 |
| TI-401 | D-401 | 0.90 | tags:TI-401; seed:TI-401 |
| TIC-701.MODE | TV-701 | 0.90 | tags:TIC-701.OP; seed:TV-701 |
| TIC-701.PV | E-701 | 0.90 | tags:TIC-701.PV; doc:PROCESS_DESCRIPTION.md#Evaporation |
| TIC-701.SP | TV-701 | 0.90 | tags:TIC-701.OP; seed:TV-701 |
| FIC-102.OP | FV-102 | 0.95 | tags:FIC-102.OP; seed:FV-102 |
| FIC-301.OP | FV-301 | 0.95 | tags:FIC-301.OP; seed:FV-301 |
| FIC-502.OP | FV-502 | 0.95 | tags:FIC-502.OP; seed:FV-502 |
| FV-102.POS | FV-102 | 0.95 | tags:FV-102.POS; seed:FV-102 |
| LIC-301.OP | LV-301 | 0.95 | tags:LIC-301.OP; seed:LV-301 |
| LIC-601.OP | LV-601 | 0.95 | tags:LIC-601.OP; seed:LV-601 |
| PIC-201.OP | PV-401 | 0.95 | tags:PIC-201.OP; seed:PV-401 |
| PIC-701.OP | PV-701 | 0.95 | tags:PIC-701.OP; seed:PV-701 |
| PV-401.POS | PV-401 | 0.95 | tags:PV-401.POS; seed:PV-401 |
| TIC-701.OP | TV-701 | 0.95 | tags:TIC-701.OP; seed:TV-701 |
