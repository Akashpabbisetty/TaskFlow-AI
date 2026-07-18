import { Link, Outlet } from 'react-router-dom';
import Logo from '../components/Logo';

export default function AuthLayout() {
  return (
    <div className="flex min-h-screen">
      <div className="flex w-full flex-col justify-center px-6 py-12 sm:px-12 lg:w-1/2 lg:px-20">
        <Link to="/login" className="mb-10 flex items-center gap-2.5">
          <Logo className="h-8 w-8" />
          <span className="font-display text-lg font-semibold tracking-tight text-tf-ink">TaskFlow AI</span>
        </Link>
        <div className="mx-auto w-full max-w-sm">
          <Outlet />
        </div>
      </div>

      <div className="relative hidden overflow-hidden bg-tf-ink lg:flex lg:w-1/2 lg:items-center lg:justify-center">
        <div
          className="absolute inset-0 opacity-[0.07]"
          style={{
            backgroundImage:
              'linear-gradient(#fff 1px, transparent 1px), linear-gradient(90deg, #fff 1px, transparent 1px)',
            backgroundSize: '40px 40px',
          }}
        />
        <div className="relative max-w-sm px-10 text-center">
          <Logo className="mx-auto mb-8 h-14 w-14" />
          <p className="font-display text-2xl font-medium leading-snug text-white">
            Plan the work. Let the flow carry the rest.
          </p>
          <p className="mt-4 text-sm text-white/50">
            Task management with rule-based productivity insights, built for people who&rsquo;d rather be
            doing the work than tracking it.
          </p>
        </div>
      </div>
    </div>
  );
}
