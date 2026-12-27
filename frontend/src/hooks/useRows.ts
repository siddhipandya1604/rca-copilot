import { useCallback } from 'react';

import { addRow, removeRow, updateRow } from '../features/investigations/formSlice';
import { useAppDispatch, useAppSelector } from '../store/hooks';
import type { InvestigationDraft, RowListKey } from '../types/api';

/** Typed access to one editable row list of the form, with edit/add/remove actions. */
export function useRows<K extends RowListKey>(list: K) {
  const dispatch = useAppDispatch();
  const rows = useAppSelector((s) => s.form.form[list]) as InvestigationDraft[K];

  const update = useCallback(
    (index: number, patch: Record<string, unknown>) => dispatch(updateRow({ list, index, patch })),
    [dispatch, list],
  );
  const add = useCallback(
    (fishboneCategory?: string) => dispatch(addRow({ list, fishboneCategory })),
    [dispatch, list],
  );
  const remove = useCallback(
    (index: number) => dispatch(removeRow({ list, index })),
    [dispatch, list],
  );

  return { rows, update, add, remove };
}
