import { Navigate, Outlet, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function ProtectedRoute() {
  const { isAuthenticated, isLoading } = useAuth();
  const location = useLocation();

  if (isLoading) {
    // Waiting on the initial /auth/me check -- render nothing definitive
    // yet rather than flashing the login page before we know the answer.
    return (
      <div className="flex h-screen items-center justify-center text-sm text-tf-ink-muted">Loading…</div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  return <Outlet />;
}
