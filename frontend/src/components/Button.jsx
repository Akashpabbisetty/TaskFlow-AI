export default function Button({ children, isLoading, className = '', disabled, ...props }) {
  return (
    <button
      className={`w-full rounded-lg bg-tf-brand px-4 py-2.5 text-sm font-medium text-white transition hover:bg-tf-brand-dim focus:outline-none focus:ring-2 focus:ring-tf-brand/40 disabled:cursor-not-allowed disabled:opacity-60 ${className}`}
      disabled={isLoading || disabled}
      {...props}
    >
      {children}
    </button>
  );
}
