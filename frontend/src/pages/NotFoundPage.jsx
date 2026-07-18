import { Link } from 'react-router-dom';
import Logo from '../components/Logo';

export default function NotFoundPage() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-tf-bg px-6 text-center">
      <Logo className="mb-6 h-10 w-10" />
      <h1 className="font-display text-3xl font-semibold text-tf-ink">Page not found</h1>
      <p className="mt-2 max-w-sm text-sm text-tf-ink-muted">
        The page you&rsquo;re looking for doesn&rsquo;t exist or has moved.
      </p>
      <Link to="/" className="mt-6 text-sm font-medium text-tf-brand hover:text-tf-brand-dim">
        Back to TaskFlow AI
      </Link>
    </div>
  );
}
