import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { vi } from 'vitest';

import { AiPanel } from '../src/features/ai-panel/components/AiPanel';
import * as sse from '../src/services/sse';
import { analysisResult } from './fixtures';
import { renderWithProviders } from './renderWithProviders';

vi.mock('../src/services/sse', async (importOriginal) => ({
  ...(await importOriginal<typeof sse>()),
  streamAnalysis: vi.fn(),
}));

describe('AiPanel', () => {
  it('disables Analyze until there is text to analyze', async () => {
    renderWithProviders(<AiPanel />);
    const button = screen.getByRole('button', { name: /analyze with ai/i });

    expect(button).toBeDisabled();
    await userEvent.type(screen.getByLabelText(/incident description/i), 'Assay OOS on batch 1');

    expect(button).toBeEnabled();
  });

  it('streams progress, then fills the form and shows warnings', async () => {
    vi.mocked(sse.streamAnalysis).mockImplementation(async (_body, onEvent) => {
      onEvent({ event: 'progress', node: 'extract_fields', label: 'Extracting' });
      onEvent({ event: 'result', data: analysisResult() });
    });
    const { store } = renderWithProviders(<AiPanel />);
    await userEvent.type(screen.getByLabelText(/incident description/i), 'Assay OOS on batch 1');

    await userEvent.click(screen.getByRole('button', { name: /analyze with ai/i }));

    await waitFor(() => expect(screen.getByText(/form populated/i)).toBeInTheDocument());
    expect(store.getState().form.form.batch_no).toBe('AT-2025-114');
    expect(store.getState().ai.completedNodes).toEqual(['extract_fields']);
    expect(screen.getByText('Area was not found in the document.')).toBeInTheDocument();
  });

  it('shows the backend error message when the analysis fails', async () => {
    vi.mocked(sse.streamAnalysis).mockImplementation(async (_body, onEvent) => {
      onEvent({ event: 'error', message: 'The AI provider failed: rate limited' });
    });
    renderWithProviders(<AiPanel />);
    await userEvent.type(screen.getByLabelText(/incident description/i), 'text');

    await userEvent.click(screen.getByRole('button', { name: /analyze with ai/i }));

    expect(await screen.findByRole('alert')).toHaveTextContent('rate limited');
  });
});
