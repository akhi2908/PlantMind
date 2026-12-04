# Onboarding draft for AMM: review

Validator: passed after 1 attempt(s); cost $0.31.

## Check these first

| Item | Proposal | Confidence | Reason |
| --- | --- | --- | --- |
| tags AIC-502.SP, AIC-502.OP, AIC-502.MODE | Owner K-401 (makeup gas compressor) as nearest in-boundary owner | 0.40 | AIC-502 trims front-end air outside this plant; its final control element is not in the seed or documents. Reviewer should decide whether to keep K-401 or add an external placeholder for the front-end trim. |
| tags AIC-502.PV, AI-501, AI-503 | Owner V-502 (loop gas sampled from separator vapour) | 0.50 | Descriptions say only 'loop gas'; the sample point (separator vapour, recycle compressor suction/discharge or converter inlet) is not stated. Seed guessed FV-101/FV-503, which are valves and unlikely sample points. |
| feed V-502 -> FV-503 | Purge taken from separator vapour | 0.50 | Documents mention a purge but not its take-off point. |
| components brg and seal on K-401 and K-402 | Generic bearing and seal components | 0.50 | Usual maintainable parts of compressors; no source confirms their configuration and no tags are attached. Drivers (motor or turbine) are not described and were not added. |
| tags AI-101, AI-102, AI-103 | Owner K-401 (makeup gas stream) | 0.55 | Makeup gas analysers; exact sample point (compressor suction/discharge or the FV-101 line) not given. Seed guessed FV-101. |
| tag FI-201 | Owner K-402 (converter feed = recycle compressor throughput) | 0.60 | Converter feed flow could alternatively be assigned to R-501 or E-503 (the equipment it leaves); doc says converter feed is proportional to recycle compressor speed. Seed guessed H-502. |
| tag PI-201 | Owner R-501 (converter inlet) | 0.60 | Described as converter inlet pressure but numbered in the 200 (recycle) series and drawn near E-503; may be recycle compressor discharge. |
| tag TI-300 | Owner R-501 (converter feed / quench gas) | 0.60 | Measured in the cold converter feed line, which is also the interchanger E-503 cold outlet; seed guessed TV-303. |
| feeds K-401 -> FV-101 -> V-502 | Makeup compressor discharges through FV-101 into the loop at V-502 | 0.60 | Doc says makeup joins at V-502 but does not state whether FV-101 is upstream or downstream of K-401. |
| tag FI-502 | Owner V-502 (liquid product leaving the separator) | 0.70 | Product flow passes through LV-501; assigned to the separator whose liquid throughput it measures. |
| tag TI-405 | Owner H-583 | 0.70 | Cooling water supply temperature may be a header measurement rather than a cooler measurement. |
| equipment H-501 | Class heat_exchanger | 0.70 | Process-gas waste-heat steam generator; could be classed as fired_heater (Heater and boiler) under the plant's convention. |
| feeds E-503 -> TV-301/302/303 and E-503 -> H-502 | Converter feed leaves the interchanger cold side and splits to the quench valves and H-502 | 0.75 | Inferred from the flowsheet and quench description; split point not explicitly drawn. |
| tags TI-321, TI-322, TI-331 | Owners R-501/bed2 and R-501/bed3 per tag descriptions | 0.85 | Seed nearest-equipment guesses (TV-302, TV-303) contradict the tag descriptions; descriptions were followed. |
| equipment K-401 | Makeup gas compressor in unit makeup | 0.85 | Only seed and JI-101 description support it; the process description does not mention a makeup compressor explicitly. |

## Tag assignments

