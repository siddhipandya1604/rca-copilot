import { Navigate, Route, Routes } from 'react-router-dom';

import { AppLayout } from '../components/layout/AppLayout';
import { InvestigationListPage } from '../features/investigations/pages/InvestigationListPage';
import { InvestigationPage } from '../features/investigations/pages/InvestigationPage';

export function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route index element={<InvestigationListPage />} />
        <Route path="investigations/new" element={<InvestigationPage />} />
        <Route path="investigations/:id" element={<InvestigationPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}
