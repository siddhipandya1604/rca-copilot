import { render, screen, waitFor } from '@testing-library/react';
import { Provider } from 'react-redux';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, vi } from 'vitest';

import { runAnalysis, setSource } from '../src/features/ai-panel/aiSlice';
import { InvestigationPage } from '../src/features/investigations/pages/InvestigationPage';
import * as sse from '../src/services/sse';
import { makeStore } from '../src/store';
import type { AnalysisEvent } from '../src/types/api';
import { analysisResult } from './fixtures';

vi.mock('../src/services/sse', async (importOriginal) => ({
  ...(await importOriginal<typeof sse>()),
  streamAnalysis: vi.fn(),
}));

const SAVED = {
  ...analysisResult({ title: 'Saved investigation B' }),
  id: 'b',
  rca_number: 'RCA-2026-B',
  created_at: '2026-01-01T00:00:00Z',
  updated_at: '2026-01-01T00:00:00Z',
};

/** Starts an analysis that stays open until the test emits events and finishes it. */
function startAnalysis(store: ReturnType<typeof makeStore>) {
  let emit: (event: AnalysisEvent) => void = () => {};
  let finish: () => void = () => {};
  vi.mocked(sse.streamAnalysis).mockImplementation((_body, onEvent) => {
    emit = onEvent;
    return new Promise<void>((resolve) => {
      finish = resolve;
    });
  });
  store.dispatch(setSource({ text: 'Report A' }));
  const done = store.dispatch(runAnalysis());
  return {
    deliver: async () => {
      emit({ event: 'progress', node: 'extract_fields', label: 'Extracting' });
      emit({ event: 'result', data: analysisResult({ title: 'Analysis of report A' }) });
      finish();
      await done;
    },
  };
}

describe('analysis still running when another investigation is opened', () => {
  afterEach(() => vi.unstubAllGlobals());

  it('leaves the opened investigation and the AI panel untouched', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () => Response.json(SAVED)),
    );
    const store = makeStore();
    const analysis = startAnalysis(store);
    render(
      <Provider store={store}>
        <MemoryRouter initialEntries={['/investigations/b']}>
          <Routes>
            <Route path="investigations/:id" element={<InvestigationPage />} />
          </Routes>
        </MemoryRouter>
      </Provider>,
    );
    await waitFor(() => expect(screen.getByLabelText(/^title/i)).toHaveValue(SAVED.title));

    await analysis.deliver();

    expect(store.getState().form.form.title).toBe(SAVED.title);
    expect(store.getState().ai.status).toBe('idle');
    expect(store.getState().ai.completedNodes).toEqual([]);
    expect(store.getState().ai.sourceText).toBe('');
  });
});
