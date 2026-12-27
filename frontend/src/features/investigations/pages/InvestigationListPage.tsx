import { Link } from 'react-router-dom';

import { Badge } from '../../../components/ui/Badge';
import {
  errorMessage,
  useDeleteInvestigationMutation,
  useListInvestigationsQuery,
} from '../../../services/api';

export function InvestigationListPage() {
  const { data, error, isLoading } = useListInvestigationsQuery();
  const [remove] = useDeleteInvestigationMutation();

  if (isLoading) return <p className="empty">Loading investigations…</p>;
  if (error) {
    return (
      <div className="alert alert-error" role="alert">
        {errorMessage(error)}
      </div>
    );
  }

  return (
    <section className="card">
      <header>
        <h2>Investigations</h2>
        <Link to="/investigations/new" className="btn btn-primary">
          + New investigation
        </Link>
      </header>
      {data?.length ? (
        <table className="table">
          <thead>
            <tr>
              <th>RCA no.</th>
              <th>Title</th>
              <th>Product / batch</th>
              <th>Severity</th>
              <th>Status</th>
              <th>Updated</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {data.map((row) => (
              <tr key={row.id}>
                <td>
                  <Link to={`/investigations/${row.id}`}>{row.rca_number}</Link>
                </td>
                <td>{row.title}</td>
                <td>{[row.product, row.batch_no].filter(Boolean).join(' · ') || '—'}</td>
                <td>{row.severity ?? '—'}</td>
                <td>
                  <Badge variant={row.status === 'saved' ? 'ok' : 'muted'}>{row.status}</Badge>
                </td>
                <td>{new Date(row.updated_at).toLocaleString()}</td>
                <td>
                  <button
                    type="button"
                    className="btn btn-ghost btn-sm btn-danger"
                    aria-label={`Delete ${row.rca_number}`}
                    onClick={() => {
                      if (window.confirm(`Delete ${row.rca_number}?`)) void remove(row.id);
                    }}
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : (
        <p className="empty">
          No investigations yet. Start one and let the AI panel fill the form from your document.
        </p>
      )}
    </section>
  );
}
