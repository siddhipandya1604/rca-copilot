import { useState } from 'react';
import { useNavigate } from 'react-router-dom';

import {
  errorMessage,
  useCreateInvestigationMutation,
  useUpdateInvestigationMutation,
} from '../../../services/api';
import { useAppDispatch, useAppSelector } from '../../../store/hooks';
import type { InvestigationStatus } from '../../../types/api';
import { markSaved, setStatus } from '../formSlice';

export function SaveBar() {
  const dispatch = useAppDispatch();
  const navigate = useNavigate();
  const { form, id, rcaNumber, saveNotice } = useAppSelector((s) => s.form);
  const [create, { isLoading: creating }] = useCreateInvestigationMutation();
  const [update, { isLoading: updating }] = useUpdateInvestigationMutation();
  const [error, setError] = useState<string | null>(null);

  const saving = creating || updating;
  const canSave = form.title.trim().length > 0 && !saving;

  const save = async (status: InvestigationStatus) => {
    setError(null);
    const body = { ...form, status };
    const result = id ? await update({ id, body }) : await create(body);
    if ('error' in result) {
      setError(errorMessage(result.error));
      return;
    }
    dispatch(setStatus(status));
    dispatch(markSaved({ id: result.data.id, rcaNumber: result.data.rca_number }));
    if (!id) navigate(`/investigations/${result.data.id}`, { replace: true });
  };

  return (
    <div className="save-bar" role="region" aria-label="Save investigation">
      <span>
        {rcaNumber ? <strong>{rcaNumber}</strong> : 'New investigation'} · {form.status}
      </span>
      {saveNotice && !error && (
        <span className="badge badge-ok" role="status">
          {saveNotice}
        </span>
      )}
      {error && (
        <span className="alert alert-error" role="alert">
          {error}
        </span>
      )}
      <span className="spacer" />
      {!form.title.trim() && <span className="hint">Add a title to save.</span>}
      <button type="button" className="btn" disabled={!canSave} onClick={() => save('draft')}>
        Save draft
      </button>
      <button
        type="button"
        className="btn btn-primary"
        disabled={!canSave}
        onClick={() => save('saved')}
      >
        {saving ? 'Saving…' : 'Save investigation'}
      </button>
    </div>
  );
}
