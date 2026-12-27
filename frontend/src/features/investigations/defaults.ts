import type {
  CapaAction,
  FishboneCause,
  InvestigationDraft,
  MissingEvidence,
  RootCause,
  RowListKey,
  WhyStep,
} from '../../types/api';

export function emptyDraft(): InvestigationDraft {
  return {
    title: '',
    status: 'draft',
    deviation_ref: null,
    product: null,
    batch_no: null,
    equipment: null,
    area: null,
    detected_on: null,
    severity: null,
    problem_statement: null,
    immediate_action: null,
    documents: [],
    why_steps: [],
    fishbone_causes: [],
    root_causes: [],
    missing_evidence: [],
    capa_actions: [],
  };
}

type RowOf = {
  why_steps: WhyStep;
  fishbone_causes: FishboneCause;
  root_causes: RootCause;
  missing_evidence: MissingEvidence;
  capa_actions: CapaAction;
};

/** A blank, user-authored row for the given list. */
export function newRow<K extends RowListKey>(list: K, nextLevel = 1): RowOf[K] {
  const rows: RowOf = {
    why_steps: { level: nextLevel, question: '', answer: '', evidence_ref: null, origin: 'user' },
    fishbone_causes: { category: 'method', cause: '', origin: 'user' },
    root_causes: {
      cause_type: 'root',
      description: '',
      confidence: null,
      status: 'suggested',
      source_snippet: null,
      origin: 'user',
    },
    missing_evidence: { item: '', reason: null, resolved: false, origin: 'user' },
    capa_actions: {
      capa_type: 'corrective',
      description: '',
      rationale: null,
      owner_role: null,
      due_in_days: null,
      effectiveness_check: null,
      origin: 'user',
    },
  };
  return rows[list];
}
