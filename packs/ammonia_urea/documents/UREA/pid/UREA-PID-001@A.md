# P&ID UREA-PID-001: Urea plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| UREA-PID-001 | A | 2025-08-20 | Demo Fertilizers, Technical Department | Engineering, drawing office |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| A | 2025-08-20 | Issued for operation |

## 1. Equipment list

| Equipment | Description | Class | Unit |
|---|---|---|---|
| K-101 | CO2 compressor | Compressor | CO2 compression |
| T-100 | NH3 storage | Storage tank | NH3 storage and supply |
| FV-102 | Fresh NH3 control valve (FIC-102) | Control valve | NH3 storage and supply |
| E-201 | HP stripper | Heat exchanger | HP synthesis loop |
| FV-301 | HP steam to stripper control valve (FIC-301) | Control valve | HP synthesis loop |
| LV-301 | Stripper bottoms let-down valve (LIC-301) | Control valve | HP synthesis loop |
| E-202 | HP carbamate condenser | Heat exchanger | HP synthesis loop |
| D-401 | HP condenser LP steam drum | Vessel | HP synthesis loop |
| PV-401 | Condenser steam drum export valve (PIC-201) | Control valve | HP synthesis loop |
| R-201 | Urea reactor | Reactor (vessel with catalyst or reaction) | HP synthesis loop |
| E-501 | LP decomposer and carbamate condenser | Heat exchanger | LP recirculation |
| FV-502 | Process water control valve (FIC-502) | Control valve | LP recirculation |
| T-501 | Carbamate tank | Vessel | LP recirculation |
| LV-501 | Carbamate recycle pump (variable speed) | Pump | LP recirculation |
| T-601 | Urea solution tank | Vessel | Evaporation |
| LV-601 | Evaporator feed valve (LIC-601) | Control valve | Evaporation |
| E-701 | Vacuum evaporator | Heat exchanger | Evaporation |
| TV-701 | Evaporator LP steam valve (TIC-701) | Control valve | Evaporation |
| PV-701 | Evaporator vacuum valve (PIC-701) | Control valve | Evaporation |

## 2. Line list (process flow)

| Line | From | To |
|---|---|---|
| UREA-PID-001-L01 | K-101 CO2 compressor | E-201 HP stripper |
| UREA-PID-001-L02 | T-100 NH3 storage | FV-102 Fresh NH3 control valve (FIC-102) |
| UREA-PID-001-L03 | FV-102 Fresh NH3 control valve (FIC-102) | E-202 HP carbamate condenser |
| UREA-PID-001-L04 | R-201 Urea reactor | E-201 HP stripper |
| UREA-PID-001-L05 | FV-301 HP steam to stripper control valve (FIC-301) | E-201 HP stripper |
| UREA-PID-001-L06 | E-201 HP stripper | E-202 HP carbamate condenser |
| UREA-PID-001-L07 | E-202 HP carbamate condenser | R-201 Urea reactor |
| UREA-PID-001-L08 | E-202 HP carbamate condenser | D-401 HP condenser LP steam drum |
| UREA-PID-001-L09 | D-401 HP condenser LP steam drum | PV-401 Condenser steam drum export valve (PIC-201) |
| UREA-PID-001-L10 | E-201 HP stripper | LV-301 Stripper bottoms let-down valve (LIC-301) |
| UREA-PID-001-L11 | LV-301 Stripper bottoms let-down valve (LIC-301) | E-501 LP decomposer and carbamate condenser |
| UREA-PID-001-L12 | FV-502 Process water control valve (FIC-502) | E-501 LP decomposer and carbamate condenser |
| UREA-PID-001-L13 | E-501 LP decomposer and carbamate condenser | T-501 Carbamate tank |
| UREA-PID-001-L14 | T-501 Carbamate tank | LV-501 Carbamate recycle pump (variable speed) |
| UREA-PID-001-L15 | LV-501 Carbamate recycle pump (variable speed) | E-202 HP carbamate condenser |
| UREA-PID-001-L16 | E-501 LP decomposer and carbamate condenser | T-601 Urea solution tank |
| UREA-PID-001-L17 | T-601 Urea solution tank | LV-601 Evaporator feed valve (LIC-601) |
| UREA-PID-001-L18 | LV-601 Evaporator feed valve (LIC-601) | E-701 Vacuum evaporator |
| UREA-PID-001-L19 | TV-701 Evaporator LP steam valve (TIC-701) | E-701 Vacuum evaporator |
| UREA-PID-001-L20 | E-701 Vacuum evaporator | PV-701 Evaporator vacuum valve (PIC-701) |

## 3. Control loops

