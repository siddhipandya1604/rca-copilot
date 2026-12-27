import { useState, type ChangeEvent } from 'react';

import { errorMessage, useIngestFileMutation } from '../../../services/api';
import { useAppDispatch, useAppSelector } from '../../../store/hooks';
import { ANALYSIS_STEPS, runAnalysis, setSource } from '../aiSlice';
import { ProgressList } from './ProgressList';

type Tab = 'paste' | 'upload';

const PREVIEW_CHARS = 500;

export function AiPanel() {
  const dispatch = useAppDispatch();
  const ai = useAppSelector((s) => s.ai);
  const warnings = useAppSelector((s) => s.form.warnings);
  const [tab, setTab] = useState<Tab>('paste');
  const [ingestFile, { isLoading: isReading, error: ingestError }] = useIngestFileMutation();

  const analyzing = ai.status === 'analyzing';

  const onFile = async (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;
    const result = await ingestFile(file);
    if (result.data) {
      dispatch(setSource({ text: result.data.text, filename: result.data.filename }));
    }
    event.target.value = '';
  };

  return (
    <section className="card ai-panel" aria-label="AI assistant">
      <header>
        <h2>✦ AI assistant</h2>
      </header>
      <p className="hint">
        Add the incident report, email or notes. The AI extracts the details, runs the 5 Whys and
        fishbone analysis, and fills the form. Everything stays editable.
      </p>

      <div className="tabs" role="tablist">
        {(['paste', 'upload'] as const).map((t) => (
          <button
            key={t}
            type="button"
            role="tab"
            className="tab"
            aria-selected={tab === t}
            onClick={() => setTab(t)}
          >
            {t === 'paste' ? 'Paste text / email' : 'Upload PDF / email'}
          </button>
        ))}
      </div>

      {tab === 'paste' ? (
        <div className="field">
          <label htmlFor="source-text">Incident description or email body</label>
          <textarea
            id="source-text"
            rows={9}
            value={ai.filename ? '' : ai.sourceText}
            placeholder="Paste the deviation / OOS report, email or investigation notes…"
            onChange={(e) => dispatch(setSource({ text: e.target.value }))}
          />
        </div>
      ) : (
        <>
          <label className="dropzone">
            {isReading ? 'Reading document…' : 'Choose a PDF, .eml or .txt file'}
            <input
              type="file"
              accept=".pdf,.eml,.txt,.md"
              onChange={onFile}
              disabled={isReading}
              style={{ display: 'none' }}
            />
          </label>
          {ingestError && <div className="alert alert-error">{errorMessage(ingestError)}</div>}
          {ai.filename && (
            <div className="alert alert-ok">
              <strong>{ai.filename}</strong> — {ai.sourceText.length.toLocaleString()} characters
              read.
              <p className="quote" style={{ marginTop: 6 }}>
                {ai.sourceText.slice(0, PREVIEW_CHARS)}
                {ai.sourceText.length > PREVIEW_CHARS ? '…' : ''}
              </p>
            </div>
          )}
        </>
      )}

      <button
        type="button"
        className="btn btn-primary"
        style={{ width: '100%' }}
        disabled={analyzing || !ai.sourceText.trim()}
        onClick={() => dispatch(runAnalysis())}
      >
        {analyzing ? 'Analyzing…' : ai.status === 'done' ? 'Re-run analysis' : 'Analyze with AI'}
      </button>

      {ai.status !== 'idle' && (
        <ProgressList steps={ANALYSIS_STEPS} completed={ai.completedNodes} running={analyzing} />
      )}

      {ai.status === 'error' && (
        <div className="alert alert-error" role="alert" style={{ marginTop: 12 }}>
          {ai.error}
        </div>
      )}

      {ai.status === 'done' && (
        <div className="alert alert-ok" role="status" style={{ marginTop: 12 }}>
          Form populated. AI output is a suggestion — review, edit and confirm causes before saving.
        </div>
      )}

      {ai.status === 'done' && warnings.length > 0 && (
        <div className="alert alert-warn">
          <strong>Needs your attention</strong>
          <ul>
            {warnings.map((w) => (
              <li key={w}>{w}</li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
}
