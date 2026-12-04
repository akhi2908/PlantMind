# P&ID AMM-PID-001: Ammonia synthesis plant

| Document number | Revision | Date | Owner | Prepared by |
|---|---|---|---|---|
| AMM-PID-001 | A | 2025-08-20 | Demo Fertilizers, Technical Department | Engineering, drawing office |

**Revision history**

| Rev | Date | Change |
|---|---|---|
| A | 2025-08-20 | Issued for operation |

## 1. Equipment list

| Equipment | Description | Class | Unit |
|---|---|---|---|
| K-401 | Makeup gas compressor | Compressor | Makeup gas |
| FV-101 | Makeup gas flow control valve | Control valve | Makeup gas |
| K-402 | Recycle compressor | Compressor | Recycle compression |
| R-501 | Synthesis converter | Reactor (vessel with catalyst or reaction) | Converter |
| TV-301 | Bed 1 quench valve | Control valve | Converter |
| TV-302 | Bed 2 quench valve | Control valve | Converter |
| TV-303 | Bed 3 quench valve | Control valve | Converter |
| H-502 | Feed/effluent preheater | Heat exchanger | Heat recovery and cooling |
| H-501 | Steam generator | Heat exchanger | Heat recovery and cooling |
| E-503 | Interchanger | Heat exchanger | Heat recovery and cooling |
| H-583 | Water cooler | Heat exchanger | Heat recovery and cooling |
| V-502 | Product separator | Vessel | Separation and purge |
| LV-501 | Product level control valve | Control valve | Separation and purge |
| FV-503 | Purge gas flow control valve | Control valve | Separation and purge |

## 2. Line list (process flow)

| Line | From | To |
|---|---|---|
| AMM-PID-001-L01 | K-401 Makeup gas compressor | K-402 Recycle compressor |
| AMM-PID-001-L02 | K-402 Recycle compressor | E-503 Interchanger |
| AMM-PID-001-L03 | E-503 Interchanger | H-502 Feed/effluent preheater |
| AMM-PID-001-L04 | H-502 Feed/effluent preheater | R-501 Synthesis converter |
| AMM-PID-001-L05 | R-501 Synthesis converter | H-501 Steam generator |
| AMM-PID-001-L06 | H-501 Steam generator | H-583 Water cooler |
| AMM-PID-001-L07 | H-583 Water cooler | V-502 Product separator |
| AMM-PID-001-L08 | V-502 Product separator | K-402 Recycle compressor |

## 3. Control loops

| Loop | Measured variable | Final control element |
|---|---|---|
| FIC-101 | FIC-101.PV | FV-101 Makeup gas flow control valve |
| TIC-301 | TIC-301.PV | TV-301 Bed 1 quench valve |
| TIC-302 | TIC-302.PV | TV-302 Bed 2 quench valve |
| TIC-303 | TIC-303.PV | TV-303 Bed 3 quench valve |
| LIC-501 | LIC-501.PV | LV-501 Product level control valve |
| FIC-503 | FIC-503.PV | FV-503 Purge gas flow control valve |
| AIC-502 | AIC-502.PV | V-502 Product separator |

## 4. Instrument list

| Instrument | Tags | Service | Located on |
|---|---|---|---|
| FIC-101 | FIC-101.MODE, FIC-101.OP, FIC-101.PV, FIC-101.SP | Makeup gas flow | FV-101 |
| AI-101 | AI-101 | Makeup gas H2/N2 ratio | K-401 |
| AI-102 | AI-102 | Makeup gas inerts (CH4 + Ar) | K-401 |
| AI-103 | AI-103 | Makeup gas oxygenates (CO + CO2) | K-401 |
| JI-101 | JI-101 | Makeup gas compressor power | K-401 |
| SIC-201 | SIC-201.PV, SIC-201.SP | Recycle compressor speed | K-402 |
| FI-201 | FI-201 | Converter feed flow | K-402 |
| PI-201 | PI-201 | Converter inlet pressure | K-402 |
| JI-201 | JI-201 | Recycle compressor power | K-402 |
| TI-300 | TI-300 | Converter feed (quench gas) temperature | R-501 |
| TI-301 | TI-301 | Preheater H-502 cold outlet temperature | H-502 |
| TIC-301 | TIC-301.MODE, TIC-301.OP, TIC-301.PV, TIC-301.SP | Bed 1 inlet temperature | R-501, TV-301 |
| TV-301 | TV-301.POS | Quench 1 valve position | TV-301 |
| TI-311 | TI-311 | Bed 1 middle temperature | R-501 |
| TI-312 | TI-312 | Bed 1 outlet temperature | R-501 |
| TIC-302 | TIC-302.MODE, TIC-302.OP, TIC-302.PV, TIC-302.SP | Bed 2 inlet temperature | R-501, TV-302 |
| TV-302 | TV-302.POS | Quench 2 valve position | TV-302 |
| TI-321 | TI-321 | Bed 2 middle temperature | R-501 |
| TI-322 | TI-322 | Bed 2 outlet temperature | R-501 |
| TIC-303 | TIC-303.MODE, TIC-303.OP, TIC-303.PV, TIC-303.SP | Bed 3 inlet temperature | R-501, TV-303 |
| TV-303 | TV-303.POS | Quench 3 valve position | TV-303 |
| TI-331 | TI-331 | Bed 3 middle temperature | R-501 |
| TI-332 | TI-332 | Converter outlet temperature | R-501 |
| AI-301 | AI-301 | Converter outlet NH3 | R-501 |
| TI-401 | TI-401 | Preheater H-502 hot outlet temperature | H-502 |
| TI-402 | TI-402 | Steam generator H-501 gas outlet temperature | H-501 |
| FI-401 | FI-401 | LP steam generated in H-501 | H-501 |
| TI-403 | TI-403 | Interchanger hot outlet temperature | E-503 |
| TI-404 | TI-404 | Water cooler H-583 gas outlet temperature | H-583 |
| TI-405 | TI-405 | Cooling water supply temperature | H-583 |
| TI-406 | TI-406 | Cooling water return temperature | H-583 |
| PI-501 | PI-501 | Separator V-502 pressure | V-502 |
| TI-501 | TI-501 | Separator V-502 temperature | V-502 |
| LIC-501 | LIC-501.MODE, LIC-501.OP, LIC-501.PV, LIC-501.SP | Separator V-502 level | LV-501, V-502 |
| LV-501 | LV-501.POS | Product valve position | LV-501 |
| FI-502 | FI-502 | Liquid ammonia product flow | LV-501 |
| FIC-503 | FIC-503.MODE, FIC-503.OP, FIC-503.PV, FIC-503.SP | Purge gas flow | FV-503 |
| AI-501 | AI-501 | Loop gas inerts (CH4 + Ar) | V-502 |
| AIC-502 | AIC-502.MODE, AIC-502.OP, AIC-502.PV, AIC-502.SP | Loop gas H2/N2 ratio | V-502 |
| AI-503 | AI-503 | Loop gas NH3 | V-502 |
