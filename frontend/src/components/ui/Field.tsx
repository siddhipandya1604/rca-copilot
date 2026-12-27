import { useId, type ReactNode } from 'react';

import type { FieldOrigin } from '../../features/investigations/formSlice';
import { Badge } from './Badge';

interface BaseProps {
  label: string;
  origin?: FieldOrigin;
  className?: string;
}

interface TextProps extends BaseProps {
  kind?: 'text' | 'date' | 'number' | 'textarea';
  value: string | number | null;
  onChange: (value: string) => void;
  rows?: number;
  placeholder?: string;
}

interface SelectProps extends BaseProps {
  kind: 'select';
  value: string | null;
  onChange: (value: string) => void;
  options: { value: string; label: string }[];
  placeholder?: string;
}

export function OriginTag({ origin }: { origin?: FieldOrigin }) {
  if (origin === 'ai') return <Badge variant="ai">AI</Badge>;
  if (origin === 'edited') return <Badge variant="edited">Edited</Badge>;
  return null;
}

/** Labelled input / textarea / select with an AI or Edited badge. */
export function Field(props: TextProps | SelectProps): ReactNode {
  const id = useId();
  const { label, origin, className } = props;
  const value = props.value ?? '';

  let control: ReactNode;
  if (props.kind === 'select') {
    control = (
      <select id={id} value={value} onChange={(e) => props.onChange(e.target.value)}>
        <option value="">{props.placeholder ?? 'Select…'}</option>
        {props.options.map((o) => (
          <option key={o.value} value={o.value}>
            {o.label}
          </option>
        ))}
      </select>
    );
  } else if (props.kind === 'textarea') {
    control = (
      <textarea
        id={id}
        rows={props.rows ?? 3}
        value={value}
        placeholder={props.placeholder}
        onChange={(e) => props.onChange(e.target.value)}
      />
    );
  } else {
    control = (
      <input
        id={id}
        type={props.kind ?? 'text'}
        value={value}
        placeholder={props.placeholder}
        onChange={(e) => props.onChange(e.target.value)}
      />
    );
  }

  return (
    <div className={`field ${className ?? ''}`}>
      <label htmlFor={id}>
        {label} <OriginTag origin={origin} />
      </label>
      {control}
    </div>
  );
}
