import { Field } from '../../../components/ui/Field';
import { Section } from '../../../components/ui/Section';
import { useAppDispatch, useAppSelector } from '../../../store/hooks';
import type { HeaderFieldKey } from '../../../types/api';
import { setHeaderField } from '../formSlice';

const SEVERITY_OPTIONS = [
  { value: 'minor', label: 'Minor' },
  { value: 'major', label: 'Major' },
  { value: 'critical', label: 'Critical' },
];

export function DetailsSection() {
  const dispatch = useAppDispatch();
  const form = useAppSelector((s) => s.form.form);
  const origin = useAppSelector((s) => s.form.fieldOrigin);

  const bind = (field: HeaderFieldKey) => ({
    value: form[field],
    origin: origin[field],
    onChange: (value: string) => dispatch(setHeaderField({ field, value })),
  });

  return (
    <Section
      title="Investigation details"
      hint="Filled by the AI panel from your document. Review and correct anything before saving."
    >
      <Field label="Title" {...bind('title')} />
      <div className="grid-3">
        <Field label="Deviation / OOS no." {...bind('deviation_ref')} />
        <Field label="Product" {...bind('product')} />
        <Field label="Batch no." {...bind('batch_no')} />
      </div>
      <div className="grid-3">
        <Field label="Equipment" {...bind('equipment')} />
        <Field label="Area / site" {...bind('area')} />
        <Field label="Date detected" kind="date" {...bind('detected_on')} />
      </div>
      <Field
        label="Severity"
        kind="select"
        options={SEVERITY_OPTIONS}
        placeholder="Not classified"
        {...bind('severity')}
      />
      <Field label="Problem statement" kind="textarea" rows={4} {...bind('problem_statement')} />
      <Field label="Immediate action / containment" kind="textarea" {...bind('immediate_action')} />
    </Section>
  );
}
