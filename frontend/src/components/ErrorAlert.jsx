export default function ErrorAlert({ children }) {
  if (!children) return null;

  return (
    <div role="alert" className="rounded-lg border border-tf-danger/20 bg-tf-danger/5 px-4 py-3 text-sm text-tf-danger">
      {children}
    </div>
  );
}
