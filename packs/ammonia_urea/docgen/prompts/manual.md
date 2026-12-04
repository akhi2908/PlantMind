Write the operation and maintenance manual for the **{class_name}** equipment class ({class_code}, ISO 14224 class
{iso_code}) in the {plant_name}. It covers these items:

{equipment_list}

Known failure modes for this class, with their symptoms (generic and plant-specific):

{failure_modes}

Use exactly these sections:

## 1. Scope and description
What the equipment does in this plant, design and construction typical for this service, its components.
## 2. Instrumentation and protection
The tags on these items (table: tag, measures, normal value from the baseline where given), alarms and trips that are
typical for this service, described qualitatively where no limit is given.
## 3. Normal operation
What to watch, normal values, how the item interacts with the rest of the loop, start-up and shutdown notes specific
to the equipment (the unit SOPs cover the full sequence).
## 4. Maintenance
### 4.1 Preventive maintenance intervals
Write only the single line `<!-- MAINTENANCE_INTERVALS -->` in this subsection: the document system inserts the
controlled interval table there. Do not state any interval values anywhere else in the manual.
Then 2 to 4 further subsections on maintenance practice: inspection methods, condition monitoring, isolation and
safety precautions, acceptance criteria after work.
## 5. Failure modes and troubleshooting
One `###` subsection per failure mode above (and any other common ones for this class): mechanism, early symptoms
as they appear on the tags, how to confirm it, typical causes, corrective action. End with a troubleshooting table
(symptom, possible causes, checks).
## 6. Spare parts and consumables
Typical critical spares for this class (no stock levels or prices).

Length: about 2,500 to 3,500 words.