| Tag | Owner | Confidence | Sources |
| --- | --- | --- | --- |
| AIC-502.MODE | K-401 | 0.40 | tags:AIC-502.OP; doc:PROCESS_DESCRIPTION.md#Loop material balance |
| AIC-502.OP | K-401 | 0.40 | tags:AIC-502.OP; doc:PROCESS_DESCRIPTION.md#Loop material balance |
| AIC-502.SP | K-401 | 0.40 | tags:AIC-502.OP; doc:PROCESS_DESCRIPTION.md#Loop material balance |
| AI-501 | V-502 | 0.50 | tags:AI-501 |
| AI-503 | V-502 | 0.50 | tags:AI-503; doc:PROCESS_DESCRIPTION.md#Heat recovery and separation |
| AIC-502.PV | V-502 | 0.50 | tags:AIC-502.PV; doc:PROCESS_DESCRIPTION.md#Loop material balance |
| AI-101 | K-401 | 0.55 | tags:AI-101; seed:AI-101 |
| AI-102 | K-401 | 0.55 | tags:AI-102; seed:AI-102 |
| AI-103 | K-401 | 0.55 | tags:AI-103; seed:AI-103 |
| FI-201 | K-402 | 0.60 | tags:FI-201; doc:PROCESS_DESCRIPTION.md#Recycle compressor |
| PI-201 | R-501 | 0.60 | tags:PI-201 |
| TI-300 | R-501 | 0.60 | tags:TI-300; doc:PROCESS_DESCRIPTION.md#Converter |
| FI-502 | V-502 | 0.70 | tags:FI-502; doc:PROCESS_DESCRIPTION.md#Unit and flowsheet |
| TI-405 | H-583 | 0.70 | tags:TI-405; seed:TI-405 |
| TI-406 | H-583 | 0.80 | tags:TI-406; seed:TI-406; doc:PROCESS_DESCRIPTION.md#Heat recovery and separation |
| AI-301 | R-501 | 0.85 | tags:AI-301 |
| TI-321 | R-501/bed2 | 0.85 | tags:TI-321 |
| TI-322 | R-501/bed2 | 0.85 | tags:TI-322 |
| TI-331 | R-501/bed3 | 0.85 | tags:TI-331 |
| TI-332 | R-501 | 0.85 | tags:TI-332 |
| TI-403 | E-503 | 0.85 | tags:TI-403 |
| FI-401 | H-501 | 0.90 | tags:FI-401; seed:FI-401 |
| FIC-101.PV | FV-101 | 0.90 | tags:FIC-101.OP; seed:FV-101 |
| FIC-503.PV | FV-503 | 0.90 | tags:FIC-503.OP; seed:FV-503 |
| JI-101 | K-401 | 0.90 | tags:JI-101; seed:JI-101 |
| TI-301 | H-502 | 0.90 | tags:TI-301 |
| TI-311 | R-501/bed1 | 0.90 | tags:TI-311; seed:TI-311 |
| TI-312 | R-501/bed1 | 0.90 | tags:TI-312; seed:TI-312 |
| TI-401 | H-502 | 0.90 | tags:TI-401; seed:TI-401 |
| TI-402 | H-501 | 0.90 | tags:TI-402; seed:TI-402 |
| TI-404 | H-583 | 0.90 | tags:TI-404 |
| TIC-301.PV | R-501/bed1 | 0.90 | tags:TIC-301.PV; doc:PROCESS_DESCRIPTION.md#Converter |
| TIC-302.PV | R-501/bed2 | 0.90 | tags:TIC-302.PV; doc:PROCESS_DESCRIPTION.md#Converter |
| TIC-303.PV | R-501/bed3 | 0.90 | tags:TIC-303.PV; doc:PROCESS_DESCRIPTION.md#Converter |
| FIC-101.MODE | FV-101 | 0.95 | tags:FIC-101.OP; seed:FV-101 |
| FIC-101.OP | FV-101 | 0.95 | tags:FIC-101.OP; seed:FV-101 |
| FIC-101.SP | FV-101 | 0.95 | tags:FIC-101.OP; seed:FV-101 |
| FIC-503.MODE | FV-503 | 0.95 | tags:FIC-503.OP; seed:FV-503 |
| FIC-503.OP | FV-503 | 0.95 | tags:FIC-503.OP; seed:FV-503 |
| FIC-503.SP | FV-503 | 0.95 | tags:FIC-503.OP; seed:FV-503 |
| JI-201 | K-402 | 0.95 | tags:JI-201; seed:JI-201 |
| LIC-501.MODE | LV-501 | 0.95 | tags:LIC-501.OP; seed:LV-501 |
| LIC-501.OP | LV-501 | 0.95 | tags:LIC-501.OP; seed:LV-501 |
| LIC-501.PV | V-502 | 0.95 | tags:LIC-501.PV; seed:LIC-501.PV |
| LIC-501.SP | LV-501 | 0.95 | tags:LIC-501.OP; seed:LV-501 |
| LV-501.POS | LV-501 | 0.95 | tags:LV-501.POS; seed:LV-501 |
| PI-501 | V-502 | 0.95 | tags:PI-501; seed:PI-501 |
| SIC-201.PV | K-402 | 0.95 | tags:SIC-201.PV; seed:SIC-201.PV; doc:PROCESS_DESCRIPTION.md#Recycle compressor |
| SIC-201.SP | K-402 | 0.95 | tags:SIC-201.SP; seed:SIC-201.SP |
| TI-501 | V-502 | 0.95 | tags:TI-501; seed:TI-501 |
| TIC-301.MODE | TV-301 | 0.95 | tags:TIC-301.OP; seed:TV-301 |
| TIC-301.OP | TV-301 | 0.95 | tags:TIC-301.OP; seed:TV-301 |
| TIC-301.SP | TV-301 | 0.95 | tags:TIC-301.OP; seed:TV-301 |
| TIC-302.MODE | TV-302 | 0.95 | tags:TIC-302.OP; seed:TV-302 |
| TIC-302.OP | TV-302 | 0.95 | tags:TIC-302.OP; seed:TV-302 |
| TIC-302.SP | TV-302 | 0.95 | tags:TIC-302.OP; seed:TV-302 |
| TIC-303.MODE | TV-303 | 0.95 | tags:TIC-303.OP; seed:TV-303 |
| TIC-303.OP | TV-303 | 0.95 | tags:TIC-303.OP; seed:TV-303 |
| TIC-303.SP | TV-303 | 0.95 | tags:TIC-303.OP; seed:TV-303 |
| TV-301.POS | TV-301 | 0.95 | tags:TV-301.POS; seed:TV-301 |
| TV-302.POS | TV-302 | 0.95 | tags:TV-302.POS; seed:TV-302 |
| TV-303.POS | TV-303 | 0.95 | tags:TV-303.POS; seed:TV-303 |
