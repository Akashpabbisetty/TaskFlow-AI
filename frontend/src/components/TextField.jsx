export default function TextField({ id, label, type = 'text', ...props }) {
  return (
    <div>
      <label htmlFor={id} className="block text-sm font-medium text-tf-ink">
        {label}
      </label>
      <input
        id={id}
        type={type}
        className="mt-1.5 block w-full rounded-lg border border-tf-border bg-white px-3.5 py-2.5 text-sm text-tf-ink placeholder:text-tf-ink-muted/60 focus:border-tf-brand focus:outline-none focus:ring-2 focus:ring-tf-brand/20"
        {...props}
      />
    </div>
  );
}
