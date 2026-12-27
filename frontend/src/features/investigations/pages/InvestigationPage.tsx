import { useEffect } from 'react';
import { useParams } from 'react-router-dom';

import { errorMessage, useGetInvestigationQuery } from '../../../services/api';
import { useAppDispatch, useAppStore } from '../../../store/hooks';
import { AiPanel } from '../../ai-panel/components/AiPanel';
import { resetAi } from '../../ai-panel/aiSlice';
import { CapaSection } from '../../capa/components/CapaSection';
import { EvidenceSection } from '../../rca-analysis/components/EvidenceSection';
import { FishboneSection } from '../../rca-analysis/components/FishboneSection';
import { RootCauseSection } from '../../rca-analysis/components/RootCauseSection';
import { WhyChainSection } from '../../rca-analysis/components/WhyChainSection';
import { DetailsSection } from '../components/DetailsSection';
import { SaveBar } from '../components/SaveBar';
import { loadInvestigation, resetForm } from '../formSlice';

export function InvestigationPage() {
  const { id } = useParams<{ id: string }>();
  const dispatch = useAppDispatch();
  const store = useAppStore();
  const { data, error, isLoading } = useGetInvestigationQuery(id ?? '', { skip: !id });

  useEffect(() => {
    if (!id) dispatch(resetForm());
    // Saving a new investigation changes the URL but not what is shown, so keep the AI panel.
    if (!id || id !== store.getState().form.id) dispatch(resetAi());
  }, [id, dispatch, store]);

  useEffect(() => {
    if (data) dispatch(loadInvestigation(data));
  }, [data, dispatch]);

  if (id && isLoading) return <p className="empty">Loading investigation…</p>;
  if (id && error) {
    return (
      <div className="alert alert-error" role="alert">
        {errorMessage(error)}
      </div>
    );
  }

  return (
    <div className="workspace">
      <main>
        <DetailsSection />
        <WhyChainSection />
        <FishboneSection />
        <RootCauseSection />
        <EvidenceSection />
        <CapaSection />
        <SaveBar />
      </main>
      <aside>
        <AiPanel />
      </aside>
    </div>
  );
}
