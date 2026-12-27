import { createSlice, type PayloadAction } from '@reduxjs/toolkit';

import type {
  AnalysisResult,
  HeaderFieldKey,
  InvestigationDraft,
  InvestigationOut,
  RowListKey,
} from '../../types/api';
import { emptyDraft, newRow } from './defaults';

export type FieldOrigin = 'ai' | 'edited';

export interface FormState {
  form: InvestigationDraft;
  id: string | null;
  rcaNumber: string | null;
  /** Which header fields the AI filled, and which of those the user has since changed. */
  fieldOrigin: Partial<Record<HeaderFieldKey, FieldOrigin>>;
  warnings: string[];
  /** Confirmation shown after a save; cleared by the next edit. */
  saveNotice: string | null;
}

export const HEADER_FIELDS: HeaderFieldKey[] = [
  'title',
  'deviation_ref',
  'product',
  'batch_no',
  'equipment',
  'area',
  'detected_on',
  'severity',
  'problem_statement',
  'immediate_action',
];

const initialState: FormState = {
  form: emptyDraft(),
  id: null,
  rcaNumber: null,
  fieldOrigin: {},
  warnings: [],
  saveNotice: null,
};

type Row = Record<string, unknown> & { origin: 'ai' | 'user' };

/** Strips server-only keys so the draft matches the backend input payload. */
function toDraft(source: InvestigationDraft): InvestigationDraft {
  const draft = emptyDraft();
  (Object.keys(draft) as (keyof InvestigationDraft)[]).forEach((key) => {
    (draft as unknown as Record<string, unknown>)[key] = source[key];
  });
  return draft;
}

const formSlice = createSlice({
  name: 'form',
  initialState,
  reducers: {
    resetForm: () => initialState,

    loadInvestigation(state, action: PayloadAction<InvestigationOut>) {
      state.form = toDraft(action.payload);
      state.id = action.payload.id;
      state.rcaNumber = action.payload.rca_number;
      state.fieldOrigin = {};
      state.warnings = [];
    },

    /** Replaces the form with AI output and marks every filled header field as AI-sourced. */
    applyAnalysis(state, action: PayloadAction<AnalysisResult>) {
      const { warnings, ...draft } = action.payload;
      state.form = toDraft(draft);
      state.warnings = warnings;
      state.saveNotice = null;
      state.fieldOrigin = {};
      for (const field of HEADER_FIELDS) {
        if (draft[field]) state.fieldOrigin[field] = 'ai';
      }
    },

    setHeaderField(state, action: PayloadAction<{ field: HeaderFieldKey; value: string | null }>) {
      const { field, value } = action.payload;
      (state.form as unknown as Record<string, unknown>)[field] = value === '' ? null : value;
      if (state.fieldOrigin[field]) state.fieldOrigin[field] = 'edited';
      state.saveNotice = null;
    },

    setStatus(state, action: PayloadAction<InvestigationDraft['status']>) {
      state.form.status = action.payload;
    },

    /** Edits a row; an AI row becomes a user-reviewed row once changed. */
    updateRow(
      state,
      action: PayloadAction<{ list: RowListKey; index: number; patch: Record<string, unknown> }>,
    ) {
      const { list, index, patch } = action.payload;
      const row = (state.form[list] as unknown as Row[])[index];
      if (!row) return;
      Object.assign(row, patch);
      row.origin = 'user';
      state.saveNotice = null;
    },

    addRow(state, action: PayloadAction<{ list: RowListKey; fishboneCategory?: string }>) {
      const { list } = action.payload;
      const rows = state.form[list] as unknown as Row[];
      const row = newRow(list, rows.length + 1) as unknown as Row;
      if (list === 'fishbone_causes' && action.payload.fishboneCategory) {
        row.category = action.payload.fishboneCategory;
      }
      rows.push(row);
      state.saveNotice = null;
    },

    removeRow(state, action: PayloadAction<{ list: RowListKey; index: number }>) {
      (state.form[action.payload.list] as unknown[]).splice(action.payload.index, 1);
      state.saveNotice = null;
    },

    markSaved(state, action: PayloadAction<{ id: string; rcaNumber: string }>) {
      state.id = action.payload.id;
      state.rcaNumber = action.payload.rcaNumber;
      state.saveNotice = `Saved as ${action.payload.rcaNumber}.`;
    },
  },
});

export const {
  resetForm,
  loadInvestigation,
  applyAnalysis,
  setHeaderField,
  setStatus,
  updateRow,
  addRow,
  removeRow,
  markSaved,
} = formSlice.actions;
export default formSlice.reducer;
