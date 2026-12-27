import { Link, Outlet } from 'react-router-dom';

export function AppLayout() {
  return (
    <>
      <header className="app-header">
        <Link to="/" className="brand">
          AI Root Cause Analysis
        </Link>
        <nav>
          <Link to="/investigations/new" className="btn">
            + New investigation
          </Link>
        </nav>
      </header>
      <div className="page">
        <Outlet />
      </div>
    </>
  );
}
