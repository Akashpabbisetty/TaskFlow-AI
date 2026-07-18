import { useAuth } from '../context/AuthContext';

export default function DashboardPage() {
  const { user } = useAuth();
  const firstName = user?.full_name?.split(' ')[0];

  return (
    <div>
      <h1 className="font-display text-2xl font-semibold text-tf-ink">
        Welcome back{firstName ? `, ${firstName}` : ''}
      </h1>
      <p className="mt-2 text-sm text-tf-ink-muted">
        Your stats, AI suggestions, and task list land here in the next milestone.
      </p>
    </div>
  );
}
