/** Types mirroring the backend Pydantic schemas (app/schemas). */

export type Origin = 'ai' | 'user';
export type Severity = 'minor' | 'major' | 'critical';
export type InvestigationStatus = 'draft' | 'under_review' | 'saved';
export type FishboneCategory =
  'man' | 'machine' | 'method' | 'material' | 'measurement' | 'environment';
export type CauseType = 'root' | 'contributing';
export type CauseStatus = 'suggested' | 'evidence_supported' | 'confirmed';
export type CapaType = 'corrective' | 'preventive';

export interface WhyStep {
  level: number;
  question: string;
  answer: string;
  evidence_ref: string | null;
  origin: Origin;
}

export interface FishboneCause {
  category: FishboneCategory;
  cause: string;
  origin: Origin;
}

export interface RootCause {
  cause_type: CauseType;
  description: string;
  confidence: number | null;
  status: CauseStatus;
  source_snippet: string | null;
  origin: Origin;
}

export interface MissingEvidence {
  item: string;
  reason: string | null;
  resolved: boolean;
  origin: Origin;
}

export interface CapaAction {
  capa_type: CapaType;
  description: string;
  rationale: string | null;
  owner_role: string | null;
  due_in_days: number | null;
  effectiveness_check: string | null;
  origin: Origin;
}

export interface SourceDocument {
  filename: string | null;
  mime_type: string | null;
  extracted_text: string;
}

/** The editable form; identical to the backend InvestigationIn payload. */
export interface InvestigationDraft {
  title: string;
  status: InvestigationStatus;
  deviation_ref: string | null;
  product: string | null;
  batch_no: string | null;
  equipment: string | null;
  area: string | null;
  detected_on: string | null;
  severity: Severity | null;
  problem_statement: string | null;
  immediate_action: string | null;
  documents: SourceDocument[];
  why_steps: WhyStep[];
  fishbone_causes: FishboneCause[];
  root_causes: RootCause[];
  missing_evidence: MissingEvidence[];
  capa_actions: CapaAction[];
}

export interface InvestigationSummary {
  id: string;
  rca_number: string;
  title: string;
  status: InvestigationStatus;
  product: string | null;
  batch_no: string | null;
  severity: Severity | null;
  updated_at: string;
}

export interface InvestigationOut extends InvestigationDraft {
  id: string;
  rca_number: string;
  created_at: string;
  updated_at: string;
}

export interface AnalysisResult extends InvestigationDraft {
  warnings: string[];
}

export interface IngestResponse {
  filename: string | null;
  mime_type: string;
  text: string;
  char_count: number;
}

/** Server-sent events emitted by POST /analyze. */
export type AnalysisEvent =
  | { event: 'progress'; node: string; label: string }
  | { event: 'result'; data: AnalysisResult }
  | { event: 'error'; message: string };

/** List fields of the draft that hold editable rows. */
export type RowListKey =
  'why_steps' | 'fishbone_causes' | 'root_causes' | 'missing_evidence' | 'capa_actions';

/** Scalar header fields of the draft. */
export type HeaderFieldKey =
  | 'title'
  | 'deviation_ref'
  | 'product'
  | 'batch_no'
  | 'equipment'
  | 'area'
  | 'detected_on'
  | 'severity'
  | 'problem_statement'
  | 'immediate_action';
