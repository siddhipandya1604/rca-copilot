import { render } from '@testing-library/react';
import type { ReactElement } from 'react';
import { Provider } from 'react-redux';
import { MemoryRouter } from 'react-router-dom';

import { makeStore } from '../src/store';

/** Renders with a fresh store; returns the store so tests can dispatch and inspect state. */
export function renderWithProviders(ui: ReactElement) {
  const store = makeStore();
  const utils = render(
    <Provider store={store}>
      <MemoryRouter>{ui}</MemoryRouter>
    </Provider>,
  );
  return { store, ...utils };
}
