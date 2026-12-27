import { OriginBadge } from '../../../components/ui/Badge';
import { Section } from '../../../components/ui/Section';
import { useRows } from '../../../hooks/useRows';
import type { CauseStatus } from '../../../types/api';

const STATUS_LABEL: Record<CauseStatus, string> = {
  suggested: 'Suggested (unverified)',
  evidence_supported: 'Supported by evidence',
  confirmed: 'Confirmed by qualified person',
};

export function RootCauseSection() {
  const { rows, update, add, remove } = useRows('root_causes');

  return (
    <Section
      title="Root causes & contributing factors"
      hint="AI causes are suggestions. Mark one as confirmed only after a qualified person has verified it against evidence."
      actions={
        <button type="button" className="btn btn-sm" onClick={() => add()}>
          + Add cause
        </button>
      }
    >
      {rows.length === 0 && <p className="empty">No causes yet. Run the AI panel.</p>}
      {rows.map((cause, i) => (
        <div key={i} className={`row-card ${cause.origin}`}>
          <div className="row-head">
            <select
              aria-label="Cause type"
              value={cause.cause_type}
              onChange={(e) => update(i, { cause_type: e.target.value })}
              style={{ width: 'auto' }}
            >
              <option value="root">Root cause</option>
              <option value="contributing">Contributing factor</option>
            </select>
            <OriginBadge origin={cause.origin} />
            {cause.confidence !== null && (
              <span title={`AI confidence ${Math.round(cause.confidence * 100)}%`}>
                <span className="meter" aria-hidden>
                  <span style={{ width: `${cause.confidence * 100}%` }} />
                </span>{' '}
                {Math.round(cause.confidence * 100)}%
              </span>
            )}
            <span className="spacer" />
            <button
              type="button"
              className="btn btn-ghost btn-sm btn-danger"
              aria-label="Remove cause"
              onClick={() => remove(i)}
            >
              Remove
            </button>
          </div>
          <div className="field">
            <label htmlFor={`cause-d-${i}`}>Description</label>
            <textarea
              id={`cause-d-${i}`}
              rows={3}
              value={cause.description}
              onChange={(e) => update(i, { description: e.target.value })}
            />
          </div>
          {cause.source_snippet ? (
            <blockquote className="quote">“{cause.source_snippet}”</blockquote>
          ) : (
            cause.origin === 'ai' && (
              <p className="hint">No verifiable quote in the document supports this cause.</p>
            )
          )}
          <div className="field">
            <label htmlFor={`cause-s-${i}`}>Evidence status</label>
            <select
              id={`cause-s-${i}`}
              value={cause.status}
              onChange={(e) => update(i, { status: e.target.value })}
            >
              {Object.entries(STATUS_LABEL).map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </select>
          </div>
        </div>
      ))}
    </Section>
  );
}
