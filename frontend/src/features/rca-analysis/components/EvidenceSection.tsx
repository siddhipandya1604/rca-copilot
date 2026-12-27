import { OriginBadge } from '../../../components/ui/Badge';
import { Section } from '../../../components/ui/Section';
import { useRows } from '../../../hooks/useRows';

export function EvidenceSection() {
  const { rows, update, add, remove } = useRows('missing_evidence');
  const open = rows.filter((r) => !r.resolved).length;

  return (
    <Section
      title={`Missing evidence${rows.length ? ` (${open} open)` : ''}`}
      hint="Tick an item once the evidence has been obtained and reviewed."
      actions={
        <button type="button" className="btn btn-sm" onClick={() => add()}>
          + Add item
        </button>
      }
    >
      {rows.length === 0 && <p className="empty">No gaps listed yet.</p>}
      {rows.map((item, i) => (
        <div key={i} className={`checklist-item ${item.resolved ? 'resolved' : ''}`}>
          <input
            type="checkbox"
            aria-label={`Resolved: ${item.item || 'evidence item'}`}
            checked={item.resolved}
            onChange={(e) => update(i, { resolved: e.target.checked })}
          />
          <div className="item-text">
            <input
              aria-label="Evidence item"
              value={item.item}
              onChange={(e) => update(i, { item: e.target.value })}
            />
            <input
              aria-label="Why it is needed"
              value={item.reason ?? ''}
              placeholder="Why it is needed"
              style={{ marginTop: 4 }}
              onChange={(e) => update(i, { reason: e.target.value || null })}
            />
          </div>
          <div>
            <OriginBadge origin={item.origin} />{' '}
            <button
              type="button"
              className="btn btn-ghost btn-sm btn-danger"
              aria-label="Remove evidence item"
              onClick={() => remove(i)}
            >
              ×
            </button>
          </div>
        </div>
      ))}
    </Section>
  );
}
