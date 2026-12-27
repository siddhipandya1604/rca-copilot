import { OriginBadge } from '../../../components/ui/Badge';
import { Section } from '../../../components/ui/Section';
import { useRows } from '../../../hooks/useRows';

export function WhyChainSection() {
  const { rows, update, add, remove } = useRows('why_steps');

  return (
    <Section
      title="5 Whys analysis"
      hint="Each answer should follow from the previous one and be backed by evidence."
      actions={
        <button type="button" className="btn btn-sm" onClick={() => add()}>
          + Add why
        </button>
      }
    >
      {rows.length === 0 && <p className="empty">No analysis yet. Run the AI panel.</p>}
      {rows.map((step, i) => (
        <div key={i} className={`row-card ${step.origin}`}>
          <div className="row-head">
            <strong>Why {step.level}</strong>
            <OriginBadge origin={step.origin} />
            <span className="spacer" />
            <button
              type="button"
              className="btn btn-ghost btn-sm btn-danger"
              aria-label={`Remove why ${step.level}`}
              onClick={() => remove(i)}
            >
              Remove
            </button>
          </div>
          <div className="field">
            <label htmlFor={`why-q-${i}`}>Question</label>
            <input
              id={`why-q-${i}`}
              value={step.question}
              onChange={(e) => update(i, { question: e.target.value })}
            />
          </div>
          <div className="field">
            <label htmlFor={`why-a-${i}`}>Answer</label>
            <textarea
              id={`why-a-${i}`}
              rows={2}
              value={step.answer}
              onChange={(e) => update(i, { answer: e.target.value })}
            />
          </div>
          <div className="field">
            <label htmlFor={`why-e-${i}`}>Supporting evidence</label>
            <input
              id={`why-e-${i}`}
              value={step.evidence_ref ?? ''}
              placeholder="Quote or record that supports this answer"
              onChange={(e) => update(i, { evidence_ref: e.target.value || null })}
            />
          </div>
        </div>
      ))}
    </Section>
  );
}
