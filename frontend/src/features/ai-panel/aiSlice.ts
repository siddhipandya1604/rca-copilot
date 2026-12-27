import { createAsyncThunk, createSlice, type PayloadAction } from '@reduxjs/toolkit';

import { streamAnalysis } from '../../services/sse';
import { applyAnalysis } from '../investigations/formSlice';

export interface AnalysisStep {
  node: string;
  label: string;
}

/** Display order of workflow steps; `node` matches the backend graph node names. */
export const ANALYSIS_STEPS: AnalysisStep[] = [
  { node: 'extract_fields', label: 'Extracting incident details' },
  { node: 'five_whys', label: 'Building 5 Whys analysis' },
  { node: 'fishbone', label: 'Building fishbone (6M) analysis' },
  { node: 'identify_causes', label: 'Identifying probable root causes' },
  { node: 'evidence_gaps', label: 'Detecting missing evidence' },
  { node: 'capa', label: 'Recommending CAPA' },
];

export type AiStatus = 'idle' | 'analyzing' | 'done' | 'error';

export interface AiState {
  status: AiStatus;
  completedNodes: string[];
  sourceText: string;
  filename: string | null;
  error: string | null;
}

const initialState: AiState = {
  status: 'idle',
  completedNodes: [],
  sourceText: '',
  filename: null,
  error: null,
};

/** Streams the analysis and writes the result into the form when it arrives. */
export const runAnalysis = createAsyncThunk<void, void, { state: { ai: AiState } }>(
  'ai/runAnalysis',
  async (_, { dispatch, getState }) => {
    const { sourceText, filename } = getState().ai;
    let failure: string | null = null;
    await streamAnalysis({ text: sourceText, filename }, (event) => {
      if (event.event === 'progress') dispatch(stepCompleted(event.node));
      else if (event.event === 'result') dispatch(applyAnalysis(event.data));
      else failure = event.message;
    });
    if (failure) throw new Error(failure);
  },
);

const aiSlice = createSlice({
  name: 'ai',
  initialState,
  reducers: {
    setSource(state, action: PayloadAction<{ text: string; filename?: string | null }>) {
      state.sourceText = action.payload.text;
      state.filename = action.payload.filename ?? null;
    },
    stepCompleted(state, action: PayloadAction<string>) {
      state.completedNodes.push(action.payload);
    },
    resetAi: () => initialState,
  },
  extraReducers: (builder) => {
    builder
      .addCase(runAnalysis.pending, (state) => {
        state.status = 'analyzing';
        state.completedNodes = [];
        state.error = null;
      })
      .addCase(runAnalysis.fulfilled, (state) => {
        state.status = 'done';
      })
      .addCase(runAnalysis.rejected, (state, action) => {
        state.status = 'error';
        state.error = action.error.message ?? 'The analysis failed.';
      });
  },
});

export const { setSource, stepCompleted, resetAi } = aiSlice.actions;
export default aiSlice.reducer;
