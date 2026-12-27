import { OriginBadge } from '../../../components/ui/Badge';
import { Section } from '../../../components/ui/Section';
import { useRows } from '../../../hooks/useRows';
import type { FishboneCategory } from '../../../types/api';

const CATEGORIES: { value: FishboneCategory; label: string }[] = [
  { value: 'man', label: 'Man (People)' },
  { value: 'machine', label: 'Machine (Equipment)' },
  { value: 'method', label: 'Method (Procedure)' },
  { value: 'material', label: 'Material' },
  { value: 'measurement', label: 'Measurement' },
  { value: 'environment', label: 'Environment' },
];

export function FishboneSection() {
  const { rows, update, add, remove } = useRows('fishbone_causes');

  return (
    <Section
      title="Fishbone (Ishikawa) analysis"
      hint="Candidate causes grouped by the 6M categories."
    >
      <div className="fishbone">
        {CATEGORIES.map(({ value, label }) => (
          <div key={value} className="fish-col">
            <h3>{label}</h3>
            {rows.map((cause, i) =>
              cause.category === value ? (
                <div key={i} className="fish-item">
                  <OriginBadge origin={cause.origin} />
                  <textarea
                    rows={2}
                    aria-label={`${label} cause`}
                    value={cause.cause}
                    onChange={(e) => update(i, { cause: e.target.value })}
                  />
                  <button
                    type="button"
                    className="btn btn-ghost btn-sm btn-danger"
                    aria-label={`Remove ${label} cause`}
                    onClick={() => remove(i)}
                  >
                    ×
                  </button>
                </div>
              ) : null,
            )}
            <button type="button" className="btn btn-sm" onClick={() => add(value)}>
              + Add
            </button>
          </div>
        ))}
      </div>
    </Section>
  );
}
