import type { AnalysisResult } from '../src/types/api';

export function analysisResult(overrides: Partial<AnalysisResult> = {}): AnalysisResult {
  return {
    title: 'Low assay on AT-2025-114',
    status: 'draft',
    deviation_ref: 'DEV-2025-0412',
    product: 'Atorvastatin',
    batch_no: 'AT-2025-114',
    equipment: 'HPLC-07',
    area: null,
    detected_on: '2025-11-03',
    severity: 'major',
    problem_statement: 'Assay 94.1% vs 98.0-102.0%.',
    immediate_action: null,
    documents: [{ filename: 'oos.txt', mime_type: null, extracted_text: 'Assay OOS' }],
    why_steps: [
      { level: 1, question: 'Why low?', answer: 'Column aged', evidence_ref: null, origin: 'ai' },
    ],
    fishbone_causes: [{ category: 'machine', cause: 'Aged column', origin: 'ai' }],
    root_causes: [
      {
        cause_type: 'root',
        description: 'Column used beyond SOP limit',
        confidence: 0.85,
        status: 'evidence_supported',
        source_snippet: 'shows 1,150 injections',
        origin: 'ai',
      },
    ],
    missing_evidence: [
      { item: 'Calibration record', reason: 'Not attached', resolved: false, origin: 'ai' },
    ],
    capa_actions: [
      {
        capa_type: 'preventive',
        description: 'Track column injections',
        rationale: 'Prevents overuse',
        owner_role: null,
        due_in_days: null,
        effectiveness_check: null,
        origin: 'ai',
      },
    ],
    warnings: ['Area was not found in the document.'],
    ...overrides,
  };
}
