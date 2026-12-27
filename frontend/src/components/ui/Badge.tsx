import type { Origin } from '../../types/api';

type Variant = 'ai' | 'edited' | 'ok' | 'muted';

interface BadgeProps {
  variant: Variant;
  children: string;
  title?: string;
}

export function Badge({ variant, children, title }: BadgeProps) {
  return (
    <span className={`badge badge-${variant}`} title={title}>
      {children}
    </span>
  );
}

/** Badge for a row's author: AI suggestion until the user edits it. */
export function OriginBadge({ origin }: { origin: Origin }) {
  return origin === 'ai' ? (
    <Badge variant="ai" title="Suggested by AI — review before relying on it">
      AI
    </Badge>
  ) : (
    <Badge variant="edited" title="Entered or edited by a user">
      Reviewed
    </Badge>
  );
}
