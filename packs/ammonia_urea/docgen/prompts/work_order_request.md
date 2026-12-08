Write the body of a maintenance work order request as the maintenance planner entered it in the CMMS, {raise_note}.

Work order: {title}
Priority: {priority}. Craft: {craft}.
Equipment: {equipment}

Condition monitoring case: {case_title}, opened at {opened} with confidence {confidence}.
Suspected failure mode: {failure_mode}
{failure_mode_text}

Alarms on this case so far (time, message):
{alerts}
{remaining_life}
Sections, in this order: `## Reason for request` (what condition monitoring saw, in the planner's words, citing the
alarms and tags), `## Scope of work` (the inspections and checks that would confirm or rule out the suspected failure
mode on this equipment, as a numbered list), `## Safety and isolation` (short), `## Notes for the technician`
(one or two lines). About 200 to 300 words. Plain and practical; a planner's text, not a report.
