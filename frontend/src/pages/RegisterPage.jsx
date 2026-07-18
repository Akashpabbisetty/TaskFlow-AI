import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import Button from '../components/Button';
import ErrorAlert from '../components/ErrorAlert';
import TextField from '../components/TextField';
import { useAuth } from '../context/AuthContext';

export default function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({ fullName: '', email: '', password: '' });
  const [error, setError] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleChange = (field) => (event) => setForm((f) => ({ ...f, [field]: event.target.value }));

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError('');

    if (form.password.length < 8) {
      setError('Password must be at least 8 characters.');
      return;
    }

    setIsSubmitting(true);
    try {
      await register({ email: form.email, password: form.password, full_name: form.fullName || null });
      navigate('/dashboard', { replace: true });
    } catch (err) {
      setError(err.response?.data?.detail || 'Something went wrong creating your account.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <>
      <h1 className="font-display text-2xl font-semibold text-tf-ink">Create your account</h1>
      <p className="mt-2 text-sm text-tf-ink-muted">Start organizing your work in a couple of minutes.</p>

      <form onSubmit={handleSubmit} className="mt-8 space-y-5">
        <ErrorAlert>{error}</ErrorAlert>

        <TextField
          id="fullName"
          label="Full name"
          autoComplete="name"
          placeholder="Jane Doe"
          value={form.fullName}
          onChange={handleChange('fullName')}
        />
        <TextField
          id="email"
          label="Email"
          type="email"
          autoComplete="email"
          required
          placeholder="you@example.com"
          value={form.email}
          onChange={handleChange('email')}
        />
        <TextField
          id="password"
          label="Password"
          type="password"
          autoComplete="new-password"
          required
          placeholder="At least 8 characters"
          value={form.password}
          onChange={handleChange('password')}
        />

        <Button type="submit" isLoading={isSubmitting}>
          {isSubmitting ? 'Creating account…' : 'Create account'}
        </Button>
      </form>

      <p className="mt-8 text-center text-sm text-tf-ink-muted">
        Already have an account?{' '}
        <Link to="/login" className="font-medium text-tf-brand hover:text-tf-brand-dim">
          Log in
        </Link>
      </p>
    </>
  );
}
