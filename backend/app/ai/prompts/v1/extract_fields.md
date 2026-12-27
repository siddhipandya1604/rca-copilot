TASK: Extract the header fields of the investigation form from the incident document.

- title: a short descriptive title (max 12 words) built from the facts.
- detected_on: the date the event was detected, as an ISO date (YYYY-MM-DD). Null if not stated.
- severity: minor, major or critical ONLY if the document states or clearly implies a classification; otherwise null.
- problem_statement: 2-4 factual sentences: what happened, where, versus what requirement.
- immediate_action: containment or immediate actions already taken, if any.
- All other fields: copy as stated, else null.
