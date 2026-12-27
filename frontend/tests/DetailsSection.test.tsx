import { act, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';

import { DetailsSection } from '../src/features/investigations/components/DetailsSection';
import { applyAnalysis } from '../src/features/investigations/formSlice';
import { analysisResult } from './fixtures';
import { renderWithProviders } from './renderWithProviders';

describe('DetailsSection', () => {
  it('shows AI-populated values with an AI badge', () => {
    const { store } = renderWithProviders(<DetailsSection />);

    act(() => {
      store.dispatch(applyAnalysis(analysisResult()));
    });

    expect(screen.getByLabelText(/batch no/i)).toHaveValue('AT-2025-114');
    expect(screen.getAllByText('AI').length).toBeGreaterThan(0);
  });

  it('switches the badge to Edited when the user changes an AI field', async () => {
    const { store } = renderWithProviders(<DetailsSection />);
    act(() => {
      store.dispatch(applyAnalysis(analysisResult()));
    });

    await userEvent.type(screen.getByLabelText(/^product/i), ' API');

    expect(screen.getByLabelText(/^product/i)).toHaveValue('Atorvastatin API');
    expect(screen.getAllByText('Edited')).toHaveLength(1);
  });

  it('does not badge fields the user fills manually', async () => {
    renderWithProviders(<DetailsSection />);

    await userEvent.type(screen.getByLabelText(/area/i), 'Block B');

    expect(screen.queryByText('Edited')).not.toBeInTheDocument();
    expect(screen.queryByText('AI')).not.toBeInTheDocument();
  });
});
