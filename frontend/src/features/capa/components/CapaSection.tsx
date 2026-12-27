import { OriginBadge } from '../../../components/ui/Badge';
import { Section } from '../../../components/ui/Section';
import { useRows } from '../../../hooks/useRows';

export function CapaSection() {
  const { rows, update, add, remove } = useRows('capa_actions');

  return (
    <Section
      title="CAPA recommendations"
      hint="Corrective actions fix this occurrence; preventive actions stop it recurring. Edit owners and dates to match your site."
      actions={
        <button type="button" className="btn btn-sm" onClick={() => add()}>
          + Add action
        </button>
      }
    >
      {rows.length === 0 && <p className="empty">No actions yet. Run the AI panel.</p>}
      {rows.map((action, i) => (
        <div key={i} className={`row-card ${action.origin}`}>
          <div className="row-head">
            <select
              aria-label="CAPA type"
              value={action.capa_type}
              onChange={(e) => update(i, { capa_type: e.target.value })}
              style={{ width: 'auto' }}
            >
              <option value="corrective">Corrective</option>
              <option value="preventive">Preventive</option>
            </select>
            <OriginBadge origin={action.origin} />
            <span className="spacer" />
            <button
              type="button"
              className="btn btn-ghost btn-sm btn-danger"
              aria-label="Remove action"
              onClick={() => remove(i)}
            >
              Remove
            </button>
          </div>
          <div className="field">
            <label htmlFor={`capa-d-${i}`}>Action</label>
            <textarea
              id={`capa-d-${i}`}
              rows={2}
              value={action.description}
              onChange={(e) => update(i, { description: e.target.value })}
            />
          </div>
          <div className="field">
            <label htmlFor={`capa-r-${i}`}>Why this action</label>
            <textarea
              id={`capa-r-${i}`}
              rows={2}
              value={action.rationale ?? ''}
              onChange={(e) => update(i, { rationale: e.target.value || null })}
            />
          </div>
          <div className="grid-2">
            <div className="field">
              <label htmlFor={`capa-o-${i}`}>Owner (role)</label>
              <input
                id={`capa-o-${i}`}
                value={action.owner_role ?? ''}
                onChange={(e) => update(i, { owner_role: e.target.value || null })}
              />
            </div>
            <div className="field">
              <label htmlFor={`capa-t-${i}`}>Due in (days)</label>
              <input
                id={`capa-t-${i}`}
                type="number"
                min={0}
                value={action.due_in_days ?? ''}
                onChange={(e) =>
                  update(i, { due_in_days: e.target.value === '' ? null : Number(e.target.value) })
                }
              />
            </div>
          </div>
          <div className="field">
            <label htmlFor={`capa-e-${i}`}>Effectiveness check</label>
            <input
              id={`capa-e-${i}`}
              value={action.effectiveness_check ?? ''}
              onChange={(e) => update(i, { effectiveness_check: e.target.value || null })}
            />
          </div>
        </div>
      ))}
    </Section>
  );
}
