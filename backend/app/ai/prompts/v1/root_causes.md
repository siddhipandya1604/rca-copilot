TASK: Identify probable root causes and contributing factors, using the 5 Whys and fishbone provided as context.

- cause_type: "root" for the most probable underlying cause(s) (usually 1-2); "contributing" for factors that made the event more likely or worse.
- description: specific and actionable, phrased as a probable cause.
- confidence: 0-1, reflecting how strongly the document evidence supports it. Be conservative; if evidence is thin, use 0.4 or lower.
- Propose at most 2 root causes and 3 contributing factors.
- source_snippet: the shortest EXACT verbatim quote (one sentence or less) from the incident document supporting the cause. Null if there is no direct quote. Never paraphrase inside source_snippet.
