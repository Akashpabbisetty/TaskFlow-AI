export default function Logo({ className = 'h-8 w-8' }) {
  return (
    <svg viewBox="0 0 32 32" className={className} fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <defs>
        <linearGradient id="tf-logo-gradient" x1="0" y1="32" x2="32" y2="0">
          <stop offset="0%" stopColor="#4F46E5" />
          <stop offset="100%" stopColor="#F59E0B" />
        </linearGradient>
      </defs>
      <rect x="3" y="18" width="6" height="11" rx="1.5" fill="url(#tf-logo-gradient)" opacity="0.55" />
      <rect x="13" y="10" width="6" height="19" rx="1.5" fill="url(#tf-logo-gradient)" opacity="0.8" />
      <rect x="23" y="3" width="6" height="26" rx="1.5" fill="url(#tf-logo-gradient)" />
    </svg>
  );
}
