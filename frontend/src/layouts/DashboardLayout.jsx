import { LayoutDashboard, ListChecks, FolderKanban, Sparkles, Settings, LogOut } from 'lucide-react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import Logo from '../components/Logo';
import { useAuth } from '../context/AuthContext';

const NAV_ITEMS = [
  { label: 'Dashboard', to: '/dashboard', icon: LayoutDashboard, available: true },
  { label: 'Tasks', to: '/tasks', icon: ListChecks, available: false },
  { label: 'Categories', to: '/categories', icon: FolderKanban, available: false },
  { label: 'AI Assistant', to: '/ai', icon: Sparkles, available: false },
  { label: 'Settings', to: '/settings', icon: Settings, available: false },
];

export default function DashboardLayout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate('/login', { replace: true });
  };

  const initial = (user?.full_name || user?.email || '?').charAt(0).toUpperCase();

  return (
    <div className="flex min-h-screen bg-tf-bg">
      <aside className="flex w-60 flex-col border-r border-black/10 bg-tf-ink px-4 py-6">
        <div className="mb-8 flex items-center gap-2.5 px-2">
          <Logo className="h-7 w-7" />
          <span className="font-display text-base font-semibold text-white">TaskFlow AI</span>
        </div>

        <nav className="flex-1 space-y-1">
          {NAV_ITEMS.map(({ label, to, icon: Icon, available }) =>
            available ? (
              <NavLink
                key={to}
                to={to}
                className={({ isActive }) =>
                  `flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition ${
                    isActive ? 'bg-white/10 text-white' : 'text-white/60 hover:bg-white/5 hover:text-white'
                  }`
                }
              >
                <Icon className="h-4 w-4" />
                {label}
              </NavLink>
            ) : (
              <div
                key={to}
                aria-disabled="true"
                title={`${label} lands in an upcoming milestone`}
                className="flex items-center justify-between rounded-lg px-3 py-2 text-sm font-medium text-white/30"
              >
                <span className="flex items-center gap-3">
                  <Icon className="h-4 w-4" />
                  {label}
                </span>
                <span className="rounded-full bg-white/5 px-2 py-0.5 text-[10px] tracking-wide uppercase">
                  Soon
                </span>
              </div>
            )
          )}
        </nav>

        <button
          onClick={handleLogout}
          className="mt-4 flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium text-white/60 transition hover:bg-white/5 hover:text-white"
        >
          <LogOut className="h-4 w-4" />
          Log out
        </button>
      </aside>

      <div className="flex flex-1 flex-col">
        <header className="flex h-16 items-center justify-end border-b border-tf-border bg-tf-surface px-8">
          <div className="flex items-center gap-3">
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-tf-brand/10 font-display text-xs font-semibold text-tf-brand">
              {initial}
            </div>
            <span className="text-sm font-medium text-tf-ink">{user?.full_name || user?.email}</span>
          </div>
        </header>

        <main className="flex-1 px-8 py-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
