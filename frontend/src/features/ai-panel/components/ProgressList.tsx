import type { AnalysisStep } from '../aiSlice';

interface ProgressListProps {
  steps: AnalysisStep[];
  completed: string[];
  running: boolean;
}

export function ProgressList({ steps, completed, running }: ProgressListProps) {
  const activeNode = running ? steps.find((s) => !completed.includes(s.node))?.node : undefined;

  return (
    <ol className="progress-list" aria-label="Analysis progress">
      {steps.map(({ node, label }) => {
        const done = completed.includes(node);
        const active = node === activeNode;
        return (
          <li key={node} className={done ? 'done' : active ? 'active' : ''}>
            <span className="step-icon" aria-hidden>
              {done ? '✓' : active ? <span className="spinner" /> : '○'}
            </span>
            {label}
            {done && <span className="sr-only"> (done)</span>}
          </li>
        );
      })}
    </ol>
  );
}