| Loop | Measured variable | Final control element |
|---|---|---|
| PIC-100 | PIC-100.PV | K-101 CO2 compressor |
| FIC-102 | FIC-102.PV | FV-102 Fresh NH3 control valve (FIC-102) |
| AIC-201 | AIC-201.PV | R-201 Urea reactor |
| PIC-201 | PIC-201.PV | E-202 HP carbamate condenser |
| FIC-301 | FIC-301.PV | FV-301 HP steam to stripper control valve (FIC-301) |
| LIC-301 | LIC-301.PV | LV-301 Stripper bottoms let-down valve (LIC-301) |
| LIC-501 | LIC-501.PV | T-501 Carbamate tank |
| FIC-502 | FIC-502.PV | E-501 LP decomposer and carbamate condenser |
| LIC-601 | LIC-601.PV | LV-601 Evaporator feed valve (LIC-601) |
| TIC-701 | TIC-701.PV | TV-701 Evaporator LP steam valve (TIC-701) |
| PIC-701 | PIC-701.PV | PV-701 Evaporator vacuum valve (PIC-701) |

## 4. Instrument list

| Instrument | Tags | Service | Located on |
|---|---|---|---|
| FI-100 | FI-100 | CO2 from the ammonia plant | K-101 |
| PIC-100 | PIC-100.MODE, PIC-100.OP, PIC-100.PV, PIC-100.SP | CO2 compressor suction pressure | K-101 |
| FV-101 | FV-101.POS | CO2 compressor capacity (guide vanes) | K-101 |
| FI-101 | FI-101 | Fresh CO2 to the HP stripper | K-101 |
| FI-103 | FI-103 | CO2 vented from the suction header | K-101 |
| FI-104 | FI-104 | NH3 from the ammonia plant to storage | T-100 |
| LI-100 | LI-100 | NH3 storage inventory | T-100 |
| FI-105 | FI-105 | NH3 export from storage to ships | T-100 |
| FIC-102 | FIC-102.MODE, FIC-102.OP, FIC-102.PV, FIC-102.SP | Fresh NH3 flow to the HP condenser | FV-102 |
| FV-102 | FV-102.POS | NH3 valve position | FV-102 |
| AIC-201 | AIC-201.MODE, AIC-201.OP, AIC-201.PV, AIC-201.SP | Reactor outlet N/C ratio | R-201 |
| PIC-201 | PIC-201.MODE, PIC-201.OP, PIC-201.PV, PIC-201.SP | Synthesis pressure | E-202 |
| PV-401 | PV-401.POS | Condenser steam export valve position | PV-401 |
| TI-200 | TI-200 | Reactor inlet (condenser outlet) temperature | E-202 |
| TI-201 | TI-201 | Reactor bottom section temperature | R-201 |
| TI-202 | TI-202 | Reactor middle section temperature | R-201 |
| TI-203 | TI-203 | Reactor top (outlet) temperature | R-201 |
| PI-401 | PI-401 | Condenser steam drum pressure | D-401 |
| TI-401 | TI-401 | Condenser steam drum temperature | D-401 |
| FI-401 | FI-401 | LP steam export from the condenser drum | D-401 |
| FIC-301 | FIC-301.MODE, FIC-301.OP, FIC-301.PV, FIC-301.SP | HP steam to the stripper | FV-301 |
| LIC-301 | LIC-301.MODE, LIC-301.OP, LIC-301.PV, LIC-301.SP | Stripper bottom level | E-201, LV-301 |
| FI-301 | FI-301 | Stripper bottoms to LP section | E-201 |
| LIC-501 | LIC-501.MODE, LIC-501.OP, LIC-501.PV, LIC-501.SP | Carbamate tank level | T-501 |
| FI-501 | FI-501 | Carbamate recycle to the HP scrubber | LV-501 |
| FIC-502 | FIC-502.MODE, FIC-502.OP, FIC-502.PV, FIC-502.SP | Process water to the LP carbamate condenser | E-501 |
| LIC-601 | LIC-601.MODE, LIC-601.OP, LIC-601.PV, LIC-601.SP | Urea solution tank level | LV-601, T-601 |
| FI-601 | FI-601 | Urea solution to the evaporator | T-601 |
| TIC-701 | TIC-701.MODE, TIC-701.OP, TIC-701.PV, TIC-701.SP | Evaporator melt temperature | E-701, TV-701 |
| PIC-701 | PIC-701.MODE, PIC-701.OP, PIC-701.PV, PIC-701.SP | Evaporator pressure | E-701, PV-701 |
| FI-701 | FI-701 | LP steam to the evaporator | E-701 |
| FI-702 | FI-702 | Urea melt to finishing | E-701 |
| AI-701 | AI-701 | Urea melt concentration | E-701 |
| AI-702 | AI-702 | Urea melt biuret (lab) | E-701 |
